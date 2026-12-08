"""Signals that other searches named, run through Cold Case's own pipeline.

The first list is the six signals Painter et al. 2025 (AJ 169:222,
arXiv:2412.05786) name in the Breakthrough Listen Green Bank archive, on
stars of the 1,327-star survey. Four of them have no hit in the survey's
own tables, so there is no catalogue drift to start from: each is first
probed blindly in the three on-star scans (any drift up to 4 Hz/s, the
survey's own limit) for the strongest line that starts within PROBE_HZ of
the named frequency. That line's drift is then used, and the case runs as
a queue case does: measurement, rules, the comb test, three hidden test
signals. Results go to the ledger tables `external` and `external_controls`
and to cases/external.json; the queue is not touched.

The follow-up checks (other days, the same half hour, the days around) are
run by their own commands, as for an open event of the queue; `followup`
then reads what they wrote and closes a case that one of them explains.

usage: uv run python tools/external_cases.py run       probe and run every case
       uv run python tools/external_cases.py followup  apply D5, D7, D9 from the stored checks
       uv run python tools/external_cases.py report
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import s3_pilot

from coldcase import db, investigate, ledger, remote, repeat
from coldcase import dedoppler as dd

OUT = ROOT / "cases" / "external.json"
# The paper's frequencies sit 400 to 870 Hz from the lines in the data (a
# first run looked within 300 Hz and found one of six), so the probe looks
# within 1 kHz and the case then starts from the line it finds.
PROBE_HZ = 1000.0
PAINTER = "Painter et al. 2025 (AJ 169:222), named signal"
CASES = [
    # id, star, MJD day, frequency named in the paper (MHz), drift if given (Hz/s)
    ("xp01", "GJ412B", 57577, 1151.94082, None),
    ("xp02", "HIP100064", 57529, 1412.48393, None),
    ("xp03", "HIP54677", 57517, 1412.48393, None),
    ("xp04", "HIP21556", 57543, 1359.9441, None),
    ("xp05", "HIP99572", 57514, 1498.44515, None),
    ("xp06", "HIP116215", 57858, 1814.54601, -0.212),
]


def first_on_mjd(hits, star, day):
    r = hits.execute(
        "select min(s.mjd) from scans s join cadences c using (file_id) "
        "where upper(s.source) = ? and floor(s.mjd) = ? and c.pos = 0",
        (star, day),
    ).fetchone()
    return r[0]


def probe(hits, case):
    """Blind look for the line at the named frequency in the on-star scans.
    Returns (drift in the data's sign, S/N, scan position, offset Hz) or None."""
    scans, _ = investigate.resolve_scans(case, hits)
    best, first = None, None
    for s in scans:
        if s["role"] != "ON":
            continue
        try:
            cu = remote.read_cutout(s["url"], case["freq_mhz"], 5.0)
        except Exception as e:  # a scan that cannot be read is skipped
            print(f"    probe: scan {s['pos']} not read: {type(e).__name__}")
            continue
        fo = cu["foff"] * 1e6
        for h in dd.search(
            cu["data"], fo, cu["tsamp"], max_drift=4.0, snr_min=8, top=50
        ):
            off = (investigate._freq(cu, h["chan"]) - case["freq_mhz"]) * 1e6
            if abs(off) <= PROBE_HZ and (best is None or h["snr"] > best[1]):
                best = (h["drift"], h["snr"], s["pos"], off)
            if (
                s["pos"] == 0
                and abs(off) <= PROBE_HZ
                and (first is None or h["snr"] > first[1])
            ):
                first = (h["drift"], h["snr"], s["pos"], off)
    # the case's time is the first on-star scan, so start from the line there
    return first or best


def run():
    led, hits = ledger.connect(), db.connect()
    led.execute(
        "create table if not exists external("
        + ", ".join(
            f"{c} {'real' if c in ('freq_mhz', 'drift', 'mjd', 'snr', 'net_mb', 'seconds') else 'text'}"
            for c in s3_pilot.COLS
        ).replace("case_id text", "case_id text primary key")
        + ", source text)"
    )
    led.execute(
        "create table if not exists external_controls(case_id text primary key, event text, "
        "kind text, recovered int, status text, verdict text, why text)"
    )
    led.commit()
    out = []
    with repeat._turn():
        for cid, star, day, f, d in CASES:
            mjd = first_on_mjd(hits, star, day)
            case = {
                "id": cid,
                "origin": PAINTER,
                "target": star,
                "site": "GBT",
                "freq_mhz": f,
                "drift": d if d is not None else 0.0,
                "mjd": mjd,
                # the named frequency is off by hundreds of hertz: the seed is
                # the strongest line of the probed drift in the cutout around it
                "freq_exact": False,
                "band": "L" if f < 1850 else "S",
                "snr": 0.0,
            }
            print(f"{cid} {star} {f} MHz, MJD {mjd:.4f}")
            if True:
                p = probe(hits, case)
                if p is None:
                    print(
                        f"    probe: no line of S/N 8 within {PROBE_HZ:.0f} Hz in any on-star scan"
                    )
                else:
                    print(
                        f"    probe: line at drift {p[0]:+.4f} Hz/s, S/N {p[1]:.1f}, scan {p[2]}, {p[3]:+.0f} Hz"
                    )
                    case["drift"], case["snr"] = float(p[0]), float(p[1])
                    case["origin"] = f"{PAINTER}; line found {p[3]:+.0f} Hz from it"
            try:
                row = s3_pilot.one_into(led, hits, case, "external_controls")
            except Exception as e:
                print(f"    failed: {type(e).__name__}: {e}"[:200])
                continue
            finally:
                remote.clear_chunks()
            row["source"] = PAINTER
            cols = s3_pilot.COLS + ["source"]
            led.execute(
                f"insert or replace into external ({', '.join(cols)}) values ({','.join('?' * len(cols))})",
                [row[k] for k in cols],
            )
            led.commit()
            out.append(row)
            print(
                f"    {row['status']} ({row['verdict']}) on {row['on_above']} off {row['off_above']} "
                f"{row['why'][:200]} [{(row['net_mb'] or 0) / 1000:.2f} GB, {row['seconds']:.0f} s]"
            )
    report()


def followup():
    """Close an open external case that a stored follow-up check explains:
    repeat.json (D5), session.json (D7) or probe_perm.json (D9). The checks
    themselves are not run here."""
    from coldcase import probe as probe_days

    led = ledger.connect()
    for cid, status in led.execute(
        "select case_id, status from external order by case_id"
    ).fetchall():
        if status != "open":
            continue
        folder = ROOT / "cases" / "evidence" / cid
        why = []
        for name in ("repeat.json", "session.json"):
            f = folder / name
            if f.exists():
                text = (json.loads(f.read_text()).get("summary") or {}).get(
                    "direct_evidence"
                )
                if text:
                    why.append(text)
        d9, _ = probe_days.closure(cid)
        if d9:
            why.append(d9)
        if not why:
            print(f"{cid}: stays open")
            continue
        led.execute(
            "update external set status='closed', verdict=?, why=? where case_id=?",
            ("rfi_identified" if d9 else "rfi_probable", json.dumps(why), cid),
        )
        led.commit()
        print(f"{cid}: closed. {why[0][:160]}")
    report()


def report():
    led = ledger.connect()
    rows = [
        dict(zip(s3_pilot.COLS + ["source"], r))
        for r in led.execute(
            f"select {', '.join(s3_pilot.COLS)}, source from external order by case_id"
        )
    ]
    ctl = led.execute(
        "select case_id, event, kind, recovered, status, verdict from external_controls order by case_id"
    ).fetchall()
    OUT.write_text(
        json.dumps(
            {
                "cases": rows,
                "controls": [
                    dict(
                        zip(
                            (
                                "case_id",
                                "event",
                                "kind",
                                "recovered",
                                "status",
                                "verdict",
                            ),
                            c,
                        )
                    )
                    for c in ctl
                ],
            },
            indent=1,
        )
    )
    for r in rows:
        print(
            f"{r['case_id']} {r['target']:10s} {r['freq_mhz']:.5f} {r['status']:7s} {r['verdict']:14s} on {r['on_above']} off {r['off_above']}"
        )
    for c in ctl:
        print("   test", c)


if __name__ == "__main__":
    {"run": run, "followup": followup, "report": report}.get(
        sys.argv[1] if len(sys.argv) > 1 else "", lambda: print(__doc__)
    )()
