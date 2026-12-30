"""The 96 observations a wrong band label hid from the search.

Until 2026-12-28 a scan's band went by the median of its hits, and 203 S-band
scans were called L (coldcase/db.py, BAND_SQL). find_cadences wants six scans
of one band in a row, so 96 on/off observations were never searched. This
draws their signals with the selections already in use, unchanged, and runs
each through the first pass as tools/s3_pilot.py does, three hidden test
signals per download included:

  main   the queue of 771: a hit in one or two on-star scans, S/N 25 or more,
         in band, under 3.9 Hz/s, no other star with a hit within 1 kHz, at
         most 20 such hits in the seed scan
  three  round 3 of s3_pilot: a hit in all three on-star scans and an off-star
         hit nearby but off the track, S/N 25 or more
  near   round 4 of s3_pilot: as main, S/N 15 to under 25
  three and near take at most two per star and ten in any 10 MHz, as there.

The drift sign is the corrected one. Written before anything was measured; the
sizes of the pools were known (47, 22, 39). The cases are a set of their own
(ms001 on), in tables missed and missed_controls.

It works in a data folder of its own, data/fixed: a copy of the hit database
with the right labels, and its own download chunks, so that the blind search
keeps its database and its downloads. The stored cutouts are shared, and with
them the budget. The 96 are added to the copy after the old observations, whose
numbers stay as they were, because cases refer to them.

usage: COLDCASE_DATA=data/fixed python tools/missed.py copy
       COLDCASE_DATA=data/fixed python tools/missed.py plan
       COLDCASE_DATA=data/fixed python tools/missed.py run [--max-gb 45]
       COLDCASE_DATA=data/fixed python tools/missed.py report
"""

import json
import os
import subprocess
import sys
import time
import urllib.error
from pathlib import Path

import duckdb
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import s3_pilot  # noqa: E402
import strata  # noqa: E402

from coldcase import db, ledger, remote  # noqa: E402

FIXED = remote.ROOT / "data" / "fixed"
LOCK = FIXED / "missed.pid"
PLAN = remote.ROOT / "cases" / "missed_96_2026-12-28" / "plan.json"
OUT = PLAN.with_name("report.json")
WAIT_S = 15 * 60  # after the archive refuses a lookup
SEED, PER_STAR, PER_BIN, FIRST_NEW = 20261228, 2, 10, 1991
ORIGIN = {
    "main": "missed observation: a hit in one or two on-star scans",
    "three": "missed observation: all three on-star scans, off-star hit nearby",
    "near": "missed observation: one or two on-star scans, S/N 15 to 25",
}


def copy(say=print):
    """Right labels in the copy, and the observations they bring back."""
    con = duckdb.connect(str(db.DB_PATH))
    if con.execute("select max(cadence_id) from cadences").fetchone()[0] >= FIRST_NEW:
        return say("the copy is already corrected")
    was = {
        tuple(x["file_id"] for x in c) for c in db.find_cadences(db.unique_scans(con))
    }
    con.execute(
        f"create temp table lab as select file_id, {db.BAND_SQL} band "
        "from hits join scans using (file_id) group by 1"
    )
    n = con.execute(
        "select count(*) from scans s join lab using (file_id) where s.band <> lab.band "
        "and file_id in (select file_id from hits_u)"
    ).fetchone()[0]
    con.execute(
        "update scans set band = lab.band from lab where scans.file_id = lab.file_id"
    )
    uniq = db.unique_scans(con)
    kept = con.execute(
        "select count(*) from (select distinct file_id from hits_u)"
    ).fetchone()[0]
    assert {s["file_id"] for s in uniq} >= {
        r[0] for r in con.execute("select distinct file_id from hits_u").fetchall()
    }, "the copy keeps another file of a scan: rebuild hits_u"
    now = [(tuple(x["file_id"] for x in c)) for c in db.find_cadences(uniq)]
    new, lost = [c for c in now if c not in was], was - set(now)
    for c in lost:
        ids = con.execute(
            "select cadence_id from cadences where file_id = ? and pos = 0", [c[0]]
        ).fetchall()
        say("dropped, its scans are not of one band:", ids)
        con.execute("delete from cadences where cadence_id = ?", [ids[0][0]])
    con.executemany(
        "insert into cadences values (?, ?, ?)",
        [(FIRST_NEW + i, p, f) for i, c in enumerate(new) for p, f in enumerate(c)],
    )
    total = con.execute("select count(distinct cadence_id) from cadences").fetchone()[0]
    con.close()
    say(
        f"{n} labels put right, {len(new)} observations added, {total} in all, {kept} scans"
    )


def tracks(con):
    """Every track of the new observations that no off-star hit matches."""
    base = "regexp_replace(upper(s.source), '_OFF$', '')"
    b = con.execute(
        f"select cast(floor(h.freq * 1000) as bigint) bin, count(distinct {base}) n "
        "from hits_u h join scans s using (file_id) group by 1"
    ).fetchnumpy()
    b0 = int(b["bin"].min()) - 2
    near = np.zeros(int(b["bin"].max()) - b0 + 3, np.int32)
    near[b["bin"] - b0] = b["n"]
    cads = {}
    for r in con.execute(
        "select c.cadence_id, s.file_id, s.source, s.mjd, s.band from cadences c "
        "join scans s using (file_id) where c.cadence_id >= ? order by 1, c.pos",
        [FIRST_NEW],
    ).fetchall():
        cads.setdefault(r[0], []).append(
            dict(zip(("file_id", "source", "mjd", "band"), r[1:]))
        )
    out = []
    for cid, cad in cads.items():
        r = con.execute(
            "select file_id, freq, drift, snr from hits_u where file_id in "
            f"({','.join(str(s['file_id']) for s in cad)}) order by file_id, freq"
        ).fetchnumpy()
        hits = {}
        for s in cad:
            m = r["file_id"] == s["file_id"]
            hits[s["file_id"]] = tuple(
                r[k][m].astype(np.float64) for k in ("freq", "drift", "snr")
            )
        res = strata.classify(cad, hits, -1.0)
        if res is None:
            continue
        k = np.floor(res[1] * 1000).astype(np.int64) - b0
        crowd = np.maximum.reduce([near[k - 1], near[k], near[k + 1]])
        for seed, f, d, snr, _, cls, cr in zip(*res, crowd):
            if (
                cls
                and d
                and abs(d) < 3.9
                and 1800 <= f <= 2800
                and not 2300 <= f <= 2360
            ):
                out.append(
                    {
                        "cadence": cid,
                        "seed": int(seed),
                        "freq": float(f),
                        "drift": float(d),
                        "snr": float(snr),
                        "cls": strata.CLASSES[int(cls)],
                        "crowd": int(cr),
                        "target": cad[0]["source"],
                        "mjd": float(cad[int(seed)]["mjd"]),
                    }
                )
    return out


def pools(rows):
    alone = [r for r in rows if r["crowd"] <= 1]
    n = {}
    for r in alone:
        n[r["cadence"], r["seed"]] = n.get((r["cadence"], r["seed"]), 0) + 1
    quiet = [r for r in alone if n[r["cadence"], r["seed"]] <= 20]
    return {
        "main": [r for r in quiet if r["snr"] >= 25],
        "three": [r for r in rows if r["cls"] == "S2" and r["snr"] >= 25],
        "near": [r for r in quiet if 15 <= r["snr"] < 25],
    }


def draw(pool):
    """At most two per star and ten in any 10 MHz, in a fixed random order."""
    star, box, out = {}, {}, []
    pool = sorted(pool, key=lambda r: (r["cadence"], r["freq"]))
    for i in np.random.default_rng(SEED).permutation(len(pool)):
        r = pool[i]
        s, b = r["target"].upper(), int(r["freq"] // 10)
        if star.get(s, 0) < PER_STAR and box.get(b, 0) < PER_BIN:
            star[s], box[b] = star.get(s, 0) + 1, box.get(b, 0) + 1
            out.append(r)
    return out


def plan(say=print):
    """The cases, in the order they run. Drawn once and kept in PLAN."""
    if PLAN.exists():
        return json.loads(PLAN.read_text())
    p = pools(tracks(db.connect()))
    say("pools:", {k: len(v) for k, v in p.items()})
    p["main"].sort(key=lambda r: (r["cadence"], r["freq"]))
    cases = []
    for name, rows in (
        ("main", p["main"]),
        ("three", draw(p["three"])),
        ("near", draw(p["near"])),
    ):
        for r in rows:
            cases.append(
                {
                    "id": f"ms{len(cases) + 1:03d}",
                    "pool": name,
                    "origin": ORIGIN[name],
                    "target": r["target"],
                    "site": "GBT",
                    "freq_mhz": r["freq"],
                    "drift": r["drift"],
                    "mjd": r["mjd"],
                    "freq_exact": True,
                    "band": "S",
                    "snr": r["snr"],
                }
            )
    PLAN.write_text(json.dumps(cases, indent=1))
    return cases


def table(led):
    led.execute("""create table if not exists missed(
        case_id text primary key, target text, band text, freq_mhz real, drift real,
        mjd real, snr real, grp text, status text, verdict text, why text,
        recovered int, on_above text, off_above text, net_mb real, seconds real,
        updated text)""")
    led.execute("""create table if not exists missed_controls(
        case_id text primary key, event text, kind text, recovered int,
        status text, verdict text, why text)""")
    led.commit()


def run(max_gb=45.0, say=print):
    # its own lock: the runner's is held by the blind search, and the two share
    # no download folder
    if LOCK.exists():
        pid = LOCK.read_text().strip()
        if subprocess.run(["kill", "-0", pid], capture_output=True).returncode == 0:
            raise SystemExit(f"already running (pid {pid})")
    LOCK.write_text(str(os.getpid()))
    led, hits = ledger.connect(), db.connect()
    led.execute("pragma busy_timeout = 60000")
    table(led)
    done = {
        r[0] for r in led.execute("select case_id from missed where status != 'retry'")
    }
    total = (led.execute("select sum(net_mb) from missed").fetchone()[0] or 0) / 1000
    try:
        for case in plan(say):
            if case["id"] in done:
                continue
            if total > max_gb:
                say(f"stopping: {total:.1f} GB downloaded, the cap is {max_gb:g}")
                break
            say(
                f"{case['id']} {case['pool']} {case['target']} {case['freq_mhz']:.6f} MHz "
                f"drift {case['drift']:+.3f} S/N {case['snr']:.0f} ..."
            )
            try:
                row = s3_pilot.one_into(led, hits, case, "missed_controls", say)
            except remote.CacheFull as e:
                say(f"stopping: {e}")
                break
            except urllib.error.HTTPError as e:
                # the archive's lookup service is down: every case would fail
                # the same way, so wait, and leave this one for the next run
                say(f"  the archive answered {e.code}; waiting {WAIT_S // 60} minutes")
                time.sleep(WAIT_S)
                continue
            except Exception as e:
                if type(e).__name__ == "BrokenProcessPool":
                    raise
                say(f"  failed: {type(e).__name__}: {e}"[:200])
                continue
            finally:
                remote.clear_chunks()
            led.execute(
                f"insert or replace into missed values ({','.join('?' * len(s3_pilot.COLS))})",
                [row[k] for k in s3_pilot.COLS],
            )
            led.commit()
            total += (row["net_mb"] or 0) / 1000
            say(
                f"  {row['status']} ({row['verdict']}) on {row['on_above']} off "
                f"{row['off_above']}  {row['why'][:160]}  "
                f"[{total:.2f} GB, {row['seconds']:.0f} s]"
            )
    finally:
        LOCK.unlink(missing_ok=True)
    report(say)


def report(say=print):
    led = ledger.connect()
    table(led)
    pool = {c["id"]: c["pool"] for c in plan(say)}
    out = {}
    for cid, status, verdict, why in led.execute(
        "select case_id, status, verdict, why from missed order by case_id"
    ):
        w = json.loads(why) if (why or "").startswith("[") else []
        key = (
            status
            if status != "closed"
            else f"closed, {verdict}" + (f" ({w[0].split(':')[0]})" if w else "")
        )
        o = out.setdefault(pool[cid], {})
        o[key] = o.get(key, 0) + 1
    res = {
        "planned": {k: sum(v == k for v in pool.values()) for k in ORIGIN},
        "outcomes": out,
        "test_signals": test_signals(led),
    }
    OUT.write_text(json.dumps(res, indent=1))
    say(json.dumps(res, indent=1))


def test_signals(led):
    rows = led.execute("select kind, recovered, status from missed_controls").fetchall()
    return {
        k: {
            "n": sum(r[0] == k for r in rows),
            "found": sum(r[0] == k and r[1] == 1 for r in rows),
            "closed": sum(r[0] == k and r[2] == "closed" for r in rows),
        }
        for k in sorted({r[0] for r in rows})
    }


def main():
    if remote.DATA.resolve() != FIXED.resolve():
        raise SystemExit(__doc__)
    a = sys.argv[1:]
    if a[:1] == ["copy"]:
        copy()
    elif a[:1] == ["plan"]:
        for c in plan():
            print(
                c["id"],
                c["pool"],
                c["target"],
                f"{c['freq_mhz']:.6f}",
                f"{c['snr']:.0f}",
            )
    elif a[:1] == ["run"]:
        run(float(a[a.index("--max-gb") + 1]) if "--max-gb" in a else 45.0)
    elif a[:1] == ["report"]:
        report()
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
