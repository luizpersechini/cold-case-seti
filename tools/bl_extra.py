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
       python tools/bl_extra.py run [--max-gb 150] [--cadences N]
       python tools/bl_extra.py report
"""

import hashlib
import json
import sys
import time
import urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from coldcase import controls, investigate, ledger, remote, repeat, triage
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
    con.commit()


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


def search_block(cad, f_c, say):
    """Chunks of the six scans, the test signals, and the hits of the blind
    search: (chunks, tests, hits per ON scan, crowded flags, MB downloaded)."""
    scans = cad["scans"]
    with ThreadPoolExecutor(6) as ex:
        chunks = list(ex.map(lambda s: remote.read_chunk(s["url"], f_c), scans))
    mb = sum(0 if c["cached"] else c["net_bytes"] for c in chunks) / 1e6
    tests = injections(chunks[0], f"{cad['key']}:{f_c}")
    cuts = [dict(c, data=c["data"].astype(np.float32, copy=True)) for c in chunks]
    for t in tests:
        investigate.apply_injection(t, scans, cuts)
    t0 = cuts[0]["tstart"]
    found, n_hits, crowded = [], [], []
    for q in (0, 2, 4):
        cu = cuts[q]
        fo = cu["foff"] * 1e6
        hs = dd.search(
            cu["data"],
            fo,
            cu["tsamp"],
            max_drift=MAX_DRIFT,
            snr_min=SNR_MIN,
            top=CROWDED + 1,
            examine=None,
        )
        step = dd.drift_step(fo, cu["tsamp"], cu["data"].shape[0])
        hs = [h for h in hs if abs(h["drift"]) > 0.5 * step]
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


def run(max_gb=150.0, max_cadences=None, say=print):
    led = ledger.connect()
    tables(led)
    done = {
        (c, round(f, 4))
        for c, f in led.execute(
            "select cadence, block_mhz from bl_extra_blocks where error is null"
        ).fetchall()
    }
    total = (
        sum(r[0] or 0 for r in led.execute("select net_mb from bl_extra_blocks")) / 1000
    )
    order = plan()
    n_cad = 0
    with repeat._turn():
        for cad in order:
            todo = [f for f in cad["blocks"] if (cad["key"], round(f, 4)) not in done]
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
                say(f" block {f_c:.3f} MHz", flush=True)
                try:
                    total += do_block(led, cad, f_c, say) / 1000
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


def report(say=print):
    led = ledger.connect()
    tables(led)
    q = lambda s: led.execute(s).fetchall()
    blocks = q(
        "select count(*), count(distinct cadence), count(distinct target), sum(net_mb), sum(seconds), sum(error is not null) from bl_extra_blocks"
    )[0]
    out = {
        "blocks": blocks[0],
        "cadences": blocks[1],
        "galaxies": blocks[2],
        "gb": round((blocks[3] or 0) / 1000, 2),
        "hours": round((blocks[4] or 0) / 3600, 2),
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
        )
    elif cmd == "report":
        report()
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
