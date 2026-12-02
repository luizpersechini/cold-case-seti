"""How often the seed search finds an ordinary catalogued hit.

Of the 771 queue hits, the seed search (investigate.pick_seed with
freq_exact) found no line at the catalogue position for 113. That rate means
little unless we know how often the same search finds hits that are ordinary
steady catalogued tones. The controls are the other hits of the survey's own
hit table in the same catalogue scan, inside the cutouts already read for
the queue hit (so nothing is downloaded), more than 300 Hz from any queue
hit. Each is given to pick_seed exactly as a queue hit is: catalogue
frequency, catalogue drift, the scan's time, freq_exact. A control counts
only when its whole track over the scan (|drift| x 320 s, plus 500 Hz) lies
inside the cutout.

Rates are given per S/N and |drift| bin beside the queue hits' own rate,
and reweighted to the queue hits' distribution over the bins, with a
bootstrap over queue events for the interval (controls in one cutout are
not independent).

Nothing is written to the ledger or to cases/evidence. Writes
cases/seed_recovery.json.

usage: python tools/seed_recovery.py [q00083 ...]
"""

import json
import sys
from pathlib import Path

import numpy as np

from coldcase import db, investigate, ledger, remote

OUT = Path(__file__).resolve().parent.parent / "cases" / "seed_recovery.json"
EXCL_HZ = 300.0
SPAN_S = 320.0
EDGE_HZ = 500.0
SNR_BINS = [0, 15, 25, 50, 100, np.inf]
DRIFT_BINS = [0, 0.1, 0.5, 1.0, 2.0, np.inf]


def bin_of(snr, drift):
    i = int(np.searchsorted(SNR_BINS, snr, side="right")) - 1
    j = int(np.searchsorted(DRIFT_BINS, abs(drift), side="right")) - 1
    return f"{i}{j}"


def label(key):
    i, j = int(key[0]), int(key[1])
    return (
        f"S/N {SNR_BINS[i]:g}-{SNR_BINS[i + 1]:g}, "
        f"|drift| {DRIFT_BINS[j]:g}-{DRIFT_BINS[j + 1]:g} Hz/s"
    )


def wilson(k, n, z=1.96):
    if n == 0:
        return None
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(c - h, 4), round(c + h, 4)]


def controls_for(con, q, half, others):
    """Other hits of the catalogue scan inside the cutout."""
    fids = [
        r[0]
        for r in con.execute(
            "select file_id from scans where abs(mjd - ?) < 0.0005 "
            "and lower(source) = lower(?)",
            [q["mjd"], q["target"]],
        ).fetchall()
    ]
    if not fids:
        return []
    rows = con.execute(
        "select freq, drift, snr from hits_u where file_id in (select unnest(?)) "
        "and abs(freq - ?) < ?",
        [fids, q["freq_mhz"], half / 1e3],
    ).fetchall()
    out, seen = [], set()
    for f, d, s in rows:
        key = round(f, 6)
        if key in seen:
            continue
        seen.add(key)
        off = abs(f - q["freq_mhz"]) * 1e6
        if any(abs(f - o) * 1e6 <= EXCL_HZ for o in others):
            continue
        if off + abs(d) * SPAN_S + EDGE_HZ > half * 1e3:
            continue
        out.append({"freq_mhz": f, "drift": float(d), "snr": float(s)})
    return out


def main():
    want = [a for a in sys.argv[1:] if a.startswith("q")]
    led = ledger.connect()
    con = db.connect()
    qs = [
        dict(zip(("case_id", "target", "freq_mhz", "drift", "mjd", "snr"), r))
        for r in led.execute(
            "select case_id, target, freq_mhz, drift, mjd, snr from queue order by case_id"
        )
    ]
    by_scan = {}
    for q in qs:
        by_scan.setdefault((q["target"].lower(), round(q["mjd"], 4)), []).append(
            q["freq_mhz"]
        )
    real, ctrl, skipped = [], [], {"no_bundle": 0, "no_cache": 0}
    for q in qs:
        if want and q["case_id"] not in want:
            continue
        p = remote.ROOT / "cases" / "evidence" / q["case_id"] / "evidence.json"
        if not p.exists():
            skipped["no_bundle"] += 1
            continue
        b = json.loads(p.read_text())
        real.append(
            {
                "case": q["case_id"],
                "snr": q["snr"],
                "drift": q["drift"],
                "bin": bin_of(q["snr"], q["drift"]),
                "found": bool(b["seed"].get("recovered")),
            }
        )
        case = b["case"]
        got = investigate._cached_cuts(case, b)
        if got is None:
            skipped["no_cache"] += 1
            continue
        scans, cuts, half = got
        others = by_scan[(q["target"].lower(), round(q["mjd"], 4))]
        for h in controls_for(con, q, half, others):
            c = {
                "id": q["case_id"] + "-ctrl",
                "freq_mhz": h["freq_mhz"],
                "drift": h["drift"],
                "mjd": case["mjd"],
                "freq_exact": True,
            }
            try:
                _, info = investigate.pick_seed(c, scans, cuts, half)
            except (Exception, SystemExit) as e:  # recorded, not hidden
                ctrl.append({"case": q["case_id"], **h, "error": repr(e)})
                continue
            ctrl.append(
                {
                    "case": q["case_id"],
                    **h,
                    "bin": bin_of(h["snr"], h["drift"]),
                    "found": bool(info["recovered"]),
                    "by_position": "method" in info,
                    "offset_hz": info.get("offset_from_catalogue_hz"),
                    "found_drift": info.get("drift"),
                    "found_snr": info.get("snr"),
                }
            )
        print(
            q["case_id"],
            sum(1 for x in ctrl if x["case"] == q["case_id"]),
            "controls",
            flush=True,
        )
    summary = summarize(real, ctrl, skipped)
    OUT.write_text(json.dumps({"summary": summary, "controls": ctrl}, indent=1))
    print(json.dumps(summary, indent=1))


def summarize(real, ctrl, skipped):
    ok = [x for x in ctrl if "error" not in x]
    bins = sorted({x["bin"] for x in real} | {x["bin"] for x in ok})
    rows = []
    for k in bins:
        r = [x for x in real if x["bin"] == k]
        c = [x for x in ok if x["bin"] == k]
        rk, ck = sum(x["found"] for x in r), sum(x["found"] for x in c)
        rows.append(
            {
                "bin": label(k),
                "queue_hits": len(r),
                "queue_found": rk,
                "controls": len(c),
                "controls_found": ck,
                "controls_rate_95": wilson(ck, len(c)),
            }
        )

    def reweighted(sample_cases):
        """Control recovery weighted to the queue hits' bins, using only
        controls from the given cases (bins without controls dropped)."""
        idx = {}
        for x in ok:
            idx.setdefault(x["case"], []).append(x)
        cc = [x for cid in sample_cases for x in idx.get(cid, [])]
        num = den = 0.0
        for k in bins:
            w = sum(1 for x in real if x["bin"] == k)
            c = [x for x in cc if x["bin"] == k]
            if w and c:
                num += w * np.mean([x["found"] for x in c])
                den += w
        return num / den if den else float("nan")

    cases = sorted({x["case"] for x in ok})
    g = np.random.default_rng(20261201)
    boot = (
        [
            reweighted(list(g.choice(cases, len(cases), replace=True)))
            for _ in range(1000)
        ]
        if cases
        else []
    )
    covered = sum(1 for x in real if any(y["bin"] == x["bin"] for y in ok))
    return {
        "queue_hits": len(real),
        "queue_found": sum(x["found"] for x in real),
        "controls": len(ok),
        "controls_found": sum(x["found"] for x in ok),
        "controls_found_by_position": sum(x["by_position"] for x in ok),
        "control_errors": len(ctrl) - len(ok),
        "queue_events_with_controls": len(cases),
        "queue_hits_in_bins_with_controls": covered,
        "controls_rate_reweighted": round(reweighted(cases), 4) if cases else None,
        "controls_rate_reweighted_95_bootstrap_by_event": (
            [round(float(np.nanpercentile(boot, q)), 4) for q in (2.5, 97.5)]
            if boot
            else None
        ),
        "skipped": skipped,
        "bins": rows,
    }


if __name__ == "__main__":
    main()
