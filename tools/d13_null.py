"""Fix and test the comb check's parameters (coldcase/comb.py, D13).

  dev     measure every event the other rules closed as local and every
          injected control measured as injected, at widths W_HZ of 3, 10 and
          30 kHz, and count the flags at STARS_MIN of 1, 2 and 3. Kept: the
          pair that flags the most events closed as local while flagging no
          more than 1% of the controls; on a tie the smaller width, then the
          larger STARS_MIN. Left out: the scout-04 line that prompted it
          (1380.501 MHz, 10 kHz either side). Open events are not read.
          Writes cases/d13_dev.json.
  null    each event closed as local moved to PER_EVENT scans of the same
          band on other days, at the same frequency and drift: how often a
          line there would be flagged by chance. Writes cases/d13_null.json.
  inject  the power, from the events closed as local, by the rule that
          closed them. Teeth added to the tables would be flagged by
          construction (the check counts them), so none are added.

usage: python tools/d13_null.py dev|null|inject
"""

import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from coldcase import comb, ledger  # noqa: E402
from coldcase import dedoppler as dd  # noqa: E402
import d11_null  # noqa: E402

DEV = ROOT / "cases" / "d13_dev.json"
NULL = ROOT / "cases" / "d13_null.json"
WIDTHS = (3_000.0, 10_000.0, 30_000.0)
KS = (1, 2, 3)
CONTROL_MAX = 0.01
LEFT_OUT = (1380.491, 1380.511)
PER_EVENT = 5


def _ids(led):
    keep = lambda f: not (LEFT_OUT[0] <= f <= LEFT_OUT[1])  # noqa: E731
    return {
        "closed_local": [c[0] for c in d11_null.closed_local(led) if keep(c[3])],
        "controls": [c[0] for c in d11_null.controls(led) if keep(c[3])],
    }


def _flags(recs, k):
    return [r for r in recs if not r["near_zero"] and r["stars_matched"] >= k]


def dev():
    groups = _ids(ledger.connect())
    res = {}
    for w in WIDTHS:
        res[w] = {}
        for name, ids in groups.items():
            got = comb.run(ids, w)
            bad = [v for v in got.values() if isinstance(v, str)]
            if bad:
                print(name, w, "errors:", bad[:3])
            res[w][name] = [v for v in got.values() if isinstance(v, dict)]
    rows = []
    for w in WIDTHS:
        cl, co = res[w]["closed_local"], res[w]["controls"]
        for k in KS:
            a, b = len(_flags(cl, k)), len(_flags(co, k))
            rows.append(
                {
                    "w_hz": w,
                    "stars_min": k,
                    "closed_local": a,
                    "n_closed": len(cl),
                    "controls": b,
                    "n_controls": len(co),
                }
            )
            print(
                f"W={w / 1e3:.0f} kHz, STARS_MIN={k}: closed as local {a}/{len(cl)}, "
                f"controls {b}/{len(co)}"
            )
    ok = [r for r in rows if r["controls"] <= CONTROL_MAX * r["n_controls"]]
    keep = (
        max(ok, key=lambda r: (r["closed_local"], -r["w_hz"], r["stars_min"]))
        if ok
        else None
    )
    print("keep:", keep)
    DEV.write_text(
        json.dumps(
            {
                "keep": keep,
                "rows": rows,
                "records": {str(w): v for w, v in res.items()},
            },
            indent=1,
        )
    )


def null():
    led = ledger.connect()
    rng = random.Random(13)
    con = comb._db()
    scans = {
        b: con.execute("select source, mjd from scans where band = ?", [b]).fetchall()
        for b in ("L", "S")
    }
    n = flagged = 0
    out = []
    for cid in _ids(led)["closed_local"]:
        p = ROOT / "cases" / "evidence" / cid / "evidence.json"
        if not p.exists():
            continue
        b = json.loads(p.read_text())
        s = b.get("seed") or {}
        if not s.get("recovered"):
            continue
        scan = next(x for x in b["scans"] if x["pos"] == s["seed_pos"])
        step = dd.drift_step(scan["chan_hz"], scan["tsamp_s"], scan["n_time"])
        band = comb.band_of(b["case"]["target"], scan["mjd"], s["freq_mhz"])
        pool = [x for x in scans[band] if abs(x[1] - scan["mjd"]) > 1]
        for src, mjd in rng.sample(pool, PER_EVENT):
            r = comb.measure_at(
                cid, src, mjd, s["freq_mhz"], s["drift"], step, band=band
            )
            n += 1
            flagged += r["flag"]
            out.append(
                {
                    "case": cid,
                    "moved_to": [src, mjd],
                    "flag": r["flag"],
                    "stars_matched": r["stars_matched"],
                }
            )
    print(
        f"W={comb.W_HZ / 1e3:.0f} kHz, STARS_MIN={comb.STARS_MIN}: moved to other days, "
        f"{flagged} of {n} flagged ({flagged / max(n, 1):.3f})"
    )
    NULL.write_text(json.dumps(out, indent=1))


def inject():
    d = json.loads(DEV.read_text())
    led = ledger.connect()
    why = {}
    for cid, text in led.execute(
        "select case_id, rationale from verdicts v where created = (select max(created) "
        "from verdicts w where w.case_id = v.case_id)"
    ):
        why[cid] = sorted(
            {t.split(":")[0] for t in (text or "").split("; ") if t[:1] == "D"}
        )
    recs = d["records"][str(comb.W_HZ)]["closed_local"]
    fl = _flags(recs, comb.STARS_MIN)
    print(
        f"W={comb.W_HZ / 1e3:.0f} kHz, STARS_MIN={comb.STARS_MIN}: "
        f"{len(fl)} of {len(recs)} closed as local flagged; "
        f"{sum(r['near_zero'] for r in recs)} left to D12 (drift near zero)"
    )
    for r in fl:
        print(
            f"  {r['case']}  {r['freq_mhz']:.6f} MHz  drift {r['drift_hz_s']:+.4f}  "
            f"{r['lines_matched']} lines, {r['stars_matched']} stars  {why.get(r['case'], [])}"
        )


if __name__ == "__main__":
    {"dev": dev, "null": null, "inject": inject}[sys.argv[1]]()
