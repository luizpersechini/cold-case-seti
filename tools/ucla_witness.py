"""UCLA's detection tables as a second witness for our L-band frequencies.

UCLA SETI (Margot et al.) observed with the Green Bank Telescope at 1.15 to
1.73 GHz on one or two days a year and published every detection of its own
pipeline, the rejected ones included. Four tables are open on Zenodo (CC0):
2016, 2017, 2018 and 2019. They hold no spectra, so nothing can be measured
again; they can only say whether a frequency of ours was also occupied on
their days. See docs/other-surveys.md.

This flags and closes nothing. It reads site_data/ and writes only under
data/ucla and cases/ucla_witness.

The rule, written before anything was compared (2026-12-31):
- A signal of ours is compared when its frequency lies inside the range the
  four tables cover in common.
- UCLA "has" a frequency in a year when that year's table holds at least one
  detection within 1 kHz of it, on any source. Both sets of frequencies are
  the telescope's own, so a fixed transmitter falls on the same place; 1 kHz
  leaves room for the drift over a scan and a slow oscillator. Counts within
  100 Hz and 10 kHz are reported beside it and decide nothing.
- The measure of a signal is the number of years, 0 to 4, in which UCLA has
  its frequency.
- Controls: for each signal, 200 frequencies drawn evenly from 20 kHz to
  2 MHz away on either side (seed 20261231), kept inside the common range.
  They say how often a frequency picked nearby is occupied, which is high
  inside a satellite band and low outside.
- A signal is "seen by UCLA" when its years are 2 or more and at most 5 in
  100 of its own controls reach as many. Two years, because one day's table
  can hold a passing satellite.
- The test of the witness itself: the share of the signals our rules closed
  as interference lines (verdict rfi_probable or rfi_identified; the ones
  closed as not a tone or not recovered are counted apart) that are seen by
  UCLA, against the share of single
  controls (one drawn per signal) that would be. If the closed ones are not
  seen clearly more often than the controls, the witness is worth little and
  the open signals' results should not be read.

usage: python tools/ucla_witness.py fetch    download the four tables, check md5
       python tools/ucla_witness.py load     sort each table by frequency
       python tools/ucla_witness.py run      compare, write the report
"""

import hashlib
import http.client
import json
import random
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "ucla"
OUT = ROOT / "cases" / "ucla_witness"
SETS = {"first": "ledger", "second": "second", "third": "third", "fourth": "missed"}
FILES = [  # year, Zenodo record, file, bytes, md5 (from the record's own listing)
    (2016, 3897303, "GBT20160415.csv", 644381544, "d465e92bbbdfb34ce13170787d7f8a7a"),
    (2017, 3969036, "GBT20170504.csv", 1065210518, "65f8dda04809b715a7ca082ad515ed9f"),
    (2018, 4023234, "GBT20180427.csv", 1087336115, "3d8b7c657ba739568aa80a1e6336ea02"),
    (2019, 4023234, "GBT20190426.csv", 1834149099, "33cd2e70eba3228e3f716c52e7a26bb4"),
]
COLUMNS = (
    "ID NAME SCAN MJD FREQ DFDT Z BW FSNR FDOP FBTH FOTH FAND PARTNER RFICODE NOTES"
)
WINDOWS = (100.0, 1000.0, 10000.0)  # Hz, half widths; the rule uses the middle one
NEAR, FAR, CONTROLS, SEED = 20e3, 2e6, 200, 20261231
PIECES = 6  # connections to Zenodo at once


def md5(path):
    h = hashlib.md5()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 22), b""):
            h.update(block)
    return h.hexdigest()


def piece(url, path, first, last):
    """Bytes first..last of url into path, resuming what path already holds."""
    want = last - first + 1
    while True:
        have = path.stat().st_size if path.exists() else 0
        if have >= want:
            return
        req = urllib.request.Request(
            url,
            headers={"Range": f"bytes={first + have}-{last}", "User-Agent": "research-script"},
        )
        try:
            with urllib.request.urlopen(req, timeout=120) as r, path.open("ab") as f:
                assert r.status == 206, r.status
                for block in iter(lambda: r.read(1 << 18), b""):
                    f.write(block)
        except (OSError, http.client.HTTPException) as e:  # a cut connection is not an OSError
            print(f"{path.name}: {e!r}; resuming", flush=True)
            time.sleep(5)


def fetch():
    """Each table to data/ucla, in PIECES parts fetched side by side (Zenodo
    gave about 40 kB/s a connection here); each part resumes, and the md5 of
    the joined file must match the record's."""
    DATA.mkdir(parents=True, exist_ok=True)
    for year, record, name, size, digest in FILES:
        path = DATA / name
        if not path.exists():
            url = f"https://zenodo.org/api/records/{record}/files/{name}/content"
            step = -(-size // PIECES)
            parts = [
                (DATA / f"{name}.part{k}", k * step, min(size, (k + 1) * step) - 1)
                for k in range(PIECES)
            ]
            with ThreadPoolExecutor(PIECES) as pool:
                jobs = [pool.submit(piece, url, p, a, b) for p, a, b in parts]
                while not all(j.done() for j in jobs):
                    time.sleep(60)
                    have = sum(p.stat().st_size for p, _, _ in parts if p.exists())
                    print(f"{name}: {have / size:.1%}", flush=True)
                for j in jobs:
                    j.result()
            with (DATA / (name + ".joined")).open("wb") as out:
                for p, _, _ in parts:
                    with p.open("rb") as f:
                        for block in iter(lambda: f.read(1 << 22), b""):
                            out.write(block)
            (DATA / (name + ".joined")).rename(path)
            for p, _, _ in parts:
                p.unlink()
        ok = path.stat().st_size == size and md5(path) == digest
        print(
            f"{name}: {'md5 matches' if ok else 'DOES NOT MATCH the record'}",
            flush=True,
        )
        assert ok, name


def load():
    """Each table sorted by frequency, as arrays: frequency, source, day."""
    import duckdb

    cols = {c: "VARCHAR" for c in COLUMNS.split()}
    cols.update(
        ID="BIGINT",
        SCAN="INTEGER",
        MJD="DOUBLE",
        FREQ="DOUBLE",
        DFDT="DOUBLE",
        Z="DOUBLE",
    )
    for year, _, name, _, _ in FILES:
        out = DATA / f"{year}.npz"
        if out.exists():
            continue
        con = duckdb.connect()
        con.execute(
            "create table u as select NAME, MJD, FREQ, Z from read_csv(?, header=false, "
            "columns=?, nullstr='\\N')",
            [str(DATA / name), cols],
        )
        rows, bad = con.execute(
            "select count(*), count(*) filter (FREQ is null) from u"
        ).fetchone()
        names = [
            n
            for (n,) in con.execute("select distinct NAME from u order by 1").fetchall()
        ]
        con.execute(
            "create table n as select unnest(?) as NAME, unnest(range(?)) as k",
            [names, len(names)],
        )
        a = con.execute(
            "select FREQ, k, MJD, Z from u join n using (NAME) where FREQ is not null order by FREQ"
        ).fetchnumpy()
        np.savez(
            out,
            freq=a["FREQ"],
            source=a["k"].astype(np.int16),
            mjd=a["MJD"].astype(np.float32),
            snr=a["Z"].astype(np.float32),
            names=np.array(names),
        )
        print(
            f"{year}: {rows:,} rows, {bad} without a frequency, {len(names)} sources, "
            f"{a['FREQ'][0] / 1e6:.3f} to {a['FREQ'][-1] / 1e6:.3f} MHz",
            flush=True,
        )


def signals():
    rows = []
    for set_name, file in SETS.items():
        for c in json.loads((ROOT / "site_data" / f"{file}.json").read_text())["cases"]:
            rows.append(
                {
                    "id": c["id"],
                    "set": set_name,
                    "star": c["star"],
                    "freq_mhz": c["freq"],
                    "status": c["status"],
                    "verdict": c.get("verdict"),
                    "rule": c.get("rule"),
                }
            )
    return rows


def run():
    tables = {year: np.load(DATA / f"{year}.npz") for year, *_ in FILES}
    freq = {y: t["freq"] for y, t in tables.items()}
    source = {y: t["source"] for y, t in tables.items()}
    lo = max(f[0] for f in freq.values())
    hi = min(f[-1] for f in freq.values())
    rng = random.Random(SEED)

    def counts(f, y, w):
        i, j = np.searchsorted(freq[y], (f - w, f + w))
        return int(i), int(j)

    def years(f):
        return sum(1 for y in freq if np.subtract(*counts(f, y, WINDOWS[1])[::-1]) > 0)

    def control(f):
        while True:
            g = f + rng.choice((-1, 1)) * rng.uniform(NEAR, FAR)
            if lo + WINDOWS[2] <= g <= hi - WINDOWS[2]:
                return g

    rows, single = [], []
    for s in signals():
        f = s["freq_mhz"] * 1e6
        if not lo + WINDOWS[2] <= f <= hi - WINDOWS[2]:
            continue
        per_year = {}
        for y in freq:
            n = [np.subtract(*counts(f, y, w)[::-1]) for w in WINDOWS]
            i, j = counts(f, y, WINDOWS[1])
            per_year[y] = {
                "within_100hz": int(n[0]),
                "within_1khz": int(n[1]),
                "within_10khz": int(n[2]),
                "sources_1khz": int(len(np.unique(source[y][i:j]))),
            }
        mine = sum(1 for y in freq if per_year[y]["within_1khz"] > 0)
        ctrl = [years(control(f)) for _ in range(CONTROLS)]
        as_many = sum(1 for c in ctrl if c >= mine) / CONTROLS
        # one control per signal, judged as a signal would be against the rest
        rest = sum(1 for c in ctrl[1:] if c >= ctrl[0]) / (CONTROLS - 1)
        single.append((ctrl[0] >= 2, ctrl[0] >= 2 and rest <= 0.05))
        rows.append(
            {
                **s,
                "years": mine,
                "controls_as_many": round(as_many, 3),
                "controls_mean_years": round(sum(ctrl) / CONTROLS, 2),
                "seen": mine >= 2 and as_many <= 0.05,
                "ucla": per_year,
            }
        )

    def share(sel):
        return {
            "n": len(sel),
            "seen": sum(r["seen"] for r in sel),
            "two_years": sum(r["years"] >= 2 for r in sel),
        }

    lines = ("rfi_probable", "rfi_identified")
    closed = [r for r in rows if r["status"] == "closed" and r["verdict"] in lines]
    other = [r for r in rows if r["status"] == "closed" and r["verdict"] not in lines]
    opened = [r for r in rows if r["status"] in ("open", "member")]
    report = {
        "rule": "see tools/ucla_witness.py",
        "common_range_mhz": [round(float(lo) / 1e6, 3), round(float(hi) / 1e6, 3)],
        "rows_per_year": {y: int(len(f)) for y, f in freq.items()},
        "compared": len(rows),
        "closed": share(closed),
        "closed_other": share(other),
        "open": share(opened),
        "single_controls": {
            "n": len(single),
            "seen": sum(b for _, b in single),
            "two_years": sum(a for a, _ in single),
        },
        "signals": rows,
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "report.json").write_text(json.dumps(report, indent=1))
    for k in (
        "common_range_mhz",
        "rows_per_year",
        "compared",
        "closed",
        "closed_other",
        "open",
        "single_controls",
    ):
        print(k, report[k])


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    {"fetch": fetch, "load": load, "run": run}.get(cmd, lambda: print(__doc__))()
