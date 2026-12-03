"""Replay the off-star rule (D1) on every stored test signal, offline.

The bundles of the test signals are on disk, so D1 can be decided again
under other thresholds with no download. A test signal counts only when
the line the search found is the planted one: same drift within the
rule's own tolerance, and not more than three times the planted strength.
The rest found a real line of the band instead and are listed apart.

usage: uv run python tools/d1_replay.py            # current thresholds
       uv run python tools/d1_replay.py --grid     # the thresholds tried
"""

import json
import math
import sqlite3
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from coldcase import triage

EV = ROOT / "cases" / "evidence"
PLACE_HZ = 25.0
SETS = (
    ("first", "controls", None),
    ("follow-up", "followup_controls", "followup"),
    ("pilot", "s3_pilot_controls", "s3_pilot"),
)


def wilson(k, n, z=1.96):
    if not n:
        return "0/0"
    p = k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return f"{k}/{n} = {100 * p:.1f}% ({100 * max(0, c - h):.1f}-{100 * (c + h):.1f})"


def planted(b):
    """Is the recovered line the planted one? It must sit within PLACE_HZ of
    where the tone was planted and keep its drift to three steps of the
    search (plus a tenth of the drift, for smearing). In the first set the
    search lands within a few hertz; a real line found instead sits tens of
    hertz away."""
    inj, seed = (b.get("case") or {}).get("inject"), b["seed"]
    if not inj or not seed.get("recovered"):
        return False
    off = seed.get("offset_from_catalogue_hz")
    return (
        abs(seed["drift"] - inj["drift"]) <= 0.03 + 0.1 * abs(inj["drift"])
        and off is not None
        and abs(off) <= PLACE_HZ
    )


def load():
    led = sqlite3.connect(f"file:{ROOT / 'cases' / 'ledger.sqlite'}?mode=ro", uri=True)
    out = []
    for name, table, parent in SETS:
        for cid, kind in led.execute(f"select case_id, kind from {table}"):
            p = EV / cid / "evidence.json"
            if p.exists():
                out.append(
                    (
                        name,
                        cid,
                        "leak" if kind == "leak" else "sky",
                        json.loads(p.read_text()),
                    )
                )
    return out


def d1(b):
    """The D1 lines the current thresholds give, without the other rules."""
    if not b["seed"].get("recovered"):
        return []
    return [x for x in triage.decide(b)["direct_evidence"] if x.startswith("D1")]


def part(line):
    for key, name in (
        ("stacked OFF", "stacked"),
        ("OFF scan margin", "margin"),
        ("two or more OFF", "two scans"),
        ("within 300 Hz", "wide 300"),
        ("within 1000 Hz", "wide 1000"),
        ("followed from scan", "followed"),
        ("at the predicted place", "crowded"),
    ):
        if key in line:
            return name
    return "other"


def score(rows, show=False):
    res = {}
    for name in [s[0] for s in SETS] + ["all"]:
        sky = [
            r for r in rows if r[2] == "sky" and name in (r[0], "all") and planted(r[3])
        ]
        leak = [
            r
            for r in rows
            if r[2] == "leak" and name in (r[0], "all") and planted(r[3])
        ]
        fc = [r for r in sky if d1(r[3])]
        caught = [r for r in leak if d1(r[3])]
        res[name] = (len(fc), len(sky), len(caught), len(leak))
        if show:
            print(
                f"  {name:10s} sky wrongly closed {wilson(len(fc), len(sky)):32s} leaks caught {wilson(len(caught), len(leak))}"
            )
            if name != "all":
                why = Counter(p for r in fc for p in {part(x) for x in d1(r[3])})
                alone = Counter(part(d1(r[3])[0]) for r in fc if len(d1(r[3])) == 1)
                if fc:
                    print(
                        f"             parts that fired on sky signals: {dict(why)}; alone: {dict(alone)}"
                    )
    return res


def queue(new):
    """Dry run on the 771: what D1 as it is now would change. Nothing is written."""
    led = sqlite3.connect(f"file:{ROOT / 'cases' / 'ledger.sqlite'}?mode=ro", uri=True)
    reopen, kept, unseen, n_open = [], 0, [], 0
    for cid, status, note in led.execute(
        "select case_id, status, note from queue order by case_id"
    ):
        if not (EV / cid / "evidence.json").exists():
            continue
        (
            triage.NEIGHBOUR_VETO,
            triage.FOLLOW_SAME_DRIFT,
            triage.D1_TRIALS,
            triage.REL_MARGIN,
        ) = False, False, 1, 0.0
        old = triage.decide_case(cid)
        (
            triage.NEIGHBOUR_VETO,
            triage.FOLLOW_SAME_DRIFT,
            triage.D1_TRIALS,
            triage.REL_MARGIN,
        ) = new
        now = triage.decide_case(cid)
        if status == "closed" and note in ("rfi_probable", "rfi_identified"):
            if old["status"] == "closed" and now["status"] == "open":
                reopen.append((cid, [x[:90] for x in old["direct_evidence"]]))
            else:
                kept += 1
        if status in ("open", "open_member"):
            n_open += status == "open"
            if now["status"] == "open" and now.get("on_scans_above_controls") == 0:
                unseen.append((cid, status))
    print(
        f"the 771, dry run: of the closures as local, {kept} stand and {len(reopen)} would reopen"
    )
    for cid, why in reopen:
        print(f"  {cid}: " + " | ".join(why))
    ev = [c for c, s in unseen if s == "open"]
    print(
        f"open events above their controls in no on-star scan: {len(ev)} of {n_open} "
        f"(and {len(unseen) - len(ev)} member signals): " + " ".join(ev)
    )


if __name__ == "__main__":
    rows = load()
    n_all = Counter((r[0], r[2]) for r in rows)
    n_ok = Counter((r[0], r[2]) for r in rows if planted(r[3]))
    print("test signals (all / the planted line was the one found):")
    for k in sorted(n_all):
        print(f"  {k[0]:10s} {k[1]:4s} {n_all[k]:5d} / {n_ok[k]:5d}")
    new = (
        triage.NEIGHBOUR_VETO,
        triage.FOLLOW_SAME_DRIFT,
        triage.D1_TRIALS,
        triage.REL_MARGIN,
    )
    (
        triage.NEIGHBOUR_VETO,
        triage.FOLLOW_SAME_DRIFT,
        triage.D1_TRIALS,
        triage.REL_MARGIN,
    ) = False, False, 1, 0.0
    print("D1 as it was before 2026-12-02:")
    score(rows, show=True)
    (
        triage.NEIGHBOUR_VETO,
        triage.FOLLOW_SAME_DRIFT,
        triage.D1_TRIALS,
        triage.REL_MARGIN,
    ) = new
    print(
        f"D1 now (neighbour veto {new[0]}, followed line keeps its drift {new[1]}, trials {new[2]}, relative margin {new[3]}):"
    )
    score(rows, show=True)
    if "--queue" in sys.argv:
        queue(new)
    if "--grid" in sys.argv:
        print(
            "grid: trials counted, and share of the control maximum an off-star excess must reach"
        )
        for veto in (False, True):
            for trials in (1, 3):
                for rel in (0.0, 0.1):
                    triage.NEIGHBOUR_VETO = triage.FOLLOW_SAME_DRIFT = veto
                    triage.D1_TRIALS, triage.REL_MARGIN = trials, rel
                    r = score(rows)
                    print(
                        f"  fixes {int(veto)} trials {trials} rel {rel:3.1f}: "
                        + " | ".join(
                            f"{k} sky {v[0]}/{v[1]} leak {v[2]}/{v[3]}"
                            for k, v in r.items()
                        )
                    )
