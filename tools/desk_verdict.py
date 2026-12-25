"""Give the verdict on a desk hand-in (maintainer only).

accept  comment ACCEPTED on the pull request, merge it, add the hand-in to
        desk/ledger.json (the credit list shown on the Desk page), commit
        and push that, and tell the unit's issue.
reject  comment REJECTED with the reason and close the pull request.
ask     comment a QUESTION; the pull request stays open.

Nothing here closes or opens a case: an accepted refute or scout hand-in
says where the code should look next, and the code decides.

usage: python tools/desk_verdict.py <pull request> accept|reject|ask "one line" [--yes]
"""

import json
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = "luizpersechini/cold-case-seti"
MAINTAINERS = {"luizpersechini"}
LEDGER = ROOT / "desk" / "ledger.json"
DESK = json.loads((ROOT / "site_data" / "desk.json").read_text())
UNITS = {u["id"]: u for u in DESK["units"]}
EMAIL = "129916604+luizpersechini@users.noreply.github.com"


def gh(*args):
    return subprocess.run(
        ["gh", *args], capture_output=True, text=True, check=True
    ).stdout


def git(*args):
    return subprocess.run(
        ["git", "-C", str(ROOT), *args], capture_output=True, text=True, check=True
    ).stdout


def handin(pr):
    files = [f["path"] for f in pr["files"] if f["path"].startswith("desk/handins/")]
    if len(files) != 1:
        sys.exit(f"expected one file under desk/handins/, found {files}")
    raw = gh(
        "api",
        f"repos/{REPO}/contents/{files[0]}?ref={pr['headRefOid']}",
        "-H",
        "Accept: application/vnd.github.raw",
    )
    return files[0], json.loads(raw)


def main():
    args = [a for a in sys.argv[1:] if a != "--yes"]
    if (
        len(args) != 3
        or args[1] not in ("accept", "reject", "ask")
        or not args[0].isdigit()
    ):
        sys.exit(__doc__)
    n, verdict, line = int(args[0]), args[1], args[2].strip()
    me = gh("api", "user", "--jq", ".login").strip()
    if me.lower() not in MAINTAINERS:
        sys.exit(f"@{me} is not a maintainer of the desk")
    pr = json.loads(
        gh(
            "pr",
            "view",
            str(n),
            "-R",
            REPO,
            "--json",
            "author,files,state,url,headRefOid,title",
        )
    )
    if pr["state"] != "OPEN":
        sys.exit(f"pull request {n} is {pr['state']}")
    path, h = handin(pr)
    unit = UNITS.get(h.get("unit"))
    who = pr["author"]["login"]
    print(
        f'{verdict.upper()} {pr["url"]}\n  {path} by @{who}, unit {h.get("unit")}\n  "{line}"'
    )
    if "--yes" not in sys.argv and input("go? [y/N] ").strip().lower() != "y":
        sys.exit("nothing done")
    if verdict == "ask":
        gh(
            "pr",
            "comment",
            str(n),
            "-R",
            REPO,
            "--body",
            f"QUESTION from the maintainer: {line}",
        )
        print("asked")
        return
    if verdict == "reject":
        gh("pr", "comment", str(n), "-R", REPO, "--body", f"REJECTED: {line}")
        gh("pr", "close", str(n), "-R", REPO)
        print("rejected and closed")
        return
    gh(
        "pr",
        "comment",
        str(n),
        "-R",
        REPO,
        "--body",
        f"ACCEPTED: {line}\n\nCredited on https://coldcaseseti.org/desk/ .",
    )
    gh(
        "pr",
        "merge",
        str(n),
        "-R",
        REPO,
        "--squash",
        "--subject",
        f"{h.get('unit')}: hand-in by @{who} accepted",
    )
    if git("status", "--porcelain", "desk/ledger.json").strip():
        sys.exit(
            "desk/ledger.json has local changes: merged, but the credit was not added"
        )
    git("pull", "--ff-only", "-q", "origin", "main")
    led = json.loads(LEDGER.read_text()) if LEDGER.exists() else {"accepted": []}
    ag = h.get("agent") or {}
    led["accepted"].append(
        {
            "pr": n,
            "unit": h.get("unit"),
            "kind": h.get("kind"),
            "github": who,
            "model": ag.get("model"),
            "harness": ag.get("harness"),
            "handed_in": h.get("date"),
            "accepted": datetime.now(UTC).strftime("%Y-%m-%d"),
            "note": line,
        }
    )
    LEDGER.write_text(json.dumps(led, indent=1, ensure_ascii=False) + "\n")
    git("add", "desk/ledger.json")
    git(
        "-c",
        f"user.email={EMAIL}",
        "commit",
        "-q",
        "-m",
        f"Desk: credit @{who} for {h.get('unit')} (pull request {n})",
    )
    git("push", "-q", "origin", "main")
    if unit and unit.get("issue"):
        gh(
            "issue",
            "comment",
            str(unit["issue"]),
            "-R",
            REPO,
            "--body",
            f"A hand-in by @{who} was accepted (pull request #{n}).",
        )
        subprocess.run(
            [
                "gh",
                "issue",
                "edit",
                str(unit["issue"]),
                "-R",
                REPO,
                "--remove-label",
                "leased",
            ],
            check=False,
            capture_output=True,
        )
        if h.get("kind") != "read":  # a read unit stays open for a second reader
            for lab in ("help wanted", "good first issue"):
                subprocess.run(
                    ["gh", "issue", "edit", str(unit["issue"]), "-R", REPO]
                    + ["--remove-label", lab],
                    check=False,
                    capture_output=True,
                )
            gh("issue", "close", str(unit["issue"]), "-R", REPO, "-r", "completed")
    print(
        "accepted, merged and credited; rebuild and publish the site to show the credit"
    )


if __name__ == "__main__":
    main()
