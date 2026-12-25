"""Survey-line check (D16): did the 2016-2018 survey catalogue this frequency
over and over, toward stars that have nothing to do with the line's galaxy?

A transmitter keeps its place in the spectrum whatever the dish points at.
The hit tables of the 1327-star search (table hits_u of hits.duckdb, every
scan once) are a record of what was on the air at Green Bank in L band from
2016 to 2018. The blind search of the galaxies came later, in 2019 to 2022,
and toward other targets, so a line of it that sits where the survey kept
catalogueing a hit is a line of the site, not of the galaxy.

The rule: the survey has an L-band hit within SAME_HZ of the line in
MIN_SCANS scans or more, toward MIN_TARGETS targets or more, on MIN_DAYS days
or more; and the line stands out, with STAND_OUT times as many scans as the
median of the same count at the eight places of NEARBY_KHZ, or as one scan
where that median is none. The second part is there because of the satellite
bands (1170 to 1180 MHz, 1680 to 1690 MHz): drifting signals fill them, nearly
any frequency there has a hit within 100 Hz in 100 scans, and the first part
alone would speak of the band and not of the line. Drift is not compared: the
lines this is for are the ones the drift comparisons of the other rules left
open. Blind-search lines only: a case of the survey has its own hit in these
tables, and S band failed the atlas's split-half check.

The limits were chosen on 24 and 25 December 2026 after looking at every line
found up to 02:15 UTC on the 25th (docs/notebook.md), so those lines cannot
judge them. They are
scored once, on blocks searched after the look (tools/d16_rule.py fresh).
Until that passes the rule closes nothing and no verdict reads its file.

`list` shows what the rule would close and writes nothing. `apply` closes the
cases named by hand, after a person has read that list: it writes
cases/evidence/<id>/surveyline.json and the ledger.

usage: python -m coldcase.surveyline list
       python -m coldcase.surveyline apply CASE_ID...
"""

import json
import statistics
import sys
import time

import duckdb

from . import atlas, db
from .remote import ROOT

NAME = "surveyline.json"
SAME_HZ = 100.0
MIN_SCANS, MIN_TARGETS, MIN_DAYS = 100, 10, 3
STAND_OUT = 5  # times the scans counted the same way at the places nearby
NEARBY_KHZ = (-8, -6, -4, -2, 2, 4, 6, 8)
BAND = "L"


def connect():
    """The survey's hits beside the atlas's table of its scans."""
    if not atlas.PATH.exists():
        raise SystemExit("no atlas: run python -m coldcase.atlas build")
    con = duckdb.connect()
    con.execute("set threads = 4")
    con.execute(f"attach '{db.DB_PATH}' as src (read_only)")
    con.execute(f"attach '{atlas.PATH}' as atl (read_only)")
    for t in ("scan_u", "survey_all"):
        con.execute(f"create temp view {t} as select * from atl.{t}")
    return con


def _counts(con, freqs, floor):
    """{index: (scans, targets, days, first day, last day)} of the survey's
    L-band hits within SAME_HZ of each frequency, and {index: the most scans
    it could have}. Most frequencies are settled by the atlas alone: the scans
    with a hit in the 1 kHz bins a window touches are at least as many as the
    scans with a hit inside it, and under `floor` the hits are not read."""
    lo, hi = atlas.BANDS[BAND]
    w = SAME_HZ / 1e6
    ids = [i for i, f in enumerate(freqs) if lo <= f < hi]
    if not ids:
        return {}, {}
    con.execute("create or replace temp table d16_w (i int, lo double, hi double)")
    con.execute(
        "insert into d16_w select unnest(?), unnest(?), unnest(?)",
        [ids, [freqs[i] - w for i in ids], [freqs[i] + w for i in ids]],
    )
    # every window with the 1 kHz bins it touches, one more on each side, so
    # that both steps join on a bin and none of them is a range join
    con.execute(
        """create or replace temp table d16_b as
           select i, lo, hi, unnest(range(cast(floor(lo * 1000) as int) - 1,
                                          cast(floor(hi * 1000) as int) + 2)) as khz
           from d16_w"""
    )
    most = dict(
        con.execute(
            """select b.i, sum(a.scans) from d16_b b join survey_all a
               on a.band = ? and a.khz = b.khz group by 1""",
            [BAND],
        ).fetchall()
    )
    con.execute("create or replace temp table d16_k (i int)")
    keep = [i for i, n in most.items() if n >= floor]
    if keep:
        con.execute("insert into d16_k select unnest(?)", [keep])
    got = {
        r[0]: r[1:]
        for r in con.execute(
            """select b.i, count(distinct h.file_id) as scans,
                      count(distinct s.target) as targets,
                      count(distinct s.day) as days,
                      min(s.day) as first_day, max(s.day) as last_day
               from d16_b b join d16_k k on k.i = b.i
               join src.hits_u h on cast(floor(h.freq * 1000) as int) = b.khz
                and h.freq between b.lo and b.hi
               join scan_u s on s.file_id = h.file_id
               where s.band = ? group by 1""",
            [BAND],
        ).fetchall()
    }
    return got, most


def measure(con, freqs):
    """One record per frequency (MHz), in order.

    con: a connection with the atlas's scan_u and survey_all and the survey's
    src.hits_u.
    """
    got, most = _counts(con, freqs, MIN_SCANS)
    enough = [
        i
        for i, (scans, targets, days, _, _) in got.items()
        if scans >= MIN_SCANS and targets >= MIN_TARGETS and days >= MIN_DAYS
    ]
    # the same count at the places nearby, for those that pass so far
    near, _ = _counts(
        con, [freqs[i] + k / 1000 for i in enough for k in NEARBY_KHZ], 1
    )
    n = len(NEARBY_KHZ)
    nearby = {
        i: statistics.median(near.get(j * n + m, (0,))[0] for m in range(n))
        for j, i in enumerate(enough)
    }
    out = []
    for i in range(len(freqs)):
        if i not in got:
            out.append({"closes": False, "scans_at_most": int(most.get(i, 0))})
            continue
        scans, targets, days, first, last = got[i]
        rec = {
            "scans": scans,
            "targets": targets,
            "days": days,
            "first_day": first,
            "last_day": last,
        }
        if i in nearby:
            rec["scans_nearby"] = nearby[i]
        rec["closes"] = bool(
            i in nearby and scans >= STAND_OUT * max(nearby[i], 1)
        )
        out.append(rec)
    return out


def closure(rec):
    """Text of rule D16 for a stored record that closes, or None."""
    if not rec or not rec.get("closes"):
        return None
    return (
        f"D16: the 2016-2018 survey catalogued a hit within {SAME_HZ:.0f} Hz of "
        f"this frequency in {rec['scans']} scans, toward {rec['targets']} "
        f"targets on {rec['days']} days, against {rec['scans_nearby']:g} at the "
        f"places 2 to 8 kHz to either side"
    )


def candidates(led, con):
    """(case id, target, MHz, drift, record) of every open line of the blind
    search."""
    rows = led.execute(
        "select case_id, target, freq_mhz, drift from bl_extra "
        "where status = 'open' and recovered = 1 order by freq_mhz"
    ).fetchall()
    return [(*r, m) for r, m in zip(rows, measure(con, [r[2] for r in rows]))]


def apply(led, con, ids, say=print):
    """Close the named cases that the rule closes now."""
    from . import triage

    got = {c[0]: c[4] for c in candidates(led, con)}
    for cid in ids:
        r = got.get(cid)
        if not r or not r["closes"]:
            say(f"{cid}: not closed by D16 (or not open)")
            continue
        path = ROOT / "cases" / "evidence" / cid / NAME
        path.write_text(json.dumps(r, indent=1))
        dec = triage.decide_case(cid)
        if dec["status"] != "closed":
            path.unlink()
            say(f"{cid}: triage leaves it open, nothing written")
            continue
        led.execute(
            "update bl_extra set status=?, verdict=?, why=?, updated=? where case_id=?",
            (
                dec["status"],
                dec["verdict"],
                json.dumps(dec["direct_evidence"]),
                time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime()),
                cid,
            ),
        )
        led.commit()
        say(f"{cid}: closed, {closure(r)}")


def main():
    from . import ledger

    a = sys.argv[1:]
    if a[:1] == ["list"]:
        got = candidates(ledger.connect(), connect())
        for cid, target, f, drift, r in got:
            if r["closes"]:
                print(f"{cid} {target} {f:.6f} MHz drift {drift:+.3f}: {closure(r)}")
        print(f"{sum(c[4]['closes'] for c in got)} of {len(got)} open lines")
    elif a[:1] == ["apply"] and a[1:]:
        apply(ledger.connect(), connect(), a[1:])
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
