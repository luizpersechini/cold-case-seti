"""How often would a line from the sky meet rule D19 (coldcase/gpscode.py)?

A line from the sky has no reason to share a comb's frequency modulo 1 kHz.
`share` asks condition 3 of the rule (enough hits of a main lobe within
TOL_HZ of the line's phase) of every phase, in steps of STEP_HZ, in every
scan of the survey's hit table that has TEETH_MIN hits in a lobe of the
group at all. A group is the codes that can claim one line: one code, or the
14 channels of GLONASS L1, whose bands overlap; there a phase counts as met
if any channel meets it, since the rule keeps the channel with most teeth.
The drift and the brightness (conditions 4 and 5) are taken as met, so the
share is an upper bound for a line of any drift and any strength.

`teeth` asks the whole rule of real hits of those scans, to say what part of
the combs themselves the rule recognises.

Reads data/derived/work/hits.duckdb, read only. Writes nothing.

usage: python tools/d19_rule.py share [GROUP...]     (L3 L1 GLONASS L5)
       python tools/d19_rule.py teeth [GROUP...]
"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from coldcase import db  # noqa: E402
from coldcase import gpscode as g  # noqa: E402

STEP_HZ = 0.5
BAR = 0.02


def group_codes(group):
    return [c for c in g.CODES if c.group == group]


def scans_of(con, codes):
    """Hits of every scan between the outer band edges of the codes, as
    (freq, drift, snr) per scan, and the number of scans with any."""
    lo = min(g.band(c)[0] for c in codes)
    hi = max(g.band(c)[1] for c in codes)
    a = con.execute(
        "select file_id, freq, drift, snr from hits_u where freq between ? and ? "
        "order by file_id",
        (lo, hi),
    ).fetchnumpy()
    fid = np.asarray(a["file_id"])
    cut = np.flatnonzero(np.diff(fid)) + 1
    cols = [np.split(np.asarray(a[k], float), cut) for k in ("freq", "drift", "snr")]
    return list(zip(*cols)), len(cut) + 1 if len(fid) else 0


def holds(freq, codes):
    """TEETH_MIN hits or more in the main lobe of one of the codes."""
    return any(
        ((freq >= g.lobe(c)[0]) & (freq <= g.lobe(c)[1])).sum() >= g.TEETH_MIN
        for c in codes
    )


def share(group):
    con = db.connect()
    codes = group_codes(group)
    scans, n_any = scans_of(con, codes)
    n_l = con.execute(
        "select count(distinct file_id) from hits_u h join scans s using (file_id) "
        "where s.band = 'L'"
    ).fetchall()[0][0]
    s = np.array([g.chance(f, codes, STEP_HZ) for f, _, _ in scans if holds(f, codes)])
    comb = s[s > 0]
    print(f"== {group}: {codes[0].name}" + (f" and {len(codes) - 1} more" if len(codes) > 1 else ""))
    print(f"L-band scans in the table: {n_l}; with a hit in the band: {n_any}")
    print(f"with {g.TEETH_MIN} hits or more in a main lobe: {len(s)}")
    print(f"where some phase finds the teeth (the comb): {len(comb)}")
    if len(comb):
        print(
            f"share of phases that meet condition 3, in those scans: mean "
            f"{comb.mean():.4f}, median {np.median(comb):.4f}, highest {comb.max():.4f}"
        )
        print(f"scans where the share is over {BAR}: {(comb > BAR).sum()}")
        print(f"over every L-band scan: {s.sum() / n_l:.4f}")
        print("under the bar at the mean" if comb.mean() <= BAR else "OVER THE BAR")


def teeth(group):
    con = db.connect()
    codes = group_codes(group)
    scans, _ = scans_of(con, codes)
    n = met = 0
    for freq, drift, snr in scans:
        if not holds(freq, codes) or g.chance(freq, codes, STEP_HZ) == 0:
            continue
        lo = min(g.lobe(c)[0] for c in codes)
        hi = max(g.lobe(c)[1] for c in codes)
        idx = np.flatnonzero((freq >= lo) & (freq <= hi))
        for i in idx[:: max(1, len(idx) // 20)]:
            n += 1
            rec = g.measure_hits(freq, drift, snr, float(freq[i]), codes)
            met += g.decide(rec, in_use=(group,))
    print(f"== {group}: real hits of the main lobes in scans with the comb, asked: {n}")
    print(f"meet the whole rule: {met} ({met / max(n, 1):.3f})")


if __name__ == "__main__":
    a = sys.argv[1:]
    fn = {"share": share, "teeth": teeth}.get((a or [""])[0])
    if fn is None:
        sys.exit(__doc__)
    for group in a[1:] or ["L3", "L1", "GLONASS", "L5"]:
        fn(group)
