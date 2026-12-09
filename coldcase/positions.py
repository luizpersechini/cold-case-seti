"""Catalogue positions of the survey's stars, and the declination that most
Green Bank file headers give wrongly for stars south of the equator.

A filterbank header holds the declination as one number, ddmmss.s. In most
Green Bank files of 2016 and 2017 a negative declination was packed with the
sign on the degrees only: -12d32m41s was written as -120000 + 3241 and reads
back as -12.13 degrees. The error is up to 1.7 degrees. A few files of May
2016 have no sign at all. It is the quirk remote._dec_parkes undoes for
Parkes, but here not every file has it, and the value alone does not say
which, so the header is compared with a catalogue.

Checked on 2026 December 8 against SIMBAD for all 1,112 stars: of 1,569
on-star scans of stars south of the equator in the hit tables, 1,354 (254
stars) hold the wrongly packed value and 12 (4 stars) the value without its
sign; the other 203, and all 4,404 scans north of the equator, agree with
the catalogue. No scan disagrees in declination in any other way.

star_positions.csv: ICRS position at epoch 2000 and proper motion from
SIMBAD (simbad.cfa.harvard.edu, 2026 December 8), one row per star name as
the hit tables spell it.
"""

import csv
import math
from functools import lru_cache
from pathlib import Path

FILE = Path(__file__).parent / "star_positions.csv"
TOL_DEG = 0.03
MJD_2000 = 51544.5


def key(name):
    return "".join(str(name or "").upper().split())


@lru_cache(maxsize=1)
def _table():
    with open(FILE, newline="") as f:
        return {
            r["name"]: (
                float(r["ra_deg"]),
                float(r["dec_deg"]),
                float(r["pmra_mas_yr"]),
                float(r["pmdec_mas_yr"]),
            )
            for r in csv.DictReader(f)
        }


def at(name, mjd=None):
    """(ra_deg, dec_deg) of a star of the survey at a date, or None when the
    name is not in the catalogue."""
    row = _table().get(key(name))
    if row is None:
        return None
    ra, dec, pmra, pmdec = row
    years = 0.0 if mjd is None else (float(mjd) - MJD_2000) / 365.25
    dec_t = dec + pmdec * years / 3.6e6
    ra_t = ra + pmra * years / 3.6e6 / max(math.cos(math.radians(dec)), 0.05)
    return ra_t % 360.0, dec_t


def packed_wrong(dec_deg):
    """What a header reads back as when a negative declination was packed
    with the sign on the degrees only."""
    a = abs(dec_deg)
    d = int(a)
    m = int((a - d) * 60)
    s = ((a - d) * 60 - m) * 60
    v = -(d * 10000) + m * 100 + s
    neg, v = v < 0, abs(v)
    dd = int(v // 10000)
    mm = int((v - dd * 10000) // 100)
    out = dd + mm / 60 + (v - dd * 10000 - mm * 100) / 3600
    return -out if neg else out


def true_dec(name, dec_header, mjd=None):
    """(declination to use, why). why is None when the header is kept: it
    agrees with the catalogue, the star is not in it, or the two differ in a
    way this error does not explain."""
    pos = at(name, mjd)
    if pos is None or dec_header is None:
        return dec_header, None
    dec = pos[1]
    if abs(dec_header - dec) <= TOL_DEG or dec >= 0:
        return dec_header, None
    if abs(dec_header - packed_wrong(dec)) <= TOL_DEG:
        return dec, "sign on the degrees only"
    if abs(dec_header + dec) <= TOL_DEG:
        return dec, "sign dropped"
    return dec_header, None


def correct(d):
    """A cutout or header dict with source_name, dec_deg and tstart: the
    declination is replaced by the catalogue's when the header holds the
    wrongly packed one. The header's value is kept as dec_header."""
    if not isinstance(d, dict) or d.get("dec_deg") is None or "dec_header" in d:
        return d
    dec, why = true_dec(d.get("source_name"), d["dec_deg"], d.get("tstart"))
    if why:
        d["dec_header"], d["dec_deg"] = d["dec_deg"], dec
        d["dec_note"] = f"header declination wrong ({why}); catalogue used"
    return d


def pointing(bundle):
    """(ra_hours, dec_deg) of a stored case, with the declination corrected
    as above. Bundles written before the correction hold the header's."""
    p = bundle["pointing"]
    case = bundle.get("case") or {}
    dec, _ = true_dec(case.get("target"), p["dec_deg"], case.get("mjd"))
    return p["ra_hours"], dec
