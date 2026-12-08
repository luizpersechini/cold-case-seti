"""Development set and null test of the recurrence rule that was tried as D10
and not adopted (coldcase/recur.py). On 2026-12-08 `dev` kept no width: every
width closed an injected control, so `null` was never run.

  dev    the reading at the three widths for
           - events other rules have already closed as local (queue and
             follow-up list): how many would D10 close?
           - every injected control that was measured as injected: a control's
             frequency was drawn, so any closure is a false one.
         The width kept is the narrowest of those that close the most
         already-closed events while closing no control.
  null   each already-closed event is moved to pretend frequencies 20 to
         500 kHz away, toward the same star, and put through the rule at the
         width kept. Every closure is a false one.

Nothing within 10 kHz of 1412.484 MHz is used: the rule was prompted by two
signals there. Open events and outside signals are not read. Hit tables
only; the ledger is not touched. Writes cases/d10_dev.json, cases/d10_null.json.

usage: python tools/d10_null.py dev
       python tools/d10_null.py null [--per-event 20]
"""

import json
import sys
from pathlib import Path

import numpy as np

from coldcase import db, ledger, recur

ROOT = Path(__file__).resolve().parent.parent
LEFT_OUT_MHZ, LEFT_OUT_HZ = 1412.484, 1e4
FAMILY = 139  # open events and open outside signals when the rule was frozen


def left_out(f):
    return abs(f - LEFT_OUT_MHZ) * 1e6 < LEFT_OUT_HZ


def closed_local(led, con):
    """(id, target, band, MHz) of events closed as local by the other rules."""
    out = []
    rows = led.execute(
        "select q.case_id, q.target, q.freq_mhz, q.mjd, (select v.verdict from verdicts v "
        "where v.case_id=q.case_id order by v.created desc limit 1) "
        "from queue q where q.status='closed' order by q.case_id"
    ).fetchall()
    for cid, target, f, mjd, verdict in rows:
        if verdict not in ("rfi_identified", "rfi_probable") or left_out(f):
            continue
        cad = db.cadence_for(con, target, mjd)
        if cad:
            out.append((cid, target, cad[0]["band"], f))
    for cid, target, band, f in led.execute(
        "select case_id, target, band, freq_mhz from followup where status='closed' "
        "and verdict in ('rfi_identified','rfi_probable') order by case_id"
    ):
        if not left_out(f):
            out.append((cid, target, band, f))
    return out


def controls(led):
    """(id, target, band, MHz) of injected controls measured as injected."""
    target = dict(led.execute("select grp, min(target) from queue group by grp"))
    return [
        (cid, target[grp], band, f)
        for cid, grp, band, f in led.execute(
            "select case_id, grp, band, freq_mhz from controls where masked=0 order by case_id"
        )
        if grp in target and not left_out(f)
    ]


def slim(o):
    return [
        {k: w[k] for k in ("half_hz", "stars", "days", "draws_as_many", "P")}
        for w in o["widths"]
    ]


def dev():
    led, con = ledger.connect(), db.connect()
    res = {"closed_local": [], "controls": []}
    for name, items in (
        ("closed_local", closed_local(led, con)),
        ("controls", controls(led)),
    ):
        for i, (cid, target, band, f) in enumerate(items):
            o = recur.measure(con, target, band, f, cid)
            res[name].append(
                {
                    "case_id": cid,
                    "target": target,
                    "band": band,
                    "freq_mhz": f,
                    "widths": slim(o),
                }
            )
            if i % 100 == 0:
                print(name, i, len(items), flush=True)
    summary = []
    for j, w_hz in enumerate(recur.WIDTHS_HZ):
        row = {"half_hz": w_hz}
        for name in res:
            ws = [r["widths"][j] for r in res[name]]
            row[name] = {
                "n": len(ws),
                "meet_d10": sum(recur.meets(w) for w in ws),
                "P_below_0.05": sum(w["P"] < 0.05 for w in ws),
            }
        summary.append(row)
        print(row)
    ok = [r for r in summary if r["controls"]["meet_d10"] == 0]
    kept = (
        max(ok, key=lambda r: (r["closed_local"]["meet_d10"], -r["half_hz"]))
        if ok
        else None
    )
    res["summary"], res["width_kept_hz"] = summary, kept and kept["half_hz"]
    print("width kept:", res["width_kept_hz"])
    (ROOT / "cases" / "d10_dev.json").write_text(json.dumps(res, indent=1))


def null(per_event):
    if recur.W_HZ is None:
        raise SystemExit("the recurrence rule was not adopted: no width was kept (W_HZ)")
    led, con = ledger.connect(), db.connect()
    w = recur.W_HZ
    rows, closed = [], 0
    reach = (recur.REACH_HZ + 5e5 + w) / 1e6
    for i, (cid, target, band, f) in enumerate(closed_local(led, con)):
        freq, star, mjd = recur.fetch(con, target, band, f - reach, f + reach)
        rng = np.random.default_rng(recur.seed_of("null" + cid))
        for k in range(per_event):
            ff = f + rng.choice((-1, 1)) * rng.uniform(2e4, 5e5) / 1e6
            if left_out(ff):
                continue
            o = recur.read(freq, star, mjd, ff, recur.seed_of(f"{cid}:{k}"), (w,))
            x = o["widths"][0]
            hit = recur.meets(x)
            closed += hit
            rows.append(
                {
                    "event": cid,
                    "freq_mhz": ff,
                    "stars": x["stars"],
                    "days": x["days"],
                    "P": x["P"],
                    "closed": bool(hit),
                }
            )
        if i % 20 == 0:
            print(i, len(rows), closed, flush=True)
    n = len(rows)
    rate = closed / n
    out = {
        "width_hz": w,
        "pretend_frequencies": n,
        "closed": closed,
        "P_below_0.05": sum(r["P"] < 0.05 for r in rows),
        "rate": rate,
        "family": FAMILY,
        "family_rate": 1 - (1 - rate) ** FAMILY,
        "family_rate_if_one_more": 1 - (1 - (closed + 1) / n) ** FAMILY,
        "rows": rows,
    }
    print({k: v for k, v in out.items() if k != "rows"})
    (ROOT / "cases" / "d10_null.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["dev"]:
        dev()
    elif a[:1] == ["null"]:
        null(int(a[a.index("--per-event") + 1]) if "--per-event" in a else 20)
    else:
        print(__doc__)
