"""How often would a line from the sky meet rule D20 (coldcase/hitcomb.py)?

A line from the sky has no reason to share a comb's frequency modulo 500 Hz.
`share` asks condition 3 of the rule (enough hits of the window within TOL_HZ
of the line's phase) of every phase, in steps of STEP_HZ, in every window of
every scan of the survey's hit table. The windows are as wide as the rule's
(HALF_MHZ either side of the centre), laid every HALF_MHZ so that each hit is
in two, and those centred in the band of a navigation code are left out, as
the rule leaves them to D19. The drift and the brightness (conditions 4 and
5) are taken as met, so the share is an upper bound for a line of any drift
and any strength.

`teeth` asks the whole rule of real hits of the windows that hold a comb, to
say what part of the combs themselves the rule recognises.

Reads data/derived/work/hits.duckdb, read only. Writes nothing.

usage: python tools/d20_rule.py share
       python tools/d20_rule.py teeth
"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from coldcase import db  # noqa: E402
from coldcase import gpscode  # noqa: E402
from coldcase import hitcomb as h  # noqa: E402

STEP_HZ = 0.5
BAR = 0.02
FILES = 400  # scans read at a time


def scans(con):
    """(file_id, freq, drift, snr) of every scan, hits sorted by frequency."""
    lo, hi = con.execute("select min(file_id), max(file_id) from hits_u").fetchall()[0]
    for a in range(lo, hi + 1, FILES):
        t = con.execute(
            "select file_id, freq, drift, snr from hits_u where file_id between ? and ? "
            "order by file_id, freq",
            (a, a + FILES - 1),
        ).fetchnumpy()
        fid = np.asarray(t["file_id"])
        if not len(fid):
            continue
        cut = np.flatnonzero(np.diff(fid)) + 1
        cols = [
            np.split(np.asarray(t[k], float), cut) for k in ("freq", "drift", "snr")
        ]
        yield from zip(fid[np.r_[0, cut]], *cols)


def windows(freq):
    """(centre, first, last) of every window with TEETH_MIN hits or more,
    outside the bands of the navigation codes; freq is sorted."""
    for k in np.unique(np.floor(freq / h.HALF_MHZ).astype(int)):
        centre = (k + 1) * h.HALF_MHZ
        i, j = np.searchsorted(freq, [centre - h.HALF_MHZ, centre + h.HALF_MHZ])
        if j - i >= h.TEETH_MIN and not gpscode.codes_for(centre):
            yield centre, i, j


def share():
    con = db.connect()
    n_scans = n_win = 0
    s, where = [], []
    for fid, freq, _, _ in scans(con):
        n_scans += 1
        for centre, i, j in windows(freq):
            n_win += 1
            c = h.chance(freq[i:j], STEP_HZ)
            if c > 0:
                s.append(c)
                where.append((fid, centre))
    s = np.array(s)
    print(f"scans in the table: {n_scans}")
    print(f"windows with {h.TEETH_MIN} hits or more, outside the code bands: {n_win}")
    print(
        f"where some phase finds the teeth (a comb): {len(s)}, in {len({f for f, _ in where})} scans"
    )
    if len(s):
        print(
            f"share of phases that meet condition 3, in those windows: mean "
            f"{s.mean():.4f}, median {np.median(s):.4f}, highest {s.max():.4f}"
        )
        print(f"windows where the share is over {BAR}: {(s > BAR).sum()}")
        print(
            f"over every window with {h.TEETH_MIN} hits or more: {s.sum() / n_win:.5f}"
        )
        mhz = np.array([c for _, c in where])
        for lo, hi in (
            (1000, 1300),
            (1300, 1500),
            (1500, 1700),
            (1700, 2000),
            (2000, 2400),
            (2400, 2900),
        ):
            m = (mhz >= lo) & (mhz < hi)
            if m.any():
                print(f"  {lo} to {hi} MHz: {m.sum()} windows, mean {s[m].mean():.4f}")
        print("under the bar at the mean" if s.mean() <= BAR else "OVER THE BAR")


def teeth():
    con = db.connect()
    n = met = 0
    for _, freq, drift, snr in scans(con):
        for _, i, j in windows(freq):
            if h.chance(freq[i:j], STEP_HZ) == 0:
                continue
            # the middle half of the window, so the line's own window is in it
            mid = (
                np.flatnonzero(
                    np.abs(freq[i:j] - (freq[i] + freq[j - 1]) / 2) <= h.HALF_MHZ / 2
                )
                + i
            )
            for q in mid[:: max(1, len(mid) // 5)]:
                lo, hi = np.searchsorted(
                    freq, [freq[q] - h.HALF_MHZ, freq[q] + h.HALF_MHZ]
                )
                rec = h.measure_hits(
                    freq[lo:hi], drift[lo:hi], snr[lo:hi], float(freq[q])
                )
                n += 1
                met += h.decide(rec)
    print(f"real hits of the windows with a comb, asked: {n}")
    print(f"meet the whole rule: {met} ({met / max(n, 1):.3f})")


if __name__ == "__main__":
    fn = {"share": share, "teeth": teeth}.get((sys.argv[1:] or [""])[0])
    if fn is None:
        sys.exit(__doc__)
    fn()
