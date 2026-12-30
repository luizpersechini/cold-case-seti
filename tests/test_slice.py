"""tools/slice.py against a refusing server, a failing slice and hand-ins
made to pass unseen (QA round of 30 December 2026). No network.

    uv run pytest -q tests/test_slice.py
"""

import copy
import json
import sys
import urllib.error
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import slice as sl  # noqa: E402

BLOCKS = [1400.0 + 3 * i for i in range(10)]


def a_slice(f_c=1400.0, **kw):
    line = {"freq_mhz": f_c + 0.1, "drift": 0.1, "snr": 30.0, "scan": 0}
    return {
        "block_mhz": f_c,
        "hits": [2, 0, 1],
        "crowded": [False, False, False],
        "tests": {"leak": "closed", "sky_persistent": "open", "sky_intermittent": "open"},
        "lines": [line | {"status": "closed", "verdict": "rfi_identified", "why": ["D1: x"]}],
        "net_mb": 400.0,
        "seconds": 300.0,
    } | kw  # fmt: skip


@pytest.fixture
def desk(monkeypatch, tmp_path):
    """A clone of our own: one unit of ten slices, and a search that never
    touches the network."""
    from coldcase import remote

    units = tmp_path / "desk" / "units"
    units.mkdir(parents=True)
    obs = {"key": "k", "target": "T", "blocks": BLOCKS, "scans": [{"url": "https://x/y"}]}
    (units / "slice-09.json").write_text(
        json.dumps({"unit": "slice-09", "commit": "c", "code": "abc", "observation": obs})
    )
    monkeypatch.setattr(sl, "ROOT", tmp_path)
    monkeypatch.setattr(sl, "UNITS", units)
    monkeypatch.setattr(sl, "OURS", tmp_path / "ours")
    monkeypatch.setattr(sl, "code", lambda: "abc")
    monkeypatch.setattr(sl, "free_to_run", lambda: None)
    monkeypatch.setattr(sl, "known", lambda key, f_c: None)
    monkeypatch.setattr(remote, "clear_chunks", lambda: None)
    return tmp_path / "desk" / "handins" / "slice-09" / "me.json"


def searches(monkeypatch, fail=()):
    """search() that raises for the blocks in `fail`, the way a refusal
    reaches us: as some other error, with no status in it."""

    def search(cad, f_c, say=print):
        if f_c in fail:
            raise TypeError("cannot pickle 'CIMultiDictProxy' object")
        return a_slice(f_c)

    monkeypatch.setattr(sl, "search", search)


def quiet(*a, **k):
    pass


def http_error(code):
    def opener(req, timeout):
        raise urllib.error.HTTPError(req.full_url, code, "x", {}, None)

    return opener


def test_a_refusal_is_asked_for_not_guessed():
    assert sl.asks_for_pause("https://x/y", http_error(503))
    assert sl.asks_for_pause("https://x/y", http_error(429))
    assert not sl.asks_for_pause("https://x/y", http_error(404))

    def down(req, timeout):
        raise urllib.error.URLError("no route")

    assert not sl.asks_for_pause("https://x/y", down)

    class Fine:
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    assert not sl.asks_for_pause("https://x/y", lambda req, timeout: Fine())


def test_a_refusing_server_stops_the_run_and_keeps_what_is_done(monkeypatch, desk):
    searches(monkeypatch, fail=BLOCKS[2:])
    asked = []
    monkeypatch.setattr(sl, "asks_for_pause", lambda url: asked.append(url) or True)
    with pytest.raises(SystemExit, match="asks for a pause"):
        sl.run("slice-09", "me", say=quiet)
    assert asked == ["https://x/y"]  # one small request, then nothing more
    assert [s["block_mhz"] for s in json.loads(desk.read_text())["slices"]] == BLOCKS[:2]


def test_two_failures_in_a_row_stop_the_run(monkeypatch, desk):
    searches(monkeypatch, fail=[BLOCKS[1], BLOCKS[4], BLOCKS[5], BLOCKS[6]])
    monkeypatch.setattr(sl, "asks_for_pause", lambda url: False)
    with pytest.raises(SystemExit, match="in a row"):
        sl.run("slice-09", "me", say=quiet)
    done = [s["block_mhz"] for s in json.loads(desk.read_text())["slices"]]
    assert done == [BLOCKS[0], BLOCKS[2], BLOCKS[3]]  # one failure alone goes on


def test_a_slice_that_keeps_failing_can_be_handed_in(monkeypatch, desk):
    unit = json.loads((sl.UNITS / "slice-09.json").read_text())
    searches(monkeypatch, fail=[BLOCKS[3]])
    monkeypatch.setattr(sl, "asks_for_pause", lambda url: False)
    sl.run("slice-09", "me", say=quiet)
    h = json.loads(desk.read_text())
    assert len(h["slices"]) == 9 and sl.problems(h, unit)  # one missing: returned
    sl.run("slice-09", "me", say=quiet, skip_failed=True)
    h = json.loads(desk.read_text())
    failed = [s for s in h["slices"] if "failed" in s]
    assert [s["block_mhz"] for s in failed] == [BLOCKS[3]] and "TypeError" in failed[0]["failed"]
    assert sl.problems(h, unit) == []
    assert not list(desk.parent.glob("*.tmp"))
    searches(monkeypatch)  # the archive is back: the failed slice is tried again
    sl.run("slice-09", "me", say=quiet)
    h = json.loads(desk.read_text())
    assert len(h["slices"]) == 10 and not any("failed" in s for s in h["slices"])


def test_a_damaged_file_is_not_overwritten(monkeypatch, desk):
    searches(monkeypatch)
    desk.parent.mkdir(parents=True)
    desk.write_text('{"unit": "slice-09", "slices": [')
    with pytest.raises(SystemExit, match="damaged"):
        sl.run("slice-09", "me", say=quiet)
    assert desk.read_text().endswith("[")


def test_form_check_refuses_what_the_program_never_writes():
    unit = {"code": "abc", "observation": {"blocks": [1400.0]}}

    def errs(**kw):
        s = a_slice()
        line = kw.pop("line", None)
        s |= kw
        if line is not None:
            s["lines"] = [s["lines"][0] | line]
        return sl.problems({"code": "abc", "slices": [s]}, unit)

    assert errs() == []
    nan, inf = float("nan"), float("inf")
    for line in (
        {"freq_mhz": nan},
        {"drift": inf},
        {"snr": -1.0},
        {"snr": True},
        {"scan": False},
        {"scan": 1},
        {"why": [5]},
        {"status": []},
        {"status": "shut"},
        {"verdict": "made_up"},
        {"freq_mhz": 1500.0},
    ):
        assert errs(line=line), line
    no_verdict = a_slice()
    del no_verdict["lines"][0]["verdict"]
    assert sl.problems({"code": "abc", "slices": [no_verdict]}, unit)
    for kw in (
        {"hits": [-1, 0, 0]},
        {"hits": [10**9, 0, 0], "crowded": [True, False, False]},
        {"tests": {"a": "open", "b": "open", "c": "open"}},
        {"tests": a_slice()["tests"] | {"leak": "maybe"}},
        {"block_mhz": "1400.0"},
        {"block_mhz": nan},
        {"net_mb": "many"},
        {"failed": "x"},  # a failed slice carries nothing else
    ):
        assert errs(**kw), kw
    assert set(sl.VERDICTS) == set(__import__("coldcase.ledger").ledger.VERDICTS)


def test_a_changed_handin_is_drawn_again(monkeypatch, desk):
    h = {"unit": "slice-09", "github": "me", "code": "abc",
         "slices": [a_slice(f, lines=[], hits=[0, 0, 0]) for f in BLOCKS]}  # fmt: skip
    desk.parent.mkdir(parents=True)
    desk.write_text(json.dumps(h))
    pick = sl.OURS / "slice-09" / "me" / "to_redo.json"
    assert sl.check(desk, say=quiet) is False  # one slice waits to be searched here
    first = json.loads(pick.read_text())
    assert len(first["drawn"]) == 1
    sl.check(desk, say=quiet)
    assert json.loads(pick.read_text()) == first  # the same file: the same draw
    # we search the drawn slice; the sender then changes another one
    f0 = first["drawn"][0]
    (pick.parent / f"ours_{f0:.4f}.json").write_text(json.dumps(a_slice(f0, lines=[], hits=[0, 0, 0])))
    assert sl.check(desk, say=quiet) is True
    v2 = copy.deepcopy(h)
    next(s for s in v2["slices"] if s["block_mhz"] != f0)["hits"] = [1, 0, 0]
    desk.write_text(json.dumps(v2))
    said = []
    sl.check(desk, say=lambda *a: said.append(" ".join(map(str, a))))
    second = json.loads(pick.read_text())
    assert second["sha"] != first["sha"] and len(second["drawn"]) == 1
    assert any(x.startswith(f"{f0:.4f}: agrees") for x in said)  # still compared


def test_open_units_ask_for_this_copy_of_the_program():
    """A change to any file of slice.CODE strands the helpers of every unit
    not yet handed in: write those units again (make_units.py --slices)."""
    for p in sorted((ROOT / "desk" / "units").glob("slice-*.json")):
        u = json.loads(p.read_text())
        if any((ROOT / "desk" / "handins" / u["unit"]).glob("*.json")):
            continue
        assert u["code"] == sl.code(), p.name
