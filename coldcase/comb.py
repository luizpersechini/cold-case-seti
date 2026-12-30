"""Comb check (D13): is the line one tooth of a comb of lines that share its
drift toward other stars at the same time?

A satellite or a wideband transmitter can fill kilohertz to megahertz with
narrow lines that all drift together. The dish sees them whatever star it
points at, in the off-star scans of the event's own cadence too, but each
tooth moves with the drift, so a check at the event's own telescope frequency
(D7) or at the predicted place (D1) can miss them. Prompted by scout-04
(s3r092, 1380.501 MHz): lines 1 to 3 kHz apart, all drifting about -0.5 Hz/s,
toward 13 stars over 1.2 hours.

For an event, take the hit-table scans of other stars in the same band within
WINDOW_MIN minutes, and count the stars with a catalogued line between GUARD_HZ
and W_HZ of the event's frequency whose drift is within DELTA of the event's.
The event's drift is the seed's (measured on the data), turned to the hit
tables' sign, which is the opposite (tools/drift_sign.py). A line with a drift
within MIN_DRIFT_STEPS search steps of zero is left to the drift check (D12).

A flag, never a closure: about 1% of all drifts tie with the event's on the
scout-04 comb, so a signal from the star that happens to drift like a nearby
comb would be flagged too (docs/notebook.md, D13). W_HZ and STARS_MIN were
fixed on closed-as-local events and injected controls by tools/d13_null.py.
Writes cases/evidence/<id>/comb.json.

usage: python -m coldcase.comb open|closed|controls|CASE_ID...
"""

import json
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from . import db
from . import dedoppler as dd
from .curvature import ids_for
from .remote import ROOT

HITS = db.DB_PATH
WINDOW_MIN = 30.0
GUARD_HZ = 300.0  # D3 and D7 look within this
DELTA = 0.02  # Hz/s, about two search steps
MIN_DRIFT_STEPS = 2
W_HZ = 30_000.0  # fixed by tools/d13_null.py dev, 2026-12-14
STARS_MIN = 1  # fixed by tools/d13_null.py dev, 2026-12-14
GRID = np.round(np.arange(-4.0, 4.0001, 0.005), 3)  # drifts for the tie fraction

_con = None


def _db():
    global _con
    if _con is None:
        import duckdb

        _con = duckdb.connect(str(HITS), read_only=True)
    return _con


def band_of(target, mjd, freq_mhz):
    """The band of the observation that holds the line, as its scans are
    labelled. The two receivers overlap from 1.7 to 1.95 GHz, and until 30
    December 2026 the band was guessed from the frequency (under 1950 MHz:
    L), so an S-band line there was compared with L-band scans, which hold no
    star observed with it. The guess is kept for a line with no observation
    in the tables."""
    cad = db.cadence_for(_db(), target, mjd)
    return cad[0]["band"] if cad else ("L" if freq_mhz < 1950 else "S")


def other_hits(target, mjd, freq_mhz, w_hz, band=None):
    """(source, offset Hz, drift) of catalogued lines toward other stars in the
    same band within WINDOW_MIN minutes, between GUARD_HZ and w_hz away."""
    band = band or band_of(target, mjd, freq_mhz)
    return (
        _db()
        .execute(
            """select s.source, (h.freq - ?) * 1e6, h.drift from hits_u h join scans s
           using (file_id) where s.band = ? and abs(s.mjd - ?) * 1440 <= ?
           and lower(s.source) <> lower(?) and abs(h.freq - ?) * 1e6 between ? and ?""",
            [freq_mhz, band, mjd, WINDOW_MIN, target, freq_mhz, GUARD_HZ, w_hz],
        )
        .fetchall()
    )


def stars(rows, d, w_hz=None):
    """Distinct stars with a line within DELTA of drift d (and w_hz)."""
    return len(
        {
            s
            for s, off, dr in rows
            if abs(dr - d) <= DELTA and (w_hz is None or abs(off) <= w_hz)
        }
    )


def measure(cid, bundle, w_hz=W_HZ):
    """The comb record of a stored case, or None without a recovered seed."""
    s = bundle.get("seed") or {}
    c = bundle.get("case") or {}
    if not s.get("recovered") or not c.get("target"):
        return None
    scan = next(x for x in bundle["scans"] if x["pos"] == s["seed_pos"])
    step = dd.drift_step(scan["chan_hz"], scan["tsamp_s"], scan["n_time"])
    return measure_at(
        cid, c["target"], scan["mjd"], s["freq_mhz"], s["drift"], step, w_hz
    )


def measure_at(cid, target, mjd, freq_mhz, drift, step, w_hz=W_HZ, band=None):
    """measure() for a line given directly; drift in the data's sign. `band`
    is for a line moved to a scan that is not its own (tools/d13_null.py)."""
    d_cat = -drift  # the hit tables' sign
    band = band or band_of(target, mjd, freq_mhz)
    rows = other_hits(target, mjd, freq_mhz, w_hz, band)
    n = stars(rows, d_cat)
    ties = int(sum(stars(rows, g) >= n for g in GRID)) if n else len(GRID)
    out = {
        "case": cid,
        "freq_mhz": freq_mhz,
        "drift_hz_s": drift,
        "band": band,
        "w_hz": w_hz,
        "other_stars": len({r[0] for r in rows}),
        "stars_matched": n,
        "lines_matched": int(sum(abs(r[2] - d_cat) <= DELTA for r in rows)),
        "tie_fraction": round(ties / len(GRID), 4),
        "near_zero": bool(abs(drift) <= MIN_DRIFT_STEPS * step + 1e-9),
    }
    out["flag"] = bool(not out["near_zero"] and n >= STARS_MIN)
    return out


def rule(cb):
    """Flag text for a stored comb record, or None."""
    if not cb or not cb.get("flag"):
        return None
    return (
        f"{cb['lines_matched']} lines toward {cb['stars_matched']} other stars within "
        f"{cb['w_hz'] / 1e3:.0f} kHz and {WINDOW_MIN:.0f} min share the line's drift "
        f"({cb['drift_hz_s']:+.4f} Hz/s, to {DELTA} Hz/s): it may be one tooth of a comb "
        f"of interference; {cb['tie_fraction']:.1%} of drifts match as many; "
        "not enough to close a case"
    )


def _work(args):
    cid, w_hz = args
    try:
        path = ROOT / "cases" / "evidence" / cid / "evidence.json"
        if not path.exists():
            return cid, None
        out = measure(cid, json.loads(path.read_text()), w_hz)
        if out is not None and w_hz == W_HZ:
            (path.parent / "comb.json").write_text(json.dumps(out, indent=1))
        return cid, out
    except Exception as e:
        return cid, f"{type(e).__name__}: {e}"[:200]


def run(ids, w_hz=W_HZ, workers=6):
    """{id: record or None or error text} for these case ids."""
    with ProcessPoolExecutor(max_workers=workers) as ex:
        return dict(ex.map(_work, [(i, w_hz) for i in ids], chunksize=8))


def main():
    ids = [c for a in sys.argv[1:] for c in ids_for(a)]
    res = run(ids)
    n = flagged = none = 0
    for cid, out in res.items():
        if isinstance(out, str):
            print(cid, out)
            continue
        if not out:
            none += 1
            continue
        n += 1
        flagged += out["flag"]
        if out["flag"] or len(ids) <= 10:
            print(
                f"{cid}  {out['freq_mhz']:.6f} MHz  drift {out['drift_hz_s']:+.4f}  "
                f"{out['lines_matched']} lines, {out['stars_matched']} of "
                f"{out['other_stars']} stars  ties {out['tie_fraction']:.3f}"
                f"  {'FLAG' if out['flag'] else ''}"
            )
    print(f"{len(ids)} cases: {n} measured, {flagged} flagged, {none} without a seed")


if __name__ == "__main__":
    main()
