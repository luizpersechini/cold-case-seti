"""Code-line rule (D19): is the line one tooth of the 1 kHz comb of a
navigation satellite's code?

A satellite navigation signal is a carrier spread by a code that repeats
every millisecond, so its spectrum is a comb of lines at multiples of 1 kHz,
all moved together by the transmitter's motion, between the nulls the chip
rate sets either side of the centre. The survey's hit tables show it. Around
1381.05 MHz (GPS L3) they hold 314,214 hits between 1380.4 and 1381.2 MHz, in
1,695 of 6,532 L-band scans, the counts fall to almost nothing near 1379.03,
1380.03, 1382.08 and 1383.09 MHz, and in a scan that holds the comb hundreds
of hits between the two inner nulls share one frequency modulo 1 kHz to a
few hertz (docs/notebook.md, D19). The same comb stands around 1575.42 MHz
(GPS L1), in the channels of GLONASS L1 and around 1176.45 MHz (GPS L5 and
Galileo E5a).

The comb comes and goes from scan to scan with the telescope's pointing, so
it can stand in the on-star scans and miss the off-star ones. D14 and D18
ask for the comb off the star and do not see these. This rule asks only
about the scan the line was found in, in the survey's own hit table, for
each code of CODES whose band holds the line, and keeps the code that gives
the most teeth:

  1. the line is in the code's band: its main lobe and the lobe either side;
  2. a hit of the table stands within NEAR_HZ of the line: that hit is the
     line, and its frequency is the one compared;
  3. at least TEETH_MIN other hits of the main lobe have the line's frequency
     modulo 1 kHz, within TOL_HZ, and at least DENSE times what the hits of
     the lobe would give if spread evenly (a wide lobe holds thousands);
  4. the line's drift is within the drifts of those teeth (their 5th to 95th
     percentile, DRIFT_SLACK either side);
  5. the line is no brighter than the brightest of those teeth.

A line from the sky would have to land on the comb's phase by chance. Asked
of every frequency modulo 1 kHz in every scan that holds the comb, 3 alone is
met by the share that tools/d19_rule.py prints for each band; a code closes
only if it is named in IN_USE, which is where a band goes once that share
is known. A tone fainter than the tooth it sits on cannot be told from that
tooth: a closure says the line found is a tooth like the others, not that
nothing hides under it. The rule names the band, not the satellite.

Nothing is downloaded: it reads data/derived/work/hits.duckdb, read only.
Writes cases/evidence/<id>/gpscode.json.

usage: python -m coldcase.gpscode ID...          measure, close nothing
       python -m coldcase.gpscode apply ID...    close the named open cases
"""

import json
import re
import sys
from collections import namedtuple

import numpy as np

from .remote import ROOT

NAME = "gpscode.json"
RULE = "D19"
LABEL = "code line"
LINE_HZ = 1000.0  # the codes repeat every millisecond
NEAR_HZ = 10.0
TOL_HZ = 5.0
TEETH_MIN = 100
DENSE = 5.0
DRIFT_SLACK = 0.02  # Hz/s, two steps of the table's drift

Code = namedtuple("Code", "group name centre chip")
CODES = (
    Code("L3", "GPS L3", 1381.05, 1.023),
    Code("L1", "GPS L1", 1575.42, 1.023),
    *(
        Code("GLONASS", f"GLONASS L1, channel {k:+d}", 1602.0 + 0.5625 * k, 0.511)
        for k in range(-7, 7)
    ),
    Code("L5", "GPS L5 and Galileo E5a", 1176.45, 10.23),
)
# Groups whose chance test is under the bar of 0.02 at the mean
# (docs/notebook.md, D19). L5 gave 0.027 and is not in use.
IN_USE = ("L3", "L1", "GLONASS")


def lobe(code):
    return code.centre - code.chip, code.centre + code.chip


def band(code):
    return code.centre - 2 * code.chip, code.centre + 2 * code.chip


def codes_for(line_mhz):
    """The codes whose band holds the line."""
    return [c for c in CODES if band(c)[0] <= line_mhz <= band(c)[1]]


def phase(freq_mhz):
    """Frequency modulo 1 kHz, in Hz."""
    return (np.asarray(freq_mhz, float) * 1e6) % LINE_HZ


def apart(a, b):
    """Distance between two phases, the short way round, in Hz."""
    return np.abs((np.asarray(a, float) - b + LINE_HZ / 2) % LINE_HZ - LINE_HZ / 2)


def needed(lobe_hits):
    """Teeth that condition 3 asks for in a lobe of that many hits."""
    return max(TEETH_MIN, int(np.ceil(DENSE * lobe_hits * 2 * TOL_HZ / LINE_HZ)))


def met_phases(freq, code, step_hz=0.5):
    """For every frequency modulo 1 kHz, in steps: would a line there find
    the teeth condition 3 asks for among these hits?"""
    freq = np.asarray(freq, float)
    lo, hi = lobe(code)
    ph = np.sort(phase(freq[(freq >= lo) & (freq <= hi)]))
    n_lobe = len(ph)
    ph = np.r_[ph - LINE_HZ, ph, ph + LINE_HZ]
    p = np.arange(0, LINE_HZ, step_hz)
    n = np.searchsorted(ph, p + TOL_HZ, "right") - np.searchsorted(ph, p - TOL_HZ)
    return n >= needed(n_lobe)


def chance(freq, codes, step_hz=0.5):
    """Share of all frequencies modulo 1 kHz at which a line would meet
    condition 3 in any of these codes: what the rule gives a line that has
    nothing to do with the comb."""
    met = np.zeros(int(LINE_HZ / step_hz), bool)
    for c in codes:
        met |= met_phases(freq, c, step_hz)
    return float(met.mean())


def measure_code(freq, drift, snr, line_mhz, code):
    """The record for a line at line_mhz among the hits of its scan (arrays
    of MHz, Hz/s and S/N), against one code."""
    freq, drift, snr = (np.asarray(x, float) for x in (freq, drift, snr))
    lo, hi = lobe(code)
    rec = {
        "line_mhz": line_mhz,
        "group": code.group,
        "code": code.name,
        "centre_mhz": code.centre,
        "lobe_mhz": [round(lo, 4), round(hi, 4)],
        "in_band": bool(band(code)[0] <= line_mhz <= band(code)[1]),
        "found": False,
    }
    if not len(freq):
        return rec
    i = int(np.argmin(np.abs(freq - line_mhz)))
    if abs(freq[i] - line_mhz) * 1e6 > NEAR_HZ:
        return rec
    in_lobe = (freq >= lo) & (freq <= hi)
    in_lobe[i] = False
    teeth = in_lobe & (apart(phase(freq), phase(freq[i])) <= TOL_HZ)
    rec.update(
        found=True,
        hit_mhz=float(freq[i]),
        phase_hz=round(float(phase(freq[i])), 1),
        drift=float(drift[i]),
        snr=float(snr[i]),
        lobe_hits=int(in_lobe.sum()),
        teeth=int(teeth.sum()),
        teeth_needed=needed(int(in_lobe.sum())),
    )
    if teeth.any():
        d_lo, d_hi = np.percentile(drift[teeth], [5, 95])
        rec.update(
            teeth_drift=[round(float(d_lo), 4), round(float(d_hi), 4)],
            teeth_snr_max=float(snr[teeth].max()),
            teeth_snr_median=float(np.median(snr[teeth])),
        )
    return rec


def measure_hits(freq, drift, snr, line_mhz, codes=None):
    """The record against the code, of those whose band holds the line, that
    gives the most teeth; with the chance of the scan over all of them."""
    codes = codes_for(line_mhz) if codes is None else codes
    if not codes:
        return {"line_mhz": line_mhz, "in_band": False, "found": False}
    recs = [measure_code(freq, drift, snr, line_mhz, c) for c in codes]
    best = max(recs, key=lambda r: r.get("teeth", -1))
    if best["found"]:
        best["chance"] = round(chance(freq, codes), 4)
    return best


def decide(rec, in_use=IN_USE):
    """Does a record meet rule D19, for a band in use?"""
    if not rec or not rec.get("found") or not rec["in_band"]:
        return False
    if rec["group"] not in in_use or rec["teeth"] < rec["teeth_needed"]:
        return False
    lo, hi = rec["teeth_drift"]
    if not lo - DRIFT_SLACK <= rec["drift"] <= hi + DRIFT_SLACK:
        return False
    return rec["snr"] <= rec["teeth_snr_max"]


def closure(rec, in_use=IN_USE):
    """Text of rule D19 for a record that meets it, or None."""
    if not decide(rec, in_use):
        return None
    lo, hi = rec["lobe_mhz"]
    return (
        f"D19: in the scan it was found in, the line is one tooth of a comb of "
        f"{rec['teeth'] + 1} lines at multiples of 1 kHz from one another between "
        f"{lo:.2f} and {hi:.2f} MHz, the band of the code centred on "
        f"{rec['centre_mhz']:g} MHz ({rec['code']}); the brightest of the other "
        f"teeth is {rec['teeth_snr_max'] / rec['snr']:.1f} times as bright as it"
    )


def scan_key(name):
    """The part of a file name that names the scan (guppi_MJD_SEC_STAR_NNNN)."""
    m = re.search(r"guppi_\d{5}_\d+_.+?_\d{4}", name)
    return m.group(0) if m else None


def scan_hits(con, key, lo_mhz, hi_mhz):
    """freq, drift, snr of one scan's hits between two frequencies, from the
    table that holds every scan once."""
    rows = con.execute(
        "select h.freq, h.drift, h.snr from hits_u h join scans s using (file_id) "
        "where s.name like ? and h.freq between ? and ?",
        (f"%{key}.%", lo_mhz, hi_mhz),
    ).fetchall()
    a = np.array(rows, float).reshape(-1, 3)
    return a[:, 0], a[:, 1], a[:, 2]


def measure(bundle, con=None):
    """The record of a stored case, or None where the scan it was found in
    cannot be named."""
    from . import db

    seed = bundle.get("seed") or {}
    scans = bundle.get("scans") or []
    pos = seed.get("seed_pos")
    if pos is None or pos >= len(scans):
        return None
    key = scan_key(scans[pos]["url"])
    if key is None:
        return None
    line = seed.get("catalogue_freq_mhz") or bundle["case"]["freq_mhz"]
    codes = codes_for(line)
    if codes:
        con = con or db.connect()
        lo = min(band(c)[0] for c in codes)
        hi = max(band(c)[1] for c in codes)
        rec = measure_hits(*scan_hits(con, key, lo, hi), line, codes)
    else:
        rec = measure_hits([], [], [], line, codes)
    return {"case": bundle["case"]["id"], "scan": key, **rec, "closes": decide(rec)}


def apply(ids, say=print, rule=None):
    """Close the named open cases that the rule closes now. By hand, as D17
    and D18 are, until the blind search ends and the rule can enter triage.
    `rule` is the module of another rule (hitcomb, D20; bursts, D21), with
    its own measure, closure, NAME, RULE and LABEL, and VERDICT where the
    closure is not "rfi_probable"."""
    import time

    from . import ledger, runner, wander

    rule = rule or sys.modules[__name__]
    verdict = getattr(rule, "VERDICT", "rfi_probable")
    tables = wander.published(only_open=True)
    for cid in ids:
        path = ROOT / "cases" / "evidence" / cid / "evidence.json"
        rec = rule.measure(json.loads(path.read_text())) if cid in tables else None
        text = rule.closure(rec)
        if not text:
            say(f"{cid}: not closed by {rule.RULE} (or not open)")
            continue
        (path.parent / rule.NAME).write_text(json.dumps(rec, indent=1))
        led = ledger.connect()
        if tables[cid] == "ledger":
            ledger.add_verdict(
                led,
                {
                    "case_id": cid,
                    "role": "triage",
                    "agent": "code",
                    "verdict": verdict,
                    "confidence": 1.0,
                    "rationale": text,
                    "evidence_refs": [text],
                },
            )
            runner.set_status(runner.queue_db(), cid, "closed", verdict)
            runner.log(f"{cid} closed: {verdict} ({rule.LABEL})")
            left = members_left(cid)
            if left:
                say(
                    f"{cid}: {len(left)} other line(s) of its event stay open, "
                    f"{', '.join(left)}; close them by name with `with {cid} ID...`"
                )
        else:
            led.execute(
                f"update {wander.TABLE[tables[cid]]} set status='closed', "
                "verdict=?, why=?, updated=? where case_id=?",
                (
                    verdict,
                    json.dumps([text]),
                    time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime()),
                    cid,
                ),
            )
            led.commit()
        say(f"{cid}: closed, {text}")


def members_left(rep):
    """The open lines of the event whose strongest line is `rep`."""
    from . import runner

    return [
        r[0]
        for r in runner.queue_db().execute(
            "select case_id from queue where status='open_member' and note=? "
            "order by case_id",
            (rep,),
        )
    ]


def close_with(rep, ids, say=print):
    """Close the named lines of an event along with its strongest line, `rep`,
    which the code has closed already. Each takes that line's verdict and its
    reasons, and the text says whose they are, as the other rules write it.
    By name only: a line of the same event can differ from the strongest one
    in the very measure that closed it."""
    from . import ledger, runner

    led = ledger.connect()
    con = runner.queue_db()
    st = con.execute("select status from queue where case_id=?", (rep,)).fetchone()
    r = led.execute(
        "select verdict, evidence_refs, rationale from verdicts where case_id=? "
        "and agent='code' order by created desc limit 1",
        (rep,),
    ).fetchone()
    if not st or st[0] != "closed" or not r:
        return say(f"{rep}: not closed by code")
    left = members_left(rep)
    for cid in ids:
        if cid not in left:
            say(f"{cid}: not an open line of the event of {rep}")
            continue
        ledger.add_verdict(
            led,
            {
                "case_id": cid,
                "role": "triage",
                "agent": "code",
                "verdict": r[0],
                "confidence": 1.0,
                "rationale": f"{r[2]}; this line belongs to the event of {rep}",
                "evidence_refs": json.loads(r[1] or "[]"),
            },
        )
        runner.set_status(con, cid, "closed", r[0])
        runner.log(f"{cid} closed with {rep}, the strongest line of its event")
        say(f"{cid}: closed with {rep}")


def main():
    a = sys.argv[1:]
    if a[:1] == ["apply"]:
        return apply(a[1:])
    if a[:1] == ["with"]:
        return close_with(a[1], a[2:])
    for cid in a:
        path = ROOT / "cases" / "evidence" / cid / "evidence.json"
        rec = measure(json.loads(path.read_text()))
        if rec is None:
            print(cid, "the scan it was found in cannot be named")
            continue
        (path.parent / NAME).write_text(json.dumps(rec, indent=1))
        print(cid, closure(rec) or f"open: {json.dumps(rec)[:400]}")


if __name__ == "__main__":
    main()
