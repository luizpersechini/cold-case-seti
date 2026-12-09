"""What the wrong header declinations (coldcase/positions.py) changed in the
stored other-day (D5) and half-hour (D7) checks. Nothing is downloaded or
written to the ledger; reads cases/evidence/ and writes cases/dec_fix_check.json.

D5  repeat.json holds, for each other day, the frequency shift a sky signal
    would show (shift_hz), computed with the stored pointing. It is computed
    again with the corrected declination. A day matters when the prediction
    moves by more than the search window (the sky-frame search looked in the
    wrong place) or crosses the smallest shift that counts.
D7  session.json holds the angle between the event's pointing and each
    other star (separation_deg). It is computed again from the catalogue. A
    scan matters when it crosses the one degree below which it is not counted.

Run on 2026 December 8, before anything was measured again: 34 other days of
17 cases, the prediction off by more than 300 Hz on 11 of them (6 cases, 4
of them open; largest 1364 Hz), none across the smallest shift; 589
other-star scans of 143 cases, 27 toward pointings the catalogue lacks, 218
angles changed by more than 0.05 deg, one neighbour moved from 2.0 to 1.0
deg. The four open cases were then measured again, so a run today shows
fewer.

usage: PYTHONPATH=. python tools/dec_fix_check.py
"""

import json
from math import acos, cos, degrees, radians, sin
from pathlib import Path

from coldcase import checks, positions, repeat, session

ROOT = Path(__file__).resolve().parent.parent
EV = ROOT / "cases" / "evidence"
OUT = ROOT / "cases" / "dec_fix_check.json"


def sep_deg(ra1_h, dec1, ra2_h, dec2):
    a1, a2, d1, d2 = (
        radians(ra1_h * 15),
        radians(ra2_h * 15),
        radians(dec1),
        radians(dec2),
    )
    x = sin(d1) * sin(d2) + cos(d1) * cos(d2) * cos(a1 - a2)
    return degrees(acos(max(-1.0, min(1.0, x))))


def main():
    d5, d7, cases = [], [], []
    for folder in sorted(EV.iterdir()):
        cid = folder.name
        ev = folder / "evidence.json"
        if cid.startswith("c") or not ev.exists():
            continue
        try:
            b = json.loads(ev.read_text())
        except ValueError:
            continue
        if "pointing" not in b or b["pointing"].get("dec_deg") is None:
            continue
        ra, dec_old = b["pointing"]["ra_hours"], b["pointing"]["dec_deg"]
        _, dec = positions.pointing(b)
        changed = abs(dec - dec_old) > 1e-9
        if changed:
            cases.append({"case": cid, "dec_header": dec_old, "dec": round(dec, 4)})
        rp = folder / "repeat.json"
        if changed and rp.exists():
            r = json.loads(rp.read_text())
            e = r.get("event") or {}
            for day in r.get("days") or []:
                rows = [
                    s for s in (day.get("shifted") or {}).get("scans", []) if "mjd" in s
                ]
                if not rows or day.get("shift_hz") is None or "freq_mhz" not in e:
                    continue
                t = min(s["mjd"] for s in rows)

                def shift(d):
                    p = checks.sky_frame_prediction(
                        ra, d, "GBT", e["mjd"], e["freq_mhz"], [t]
                    )
                    return (p["freq_mhz"][0] - e["freq_mhz"]) * 1e6

                old, new = shift(dec_old), shift(dec)
                d5.append(
                    {
                        "case": cid,
                        "day": day["mjd"],
                        "outcome": day.get("outcome"),
                        "stored_shift_hz": day["shift_hz"],
                        "shift_header_hz": round(old, 1),
                        "shift_hz": round(new, 1),
                        "moved_hz": round(new - old, 1),
                        "outside_window": abs(new - old) > repeat.WINDOW_HZ,
                        "crosses_min_shift": (abs(old) >= repeat.MIN_SHIFT_HZ)
                        != (abs(new) >= repeat.MIN_SHIFT_HZ),
                    }
                )
        sp = folder / session.NAME
        if sp.exists():
            s = json.loads(sp.read_text())
            mjd = (s.get("event") or {}).get("mjd")
            for row in s.get("scans") or []:
                if row.get("separation_deg") is None:
                    continue
                other = positions.at(row.get("source"), mjd)
                if other is None:
                    d7.append(
                        {"case": cid, "source": row.get("source"), "known": False}
                    )
                    continue
                new = sep_deg(ra, dec, other[0] / 15, other[1])
                old = row["separation_deg"]
                d7.append(
                    {
                        "case": cid,
                        "source": row["source"],
                        "known": True,
                        "stored_deg": old,
                        "deg": round(new, 2),
                        "crosses_1_deg": (old >= session.MIN_SEP_DEG)
                        != (new >= session.MIN_SEP_DEG),
                        "outcome": (s.get("summary") or {}).get("outcome"),
                    }
                )
    OUT.write_text(json.dumps({"cases": cases, "d5": d5, "d7": d7}, indent=1))
    out = [x for x in d5 if x["outside_window"]]
    print(f"{len(cases)} stored cases with a corrected declination")
    print(
        f"D5: {len(d5)} other days of {len({x['case'] for x in d5})} cases; "
        f"prediction moved by more than {repeat.WINDOW_HZ:.0f} Hz on {len(out)} "
        f"({len({x['case'] for x in out})} cases); "
        f"{sum(x['crosses_min_shift'] for x in d5)} cross the smallest shift; "
        f"largest move {max((abs(x['moved_hz']) for x in d5), default=0):.0f} Hz"
    )
    chk = [abs(x["stored_shift_hz"] - x["shift_header_hz"]) for x in d5]
    print(f"    stored shift reproduced to within {max(chk, default=0):.0f} Hz")
    known = [x for x in d7 if x["known"]]
    moved = [x for x in known if abs(x["deg"] - x["stored_deg"]) > 0.05]
    print(
        f"D7: {len(d7)} other-star scans of {len({x['case'] for x in d7})} cases, "
        f"{len(d7) - len(known)} toward a star not in the catalogue; "
        f"{len(moved)} angles changed by more than 0.05 deg; "
        f"{sum(x['crosses_1_deg'] for x in known)} cross one degree; "
        f"smallest angle {min((x['deg'] for x in known), default=None)}"
    )
    for x in known:
        if x["crosses_1_deg"]:
            print("   ", x)


if __name__ == "__main__":
    main()
