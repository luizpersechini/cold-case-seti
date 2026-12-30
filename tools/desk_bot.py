"""Desk watcher, run by .github/workflows/desk.yml (no AI, no secrets).

lease   an issue comment "lease" or "release" on a desk issue: confirm,
        refuse (someone else holds it) or give the unit back.
handin  a pull request: fetch each changed file as data (never run, never
        checked out), check it with tools/desk_check.py and post one
        comment, updated on each push.
expire  daily: leases past 72 hours with no open hand-in pull request
        from the holder are given back.

Lease state lives in the bot's own comments (an HTML marker), so the
watcher keeps no store of its own. Everything read from GitHub (comment
text, file contents, names) is data: it is parsed, never executed, and
never passed through a shell.

usage: python tools/desk_bot.py lease|handin|expire   (inputs in env)
"""

import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = os.environ.get("REPO", "luizpersechini/cold-case-seti")
DESK = json.loads((ROOT / "site_data" / "desk.json").read_text())
UNITS = {u["id"]: u for u in DESK["units"]}
BY_ISSUE = {u["issue"]: u for u in DESK["units"] if u.get("issue")}
LEASE_H = DESK.get("lease_hours", 72)
LEASE_RE = re.compile(r"<!-- desk-lease user=([A-Za-z0-9-]+) until=(\S+) -->")
FREE = "<!-- desk-free -->"
CHECK = "<!-- desk-check -->"
SHA_MARK = "<!-- desk-sha {sha} -->"
HANDIN_RE = re.compile(r"^desk/handins/([a-z]+-\d{2,})/([A-Za-z0-9-]+)\.json$")
MAX_BYTES = 200_000
MAX_LEASES = DESK.get("max_leases", 8)  # live leases one account may hold
PICK = "Pick a unit from https://coldcaseseti.org/desk/ ."


def clean(text):
    """Text from a hand-in, echoed in a comment of ours: it must not be able
    to write one of our own markers."""
    return str(text).replace("<!--", "<! --").replace("-->", "-- >")


def checked_at(body, sha):
    """Does this comment of ours say the pull request was checked at this
    commit? The marker counts only as the comment's last line."""
    return body.rstrip().endswith(SHA_MARK.format(sha=sha))


RETRY_WAITS = (5, 20)  # seconds before the second and third try
TRANSIENT_RE = re.compile(
    r"HTTP 5\d\d|\b50[0234]\b|timed? ?out|timeout|connection (reset|refused)|"
    r"\bEOF\b|TLS|handshake|could not resolve|no such host|temporary failure|"
    r"network is unreachable|broken pipe",
    re.I,
)


def is_read(args):
    """True for a `gh api` call that only reads (GET). Writes are never
    repeated: an answer lost after GitHub stored the write would post the
    comment or label twice."""
    if not args or args[0] != "api":
        return False
    args = list(args)
    for flag in ("-X", "--method"):
        if flag in args and args.index(flag) + 1 < len(args):
            return args[args.index(flag) + 1].upper() == "GET"
    return not any(a in ("--input", "-f", "-F", "--field", "--raw-field") for a in args)


def gh(*args, data=None):
    """Run gh. A read that fails with what looks like a passing network or
    server fault (5xx, timeout, reset, TLS, DNS) is tried again after
    RETRY_WAITS; anything else fails at once. The last failure is raised
    with the end of gh's own error message."""
    tries = 1 + (len(RETRY_WAITS) if is_read(args) else 0)
    for n in range(tries):
        r = subprocess.run(
            ["gh", *args],
            input=None if data is None else json.dumps(data),
            capture_output=True,
            text=True,
        )
        if r.returncode == 0:
            return r.stdout
        err = (r.stderr or "").strip()
        if n + 1 < tries and TRANSIENT_RE.search(err):
            time.sleep(RETRY_WAITS[n])
            continue
        raise GhError(
            r.returncode, ["gh", *args], output=r.stdout, stderr=r.stderr, tries=n + 1
        )


class GhError(subprocess.CalledProcessError):
    """A failed gh call; its text ends with gh's own last error line."""

    def __init__(self, *a, tries=1, **kw):
        super().__init__(*a, **kw)
        self.tries = tries

    def __str__(self):
        err = (self.stderr or "").strip()
        last = err.splitlines()[-1] if err else "no message"
        return f"{super().__str__()} after {self.tries} try(ies): {last}"


def api(path, method="GET", data=None, paginate=False):
    args = ["api", path, "-X", method]
    if paginate:
        args += ["--paginate", "--slurp"]
    if data is not None:
        args += ["--input", "-"]
    out = gh(*args, data=data)
    if not out.strip():
        return None
    if paginate:  # --slurp gives a list of pages
        return [x for page in json.loads(out) for x in page]
    return json.loads(out)


def now():
    return datetime.now(UTC)


def comment(issue, body):
    api(f"repos/{REPO}/issues/{issue}/comments", "POST", {"body": body})


def labels(issue, add=(), remove=()):
    if add:
        api(f"repos/{REPO}/issues/{issue}/labels", "POST", {"labels": list(add)})
    for name in remove:
        try:
            api(f"repos/{REPO}/issues/{issue}/labels/{name}", "DELETE")
        except subprocess.CalledProcessError:
            pass


def lease_of(issue):
    """(holder, until) of the live lease on an issue, or None."""
    state = None
    for c in api(f"repos/{REPO}/issues/{issue}/comments?per_page=100", paginate=True):
        if c["user"]["type"] != "Bot":
            continue
        body = c["body"]
        m = LEASE_RE.search(body)
        if m:
            state = (m.group(1), datetime.fromisoformat(m.group(2)))
        elif FREE in body:
            state = None
    return state


def stamp(t):
    return t.strftime("%Y-%m-%d %H:%M UTC")


def do_lease():
    issue = int(os.environ["ISSUE_NUMBER"])
    user = os.environ["COMMENT_USER"]
    words = os.environ.get("COMMENT_BODY", "").strip().lower().split()
    word = re.sub(r"[^a-z]", "", words[0]) if words else ""
    if word not in ("lease", "release") or issue not in BY_ISSUE:
        return
    unit = BY_ISSUE[issue]["id"]
    held = lease_of(issue)
    live = held if held and held[1] > now() else None
    if word == "release":
        if live and live[0].lower() == user.lower():
            labels(issue, remove=["leased"])
            comment(issue, f"{unit} is free again; @{user} gave it back.\n\n{FREE}")
        return
    if live and live[0].lower() != user.lower():
        comment(
            issue,
            f"@{user}: {unit} is leased by @{live[0]} until {stamp(live[1])}. "
            "Pick another unit from https://coldcaseseti.org/desk/ .",
        )
        return
    if live:
        comment(issue, f"@{user}: you already hold {unit} until {stamp(live[1])}.")
        return
    no = refusal(issue, user)
    if no:
        comment(issue, f"@{user}: {no}")
        return
    until = now() + timedelta(hours=LEASE_H)
    labels(issue, add=["leased"])
    comment(
        issue,
        f"Leased to @{user} until {stamp(until)}. Hand in by pull request: one file, "
        f"`desk/handins/{unit}/{user}.json`, title `{unit}: hand-in`, body `Unit #{issue}`. "
        "Format: desk/HANDIN.md. A check runs on the pull request; a person reads "
        "every hand-in.\n\n"
        f"<!-- desk-lease user={user} until={until.isoformat(timespec='seconds')} -->",
    )


def refusal(issue, user):
    """Why this account may not lease this unit now, or None."""
    u = BY_ISSUE[issue]
    if api(f"repos/{REPO}/issues/{issue}")["state"] != "open":
        return f"{u['id']} is finished and its issue is closed. {PICK}"
    invited = u.get("invited")
    if invited is not None and user.lower() not in {x.lower() for x in invited}:
        return (
            f"{u['id']} is by invitation only, and this account was not "
            f"invited. {PICK}"
        )
    held = 0
    for i in api(
        f"repos/{REPO}/issues?labels=leased&state=open&per_page=100", paginate=True
    ):
        if i["number"] == issue or i["number"] not in BY_ISSUE:
            continue
        other = lease_of(i["number"])
        held += bool(
            other and other[0].lower() == user.lower() and other[1] > now()
        )
    if held >= MAX_LEASES:
        return (
            f"you hold {held} units, the most one account may hold at a time. "
            'Hand one in, or comment "release" on one, and ask again.'
        )
    return None


def load_checker():
    spec = importlib.util.spec_from_file_location(
        "desk_check", ROOT / "tools" / "desk_check.py"
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def do_handin():
    check_pr(
        int(os.environ["PR_NUMBER"]),
        os.environ["PR_AUTHOR"],
        os.environ["PR_HEAD_SHA"],
    )


MAINTAINERS = {"luizpersechini"}


def check_comments(pr):
    """Format-check comments, from the Action bot or from the maintainer's Mac
    (tools/desk_auto.py posts as the maintainer)."""
    return [
        c
        for c in api(f"repos/{REPO}/issues/{pr}/comments?per_page=100", paginate=True)
        if CHECK in c["body"]
        and (c["user"]["type"] == "Bot" or c["user"]["login"].lower() in MAINTAINERS)
    ]


def check_pr(pr, author, sha):
    files = api(f"repos/{REPO}/pulls/{pr}/files?per_page=100", paginate=True)
    checker = load_checker()
    lines, ok = [], True
    if len(files) != 1:
        ok = False
        lines.append(
            f"- This pull request changes {len(files)} files; a hand-in is exactly one file."
        )
    with tempfile.TemporaryDirectory() as tmp:
        for f in files:
            path = f["filename"]
            m = HANDIN_RE.match(path)
            if not m or f["status"] not in ("added", "modified"):
                ok = False
                lines.append(
                    f"- `{path}` ({f['status']}): only new files under `desk/handins/<unit>/` are accepted."
                )
                continue
            unit, name = m.groups()
            if name.lower() != author.lower():
                ok = False
                lines.append(
                    f"- `{path}`: the file name must be your GitHub name, `{author}.json`."
                )
            meta = api(f"repos/{REPO}/contents/{path}?ref={sha}")
            if not meta or meta.get("size", MAX_BYTES + 1) > MAX_BYTES:
                ok = False
                lines.append(f"- `{path}`: missing or over {MAX_BYTES // 1000} kB.")
                continue
            raw = gh(
                "api",
                f"repos/{REPO}/contents/{path}?ref={sha}",
                "-H",
                "Accept: application/vnd.github.raw",
            )
            local = Path(tmp) / path
            local.parent.mkdir(parents=True, exist_ok=True)
            local.write_text(raw)
            try:
                errs, notes = checker.check(local)
            except Exception as e:  # noqa: BLE001
                errs, notes = [f"could not be checked ({type(e).__name__})"], []
            ok &= not errs
            lines.append(f"- `{path}`: **{'FORMAT OK' if not errs else 'RETURN'}**")
            lines += [f"  - error: {clean(e)}" for e in errs]
            lines += [f"  - note: {clean(n)}" for n in notes]
            u = UNITS.get(unit)
            if u and u.get("issue"):
                held = lease_of(u["issue"])
                if held and held[0].lower() == author.lower():
                    lines.append(f"  - lease: held by @{author} on #{u['issue']}")
                else:
                    lines.append(
                        f"  - lease: @{author} holds no lease on #{u['issue']}; a person will decide"
                    )
    head = "Automatic format check: " + (
        "passed." if ok else "please fix and push again."
    )
    body = (
        f"{head}\n\n"
        + "\n".join(lines)
        + "\n\nThis checks the format only. A person reads "
        "every hand-in and answers here: ACCEPTED, REJECTED with the reason, or a question."
        f"\n\n{CHECK}\n{SHA_MARK.format(sha=sha)}"
    )
    # Edit our own last check only: the Action cannot edit the Mac's comments
    # and the Mac cannot edit the Action's.
    bot = bool(os.environ.get("GITHUB_ACTIONS"))
    mine = [c for c in check_comments(pr) if (c["user"]["type"] == "Bot") == bot]
    if mine:
        api(f"repos/{REPO}/issues/comments/{mine[-1]['id']}", "PATCH", {"body": body})
    else:
        comment(pr, body)
    labels(pr, add=["desk"])


def do_sweep():
    """Format-check every open hand-in pull request not yet checked at its head.

    Runs on a schedule because GitHub blocks pull_request_target on public
    repositories by default. Files are fetched as data; no pull request code
    is checked out or run.
    """
    failed = []
    for p in api(f"repos/{REPO}/pulls?state=open&per_page=100", paginate=True):
        files = api(
            f"repos/{REPO}/pulls/{p['number']}/files?per_page=100", paginate=True
        )
        if not any(f["filename"].startswith("desk/handins/") for f in files):
            continue
        sha = p["head"]["sha"]
        mine = check_comments(p["number"])
        if mine and checked_at(mine[-1]["body"], sha):
            continue
        print(f"checking #{p['number']} at {sha[:7]}")
        try:  # one pull request that cannot be checked must not stop the rest
            check_pr(p["number"], p["user"]["login"], sha)
        except Exception as e:  # noqa: BLE001
            failed.append(p["number"])
            print(f"#{p['number']}: not checked ({type(e).__name__}: {e})"[:300])
    if failed:
        raise SystemExit(f"not checked: {failed}")


def open_handins():
    """{(unit, author_lower)} for open pull requests touching desk/handins/."""
    out = set()
    for p in api(f"repos/{REPO}/pulls?state=open&per_page=100", paginate=True):
        for f in api(
            f"repos/{REPO}/pulls/{p['number']}/files?per_page=100", paginate=True
        ):
            m = HANDIN_RE.match(f["filename"])
            if m:
                out.add((m.group(1), p["user"]["login"].lower()))
    return out


def do_expire():
    issues = api(
        f"repos/{REPO}/issues?labels=leased&state=open&per_page=100", paginate=True
    )
    if not issues:
        return
    pending = open_handins()
    for i in issues:
        u = BY_ISSUE.get(i["number"])
        if not u:
            continue
        held = lease_of(i["number"])
        if held and held[1] > now():
            continue
        if held and (u["id"], held[0].lower()) in pending:
            continue
        labels(i["number"], remove=["leased"])
        who = f"@{held[0]}'s lease" if held else "The lease"
        comment(
            i["number"],
            f"{who} lapsed with no hand-in pull request. {u['id']} is free again.\n\n{FREE}",
        )


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    {"lease": do_lease, "handin": do_handin, "sweep": do_sweep, "expire": do_expire}[
        cmd
    ]()


if __name__ == "__main__":
    main()
