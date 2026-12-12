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
HANDIN_RE = re.compile(r"^desk/handins/([a-z]+-\d\d)/([A-Za-z0-9-]+)\.json$")
MAX_BYTES = 200_000


def gh(*args, data=None):
    r = subprocess.run(
        ["gh", *args],
        input=None if data is None else json.dumps(data),
        capture_output=True,
        text=True,
        check=True,
    )
    return r.stdout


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


def check_comments(pr):
    return [
        c
        for c in api(f"repos/{REPO}/issues/{pr}/comments?per_page=100", paginate=True)
        if c["user"]["type"] == "Bot" and CHECK in c["body"]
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
            errs, notes = checker.check(local)
            ok &= not errs
            lines.append(f"- `{path}`: **{'FORMAT OK' if not errs else 'RETURN'}**")
            lines += [f"  - error: {e}" for e in errs]
            lines += [f"  - note: {n}" for n in notes]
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
    mine = check_comments(pr)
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
    for p in api(f"repos/{REPO}/pulls?state=open&per_page=100", paginate=True):
        files = api(
            f"repos/{REPO}/pulls/{p['number']}/files?per_page=100", paginate=True
        )
        if not any(f["filename"].startswith("desk/handins/") for f in files):
            continue
        sha = p["head"]["sha"]
        mine = check_comments(p["number"])
        if mine and SHA_MARK.format(sha=sha) in mine[-1]["body"]:
            continue
        print(f"checking #{p['number']} at {sha[:7]}")
        check_pr(p["number"], p["user"]["login"], sha)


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
