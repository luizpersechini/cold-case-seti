"""The Desk watcher's gh wrapper: a read that fails with a passing network
or server fault is tried again; anything else, and every write, fails at
once. No network: subprocess.run and time.sleep are replaced.

    uv run pytest -q tests/test_desk_bot.py
"""

import importlib.util
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture
def bot(monkeypatch):
    spec = importlib.util.spec_from_file_location(
        "desk_bot", ROOT / "tools" / "desk_bot.py"
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    waits = []
    monkeypatch.setattr(mod.time, "sleep", waits.append)
    mod.waits = waits
    return mod


def fake_run(monkeypatch, bot, results):
    """Each call to subprocess.run returns the next (returncode, stderr)."""
    calls = []

    def run(cmd, **kw):
        calls.append(cmd)
        code, err = results[len(calls) - 1]
        return subprocess.CompletedProcess(
            cmd, code, stdout="[]" if code == 0 else "", stderr=err
        )

    monkeypatch.setattr(bot.subprocess, "run", run)
    return calls


GET = ("api", "repos/o/r/pulls?state=open", "-X", "GET")


def test_read_retried_after_server_errors(monkeypatch, bot):
    calls = fake_run(
        monkeypatch, bot, [(1, "HTTP 502: Bad Gateway"), (1, "HTTP 502"), (0, "")]
    )
    assert bot.gh(*GET) == "[]"
    assert len(calls) == 3
    assert bot.waits == [5, 20]


def test_not_found_fails_at_once(monkeypatch, bot):
    calls = fake_run(monkeypatch, bot, [(1, "gh: Not Found (HTTP 404)")])
    with pytest.raises(subprocess.CalledProcessError) as e:
        bot.gh(*GET)
    assert len(calls) == 1 and bot.waits == []
    assert "HTTP 404" in str(e.value)


def test_write_never_repeated(monkeypatch, bot):
    calls = fake_run(monkeypatch, bot, [(1, "HTTP 502")])
    with pytest.raises(subprocess.CalledProcessError):
        bot.gh(
            "api",
            "repos/o/r/issues/1/comments",
            "-X",
            "POST",
            "--input",
            "-",
            data={"body": "x"},
        )
    assert len(calls) == 1 and bot.waits == []


def test_last_failure_carries_gh_message(monkeypatch, bot):
    calls = fake_run(
        monkeypatch,
        bot,
        [(1, "HTTP 503"), (1, "read: connection reset by peer"), (1, "i/o timeout")],
    )
    with pytest.raises(bot.GhError) as e:
        bot.gh(*GET)
    assert len(calls) == 3 and bot.waits == [5, 20]
    assert e.value.tries == 3
    assert str(e.value).endswith("after 3 try(ies): i/o timeout")


def test_which_calls_count_as_reads(bot):
    assert bot.is_read(("api", "x"))
    assert bot.is_read(("api", "x", "-H", "Accept: application/vnd.github.raw"))
    assert bot.is_read(GET)
    assert not bot.is_read(("api", "x", "-X", "DELETE"))
    assert not bot.is_read(("api", "x", "-f", "body=hi"))
    assert not bot.is_read(("pr", "comment", "1"))


# ---- hand-ins made to break the Desk (QA round of 30 December 2026) ----


def tool(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "tools" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def unit_of(checker, kind):
    return next(u["id"] for u in checker.UNITS.values() if u["kind"] == kind)


def test_malformed_handin_is_returned_not_raised(tmp_path):
    import json

    checker = tool("desk_check")
    base = {"github": "x", "agent": {"model": "m"}, "owner_agreed": True}
    scout, read, refute = (unit_of(checker, k) for k in ("scout", "read", "refute"))
    bad = [
        (scout, {"unit": []}),
        (scout, [1, 2]),
        (scout, {**base, "unit": scout, "kind": "scout", "searched": ["a"],
                 "findings": [{"type": [], "source_url": "https://a.b"}]}),
        (read, {**base, "unit": read, "kind": "read", "readings": [{"verdict": []}]}),
        (refute, {**base, "unit": refute, "kind": "refute", "argument_type": {}}),
        (scout, {**base, "unit": scout, "kind": "scout", "findings": [],
                 "searched": ["a"], "agent": {"model": 5}}),
    ]  # fmt: skip
    for uid, h in bad:
        p = tmp_path / uid / "x.json"
        p.parent.mkdir(exist_ok=True)
        p.write_text(json.dumps(h))
        errs, _ = checker.check(p)
        assert errs, h


def test_unit_numbers_go_past_99(bot):
    for rx in (bot.HANDIN_RE, tool("desk_verdict").HANDIN_RE):
        assert rx.match("desk/handins/scout-100/a-b.json").groups() == ("scout-100", "a-b")
        assert rx.match("desk/handins/scout-07/a.json")
        for no in ("desk/handins/scout-7/a.json", "desk/handins/../x.json",
                   "desk/handins/scout-07/a/b.json", "tools/desk_bot.py"):  # fmt: skip
            assert not rx.match(no)


def test_marker_counts_only_as_the_last_line(bot):
    sha = "a" * 40
    mark = bot.SHA_MARK.format(sha=sha)
    assert bot.checked_at(f"passed.\n\n{bot.CHECK}\n{mark}\n", sha)
    # a hand-in whose unit name is the marker, echoed in the error line
    forged = f"- error: unknown unit '{mark}'\n\n{bot.CHECK}\n" + bot.SHA_MARK.format(
        sha="b" * 40
    )
    assert not bot.checked_at(forged, sha)
    assert "<!--" not in bot.clean(mark) and "-->" not in bot.clean(mark)


def lease_world(monkeypatch, bot, state="open", leases=()):
    """A desk of three units; `leases` are (issue, holder) held for a day more."""
    from datetime import timedelta

    units = {
        7: {"id": "scout-07", "issue": 7},
        8: {"id": "slice-01", "issue": 8, "invited": ["Helper"]},
    }
    units |= {n: {"id": f"scout-{n}", "issue": n} for n in range(20, 40)}
    monkeypatch.setattr(bot, "BY_ISSUE", units)
    held = dict(leases)

    def api(path, method="GET", data=None, paginate=False):
        if "labels=leased" in path:
            return [{"number": n} for n in held]
        return {"state": state}

    monkeypatch.setattr(bot, "api", api)
    monkeypatch.setattr(
        bot,
        "lease_of",
        lambda n: (held[n], bot.now() + timedelta(days=1)) if n in held else None,
    )
    said, labelled = [], []
    monkeypatch.setattr(bot, "comment", lambda issue, body: said.append(body))
    monkeypatch.setattr(bot, "labels", lambda issue, add=(), remove=(): labelled.append(add))
    return said, labelled


def ask_lease(monkeypatch, bot, issue, user):
    monkeypatch.setenv("ISSUE_NUMBER", str(issue))
    monkeypatch.setenv("COMMENT_USER", user)
    monkeypatch.setenv("COMMENT_BODY", "lease")
    bot.do_lease()


def test_no_lease_on_a_closed_issue(monkeypatch, bot):
    said, labelled = lease_world(monkeypatch, bot, state="closed")
    ask_lease(monkeypatch, bot, 7, "anyone")
    assert "is finished" in said[0] and not labelled


def test_slice_units_go_only_to_the_invited(monkeypatch, bot):
    said, labelled = lease_world(monkeypatch, bot)
    ask_lease(monkeypatch, bot, 8, "anyone")
    assert "by invitation only" in said[0] and not labelled
    ask_lease(monkeypatch, bot, 8, "helper")  # GitHub names ignore case
    assert said[1].startswith("Leased to @helper") and labelled == [["leased"]]
    ask_lease(monkeypatch, bot, 7, "anyone")  # other units are for everybody
    assert said[2].startswith("Leased to @anyone")


def test_one_account_holds_a_limited_number_of_units(monkeypatch, bot):
    full = [(n, "Greedy") for n in range(20, 20 + bot.MAX_LEASES)]
    said, labelled = lease_world(monkeypatch, bot, leases=full)
    ask_lease(monkeypatch, bot, 7, "greedy")
    assert f"you hold {bot.MAX_LEASES} units" in said[0] and not labelled
    ask_lease(monkeypatch, bot, 7, "other")
    assert said[1].startswith("Leased to @other")
    said, _ = lease_world(monkeypatch, bot, leases=full[1:])
    ask_lease(monkeypatch, bot, 7, "greedy")
    assert said[0].startswith("Leased to @greedy")


def pull(files, who="ann", sha="c" * 40):
    return {"author": {"login": who}, "headRefOid": sha, "files": [{"path": f} for f in files]}


def test_only_a_single_handin_file_can_be_accepted(monkeypatch):
    v = tool("desk_verdict")
    monkeypatch.setattr(v, "gh", lambda *a: '{"unit": "scout-07"}')
    good = "desk/handins/scout-07/Ann.json"
    assert v.handin(pull([good])) == (good, {"unit": "scout-07"})
    for files in (
        [good, "tools/desk_auto.py"],  # a second file rides along
        [good, "desk/ledger.json"],
        ["desk/handins/scout-07/bob.json"],  # somebody else's name
        ["desk/handins/scout-08/ann.json"],  # the file says another unit
        ["tools/desk_bot.py"],
        [],
    ):
        with pytest.raises(SystemExit):
            v.handin(pull(files))
    # a rejection or a question still reaches a pull request with extra files
    assert v.handin(pull([good, "x.py"]), strict=False)[0] == good


def test_merge_names_the_commit_that_was_read():
    args = tool("desk_verdict").merge_args(12, "d" * 40, "s")
    assert args[args.index("--match-head-commit") + 1] == "d" * 40


def test_review_survives_any_handin(monkeypatch, tmp_path):
    r = tool("desk_review")
    monkeypatch.setattr(r, "OUT", tmp_path / "out")
    p = tmp_path / "scout-07" / "x.json"
    p.parent.mkdir()
    p.write_text("[1, 2]")
    assert "RETURN" in r.review(p, None, ai=False)

    class Passes:
        UNITS = {}

        @staticmethod
        def check(path):
            return [], []

    monkeypatch.setattr(r, "load", lambda name: Passes)
    p.write_text('{"unit": "refute-01", "kind": "refute", "look_at": {"scan": "x"}}')
    monkeypatch.setattr(r, "check_refute", lambda h: int(h["look_at"]["scan"]))
    assert "the checks could not run (ValueError" in r.review(p, None, ai=False)


def test_scout_sources_are_capped(monkeypatch):
    r = tool("desk_review")
    seen = []
    monkeypatch.setattr(r, "page_text", lambda url: (seen.append(url), ("text", None))[1])
    monkeypatch.setattr(r, "MAX_SOURCES", 2)
    h = {"findings": [{"source_url": f"https://a.b/{i}", "quote": "q"} for i in range(5)]}
    lines, _ = r.check_scout(h, "")
    assert len(seen) == 2 and sum("not fetched (limit" in x for x in lines) == 3


def test_notification_title_cannot_leave_its_quotes(monkeypatch):
    a = tool("desk_auto")
    ran = []
    monkeypatch.setattr(a.shutil, "which", lambda name: None)
    monkeypatch.setattr(a.subprocess, "run", lambda cmd, **kw: ran.append(cmd))
    a.notify('Desk #1: " & (do shell script "x") & "', "text")
    assert ran[0][2].count('"') == 4  # the two strings' own quotes, no more


def test_a_rule_handin_needs_its_risk_its_bar_and_closed_cases():
    checker = tool("desk_check")
    closed = sorted(checker.closed_cases())[:3]
    unit = {"ref": ["open-1"]}
    long = " ".join(["word"] * 30)
    good = {
        "outcome": "proposal",
        "about": "own idea",
        "name": "n",
        "pattern": long,
        "closes_when": "the share is under 0.02",
        "sky_risk": long,
        "test": {"planted": long, "bar": "0 of 300 closed"},
        "tried_on": [{"case": c, "meets": True, "measured": "1.2"} for c in closed],
    }
    assert checker.rule_problems(good, unit) == []
    for change in (
        {"sky_risk": "short"},
        {"test": {"planted": long, "bar": "none closed"}},  # a bar with no number
        {"closes_when": "when it looks local"},
        {"tried_on": good["tried_on"][:2]},
        {"tried_on": good["tried_on"][:2] + [{"case": "open-1", "meets": True, "measured": "1"}]},
        {"outcome": "close them"},
    ):  # fmt: skip
        assert checker.rule_problems({**good, **change}, unit), change
    fails = {
        "outcome": "does_not_work",
        "about": "desk/handins/rule-01/someone.json",
        "pattern": long,
        "why_not": long,
        "tried_on": good["tried_on"][:1],
    }
    assert checker.rule_problems(fails, unit) == []
    assert checker.rule_problems({**fails, "why_not": "it fails"}, unit)
