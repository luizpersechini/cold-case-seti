"""Could the comb-tooth check (coldcase/teeth.py, D18) close a case?

A tone from the star that happens to sit on a tooth of a local comb is the
case the rule could get wrong. So tones are planted on the star only, on real
combs: in windows of real events that hold a comb on the star and in two
off-star scans, at places of the comb 100 to 2,000 Hz from the event's line,
drifting as the comb does. Each is planted RHOS times as bright as the middle
tooth about it (in the scan the event was found in), and once at an S/N drawn
as the test signals of coldcase/controls.py are (15 to 80); those are counted
apart as bright (the tone at least as bright as the middle tooth) or faint. A
closure of any of them is wrong. The same places with nothing planted are
right closures: the power.

  dev    windows of the events closed as local, and the test signals planted
         on the sky anywhere (the dev half of tools/d14_null.py). Picks the
         limits: of the settings that wrongly close at most WRONG_MAX of the
         tones as bright as the middle tooth or brighter and of the test
         signals, the one that closes the most bare places
  test   the other half of the test signals, scored with the limits written
         in teeth.py
  open   windows of the open events (the three published sets and the missed
         observations), whose combs no limit was fixed on: the test that
         counts, with OPEN_TIMES times as many places in each window. The
         open events' own records are not kept or printed

  strong the same windows of open events, with the place made a bright
         tooth first: a line STRONG times the middle tooth of each scan is
         added there in all six scans, on the star and off it, as a local
         line would be (s3r102 is such a tooth, about five times the others;
         refute-40). Then the tones are planted on the star only, as above.
         Asked: no tone of half a middle tooth or more is closed

Tones fainter than the teeth are scored too and reported, not asked to pass:
no check of six scans can tell a star's tone from the tooth it hides under.
The tone's place and drift are given, not searched for.

usage: python tools/d18_rule.py dev|test|open|strong
"""

import itertools
import json
import random
import sqlite3
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from coldcase import dedoppler as dd  # noqa: E402
from coldcase import finecomb as fc  # noqa: E402
from coldcase import investigate, teeth  # noqa: E402
from d1_replay import planted, wilson  # noqa: E402
from d14_null import items as null_items  # noqa: E402

EV = ROOT / "cases" / "evidence"
HOSTS = 4  # places of the comb tried in each window
OPEN_TIMES = 4  # times as many in the windows of open events
RHOS = (0.25, 0.5, 1.0, 2.0, 4.0)
STRONG = (2, 5, 10)  # times the middle tooth: the bright teeth of `strong`
ASKED = ("tone x1", "tone x2", "tone x4", "tone S/N bright", "sky")
WRONG_MAX = 0.005
LOOSE = 0.2  # height at which a window counts as holding a comb at all
GRID = [
    dict(height=h, excess_max=e, loose_max=s)
    for h, e, s in itertools.product(
        (0.2, 0.3, 0.4, 0.5), (1.15, 1.25, 1.5, 2.0), (0.0, 0.02, 0.05, 0.1, 1.0)
    )
]


def items(which):
    if which == "test":
        return [j for j in null_items("test") if j[0] == "sky"]
    sets = [
        json.loads((ROOT / "site_data" / f"{n}.json").read_text())["cases"]
        for n in ("ledger", "second", "third")
    ]
    if which in ("open", "strong"):
        led = sqlite3.connect(
            f"file:{ROOT / 'cases' / 'ledger.sqlite'}?mode=ro", uri=True
        )
        ms = [
            r[0]
            for r in led.execute("select case_id from missed where status = 'open'")
        ]
        return [
            (which, c["id"]) for s in sets for c in s if c.get("status") == "open"
        ] + [(which, i) for i in ms]
    out = [j for j in null_items("dev") if j[0] == "sky"]
    seen = set()
    for s in sets:
        for c in s:
            if c.get("status") == "closed" and c.get("kind") == "local":
                if c["id"] not in seen:
                    seen.add(c["id"])
                    out.append(("real", c["id"]))
    return out


def plant(scans, cuts, i, fn, drift, amp):
    """Add a tone to the on-star scans: amp noise units of the time average
    (the units of teeth.contrast), at fn at the start of scan i. With amp a
    dict {scan position: units}, a local line: added to each scan named, on
    the star or off it."""
    t0 = cuts[i]["tstart"]
    for s, c in zip(scans, cuts):
        if "error" in c:
            continue
        if isinstance(amp, dict):
            a = amp.get(s["pos"])
            if not a:
                continue
        elif s["role"] != "ON":
            continue
        else:
            a = amp
        data = c["data"]
        bp = np.clip(dd.bandpass(data.mean(axis=0), 257), 1e-30, None)
        flat = data / bp
        med = np.median(flat)
        mad = 1.4826 * np.median(np.abs(flat - med)) or 1.0
        foff = c["foff"] * 1e6
        f = fn + drift * (c["tstart"] - t0) * 86400.0 * 1e-6
        i0 = int(round((f - c["fch1"]) * 1e6 / foff))
        for r in range(data.shape[0]):
            k = i0 + int(round(drift * (r + 0.5) * c["tsamp"] / foff))
            if 0 <= k < data.shape[1]:
                data[r, k] += a * mad * bp[k]


def hosts(cut, f0, drift, step_hz, rng, most=HOSTS):
    """Up to `most` places of the comb in the event's own scan, 100 to 2,000 Hz
    from its line, whatever stands there (MHz)."""
    off, x = fc.profile(cut, f0, drift, np.inf)
    ch = abs(off[1] - off[0])
    j0 = np.flatnonzero(np.abs(off) <= 1.5 * ch)
    at = off[j0[x[j0].argmax()]]
    n = int(2000 / step_hz)
    out = []
    for m in range(-n, n + 1):
        p = at + m * step_hz
        if 100 <= abs(m * step_hz) <= 2000 and abs(p) <= np.abs(off).max() - 5 * ch:
            out.append(f0 + p * 1e-6)
    rng.shuffle(out)
    return out[:most]


def one(job):
    kind, cid = job
    try:
        b = json.loads((EV / cid / "evidence.json").read_text())
        seed = b["seed"]
        if not seed.get("recovered") or (kind == "sky" and not planted(b)):
            return []
        got = investigate._cached_cuts(b["case"], b)
        if got is None:
            return []
        scans, cuts, _ = got
        pos, f0, d = seed["seed_pos"], seed["freq_mhz"], seed["drift"]
        r = teeth.measure_cuts(scans, cuts, pos, f0, d)
        hidden = kind in ("open", "strong")
        out = [] if hidden else [("sky" if kind == "sky" else "event", cid, r)]
        if kind == "sky" or not r["step_hz"]:
            return out
        if len(teeth.sides(r, LOOSE)[1]) < teeth.OFF_MIN:
            return out
        rng = random.Random("d18" + cid)
        clean = [None if "error" in c else c["data"].copy() for c in cuts]
        i = next(n for n, s in enumerate(scans) if s["pos"] == pos)
        t0 = min(c["tstart"] for c in cuts if "error" not in c)

        def fresh():
            for c, x in zip(cuts, clean):
                if x is not None:
                    c["data"] = x.copy()

        most = HOSTS * (OPEN_TIMES if hidden else 1)
        for fn in hosts(cuts[i], f0, d, r["step_hz"], rng, most):
            bare = teeth.measure_cuts(scans, cuts, pos, fn, d)
            # the middle tooth of the event's own scan, about this place
            bright = next((s["teeth"] for s in bare["scans"] if s["pos"] == pos), None)
            if bright is None:
                continue
            if kind == "strong":
                # the middle tooth of each scan that holds a comb about here
                mid = {s["pos"]: s["teeth"] for s in bare["scans"] if s.get("teeth")}
                for k in STRONG:
                    local = {p_: (k - 1) * t for p_, t in mid.items()}
                    for rho in (0, *RHOS):
                        fresh()
                        plant(scans, cuts, i, fn, d, local)
                        if rho:
                            plant(scans, cuts, i, fn, d, rho * bright)
                        got = teeth.measure_cuts(scans, cuts, pos, fn, d)
                        name = f"x{k} tone x{rho:g}" if rho else f"x{k} tooth"
                        out.append((name, cid, got))
                fresh()
                continue
            out.append(("tooth", cid, bare))
            for rho in RHOS:
                fresh()
                plant(scans, cuts, i, fn, d, rho * bright)
                out.append(
                    (f"tone x{rho:g}", cid, teeth.measure_cuts(scans, cuts, pos, fn, d))
                )
            fresh()
            spec = {
                "f0_mhz": fn - d * (cuts[i]["tstart"] - t0) * 86400.0 * 1e-6,
                "drift": d,
                "snr": round(rng.uniform(15, 80), 1),
                "present_on": [1] * 6,
                "scint": [1.0] * 6,
            }
            investigate.apply_injection({"inject": spec}, scans, cuts)
            got = teeth.measure_cuts(scans, cuts, pos, fn, d)
            # as bright as the middle tooth or brighter, in the event's own scan?
            a, c = (
                next((s["line"] for s in x["scans"] if s["pos"] == pos), None)
                for x in (bare, got)
            )
            faint = a is None or c is None or c - a < bright
            out.append((f"tone S/N {'faint' if faint else 'bright'}", cid, got))
            fresh()
        return out
    except Exception as e:  # noqa: BLE001
        return [("error", cid, f"{type(e).__name__}: {e}"[:160])]


def rate(rows, kind, **g):
    recs = [r for k, _, r in rows if k == kind]
    return sum(teeth.decide(r, **g) for r in recs), len(recs)


def pick(rows):
    ok = []
    for g in GRID:
        got = {k: rate(rows, k, **g) for k in ASKED}
        if all(n and c <= WRONG_MAX * n for c, n in got.values()):
            ok.append((rate(rows, "tooth", **g)[0], -g["excess_max"], g["height"], g))
    return max(ok, key=lambda x: x[:3])[3] if ok else None


def table(rows, **g):
    kinds = ["event", "tooth"] + [f"tone x{r:g}" for r in RHOS]
    kinds += ["tone S/N faint", "tone S/N bright", "sky"]
    for k in STRONG:
        kinds += [f"x{k} tooth"] + [f"x{k} tone x{r:g}" for r in RHOS]
    for k in kinds:
        c, n = rate(rows, k, **g)
        if n:
            wins = len({cid for kk, cid, _ in rows if kk == k})
            print(f"  {k:16} closed {wilson(c, n)}  in {wins} windows or signals")


def main():
    which = sys.argv[1]
    jobs = items(which)
    with ProcessPoolExecutor(max_workers=4) as ex:
        rows = [r for part in ex.map(one, jobs, chunksize=4) for r in part]
    errs = [r for r in rows if r[0] == "error"]
    rows = [r for r in rows if r[0] != "error"]
    print(f"{len(jobs)} items, {len(rows)} records, {len(errs)} errors", errs[:3])
    (ROOT / "cases" / f"d18_{which}.json").write_text(json.dumps(rows))
    if which == "dev":
        g = pick(rows)
        print("picked:", g)
        for s in sorted({x["loose_max"] for x in GRID}):
            for e in sorted({x["excess_max"] for x in GRID}):
                h = (g or {"height": 0.3})["height"]
                gg = dict(height=h, excess_max=e, loose_max=s)
                cells = [rate(rows, k, **gg) for k in ("tooth", "tone x0.5", *ASKED)]
                print(
                    f"  height {h} loose {s} excess {e}: teeth {cells[0][0]}/{cells[0][1]}, x0.5 "
                    f"{cells[1][0]}/{cells[1][1]}, "
                    + ", ".join(f"{k} {c}/{n}" for k, (c, n) in zip(ASKED, cells[2:]))
                )
        if g:
            table(rows, **g)
    print("with the limits written in teeth.py:")
    table(rows)
    if which == "strong":
        print("with the ratio alone, as the rule was until 31 December 2026:")
        table(rows, surplus_max=None)


if __name__ == "__main__":
    main()
