"""Check desk hand-ins as they arrive, on the maintainer's Mac (desk v1).

Run every 15 minutes by launchd (tools/launchd/org.coldcaseseti.desk-auto.plist):

1. List the open pull requests that touch desk/handins/.
2. Format check (tools/desk_bot.check_pr), unless one is already posted at
   the head commit, by the Action or by this script.
3. Content review (tools/desk_review.review), once per head commit: sources
   fetched as text (public https hosts only), quotes looked for, then a
   Claude reader with no tools gives an opinion.
4. Post the code's checks on the pull request. For scout hand-ins this is the
   source-by-source result; read and refute results are not posted, because
   they touch the hidden test signals. The post never carries a verdict word.
   Then notify the maintainer on the Mac. The verdict and the merge are his:
   tools/desk_verdict.py.

Nothing from a pull request is checked out or run; its file is read as data.
The API key comes from .env through coldcase.readers, for this process only.

usage: python -I tools/desk_auto.py [--dry-run] [--no-ai] [--pr N ...]
       --dry-run  review and print, post nothing, keep no state
"""

import fcntl
import importlib.util
import json
import shutil
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / "cases" / "desk_auto_state.json"
LOCK = ROOT / "cases" / "desk_auto.lock"
SPEND = ROOT / "cases" / "spend.jsonl"
CONTENT = "<!-- desk-content -->"
MAX_REVIEWS_PER_RUN = 3
DAILY_TOKEN_CAP = 400_000


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "tools" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def log(msg):
    print(f"{datetime.now(UTC).isoformat(timespec='seconds')} {msg}", flush=True)


def tokens_today():
    if not SPEND.exists():
        return 0
    day = datetime.now(UTC).date().isoformat()
    n = 0
    for line in SPEND.read_text().splitlines():
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if r.get("role") == "desk_review" and str(r.get("ts", "")).startswith(day):
            n += int(r.get("total_tokens") or 0)
    return n


def safe(s, n=300):
    """Text from a hand-in, made inert for a GitHub comment or a notification."""
    s = str(s).replace("`", "'").replace("@", "@​").replace("\n", " ")
    return s[:n]


def notify(title, text, url=None):
    """Clicking opens url when terminal-notifier is installed (brew install
    terminal-notifier); otherwise a plain osascript notification."""
    t = safe(text, 200).replace('"', "'").replace("\\", "/")
    tn = shutil.which("terminal-notifier")
    if tn:
        cmd = [tn, "-title", safe(title, 60), "-message", t, "-group", "coldcase-desk"]
        if url:
            cmd += ["-open", url]
    else:
        head = safe(title, 60).replace('"', "'").replace("\\", "/")
        cmd = ["osascript", "-e", f'display notification "{t}" with title "{head}"']
    subprocess.run(cmd, check=False, capture_output=True)


def content_body(result, sha):
    lines = ["Automatic content check (code only; this is not the verdict).", ""]
    if result.get("kind") == "scout" and result.get("format_ok"):
        keep = [
            c.strip()
            for c in result.get("checks") or []
            if c.startswith(
                ("  source", "  frequencies", "searched:", "pull request author")
            )
            or c.startswith("finding ")
        ]
        keep = [c.split(" — ")[0] if c.startswith("finding ") else c for c in keep]
        lines += ["```text", *[safe(c, 400) for c in keep], "```", ""]
        lines.append(
            "A quote not found word for word may still be right: some pages need a "
            "browser, and PDFs are opened by a person."
        )
    elif not result.get("format_ok"):
        lines.append("The format check must pass first; see the comment above.")
    else:
        lines.append("The checks of this kind of unit are run privately.")
    lines += [
        "",
        "A person reads every hand-in and answers here: ACCEPTED, REJECTED with "
        "the reason, or a question.",
        "",
        CONTENT,
        f"<!-- desk-sha {sha} -->",
    ]
    return "\n".join(lines)


def main():
    argv = sys.argv[1:]
    dry = "--dry-run" in argv
    ai = "--no-ai" not in argv
    only = {int(a) for a in argv if a.isdigit()}

    LOCK.parent.mkdir(parents=True, exist_ok=True)
    lock = open(LOCK, "w")  # noqa: SIM115
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        log("another run holds the lock; exiting")
        return

    bot = load("desk_bot")
    review = load("desk_review")
    state = json.loads(STATE.read_text()) if STATE.exists() else {}
    done = 0

    for p in bot.api(f"repos/{bot.REPO}/pulls?state=open&per_page=100", paginate=True):
        try:  # one pull request that breaks a check must not stop the others
            n, sha, author = p["number"], p["head"]["sha"], p["user"]["login"]
            if only and n not in only:
                continue
            files = bot.api(f"repos/{bot.REPO}/pulls/{n}/files?per_page=100", paginate=True)
            if not any(f["filename"].startswith("desk/handins/") for f in files):
                continue
            mark = f"<!-- desk-sha {sha} -->"
            # Only our own comments count: anyone can paste a marker into theirs.
            comments = [
                c
                for c in bot.api(
                    f"repos/{bot.REPO}/issues/{n}/comments?per_page=100", paginate=True
                )
                if c["user"]["type"] == "Bot"
                or c["user"]["login"].lower() in bot.MAINTAINERS
            ]
            # the marker counts only as the last line: a hand-in's own text, echoed
            # in a check, must not be able to stand in for it
            at = lambda c: c["body"].rstrip().endswith(mark)  # noqa: E731
            checked = any(bot.CHECK in c["body"] and at(c) for c in comments)
            posted = any(CONTENT in c["body"] and at(c) for c in comments)

            if not checked:
                log(f"#{n} {sha[:7]}: format check")
                if not dry:
                    bot.check_pr(n, author, sha)

            # state[n] == sha once a review finished with its reader (or with
            # --no-ai); a failed reader is tried again next run, posting nothing new.
            if state.get(str(n)) == sha and not dry:
                continue
            if done >= MAX_REVIEWS_PER_RUN:
                log(f"#{n}: left for the next run ({MAX_REVIEWS_PER_RUN} reviews per run)")
                continue
            use_ai = ai and tokens_today() < DAILY_TOKEN_CAP
            if ai and not use_ai:
                log(
                    f"#{n}: daily cap of {DAILY_TOKEN_CAP} tokens reached; code checks only"
                )

            log(f"#{n} {sha[:7]}: content review")
            pr, paths = review.from_pr(n)
            pr["number"] = n
            if pr["headRefOid"] != sha:
                log(f"#{n}: head moved during the run; next run")
                continue
            reader_error = ""
            for path in paths:
                try:
                    text = review.review(path, pr, use_ai)
                except Exception as e:  # noqa: BLE001  (API down, key refused, ...)
                    if not use_ai:
                        raise
                    reader_error = f"{type(e).__name__}: {str(e)[:120]}"
                    log(f"#{n}: Claude reader failed ({reader_error}); code checks only")
                    text = review.review(path, pr, False)
                result = json.loads((review.OUT / f"pr{n}.json").read_text())
                body = content_body(result, sha)
                op = result.get("opinion") or {}
                rec = op.get("recommendation") or (
                    "reader failed" if reader_error else "no reader"
                )
                if op.get("recommendation") not in (None, "", "accept", "reject", "ask"):
                    rec = "ask"  # the reader has three words; anything else is not one
                inj = " Embedded instructions reported." if op.get("injection") else ""
                if dry:
                    print(text, "\n---- would post ----\n", body, sep="\n")
                    continue
                if posted:
                    log(f"#{n}: content check already posted; reader says {rec}")
                    if reader_error:
                        continue
                else:
                    bot.comment(n, body)
                    log(f"#{n}: posted content check")
                notify(
                    f"Desk #{n}: {rec}",
                    f"{result.get('unit')} by {result.get('github')}.{inj} "
                    f"Click to open the pull request; review in cases/desk_reviews/pr{n}.md",
                    f"https://github.com/{bot.REPO}/pull/{n}",
                )
                log(f"#{n}: reader says {rec}{inj}")
            done += 1
            if not dry and not reader_error:
                state[str(n)] = sha
                STATE.write_text(json.dumps(state, indent=1))
                load("desk_next").refresh()
        except Exception as e:  # noqa: BLE001
            log(f"#{p['number']}: not reviewed ({type(e).__name__}: {str(e)[:200]})")
            continue


if __name__ == "__main__":
    main()
