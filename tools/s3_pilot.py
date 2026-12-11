"""Pilot: signals seen in all three on-star scans that the survey's filter
discarded for an off-star hit nearby but not on the track.

The queue of 771 holds signals seen in one or two of the three on-star
scans. This class (S2 of tools/strata.py) is the other kind of near miss:
a hit in all three on-star scans, and an off-star hit within 1.2 kHz of the
seed frequency that does not lie on the track. Fifty are drawn at random
from the track table built with the corrected drift sign (in band, under
3.9 Hz/s, S/N 25 or more; half at 0.5 Hz/s or slower; at most two per
star) and run through the first pass as it stands: seed, six scans,
off-star stack, rules D1 to D4 and the comb-tooth test, with three hidden
test signals per download. The later checks (other days, same half hour,
satellites) and the AI readers are not run.

Results go to their own tables (s3_pilot, s3_pilot_controls) and to
cases/s3_pilot.json; the queue and its counts are untouched.

Round 3 (2026-12-08) is not a pilot: up to 300 cases for a second
collection on the site, beside the 771. The draw gives 289: the two caps
leave no more. The rule of the draw, written before anything was
measured: the same pool, none of the 100 signals of rounds 1 and 2, at most
two per star and ten in any 10 MHz, seed 20261208, and no quota by drift
rate, so within the caps the draw follows the class (83% of the pool
drifts at 0.5 Hz/s or slower). The caps bind: the pool holds 8632 signals
in 63 such bins, and ten from each bin is 346 at most, so the draw takes
nearly everything outside the crowded satellite bands and ten from each of
those.

usage: python tools/s3_pilot.py plan
       python tools/s3_pilot.py run [--max-gb 20]
       python tools/s3_pilot.py report
"""

import json
import sys
import time

import duckdb
import numpy as np

from coldcase import db, followup, investigate, ledger, remote, repeat, spurs, triage

TRACKS = remote.DATA / "derived" / "work" / "tracks_nonrfi_drifting_signfix.parquet"
OUT = remote.ROOT / "cases" / "s3_pilot.json"
N, PER_STAR, SEED = 50, 2, 20261202
# Round 2 (2026-12-02) is the test of the changes round 1 led to: a new draw,
# none of round 1's signals, and at most CAP cases in any 10 MHz, because 42
# of round 1's 50 fell in four satellite bands.
ROUNDS = {
    1: {"seed": SEED, "prefix": "s3p", "cap": None, "out": OUT},
    2: {
        "seed": 20261203,
        "prefix": "s3q",
        "cap": 5,
        "out": OUT.with_name("s3_pilot_round2.json"),
    },
    3: {
        "seed": 20261208,
        "prefix": "s3r",
        "cap": 10,
        "n": 300,
        "halves": False,
        "out": OUT.with_name("s3_round3.json"),
    },
    # Round 4 (2026-12-10) is a third collection, written before anything was
    # measured: the class of the 771 (a hit in one or two of the three
    # on-star scans, the same filters as the queue: in band, under 3.9 Hz/s,
    # at most one source, at most 20 hits per seed scan) but S/N 15 to under
    # 25, just below the queue's cut. At most two per star and ten in any
    # 10 MHz, seed 20261210, no quota by drift. Cases run in the order drawn,
    # so a run stopped early leaves a random subset.
    4: {
        "seed": 20261210,
        "prefix": "s4a",
        "cap": 10,
        "n": 2000,
        "halves": False,
        "pool": "near",
        "origin": "below the cut: a hit in one or two on-star scans, S/N 15 to 25",
        "out": OUT.with_name("s4_round4.json"),
    },
}
BAND = """abs(drift) < 3.9 and (
    (band = 'L' and freq between 1100 and 1900 and not freq between 1200 and 1340) or
    (band = 'S' and freq between 1800 and 2800 and not freq between 2300 and 2360))"""
NEAR = f"""with s2 as (select * from '{TRACKS}' where {BAND}),
s3 as (select * from s2 where nsrc <= 1),
s4 as (select * from s3 where (cadence, seed_scan) in
    (select cadence, seed_scan from s3 group by 1, 2 having count(*) <= 20))
select cadence, target, band, seed_scan, freq, drift, snr from s4
where snr >= 15 and snr < 25 order by cadence, freq"""
POOL = """cls = 'S2' and abs(drift) < 3.9 and snr >= 25 and (
    (band = 'L' and freq between 1100 and 1900 and not freq between 1200 and 1340) or
    (band = 'S' and freq between 1800 and 2800 and not freq between 2300 and 2360))"""


def pool_counts(rnd=1):
    con = duckdb.connect()
    if ROUNDS[rnd].get("pool") == "near":
        n = con.execute(f"select count(*) from ({NEAR})").fetchone()[0]
        return {"the queue's filters, S/N 15 to under 25": n}
    q = f"select count(*) from '{TRACKS}' where "
    return {
        "all three on-star scans, off-star hit nearby (in band, under 3.9 Hz/s)": con.execute(
            q + POOL.replace("and snr >= 25", "")
        ).fetchone()[0],
        "of those, S/N 25 or more": con.execute(q + POOL).fetchone()[0],
    }


def sample(rnd=1):
    """The cases of a round, in the order they are run."""
    cfg = ROUNDS[rnd]
    n, halves = cfg.get("n", N), cfg.get("halves", True)
    want = {"slow": n // 2, "fast": n // 2} if halves else {"any": n}
    taken = (
        {
            (c["target"].upper(), round(c["freq_mhz"], 6))
            for r in range(1, rnd)
            for c in sample(r)
        }
        if rnd > 1
        else set()
    )
    sql = (
        NEAR
        if cfg.get("pool") == "near"
        else f"select cadence, target, band, seed_scan, freq, drift, snr from '{TRACKS}' "
        f"where {POOL} order by cadence, freq"
    )
    rows = duckdb.connect().execute(sql).fetchall()
    hits = db.connect()
    mjd_of = {
        (c, p): m
        for c, p, m in hits.execute(
            "select c.cadence_id, c.pos, s.mjd from cadences c join scans s using (file_id)"
        ).fetchall()
    }
    g = np.random.default_rng(cfg["seed"])
    order = g.permutation(len(rows))
    per_star, per_bin, picked = {}, {}, {k: [] for k in want}
    for i in order:
        cad, tgt, band, seed, f, d, snr = rows[i]
        kind = "any" if not halves else "slow" if abs(d) <= 0.5 else "fast"
        if len(picked[kind]) >= want[kind] or per_star.get(tgt.upper(), 0) >= PER_STAR:
            continue
        if (tgt.upper(), round(float(f), 6)) in taken:
            continue
        if cfg["cap"] and per_bin.get(int(f // 10), 0) >= cfg["cap"]:
            continue
        per_bin[int(f // 10)] = per_bin.get(int(f // 10), 0) + 1
        per_star[tgt.upper()] = per_star.get(tgt.upper(), 0) + 1
        picked[kind].append((cad, tgt, band, seed, f, d, snr))
        if all(len(v) >= want[k] for k, v in picked.items()):
            break
    both = (
        [x for pair in zip(picked["slow"], picked["fast"]) for x in pair]
        if halves
        else picked["any"]
    )
    out = []
    for cad, tgt, band, seed, f, d, snr in both:
        out.append(
            {
                "id": f"{cfg['prefix']}{len(out) + 1:03d}",
                "origin": cfg.get(
                    "origin",
                    "pilot: all three on-star scans, off-star hit within "
                    "1.2 kHz but not on the track",
                ),
                "target": tgt,
                "site": "GBT",
                "freq_mhz": float(f),
                "drift": float(d),
                "mjd": float(mjd_of[(int(cad), int(seed))]),
                "freq_exact": True,
                "band": band,
                "snr": float(snr),
            }
        )
    return out


def table(con):
    con.execute("""create table if not exists s3_pilot(
        case_id text primary key, target text, band text, freq_mhz real, drift real,
        mjd real, snr real, grp text, status text, verdict text, why text,
        recovered int, on_above text, off_above text, net_mb real, seconds real,
        updated text)""")
    con.execute("""create table if not exists s3_pilot_controls(
        case_id text primary key, event text, kind text, recovered int,
        status text, verdict text, why text)""")
    con.commit()


def one(led, hits, case, say=print):
    return one_into(led, hits, case, "s3_pilot_controls", say)


def one_into(led, hits, case, controls_table, say=print):
    t0 = time.time()
    row = {
        "case_id": case["id"],
        "target": case["target"],
        "band": case["band"],
        "freq_mhz": case["freq_mhz"],
        "drift": case["drift"],
        "mjd": case["mjd"],
        "snr": case["snr"],
        "grp": None,
        "status": "",
        "verdict": "",
        "why": "",
        "recovered": None,
        "on_above": None,
        "off_above": None,
        "net_mb": 0.0,
        "seconds": 0.0,
        "updated": followup._now(),
    }
    cad = db.cadence_for(hits, case["target"], case["mjd"])
    if cad is None:
        row.update(status="no_data", verdict="no_data", why="no six-scan cadence")
        return row
    grp = row["grp"] = followup._grp(hits, cad, case)
    c = {
        k: case[k]
        for k in (
            "id",
            "origin",
            "target",
            "site",
            "freq_mhz",
            "drift",
            "mjd",
            "freq_exact",
        )
    }
    try:
        b = investigate.run(c, verbose=False)
    except investigate.NoData as e:
        row.update(status="no_data", verdict="no_data", why=str(e))
        return row
    row["net_mb"] = sum(s.get("net_mb", 0) for s in b["scans"] if "error" not in s)
    if any("error" in s for s in b["scans"]):
        row.update(status="retry", why="a scan could not be read")
        row["seconds"] = round(time.time() - t0, 1)
        return row
    dec = triage.decide(b)
    why, status, verdict = list(dec["direct_evidence"]), dec["status"], dec["verdict"]
    if status == "open":
        t = spurs.test(hits, b)
        if t and t["tooth"]:
            status, verdict = "closed", "rfi_identified"
            why.append(spurs.text_for(t))

    def above(role):
        return "".join(
            "1" if s.get("track_exceeds_all_controls") else "0"
            for s in b["scans"]
            if s["role"] == role
        )

    row.update(
        status=status,
        verdict=verdict,
        why=json.dumps(why),
        recovered=int(bool(b["seed"].get("recovered"))),
        on_above=above("ON"),
        off_above=above("OFF"),
    )
    if grp:
        followup._controls(led, c, grp, say, table=controls_table)
    row["seconds"] = round(time.time() - t0, 1)
    return row


COLS = (
    "case_id target band freq_mhz drift mjd snr grp status verdict why "
    "recovered on_above off_above net_mb seconds updated"
).split()


def run(max_gb=20.0, say=print, rnd=1):
    led, hits = ledger.connect(), db.connect()
    table(led)
    done = {
        r[0]
        for r in led.execute("select case_id from s3_pilot where status != 'retry'")
    }
    like = ROUNDS[rnd]["prefix"] + "%"
    total = (
        sum(
            r[0] or 0
            for r in led.execute(
                "select net_mb from s3_pilot where case_id like ?", (like,)
            )
        )
        / 1000
    )
    with repeat._turn():
        for case in sample(rnd):
            if case["id"] in done:
                continue
            if total > max_gb:
                say(f"stopping: {total:.1f} GB downloaded, the cap is {max_gb:g}")
                break
            say(
                f"{case['id']} {case['target']} {case['freq_mhz']:.6f} MHz "
                f"drift {case['drift']:+.3f} S/N {case['snr']:.0f} ..."
            )
            try:
                row = one(led, hits, case, say)
            except Exception as e:
                if type(e).__name__ == "BrokenProcessPool":
                    raise
                say(f"  failed: {type(e).__name__}: {e}"[:200])
                continue
            finally:
                remote.clear_chunks()
            led.execute(
                f"insert or replace into s3_pilot values ({','.join('?' * len(COLS))})",
                [row[k] for k in COLS],
            )
            led.commit()
            total += (row["net_mb"] or 0) / 1000
            say(
                f"  {row['status']} ({row['verdict']}) on {row['on_above']} off "
                f"{row['off_above']}  {row['why'][:160]}  "
                f"[{total:.2f} GB, {row['seconds']:.0f} s]"
            )
    report(say, rnd)


def test_signals(led, like):
    """Hidden test signals of a round, counted only when the planted line
    was the one found (tools/d1_replay.py says how that is told). Cases of
    one cadence and coarse channel share a download and are given the same
    three signals (followup._grp); each such signal is counted once."""
    sys.path.insert(0, str(remote.ROOT / "tools"))
    import d1_replay

    out, seen = {}, set()
    for cid, kind, status in led.execute(
        "select case_id, kind, status from s3_pilot_controls where event like ? "
        "order by case_id",
        (like,),
    ):
        p = remote.ROOT / "cases" / "evidence" / cid / "evidence.json"
        b = json.loads(p.read_text()) if p.exists() else {}
        inj = (b.get("case") or {}).get("inject") or {}
        key = (inj.get("seed"), round(inj.get("f0_mhz", 0), 6), inj.get("kind"))
        if inj and key in seen:
            continue
        seen.add(key)
        k = out.setdefault(
            "leak" if kind == "leak" else "sky",
            {"n": 0, "planted_line_found": 0, "closed": 0},
        )
        k["n"] += 1
        if b and d1_replay.planted(b):
            k["planted_line_found"] += 1
            k["closed"] += status == "closed"
    return out


def report(say=print, rnd=1):
    led = ledger.connect()
    table(led)
    like = ROUNDS[rnd]["prefix"] + "%"
    rows = [
        dict(zip(COLS, r))
        for r in led.execute(
            f"select {', '.join(COLS)} from s3_pilot where case_id like ? order by case_id",
            (like,),
        )
    ]
    ok = [r for r in rows if r["status"] in ("open", "closed")]
    by = {}
    for r in ok:
        why = json.loads(r["why"]) if r["why"].startswith("[") else []
        rule = why[0].split(":")[0] if why else "none"
        key = "open" if r["status"] == "open" else f"closed, {r['verdict']} ({rule})"
        by[key] = by.get(key, 0) + 1
    opens = [r for r in ok if r["status"] == "open"]
    bins = {}
    for r in ok:
        bins[int(r["freq_mhz"] // 10) * 10] = (
            bins.get(int(r["freq_mhz"] // 10) * 10, 0) + 1
        )
    gb = sum(r["net_mb"] or 0 for r in rows) / 1000
    mins = sum(r["seconds"] or 0 for r in rows) / 60
    summary = {
        "pool": pool_counts(rnd) if TRACKS.exists() else None,
        "drawn": len(sample(rnd)),
        "done": len(rows),
        "measured": len(ok),
        "other": {
            s: sum(r["status"] == s for r in rows)
            for s in ("no_data", "retry")
            if any(r["status"] == s for r in rows)
        },
        "found_again": sum(r["recovered"] or 0 for r in ok),
        "outcomes": dict(sorted(by.items(), key=lambda kv: -kv[1])),
        "round": rnd,
        "most_cases_in_one_10_mhz": max(bins.values(), default=0),
        "all_cases_on_star_scans_above_controls": {
            str(k): sum(r["on_above"].count("1") == k for r in ok) for k in range(4)
        },
        "open_on_star_scans_above_controls": {
            str(k): sum(r["on_above"].count("1") == k for r in opens) for k in range(4)
        },
        "open_but_not_above_controls_in_any_on_star_scan": sum(
            r["on_above"].count("1") == 0 for r in opens
        ),
        "test_signals": test_signals(led, like),
        "gb": round(gb, 2),
        "gb_per_case": round(gb / len(rows), 3) if rows else None,
        "minutes": round(mins, 1),
        "minutes_per_case": round(mins / len(rows), 2) if rows else None,
    }
    ROUNDS[rnd]["out"].write_text(
        json.dumps({"summary": summary, "cases": rows}, indent=1)
    )
    say(json.dumps(summary, indent=1))


def main():
    args = sys.argv[1:]
    cmd = args[0] if args else "plan"
    rnd = int(args[args.index("--round") + 1]) if "--round" in args else 1
    if cmd == "plan":
        for k, v in pool_counts(rnd).items():
            print(f"{v:>8}  {k}")
        cases = sample(rnd)
        for c in cases:
            print(
                f"{c['id']} {c['band']} {c['target']:<10} {c['freq_mhz']:.6f} MHz "
                f"drift {c['drift']:+.4f} S/N {c['snr']:.1f}"
            )
        print(
            f"{len(cases)} cases, {len({c['target'].upper() for c in cases})} stars, "
            f"{sum(abs(c['drift']) <= 0.5 for c in cases)} at 0.5 Hz/s or slower"
        )
    elif cmd == "run":
        run(
            float(args[args.index("--max-gb") + 1]) if "--max-gb" in args else 20.0,
            rnd=rnd,
        )
    elif cmd == "report":
        report(rnd=rnd)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
