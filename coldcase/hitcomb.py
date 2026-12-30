"""Hit-table comb rule (D20): is the line one tooth of a comb of lines 500 Hz
apart in the survey's own hit table?

D19 closes a line of the 1 kHz comb of a navigation code, in the band of that
code. Other transmitters lay combs too. Counted around every open signal on
30 December 2026 (docs/notebook.md, D20), a few sit among hits that all share
one frequency modulo 500 Hz: around 2188.39 MHz every one of 31 hits within
100 kHz of the line, and the comb is in the six scans of the cadence, on the
star and off it; around 2612.1 MHz every one of 30, in one scan only. D1
leaves them open: off the star the band holds too many lines for one at the
predicted place to count, or the comb is not there at all.

This rule asks only about the scan the line was found in, among the hits of
the survey's table within HALF_MHZ of the line:

  1. the line is outside the bands of the navigation codes (gpscode.CODES):
     those are D19's, the band where D19 failed its test among them;
  2. a hit of the table stands within NEAR_HZ of the line: that hit is the
     line, and its frequency is the one compared;
  3. at least TEETH_MIN other hits of the window have the line's frequency
     modulo STEP_HZ, within TOL_HZ, and at least DENSE times what the hits of
     the window would give if spread evenly;
  4. the line's drift is within the drifts of those teeth (their 5th to 95th
     percentile, DRIFT_SLACK either side);
  5. the line is no brighter than the brightest of those teeth.

A comb of lines 1 kHz apart meets it as well: multiples of 1 kHz are
multiples of 500 Hz. A line from the sky would have to land on the comb's
phase by chance; tools/d20_rule.py prints the share of all phases at which 3
is met, in every window of the table that holds such a comb. A tone fainter
than the tooth it sits on cannot be told from that tooth: a closure says the
line found is a tooth like the others, not that nothing hides under it. The
rule names no emitter.

Nothing is downloaded: it reads data/derived/work/hits.duckdb, read only.
Writes cases/evidence/<id>/hitcomb.json.

usage: python -m coldcase.hitcomb ID...          measure, close nothing
       python -m coldcase.hitcomb apply ID...    close the named open cases
"""

import json
import sys

import numpy as np

from . import gpscode
from .remote import ROOT

NAME = "hitcomb.json"
RULE = "D20"
LABEL = "comb in the hit table"
STEP_HZ = 500.0
HALF_MHZ = 0.1
NEAR_HZ = 10.0
TOL_HZ = 4.0
TEETH_MIN = 20
DENSE = 5.0
DRIFT_SLACK = 0.02  # Hz/s, two steps of the table's drift


def phase(freq_mhz):
    """Frequency modulo STEP_HZ, in Hz."""
    return (np.asarray(freq_mhz, float) * 1e6) % STEP_HZ


def apart(a, b):
    """Distance between two phases, the short way round, in Hz."""
    return np.abs((np.asarray(a, float) - b + STEP_HZ / 2) % STEP_HZ - STEP_HZ / 2)


def needed(window_hits):
    """Teeth that condition 3 asks for in a window of that many hits."""
    return max(TEETH_MIN, int(np.ceil(DENSE * window_hits * 2 * TOL_HZ / STEP_HZ)))


def chance(freq, step_hz=0.5):
    """Share of all frequencies modulo STEP_HZ at which a line would find the
    teeth condition 3 asks for among these hits of one window: what the rule
    gives a line that has nothing to do with the comb."""
    ph = np.sort(phase(freq))
    n_hits = len(ph)
    ph = np.r_[ph - STEP_HZ, ph, ph + STEP_HZ]
    p = np.arange(0, STEP_HZ, step_hz)
    n = np.searchsorted(ph, p + TOL_HZ, "right") - np.searchsorted(ph, p - TOL_HZ)
    return float((n >= needed(n_hits)).mean())


def measure_hits(freq, drift, snr, line_mhz):
    """The record for a line at line_mhz among the hits of its scan (arrays
    of MHz, Hz/s and S/N)."""
    freq, drift, snr = (np.asarray(x, float) for x in (freq, drift, snr))
    rec = {
        "line_mhz": line_mhz,
        "step_hz": STEP_HZ,
        "code_band": bool(gpscode.codes_for(line_mhz)),
        "found": False,
    }
    if rec["code_band"] or not len(freq):
        return rec
    i = int(np.argmin(np.abs(freq - line_mhz)))
    if abs(freq[i] - line_mhz) * 1e6 > NEAR_HZ:
        return rec
    window = np.abs(freq - freq[i]) <= HALF_MHZ
    window[i] = False
    teeth = window & (apart(phase(freq), phase(freq[i])) <= TOL_HZ)
    rec.update(
        found=True,
        hit_mhz=float(freq[i]),
        phase_hz=round(float(phase(freq[i])), 1),
        drift=float(drift[i]),
        snr=float(snr[i]),
        window_hits=int(window.sum()),
        teeth=int(teeth.sum()),
        teeth_needed=needed(int(window.sum())),
        chance=round(chance(freq[window]), 4),
    )
    if teeth.any():
        d_lo, d_hi = np.percentile(drift[teeth], [5, 95])
        both = teeth.copy()
        both[i] = True
        rec.update(
            teeth_drift=[round(float(d_lo), 4), round(float(d_hi), 4)],
            teeth_snr_max=float(snr[teeth].max()),
            teeth_snr_median=float(np.median(snr[teeth])),
            comb_mhz=[
                round(float(freq[both].min()), 4),
                round(float(freq[both].max()), 4),
            ],
        )
    return rec


def decide(rec):
    """Does a record meet rule D20?"""
    if not rec or not rec.get("found") or rec["code_band"]:
        return False
    if rec["teeth"] < rec["teeth_needed"]:
        return False
    lo, hi = rec["teeth_drift"]
    if not lo - DRIFT_SLACK <= rec["drift"] <= hi + DRIFT_SLACK:
        return False
    return rec["snr"] <= rec["teeth_snr_max"]


def closure(rec):
    """Text of rule D20 for a record that meets it, or None."""
    if not decide(rec):
        return None
    lo, hi = rec["comb_mhz"]
    return (
        f"D20: in the scan it was found in, the line is one tooth of a comb of "
        f"{rec['teeth'] + 1} lines at multiples of {rec['step_hz']:g} Hz from one "
        f"another between {lo:.3f} and {hi:.3f} MHz, of the {rec['window_hits'] + 1} "
        f"lines the survey's table holds within {HALF_MHZ * 1e3:g} kHz of it; the "
        f"brightest of the other teeth is {rec['teeth_snr_max'] / rec['snr']:.1f} "
        f"times as bright as it"
    )


def measure(bundle, con=None):
    """The record of a stored case, or None where the scan it was found in
    cannot be named."""
    from . import db

    seed = bundle.get("seed") or {}
    scans = bundle.get("scans") or []
    pos = seed.get("seed_pos")
    if pos is None or pos >= len(scans):
        return None
    key = gpscode.scan_key(scans[pos]["url"])
    if key is None:
        return None
    line = seed.get("catalogue_freq_mhz") or bundle["case"]["freq_mhz"]
    if gpscode.codes_for(line):
        rec = measure_hits([], [], [], line)
    else:
        con = con or db.connect()
        pad = HALF_MHZ + 2 * NEAR_HZ * 1e-6
        rec = measure_hits(*gpscode.scan_hits(con, key, line - pad, line + pad), line)
    return {"case": bundle["case"]["id"], "scan": key, **rec, "closes": decide(rec)}


def apply(ids, say=print):
    """Close the named open cases that the rule closes now. By hand, as D17,
    D18 and D19 are, until the blind search ends."""
    return gpscode.apply(ids, say, rule=sys.modules[__name__])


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
