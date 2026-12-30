"""Code-line rule (D19): is the line one tooth of the 1 kHz comb of the code
centred on 1381.05 MHz (GPS L3)?

The survey's hit tables hold 314,214 hits between 1380.4 and 1381.2 MHz, in
1,695 of 6,532 L-band scans, and the counts fall to almost nothing near
1379.03, 1380.03, 1382.08 and 1383.09 MHz: the nulls of a code of 1.023
million chips a second centred on 1381.05 MHz. Such a code repeats every
millisecond, so its spectrum is a comb of lines at multiples of 1 kHz, all
moved together by the transmitter's motion. In a scan that holds it, hundreds
of hits between the two inner nulls share one frequency modulo 1 kHz to a few
hertz (docs/notebook.md, D19).

The comb comes and goes from scan to scan with the telescope's pointing, so
it can stand in the on-star scans and miss the off-star ones. D14 and D18
ask for the comb off the star and do not see these. This rule asks only
about the scan the line was found in, in the survey's own hit table:

  1. the line is between BAND[0] and BAND[1] MHz, the main lobe of the code
     and the lobe either side of it;
  2. a hit of the table stands within NEAR_HZ of the line: that hit is the
     line, and its frequency is the one compared;
  3. at least TEETH_MIN other hits of the main lobe have the line's frequency
     modulo 1 kHz, within TOL_HZ;
  4. the line's drift is within the drifts of those teeth (their 5th to 95th
     percentile, DRIFT_SLACK either side);
  5. the line is no brighter than the brightest of those teeth.

A line from the sky would have to land on the comb's phase by chance. Asked
of every frequency modulo 1 kHz in every scan that holds the comb, 3 alone is
met by the share that tools/d19_rule.py prints. A tone fainter than the tooth
it sits on cannot be told from that tooth: a closure says the line found is
a tooth like the others, not that nothing hides under it.

Nothing is downloaded: it reads data/derived/work/hits.duckdb, read only.
Writes cases/evidence/<id>/gpscode.json.

usage: python -m coldcase.gpscode ID...          measure, close nothing
       python -m coldcase.gpscode apply ID...    close the named open cases
"""

import json
import re
import sys

import numpy as np

from .remote import ROOT

NAME = "gpscode.json"
CENTRE_MHZ = 1381.05
CHIP_MHZ = 1.023
LINE_HZ = 1000.0  # the code repeats every millisecond
LOBE = (CENTRE_MHZ - CHIP_MHZ, CENTRE_MHZ + CHIP_MHZ)
BAND = (CENTRE_MHZ - 2 * CHIP_MHZ, CENTRE_MHZ + 2 * CHIP_MHZ)
NEAR_HZ = 10.0
TOL_HZ = 5.0
TEETH_MIN = 100
DRIFT_SLACK = 0.02  # Hz/s, two steps of the table's drift


def phase(freq_mhz):
    """Frequency modulo 1 kHz, in Hz."""
    return (np.asarray(freq_mhz, float) * 1e6) % LINE_HZ


def apart(a, b):
    """Distance between two phases, the short way round, in Hz."""
    return np.abs((np.asarray(a, float) - b + LINE_HZ / 2) % LINE_HZ - LINE_HZ / 2)


def chance(freq, step_hz=0.5):
    """Share of all frequencies modulo 1 kHz at which a line would find
    TEETH_MIN teeth among these hits: what condition 3 gives a line that has
    nothing to do with the comb."""
    freq = np.asarray(freq, float)
    ph = np.sort(phase(freq[(freq >= LOBE[0]) & (freq <= LOBE[1])]))
    ph = np.r_[ph - LINE_HZ, ph, ph + LINE_HZ]
    p = np.arange(0, LINE_HZ, step_hz)
    n = np.searchsorted(ph, p + TOL_HZ, "right") - np.searchsorted(ph, p - TOL_HZ)
    return float((n >= TEETH_MIN).mean())


def measure_hits(freq, drift, snr, line_mhz):
    """The record for a line at line_mhz among the hits of its scan (arrays
    of MHz, Hz/s and S/N)."""
    freq, drift, snr = (np.asarray(x, float) for x in (freq, drift, snr))
    rec = {
        "line_mhz": line_mhz,
        "in_band": bool(BAND[0] <= line_mhz <= BAND[1]),
        "found": False,
    }
    if not len(freq):
        return rec
    i = int(np.argmin(np.abs(freq - line_mhz)))
    if abs(freq[i] - line_mhz) * 1e6 > NEAR_HZ:
        return rec
    lobe = (freq >= LOBE[0]) & (freq <= LOBE[1])
    lobe[i] = False
    teeth = lobe & (apart(phase(freq), phase(freq[i])) <= TOL_HZ)
    rec.update(
        found=True,
        hit_mhz=float(freq[i]),
        phase_hz=round(float(phase(freq[i])), 1),
        drift=float(drift[i]),
        snr=float(snr[i]),
        lobe_hits=int(lobe.sum()),
        teeth=int(teeth.sum()),
        chance=round(chance(freq), 4),
    )
    if teeth.any():
        lo, hi = np.percentile(drift[teeth], [5, 95])
        rec.update(
            teeth_drift=[round(float(lo), 4), round(float(hi), 4)],
            teeth_snr_max=float(snr[teeth].max()),
            teeth_snr_median=float(np.median(snr[teeth])),
        )
    return rec


def decide(rec):
    """Does a record meet rule D19?"""
    if not rec or not rec.get("found") or not rec["in_band"]:
        return False
    if rec["teeth"] < TEETH_MIN:
        return False
    lo, hi = rec["teeth_drift"]
    if not lo - DRIFT_SLACK <= rec["drift"] <= hi + DRIFT_SLACK:
        return False
    return rec["snr"] <= rec["teeth_snr_max"]


def closure(rec):
    """Text of rule D19 for a record that meets it, or None."""
    if not decide(rec):
        return None
    return (
        f"D19: in the scan it was found in, the line is one tooth of a comb of "
        f"{rec['teeth'] + 1} lines at multiples of 1 kHz from one another between "
        f"{LOBE[0]:.2f} and {LOBE[1]:.2f} MHz, the pattern of a code centred on "
        f"{CENTRE_MHZ} MHz (GPS L3); the brightest of the other teeth is "
        f"{rec['teeth_snr_max'] / rec['snr']:.1f} times as bright as it"
    )


def scan_key(name):
    """The part of a file name that names the scan (guppi_MJD_SEC_STAR_NNNN)."""
    m = re.search(r"guppi_\d{5}_\d+_.+?_\d{4}", name)
    return m.group(0) if m else None


def scan_hits(con, key):
    """freq, drift, snr of one scan's hits in the band, from the table that
    holds every scan once."""
    rows = con.execute(
        "select h.freq, h.drift, h.snr from hits_u h join scans s using (file_id) "
        "where s.name like ? and h.freq between ? and ?",
        (f"%{key}.%", BAND[0], BAND[1]),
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
    con = con or db.connect()
    rec = measure_hits(*scan_hits(con, key), line)
    return {"case": bundle["case"]["id"], "scan": key, **rec, "closes": decide(rec)}


def apply(ids, say=print):
    """Close the named open cases that the rule closes now. By hand, as D17
    and D18 are, until the blind search ends and the rule can enter triage."""
    import time

    from . import ledger, runner, wander

    tables = wander.published(only_open=True)
    for cid in ids:
        path = ROOT / "cases" / "evidence" / cid / "evidence.json"
        rec = measure(json.loads(path.read_text())) if cid in tables else None
        text = closure(rec)
        if not text:
            say(f"{cid}: not closed by D19 (or not open)")
            continue
        (path.parent / NAME).write_text(json.dumps(rec, indent=1))
        led = ledger.connect()
        if tables[cid] == "ledger":
            ledger.add_verdict(
                led,
                {
                    "case_id": cid,
                    "role": "triage",
                    "agent": "code",
                    "verdict": "rfi_probable",
                    "confidence": 1.0,
                    "rationale": text,
                    "evidence_refs": [text],
                },
            )
            runner.set_status(runner.queue_db(), cid, "closed", "rfi_probable")
            runner.log(f"{cid} closed: rfi_probable (code line)")
        else:
            led.execute(
                "update s3_pilot set status='closed', verdict='rfi_probable', why=?, "
                "updated=? where case_id=?",
                (
                    json.dumps([text]),
                    time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime()),
                    cid,
                ),
            )
            led.commit()
        say(f"{cid}: closed, {text}")


def main():
    a = sys.argv[1:]
    if a[:1] == ["apply"]:
        return apply(a[1:])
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
