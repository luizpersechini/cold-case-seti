"""How often does rule D9 close an event whose line is not seen toward other
stars?

For each event probed by coldcase/probe_perm.py, the same cached cutouts of
other stars' scans are read again and the event is moved to pretend
frequencies 10 to 250 kHz away, at its own drift. A sky-only signal is
absent toward other stars, so a pretend event is what D9 sees for one. Each
goes through the full statistic: the three window widths, the factor of
three, the factor for the number of events probed, and the need to stand
out in two scans. Every closure is a false one.

Cached data only; nothing is downloaded and the ledger is not touched.
Writes cases/d9_null.json.

usage: python tools/d9_null.py [--per-event 40]
"""

import hashlib
import json
import sys
from pathlib import Path

import numpy as np

from coldcase import db, probe, probe_perm, remote

OUT = Path(__file__).resolve().parent.parent / "cases" / "d9_null.json"


def load(case_id):
    folder = remote.ROOT / "cases" / "evidence" / case_id
    week = json.loads((folder / probe.NAME).read_text())
    b = json.loads((folder / "evidence.json").read_text())
    ev = week["event"]
    con = db.connect()
    cad = db.cadence_for(con, b["case"]["target"], ev["mjd"])
    listed = {
        (s["source"].upper(), round(s["mjd"], 5)): s
        for s in probe.scans(con, cad, b["case"]["target"], ev["mjd"], probe.DAYS)
    }
    cuts = []
    for r in week["scans"]:
        s = listed.get((r["source"].upper(), round(r["mjd"], 5)))
        if s is None or "error" in r:
            continue
        cu = probe_perm.cached(
            remote.url_for_scan(s["name"], s["source"]), ev["freq_mhz"]
        )
        if cu is not None:
            cuts.append((cu, probe_perm.best_snr(cu, ev["drift"], ev["drift_tol"])))
    return ev, cuts


def decide(ev, cuts, f_fake, n_events):
    per_scan = [
        (best, (f_fake - cu["fch1"]) / cu["foff"], abs(cu["foff"]) * 1e6)
        for cu, best in cuts
    ]
    res = [
        r for r in (probe_perm.one_width(per_scan, w) for w in probe_perm.PERM_W) if r
    ]
    if not res:
        return None
    k = min(res, key=lambda r: r["P"])
    p = min(1.0, k["P"] * len(res) * n_events)
    return {
        "P_corrected": min(1.0, k["P"] * len(res)),
        "P_over_events": p,
        "half_hz": k["half_hz"],
        "scans_standing_out": k["scans_standing_out"],
        "closed": bool(
            p < probe_perm.CHANCE_MAX
            and k["scans_standing_out"] >= probe_perm.MIN_SCANS
        ),
    }


def main():
    args = sys.argv[1:]
    per = int(args[args.index("--per-event") + 1]) if "--per-event" in args else 40
    ids = sorted(
        p.parent.name
        for p in (remote.ROOT / "cases" / "evidence").glob("*/" + probe_perm.NAME)
    )
    n_events = probe_perm.events_probed()
    rows = []
    for cid in ids:
        ev, cuts = load(cid)
        if not cuts:
            print(cid, "no cached scans")
            continue
        rng = np.random.default_rng(
            int(hashlib.sha1(("d9null:" + cid).encode()).hexdigest()[:8], 16)
        )
        offs = rng.uniform(10e3, 250e3, per) * rng.choice([-1, 1], per)
        got = 0
        for off in offs:
            d = decide(ev, cuts, ev["freq_mhz"] + off * 1e-6, n_events)
            if d is None:
                continue
            d.update(case=cid, offset_hz=round(float(off), 1))
            rows.append(d)
            got += d["closed"]
        n = sum(1 for r in rows if r["case"] == cid)
        below = sum(1 for r in rows if r["case"] == cid and r["P_corrected"] < 0.05)
        print(
            f"{cid}: {n} pretend events, {below} with corrected P below 0.05, {got} closed by D9"
        )
    OUT.write_text(json.dumps(rows, indent=1))
    n = len(rows)
    c = sum(r["closed"] for r in rows)
    b = sum(r["P_corrected"] < 0.05 for r in rows)
    print(
        f"all: {n} pretend events; {b} ({100 * b / max(n, 1):.1f}%) below 0.05 before the factor for "
        f"{n_events} events; {c} closed by D9"
    )


if __name__ == "__main__":
    main()
