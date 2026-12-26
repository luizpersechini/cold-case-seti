"""Galaxies at L band: a blind search in a sample of coarse channels.

The Breakthrough Listen open archive holds GBT observations that are not in
the hit tables Cold Case uses (Zenodo 7600403). Among them are the nearby
galaxies of Choza et al. 2024, observed in ON-OFF cadences with Hipparcos
stars as the OFF scans. No hit table comes with them, so this script makes
its own hits.

The rule, written before anything was measured (2026-12-10):
- Cadences: L-band fine-resolution files (.0000.h5) under the archive's
  pipeline folder, one recorder node (187.5 MHz, files under 5 GB) at a
  time, six scans in time order with the same target at positions 1, 3 and 5
  and HIP stars at 2, 4, 6; targets named HIP or GJ (stars) are left out.
- Order: galaxies taken in turn (round robin), each galaxy's cadences
  shuffled, seed 20261211; so the first pass covers every galaxy once.
- Blocks: ten coarse channels (2.93 MHz each) per cadence, drawn with the same
  seed from the node's channels whose centre lies in 1100-1900 MHz outside
  1200-1340 MHz (the queue's band rule), the two edge channels left out.
- Search: dedoppler.search on each ON scan of a block, |drift| up to 3.9 Hz/s,
  S/N 15 or more, drift not zero, every channel looked at (the default budget
  of 2000 is used up by the ghosts of a strong RFI line). An ON scan with
  more than 20 such hits in a block is crowded and gives no cases (the
  queue's crowding rule); a test signal only in crowded scans counts as not
  searched, not as missed. Hits in
  different ON scans that lie on one track count once, at the strongest.
- Each hit is a case run through the first pass as it stands
  (investigate.run without hit tables, then triage.decide: rules D1 to D7
  where they need no hit tables; D3's other-star test and the comb-tooth test
  need the tables and are not run).
- Three test signals (sky persistent, sky intermittent, leak; as in
  coldcase.controls) are added to every block BEFORE the search, so the score
  counts what the search misses as well as what the rules close.

Results go to ledger tables bl_extra, bl_extra_controls and bl_extra_blocks;
the queue and its counts are untouched.

usage: python tools/bl_extra.py catalogue      fetch the archive's GBT file list
       python tools/bl_extra.py plan           cadences and blocks, in run order
       python tools/bl_extra.py run [--max-gb 150] [--cadences N] [--redo]
                                       --redo: first search again the blocks
                                       searched before the fix of 2026-12-14
                                       --first AND_I:1712.5,...: of those,
                                       these targets' blocks before the rest
       python tools/bl_extra.py report
"""

import hashlib
import json
import sys
import time
import urllib.request
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from coldcase import controls, drift_rfi, investigate, ledger, remote, repeat, triage
from coldcase import dedoppler as dd

OUT = ROOT / "cases" / "bl_extra"
CAT = OUT / "catalogue.json"
API = (
    "http://seti.berkeley.edu/opendata/api/query-files?target=%25&limit=10000"
    "&file-types=HDF5&telescopes=GBT"
)
SEED, BLOCKS, SNR_MIN, MAX_DRIFT, CROWDED = 20261211, 10, 15.0, 3.9, 20
NODE_MHZ, COARSE = 187.5, 64


def catalogue(say=print):
    rows = {}
    for a in range(57000, 61200, 100):
        url = f"{API}&time-start={a}&time-end={a + 100}"
        with urllib.request.urlopen(url, timeout=300) as r:
            got = json.loads(r.read())["data"]
        if len(got) >= 10000:
            raise SystemExit(f"window {a} hit the API's limit of 10000 rows")
        rows.update({x["id"]: x for x in got})
    OUT.mkdir(parents=True, exist_ok=True)
    CAT.write_text(json.dumps(list(rows.values())))
    say(f"{len(rows)} GBT HDF5 files listed")


def in_band(f):
    return 1100 <= f <= 1900 and not 1200 <= f <= 1340


def cadences():
    rows = json.loads(CAT.read_text())
    by = defaultdict(list)
    for r in rows:
        u = r["url"]
        if (
            u.endswith(".0000.h5")
            and "/pipeline/" in u
            and r["center_freq"] < 2000
            and r["size"] < 5e9  # one recorder node, 187.5 MHz
        ):
            by["/".join(u.split("/")[4:6])].append(r)
    out = []
    for key, v in sorted(by.items()):
        v.sort(key=lambda r: r["mjd"])
        i = 0
        while i + 6 <= len(v):
            six = v[i : i + 6]
            t = [x["target"].upper() for x in six]
            if (
                t[0] == t[2] == t[4]
                and not t[0].startswith(("HIP", "GJ"))
                and all(t[k].startswith("HIP") for k in (1, 3, 5))
            ):
                out.append(
                    {
                        "key": f"{key}/{six[0]['mjd']:.4f}",
                        "target": six[0]["target"],
                        "center_mhz": float(six[0]["center_freq"]),
                        "scans": [
                            {
                                "name": x["url"].rsplit("/", 1)[-1],
                                "source": x["target"],
                                "role": "ON" if k % 2 == 0 else "OFF",
                                "url": x["url"],
                                "mjd": x["mjd"],
                            }
                            for k, x in enumerate(six)
                        ],
                    }
                )
                i += 6
            else:
                i += 1
    return out


def plan():
    cads = cadences()
    g = np.random.default_rng(SEED)
    per = defaultdict(list)
    for c in cads:
        per[c["target"].upper()].append(c)
    for k in sorted(per):
        per[k] = [per[k][j] for j in g.permutation(len(per[k]))]
    names = [sorted(per)[j] for j in g.permutation(len(per))]
    order = []
    while any(per[n] for n in names):
        for n in names:
            if per[n]:
                order.append(per[n].pop(0))
    width = NODE_MHZ / COARSE
    for c in order:
        lo = c["center_mhz"] - NODE_MHZ / 2
        cent = [lo + (k + 0.5) * width for k in range(1, COARSE - 1)]
        ok = [f for f in cent if in_band(f)]
        r = np.random.default_rng(
            SEED + int(hashlib.sha1(c["key"].encode()).hexdigest()[:8], 16)
        )
        c["blocks"] = (
            sorted(
                round(float(x), 4)
                for x in r.choice(ok, min(BLOCKS, len(ok)), replace=False)
            )
            if ok
            else []
        )
    return order


def tables(con):
    con.execute("""create table if not exists bl_extra(
        case_id text primary key, cadence text, target text, block_mhz real,
        freq_mhz real, drift real, snr real, seed_scan int, status text,
        verdict text, why text, recovered int, on_above text, off_above text,
        updated text)""")
    con.execute("""create table if not exists bl_extra_controls(
        case_id text primary key, cadence text, block_mhz real, kind text,
        found int, recovered int, status text, verdict text, why text)""")
    con.execute("""create table if not exists bl_extra_blocks(
        cadence text, block_mhz real, target text, hits text, crowded text,
        cases int, net_mb real, seconds real, error text, updated text,
        primary key (cadence, block_mhz))""")
    # what a block held before it was searched again (run --redo)
    for t in OLD:
        con.execute(f"create table if not exists {t}_old as select * from {t} where 0")
    con.commit()


OLD = ("bl_extra", "bl_extra_controls", "bl_extra_blocks")


def set_aside(led, key, f_c):
    """Before a block is searched again: its cases, test signals and block
    row are copied to the _old tables (the first time only, so a redo that
    stopped half way does not file its own rows as old), and its cases and
    test signals leave the live tables."""
    at = "cadence = ? and abs(block_mhz - ?) < 1e-3"
    first = not led.execute(
        f"select 1 from bl_extra_blocks_old where {at}", (key, f_c)
    ).fetchone()
    for t in OLD:
        if first:
            led.execute(f"insert into {t}_old select * from {t} where {at}", (key, f_c))
        if t != "bl_extra_blocks":
            led.execute(f"delete from {t} where {at}", (key, f_c))
    led.commit()


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime())


def injections(chunk, key):
    """Three test signals inside one block, as coldcase.controls makes them."""
    lo, hi = sorted(
        [chunk["fch1"], chunk["fch1"] + (chunk["data"].shape[1] - 1) * chunk["foff"]]
    )
    rng = np.random.default_rng(int(hashlib.sha1(key.encode()).hexdigest()[:8], 16))
    out, taken = [], []
    for kind in controls.KINDS:
        for _ in range(200):
            f0 = float(rng.uniform(lo + 0.1, hi - 0.1))
            if all(abs(f0 - t) > 0.02 for t in taken):
                break
        taken.append(f0)
        drift = float(rng.uniform(0.03, 0.5) * rng.choice([-1, 1]))
        if kind == "leak":
            snr, off = (
                float(np.exp(rng.uniform(np.log(25), np.log(80)))),
                float(rng.uniform(0.12, 0.25)),
            )
        else:
            snr, off = float(np.exp(rng.uniform(np.log(12), np.log(60)))), 0.0
        present = (
            [1, 1, 1]
            if kind != "sky_intermittent"
            else controls.PATTERNS[rng.integers(len(controls.PATTERNS))]
        )
        out.append(
            {
                "kind": kind,
                "inject": {
                    "f0_mhz": f0,
                    "drift": drift,
                    "snr": round(snr, 1),
                    "present_on": present,
                    "off_fraction": round(off, 3),
                    "scint": [round(float(x), 2) for x in rng.uniform(0.7, 1.3, 3)],
                    "flicker": round(float(rng.uniform(0.15, 0.4)), 2),
                    "curve": float(rng.uniform(-3e-5, 3e-5)),
                    "seed": int(rng.integers(1 << 30)),
                },
            }
        )
    return out


def _fetch(job):
    """In a process of its own: h5py holds one lock for a whole process, so
    threads read the six scans one after the other. The chunk is left in the
    disk cache; returns the megabytes that came over the network."""
    url, f_c = job
    c = remote.read_chunk(url, f_c)
    return 0.0 if c["cached"] else c["net_bytes"] / 1e6


def _search(job):
    data, fo, tsamp = job
    step = dd.drift_step(fo, tsamp, data.shape[0])
    # steady lines (no drift) mask their ghosts but are not counted: in
    # satellite bands they used to fill `top` before any drifting line
    # was reached, and the scan was not even called crowded (2026-12-14)
    return dd.search(
        data,
        fo,
        tsamp,
        max_drift=MAX_DRIFT,
        snr_min=SNR_MIN,
        top=CROWDED + 1,
        examine=None,
        min_drift=0.5 * step,
    )


def search_block(cad, f_c, say):
    """Chunks of the six scans, the test signals, and the hits of the blind
    search: (chunks, tests, hits per ON scan, crowded flags, MB downloaded)."""
    scans = cad["scans"]
    with ProcessPoolExecutor(6) as ex:
        mb = sum(ex.map(_fetch, [(s["url"], f_c) for s in scans]))
    chunks = [remote.read_chunk(s["url"], f_c) for s in scans]  # from the cache
    tests = injections(chunks[0], f"{cad['key']}:{f_c}")
    cuts = [dict(c, data=c["data"].astype(np.float32, copy=True)) for c in chunks]
    for t in tests:
        investigate.apply_injection(t, scans, cuts)
    t0 = cuts[0]["tstart"]
    found, n_hits, crowded = [], [], []
    with ProcessPoolExecutor(3) as ex:  # the three ON scans at once
        searched = list(
            ex.map(
                _search,
                [(cuts[q]["data"], cuts[q]["foff"] * 1e6, cuts[q]["tsamp"]) for q in (0, 2, 4)],
            )
        )
    for q, hs in zip((0, 2, 4), searched):
        cu = cuts[q]
        n_hits.append(len(hs))
        crowded.append(len(hs) > CROWDED)
        if len(hs) > CROWDED:
            continue
        dt = (cu["tstart"] - t0) * 86400.0
        for h in hs:
            f = cu["fch1"] + h["chan"] * cu["foff"]
            found.append(
                {
                    "scan": q,
                    "freq_mhz": f,
                    "f0_mhz": f - h["drift"] * dt * 1e-6,
                    "drift": h["drift"],
                    "snr": h["snr"],
                    "mjd": cu["tstart"],
                }
            )
    found.sort(key=lambda h: -h["snr"])
    kept = []
    for h in found:
        tol = 20.0 + 0.5 * abs(h["drift"]) * 600
        if not any(
            abs(h["f0_mhz"] - k["f0_mhz"]) * 1e6 < tol
            and abs(h["drift"] - k["drift"]) < 0.05 + 0.25 * abs(k["drift"])
            for k in kept
        ):
            kept.append(h)
    return scans, tests, kept, n_hits, crowded, mb


def match(h, tests):
    for t in tests:
        sp = t["inject"]
        if abs(h["f0_mhz"] - sp["f0_mhz"]) * 1e6 < 50.0 + 300 * abs(
            sp["drift"]
        ) and abs(h["drift"] - sp["drift"]) < 0.05 + 0.25 * abs(sp["drift"]):
            return t
    return None


def one_case(case):
    b = investigate.run(case, verbose=False)
    if any("error" in s for s in b["scans"]):
        return b, None
    return b, triage.decide(b)


def above(b, role):
    return "".join(
        "1" if s.get("track_exceeds_all_controls") else "0"
        for s in b["scans"]
        if s["role"] == role
    )


def do_block(led, cad, f_c, say):
    t0 = time.time()
    scans, tests, hits, n_hits, crowded, mb = search_block(cad, f_c, say)
    tag = hashlib.sha1(cad["key"].encode()).hexdigest()[:6]
    base = f"bx{tag}_{int(round(f_c * 1000))}"
    plain = [{k: s[k] for k in ("name", "source", "role", "url")} for s in scans]
    n_cases, seen_tests = 0, set()
    for i, h in enumerate(hits):
        t = match(h, tests)
        cid = f"{base}_{'t' if t else 'h'}{i + 1:02d}"
        case = {
            "id": cid,
            "origin": "bl_extra: blind search, galaxies at L band",
            "target": cad["target"],
            "site": "GBT",
            "freq_mhz": round(h["freq_mhz"], 6),
            "drift": round(h["drift"], 4),
            "mjd": h["mjd"],
            "freq_exact": True,
            "use_hit_tables": False,
            "scans": plain,
        }
        if t:
            case["inject"] = t["inject"]
        try:
            b, dec = one_case(case)
        except remote.CacheFull:
            raise  # the budget stops the run; the block is searched again later
        except Exception as e:  # noqa: BLE001
            say(f"  {cid}: failed: {type(e).__name__}: {e}"[:200])
            continue
        if dec is None:
            say(f"  {cid}: a scan could not be read")
            continue
        if t:
            seen_tests.add(t["kind"])
            led.execute(
                "insert or replace into bl_extra_controls values (?,?,?,?,?,?,?,?,?)",
                (
                    cid,
                    cad["key"],
                    f_c,
                    t["kind"],
                    1,
                    int(b["seed"]["recovered"]),
                    dec["status"],
                    dec["verdict"],
                    json.dumps(dec["direct_evidence"]),
                ),
            )
            say(f"  test signal {t['kind']}: found, {dec['status']} ({dec['verdict']})")
        else:
            n_cases += 1
            led.execute(
                "insert or replace into bl_extra values (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (
                    cid,
                    cad["key"],
                    cad["target"],
                    f_c,
                    case["freq_mhz"],
                    case["drift"],
                    round(h["snr"], 1),
                    h["scan"],
                    dec["status"],
                    dec["verdict"],
                    json.dumps(dec["direct_evidence"]),
                    int(b["seed"]["recovered"]),
                    above(b, "ON"),
                    above(b, "OFF"),
                    now(),
                ),
            )
            say(
                f"  {cid} {case['freq_mhz']:.6f} MHz drift {case['drift']:+.3f} S/N {h['snr']:.0f}: "
                f"{dec['status']} ({dec['verdict']}) {'; '.join(dec['direct_evidence'])[:140]}"
            )
        led.commit()
    for t in tests:
        if t["kind"] not in seen_tests:
            # an ON scan with more than CROWDED hits is not searched: a test
            # signal only in such scans was never looked for
            on = [p for p, c in zip(t["inject"]["present_on"], crowded) if p and not c]
            why = (
                "not found by the search"
                if on
                else "not searched: its ON scans crowded"
            )
            led.execute(
                "insert or replace into bl_extra_controls values (?,?,?,?,?,?,?,?,?)",
                (
                    f"{base}_miss_{t['kind']}",
                    cad["key"],
                    f_c,
                    t["kind"],
                    0,
                    0,
                    why,
                    "",
                    "",
                ),
            )
            say(f"  test signal {t['kind']}: {why.upper() if on else why}")
    led.execute(
        "insert or replace into bl_extra_blocks values (?,?,?,?,?,?,?,?,?,?)",
        (
            cad["key"],
            f_c,
            cad["target"],
            json.dumps(n_hits),
            json.dumps(crowded),
            n_cases,
            round(mb, 1),
            round(time.time() - t0, 1),
            None,
            now(),
        ),
    )
    led.commit()
    return mb


def run(max_gb=150.0, max_cadences=None, redo=False, first=(), say=print):
    """With redo, the blocks searched before SEARCH_FIXED are searched again
    first, in the plan's order; what they held goes to the _old tables. The
    cap counts every download, those of the old searches too. `first` names
    (target, MHz) pairs whose blocks are searched again before the others."""
    led = ledger.connect()
    tables(led)
    done = {
        (c, round(f, 4))
        for c, f in led.execute(
            "select cadence, block_mhz from bl_extra_blocks where error is null"
        ).fetchall()
    }
    old = {
        (c, round(f, 4))
        for c, f in led.execute(
            "select cadence, block_mhz from bl_extra_blocks where error is null "
            "and updated < ?",
            (SEARCH_FIXED,),
        ).fetchall()
    }
    total = (
        sum(
            r[0] or 0
            for t in ("bl_extra_blocks", "bl_extra_blocks_old")
            for r in led.execute(f"select net_mb from {t}")
        )
        / 1000
    )
    order = plan()
    n_cad = 0
    with repeat._turn():
        wanted = lambda c, f: any(
            c["target"].upper() == t.upper() and abs(f - m) < 187.5 / 64 / 2
            for t, m in first
        )
        passes = (
            [("first", c) for c in order if redo and first]
            + [(True, c) for c in order if redo]
            + [(False, c) for c in order]
        )
        for again, cad in passes:
            todo = [
                f
                for f in cad["blocks"]
                if (
                    (cad["key"], round(f, 4)) in old
                    and (again != "first" or wanted(cad, f))
                    if again
                    else (cad["key"], round(f, 4)) not in done
                )
            ]
            if not todo:
                continue
            if max_cadences is not None and n_cad >= max_cadences:
                break
            n_cad += 1
            say(f"{cad['target']} {cad['key']} ({len(todo)} blocks)", flush=True)
            for f_c in todo:
                if total > max_gb:
                    say(f"stopping: {total:.1f} GB downloaded, the cap is {max_gb:g}")
                    return
                say(f" block {f_c:.3f} MHz{' (again)' if again else ''}", flush=True)
                try:
                    if again:
                        set_aside(led, cad["key"], f_c)
                    total += do_block(led, cad, f_c, say) / 1000
                    old.discard((cad["key"], round(f_c, 4)))
                except remote.CacheFull as e:
                    # a refused download stops the run: the block gets no row,
                    # so it is not counted as searched and the next run does it
                    led.rollback()
                    raise SystemExit(
                        f"stopping at {cad['target']} block {f_c:.3f} MHz: {e}\n"
                        "no block was skipped; make room, then run again"
                    ) from None
                except Exception as e:  # noqa: BLE001
                    say(f"  block failed: {type(e).__name__}: {e}"[:200])
                    led.execute(
                        "insert or replace into bl_extra_blocks values (?,?,?,?,?,?,?,?,?,?)",
                        (
                            cad["key"],
                            f_c,
                            cad["target"],
                            None,
                            None,
                            0,
                            0,
                            0,
                            f"{type(e).__name__}: {e}"[:200],
                            now(),
                        ),
                    )
                    led.commit()
            remote.clear_chunks()
            say(f" [{total:.2f} GB so far]", flush=True)


# a coarse channel of the GBT fine-resolution files: 2**20 channels, fch1 half
# a channel width above the block centre, frequency falling
COARSE_N, COARSE_FOFF = 1 << 20, -2.7939677238464355e-6
# near the coarse channel's centre the DC spike's ghosts cover every drift
# out to MAX_DRIFT over a scan (about 1.1 kHz); a test signal whose track
# passes within this of the centre was never really searched
CENTRE_HZ, CADENCE_S = 1500.0, 1800.0
DRIFT_BANDS = ((0.0, 0.1), (0.1, 0.25), (0.25, 0.5))


def test_params(key, f_c):
    """The test signals of a block, rebuilt from its key alone (the same
    draws as injections(); the coarse channel's edges from f_c)."""
    fake = {
        "fch1": f_c - COARSE_N / 2 * COARSE_FOFF,
        "foff": COARSE_FOFF,
        "data": np.empty((0, COARSE_N), dtype=np.uint8),
    }
    return {t["kind"]: t["inject"] for t in injections(fake, f"{key}:{f_c}")}


def near_centre(sp, f_c):
    a = (sp["f0_mhz"] - f_c) * 1e6
    b = a + sp["drift"] * CADENCE_S
    return (0.0 if a * b <= 0 else min(abs(a), abs(b))) <= CENTRE_HZ


def tests_by_drift(rows):
    """Found / searched test signals per kind and |drift| band, leaving out
    those on the centre spike and those in crowded scans only."""
    out, spike = {}, 0
    params = {}
    for key, f_c, kind, found, status in rows:
        if (key, f_c) not in params:
            params[(key, f_c)] = test_params(key, f_c)
        sp = params[(key, f_c)][kind]
        if near_centre(sp, f_c):
            spike += 1
            continue
        if status.startswith("not searched"):
            continue
        d = abs(sp["drift"])
        band = next(f"{lo}-{hi}" for lo, hi in DRIFT_BANDS if lo <= d < hi)
        n, f = out.setdefault(kind, {}).get(band, (0, 0))
        out[kind][band] = (n + 1, f + found)
    return {
        "on_centre_spike": spike,
        "found_of_searched": {
            k: {b: f"{f}/{n}" for b, (n, f) in sorted(v.items())}
            for k, v in sorted(out.items())
        },
    }


def tests_in_satellite_bands(rows):
    """Test signals whose planted frequency lies in a satellite downlink
    band: how many, found, and found and open. Those found open are listed
    apart from the main open list, as real events there are."""
    out, params = {}, {}
    for key, f_c, kind, found, status in rows:
        if (key, f_c) not in params:
            params[(key, f_c)] = test_params(key, f_c)
        if not triage.satellite_band(params[(key, f_c)][kind]["f0_mhz"]):
            continue
        n, f, o = out.get(kind, (0, 0, 0))
        out[kind] = (n + 1, f + found, o + (status == "open"))
    return {
        k: {"planted": n, "found": f, "found_open": o} for k, (n, f, o) in sorted(out.items())
    }


GROUP_KHZ = 100.0
# blocks searched before this (UTC) used the search that stopped after 21
# steady lines (docs/notebook.md, 2026-12-14)
SEARCH_FIXED = "2026-12-14T22:35:00"


def groups(rows, signs):
    """Open cases of one cadence and block whose frequencies chain within
    GROUP_KHZ of each other: one emitter, most likely, with many lines."""
    by = {}
    for cid, cad, target, f_c, f, d, snr in rows:
        by.setdefault((cad, f_c, target), []).append((f, cid, d, snr))
    out = []
    for (cad, f_c, target), xs in by.items():
        xs.sort()
        run = [xs[0]]
        for x in xs[1:] + [None]:
            if x is not None and (x[0] - run[-1][0]) * 1e3 <= GROUP_KHZ:
                run.append(x)
                continue
            out.append(
                {
                    "target": target,
                    "cadence": cad,
                    "block_mhz": f_c,
                    "lines": len(run),
                    "freq_mhz": [round(run[0][0], 6), round(run[-1][0], 6)],
                    "drift": [min(r[2] for r in run), max(r[2] for r in run)],
                    "snr_max": max(r[3] for r in run),
                    "rfi_signs": sorted({s for r in run for s in signs.get(r[1], [])}),
                    "cases": [r[1] for r in run],
                }
            )
            run = [x]
    out.sort(key=lambda g: (-g["lines"], -g["snr_max"]))
    return out


def redone(led):
    """Blocks searched again after the fix, and their test signals found by
    the old search and by the new one (the same signals: they are drawn from
    the block's key)."""
    blocks = led.execute(
        "select o.cadence, o.block_mhz from bl_extra_blocks_old o join "
        "bl_extra_blocks b on b.cadence = o.cadence and "
        "abs(b.block_mhz - o.block_mhz) < 1e-3 "
        "where b.error is null and b.updated >= ?",
        (SEARCH_FIXED,),
    ).fetchall()
    out = {"blocks": len(blocks), "tests": {}, "cases": {}}
    for name, t in (("before", "_old"), ("after", "")):
        tests, cases = defaultdict(lambda: [0, 0, 0]), defaultdict(int)
        for key, f_c in blocks:
            at = "cadence = ? and abs(block_mhz - ?) < 1e-3"
            for kind, found, status in led.execute(
                f"select kind, found, status from bl_extra_controls{t} where {at}",
                (key, f_c),
            ):
                x = tests[kind]
                x[0] += 1
                x[1] += found
                x[2] += status.startswith("not searched")
            for status, n in led.execute(
                f"select status, count(*) from bl_extra{t} where {at} group by 1",
                (key, f_c),
            ):
                cases[status] += n
        out["tests"][name] = {
            k: {"planted": a, "found": b, "not_searched": c}
            for k, (a, b, c) in sorted(tests.items())
        }
        out["cases"][name] = dict(cases)
    return out


def report(say=print):
    led = ledger.connect()
    tables(led)
    q = lambda s: led.execute(s).fetchall()
    blocks = q(
        # a block whose download failed or was refused was not searched
        "select count(*), count(distinct case when error is null then cadence end), "
        "count(distinct case when error is null then target end), "
        "sum(net_mb), sum(seconds), sum(error is not null) from bl_extra_blocks"
    )[0]
    planned = plan()
    was = q("select sum(net_mb), sum(seconds) from bl_extra_blocks_old")[0]
    out = {
        "generated": now(),
        "planned": {
            "cadences": len(planned),
            "blocks": sum(len(c["blocks"]) for c in planned),
            "galaxies": len({c["target"] for c in planned}),
        },
        "blocks_searched": q(
            "select count(*) from bl_extra_blocks where error is null"
        )[0][0],
        "blocks_searched_before_fix": led.execute(
            "select count(*) from bl_extra_blocks where error is null and updated < ?",
            (SEARCH_FIXED,),
        ).fetchone()[0],
        "blocks": blocks[0],
        "cadences": blocks[1],
        "galaxies": blocks[2],
        "gb": round(((blocks[3] or 0) + (was[0] or 0)) / 1000, 2),
        "hours": round(((blocks[4] or 0) + (was[1] or 0)) / 3600, 2),
        "searched_again": redone(led),
        "blocks_failed": blocks[5],
        "cases": dict(
            q(
                "select status || ' (' || verdict || ')', count(*) from bl_extra group by 1 order by 2 desc"
            )
        ),
        "tests": [
            {"kind": k, "n": n, "found": f, "not_searched": ns, "open": o}
            for k, n, f, ns, o in q(
                "select kind, count(*), sum(found), sum(status like 'not searched%'), sum(status = 'open') from bl_extra_controls group by 1 order by 1"
            )
        ],
        "tests_by_drift": tests_by_drift(
            q("select cadence, block_mhz, kind, found, status from bl_extra_controls")
        ),
        "tests_in_satellite_bands": tests_in_satellite_bands(
            q("select cadence, block_mhz, kind, found, status from bl_extra_controls")
        ),
        "open": [
            dict(
                zip(
                    (
                        "case_id",
                        "target",
                        "freq_mhz",
                        "drift",
                        "snr",
                        "on_above",
                        "off_above",
                    ),
                    r,
                )
            )
            for r in q(
                "select case_id, target, freq_mhz, drift, snr, on_above, off_above from bl_extra where status = 'open' order by snr desc"
            )
        ],
    }
    for c in out["open"]:
        c["satellite_band"] = triage.satellite_band(c["freq_mhz"])
        dp = ROOT / "cases" / "evidence" / c["case_id"] / drift_rfi.NAME
        d = json.loads(dp.read_text()) if dp.exists() else None
        c["green_bank_rfi_scan"] = (
            "not checked" if d is None else d.get("none") or drift_rfi.rule(d) or "no line there"
        )
    out["green_bank_rfi_scans"] = drift_rfi.summary([c["case_id"] for c in out["open"]])
    for c in out["open"]:
        try:
            c["rfi_signs"] = triage.decide_case(c["case_id"]).get("rfi_signs", [])
        except FileNotFoundError:
            c["rfi_signs"] = []
    out["open_groups"] = groups(
        q(
            "select case_id, cadence, target, block_mhz, freq_mhz, drift, snr from bl_extra where status = 'open'"
        ),
        {c["case_id"]: c["rfi_signs"] for c in out["open"]},
    )
    sat = [c for c in out["open"] if c["satellite_band"]]
    out["open_split"] = {
        "groups": len(out["open_groups"]),
        "outside_satellite_bands": len(out["open"]) - len(sat),
        "in_satellite_bands": len(sat),
        "two_or_more_rfi_signs": sum(len(c["rfi_signs"]) >= 2 for c in out["open"]),
    }
    # the main list first, then the satellite-band cases, then those with two
    # or more signs of interference
    out["open"].sort(key=lambda c: (len(c["rfi_signs"]) >= 2, bool(c["satellite_band"])))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "report.json").write_text(json.dumps(out, indent=1))
    say(json.dumps(out, indent=1))


def main():
    a = sys.argv[1:]
    cmd = a[0] if a else ""
    if cmd == "catalogue":
        catalogue()
    elif cmd == "plan":
        order = plan()
        for c in order[:20]:
            print(c["target"], c["key"], c["center_mhz"], c["blocks"])
        print(
            f"{len(order)} cadences, {len({c['target'].upper() for c in order})} galaxies, "
            f"{sum(len(c['blocks']) for c in order)} blocks"
        )
    elif cmd == "run":
        run(
            float(a[a.index("--max-gb") + 1]) if "--max-gb" in a else 150.0,
            int(a[a.index("--cadences") + 1]) if "--cadences" in a else None,
            redo="--redo" in a,
            first=[
                (x.split(":")[0], float(x.split(":")[1]))
                for x in (a[a.index("--first") + 1].split(",") if "--first" in a else [])
            ],
        )
    elif cmd == "report":
        report()
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
