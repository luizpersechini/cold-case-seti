"""How often would a line from the sky meet rule D19 (coldcase/gpscode.py)?

A line from the sky has no reason to share the comb's frequency modulo 1 kHz.
`share` asks condition 3 of the rule (TEETH_MIN hits of the main lobe within
TOL_HZ of the line's phase) of every phase, in steps of STEP_HZ, in every
scan of the survey's hit table that has TEETH_MIN hits in the lobe at all.
The drift and the brightness (conditions 4 and 5) are taken as met, so the
share is an upper bound for a line of any drift and any strength.

`teeth` asks the whole rule of every real hit of those scans, to say what
part of the comb itself the rule recognises.

Reads data/derived/work/hits.duckdb, read only. Writes nothing.

usage: python tools/d19_rule.py share
       python tools/d19_rule.py teeth
"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from coldcase import db  # noqa: E402
from coldcase import gpscode as g  # noqa: E402

STEP_HZ = 0.5


def lobe_scans(con):
    """{file_id: (freq, drift, snr)} of the hits in the band, scans with
    TEETH_MIN or more hits in the main lobe."""
    rows = con.execute(
        "select file_id, freq, drift, snr from hits_u where freq between ? and ? "
        "order by file_id",
        g.BAND,
    ).fetchall()
    a = np.array(rows, float)
    out = {}
    for fid in np.unique(a[:, 0]):
        h = a[a[:, 0] == fid]
        if ((h[:, 1] >= g.LOBE[0]) & (h[:, 1] <= g.LOBE[1])).sum() >= g.TEETH_MIN:
            out[int(fid)] = (h[:, 1], h[:, 2], h[:, 3])
    return out, len(np.unique(a[:, 0]))


def share():
    con = db.connect()
    scans, n_any = lobe_scans(con)
    n_l = con.execute(
        "select count(distinct file_id) from hits_u h join scans s using (file_id) "
        "where s.band = 'L'"
    ).fetchall()[0][0]
    s = np.array([g.chance(f, STEP_HZ) for f, _, _ in scans.values()])
    comb = s[s > 0]
    print(f"L-band scans in the table: {n_l}")
    print(f"with a hit between {g.BAND[0]:.2f} and {g.BAND[1]:.2f} MHz: {n_any}")
    print(f"with {g.TEETH_MIN} hits or more in the main lobe: {len(s)}")
    print(f"where some phase finds {g.TEETH_MIN} teeth (the comb): {len(comb)}")
    print(
        f"share of phases that meet condition 3, in those scans: mean "
        f"{comb.mean():.4f}, median {np.median(comb):.4f}, highest {comb.max():.4f}"
    )
    print(f"scans where the share is over 0.02: {(comb > 0.02).sum()}")
    print(f"over every L-band scan: {s.sum() / n_l:.4f}")


def teeth():
    con = db.connect()
    scans, _ = lobe_scans(con)
    n = met = 0
    for freq, drift, snr in scans.values():
        if g.chance(freq, STEP_HZ) == 0:
            continue
        lobe = np.flatnonzero((freq >= g.LOBE[0]) & (freq <= g.LOBE[1]))
        for i in lobe[:: max(1, len(lobe) // 40)]:
            n += 1
            met += g.decide(g.measure_hits(freq, drift, snr, float(freq[i])))
    print(f"real hits of the main lobe in scans with the comb, asked: {n}")
    print(f"meet the whole rule: {met} ({met / n:.3f})")


if __name__ == "__main__":
    {"share": share, "teeth": teeth}.get(
        (sys.argv[1:] or [""])[0], lambda: sys.exit(__doc__)
    )()
