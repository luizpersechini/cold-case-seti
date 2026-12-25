"""Could the survey-line check (coldcase/surveyline.py, D16) close a case?

The limits (a survey hit within 100 Hz in 100 scans or more, toward 10
targets or more, on 3 days or more, and 5 times as many scans as at the
places 2 to 8 kHz to either side) were chosen on 24 and 25 December 2026
after looking at every line the blind search had found up to FRESH. Those
lines cannot judge them, so two sets are kept apart by FRESH:

  seen    blocks searched up to FRESH. Shown for the record; no bar is scored
  fresh   blocks searched after FRESH: what counts. To be run once, when the
          search run that began on 24 December has ended; it refuses with
          fewer than FRESH_MIN planted signals

  planted   the test signals planted on the sky in the blind search and found
            by it. They sit at frequencies drawn at random, so a closure is
            wrong. The bar, set in advance: at most WRONG_MAX
  moved     every real line moved by 20 to 500 kHz, either way, MOVES times:
            how often a place with no line of its own is closed. Bar:
            MOVED_MAX
  closed    real lines that the other rules closed as interference: how many
            D16 would close too. Bar: at least RATIO_MIN times the rate on
            the planted signals, and more than none

If a bar fails, D16 closes nothing. Reads the ledger, the atlas and the
survey's hit tables; writes nothing.

usage: python tools/d16_rule.py seen|fresh
"""

import random
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from coldcase import atlas  # noqa: E402
from coldcase import surveyline as sl  # noqa: E402
from d1_replay import wilson  # noqa: E402

WRONG_MAX, MOVED_MAX, RATIO_MIN, MOVES = 0.005, 0.01, 10, 20
FRESH, FRESH_MIN = "2026-12-25T02:15:00", 400  # UTC


def verdict(ok):
    return "  PASS" if ok else "  FAIL"


def main():
    if sys.argv[1:] not in (["seen"], ["fresh"]):
        raise SystemExit(__doc__)
    fresh = sys.argv[1] == "fresh"
    led = sqlite3.connect(f"file:{atlas.LEDGER}?mode=ro", uri=True)
    # a block being searched has lines in the ledger and no time of its own
    # yet: it is in neither set
    mine_set = {
        (c, round(f, 3))
        for c, f in led.execute(
            "select cadence, block_mhz from bl_extra_blocks where error is null "
            f"and updated {'>' if fresh else '<='} ?",
            (FRESH,),
        )
    }
    mine = lambda c, f: (c, round(f, 3)) in mine_set
    planted = [
        f
        for c, b, f in led.execute(
            "select k.cadence, k.block_mhz, c.freq_mhz from bl_extra_controls k "
            "join cases c on c.id = k.case_id "
            "where k.found = 1 and k.kind like 'sky%'"
        )
        if mine(c, b)
    ]
    lines = [
        (f, s, v)
        for c, b, f, s, v in led.execute(
            "select cadence, block_mhz, freq_mhz, status, verdict from bl_extra "
            "where recovered = 1"
        )
        if mine(c, b)
    ]
    print(
        f"{'after' if fresh else 'up to'} {FRESH} UTC: {len(planted)} planted "
        f"sky signals found, {len(lines)} real lines"
    )
    if fresh and len(planted) < FRESH_MIN:
        raise SystemExit(f"too early: at least {FRESH_MIN} are needed")
    score = verdict if fresh else (lambda ok: "")
    con = sl.connect()
    hits = lambda freqs: sum(r["closes"] for r in sl.measure(con, freqs))

    p = hits(planted)
    print(f"planted: {wilson(p, len(planted))}{score(p <= WRONG_MAX * len(planted))}")

    rng = random.Random(161616 if fresh else 16)
    moved = [
        f + rng.choice((-1, 1)) * rng.uniform(0.02, 0.5)
        for f, _, _ in lines
        for _ in range(MOVES)
    ]
    m = hits(moved)
    print(
        f"moved 20 to 500 kHz: {wilson(m, len(moved))}"
        f"{score(m <= MOVED_MAX * len(moved))}"
    )

    rfi = [f for f, s, v in lines if s == "closed" and v == "rfi_probable"]
    r = hits(rfi)
    # r / len(rfi) >= RATIO_MIN * p / len(planted), without dividing
    ok = r > 0 and r * len(planted) >= RATIO_MIN * p * len(rfi)
    print(f"closed as interference, D16 too: {wilson(r, len(rfi))}{score(ok)}")

    for name, pick in (
        ("closed as not a tone", lambda s, v: s == "closed" and v == "not_a_tone"),
        ("open", lambda s, v: s == "open"),
    ):
        fs = [f for f, s, v in lines if pick(s, v)]
        print(f"{name}, D16 would close: {wilson(hits(fs), len(fs))}")


if __name__ == "__main__":
    main()
