"""A count: is an open signal a wide burst that was read as a drifting line?

The Parkes trial case pks45 (31 December 2026) was a band several kilohertz
wide, on for some tens of seconds, in which the survey's search had fitted a
fast-drifting line. D4 and D21 look at how a track's power is spread in
time; neither asks whether the moments that carry it are bright across the
whole window. This counts how many signals are like that. It is a count, not
a rule: it closes nothing and writes one file, cases/wide_bursts/count.json.

What is counted, written before anything was measured (2026-12-31), in the
scan the line was found in:

- The level of a time sample is the middle value of its channels, taken two
  ways: across the whole cutout, and within NEAR channels of the track with
  the GUARD channels next to it left out. A narrow line moves neither.
- A sample is "raised" when either level is RISE or more above the scan's
  own quiet level, which is the lower quartile of that level over the scan's
  samples (a burst can fill more than half of a scan).
- A signal "has a wide burst" when at least one sample is raised and at
  least REST_MIN samples are not.
- A signal "is a wide burst" when, besides, its track stands above its
  control windows on the whole scan and no longer does with the raised
  samples taken out (measured as D21 measures without its two samples).

Counted on three groups: the open signals; the signals closed by D1, which
are steady lines and should almost never be wide bursts; and the signals
closed by D4, which are bursts already, to see how many of those are wide.

Nothing is downloaded: cutouts come from the cache, and a signal whose
cutouts are no longer there is not measured.

usage: python tools/wide_bursts.py            the three groups
       python tools/wide_bursts.py planted    steady tones added in memory
       python tools/wide_bursts.py trial ID   a case of the Parkes trial
"""

import json
import os
import sys
import zlib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
TRIAL = len(sys.argv) > 1 and sys.argv[1] == "trial"
if TRIAL:  # the trial keeps its own cache; set before coldcase is imported
    os.environ["COLDCASE_DATA"] = str(ROOT / "data" / "parkes_trial")
sys.path.insert(0, str(ROOT))

RISE = 0.10  # a tenth above the quiet level; noise moves a level by about 1%
NEAR = 100  # channels to either side of the track
GUARD = 10
REST_MIN = 4
EVIDENCE = ROOT / "cases" / ("parkes_trial/cases/evidence" if TRIAL else "evidence")


def levels(data, path):
    """Per time sample, the middle value across the cutout and near the track."""
    nt, nf = data.shape
    wide = np.median(data, axis=1)
    near = np.empty(nt)
    for t in range(nt):
        a, b = max(0, path[t] - NEAR), min(nf, path[t] + NEAR + 1)
        keep = np.abs(np.arange(a, b) - path[t]) > GUARD
        near[t] = np.median(data[t, a:b][keep]) if keep.any() else np.nan
    return wide, near


def read_scan(cu, f_mhz, drift):
    from coldcase import bursts, investigate
    from coldcase import companions as co
    from coldcase import dedoppler as dd

    data = np.array(cu["data"], dtype=np.float64)
    nt, nf = data.shape
    fo = cu["foff"] * 1e6
    k = (f_mhz - cu["fch1"]) / cu["foff"]
    tr, ctrl, ks, ctol, dtol, _ = investigate._track_and_controls(cu, k, 0.0, drift)
    if tr["snr"] is None or tr["chan"] is None or not len(ctrl):
        return None
    path = np.clip(int(round(tr["chan"])) + co._shifts(cu, tr["drift"], nt), 0, nf - 1)
    wide, near = levels(data, path)
    rise_w = wide / np.percentile(wide, 25) - 1
    rise_n = near / np.nanpercentile(near, 25) - 1
    raised = np.flatnonzero((rise_w >= RISE) | (np.nan_to_num(rise_n) >= RISE))
    rec = {
        "samples": int(nt),
        "raised": [int(i) + 1 for i in raised],
        "max_rise_wide": round(float(rise_w.max()), 3),
        "max_rise_near": round(float(np.nanmax(rise_n)), 3),
        "full_snr": round(float(tr["snr"]), 2),
        "full_control_max_snr": round(float(ctrl.max()), 2),
    }
    rec["has"] = bool(len(raised)) and nt - len(raised) >= REST_MIN
    rec["is"] = False
    if rec["has"]:
        res = dd.track_multi(
            bursts.without_samples(data, raised),
            fo,
            cu["tsamp"],
            ks,
            drift,
            chan_tol=ctol,
            drift_tol=dtol,
        )
        left = [r["snr"] for r in res[1:] if r["in_cutout"]]
        if res[0]["snr"] is not None and left:
            rec["snr_without"] = round(float(res[0]["snr"]), 2)
            rec["control_max_without"] = round(float(max(left)), 2)
            rec["is"] = bool(
                rec["full_snr"] > rec["full_control_max_snr"]
                and rec["snr_without"] <= rec["control_max_without"]
            )
    return rec


def measure(cid):
    from coldcase import investigate

    path = EVIDENCE / cid / "evidence.json"
    if not path.exists():
        return None
    b = json.loads(path.read_text())
    seed = b.get("seed") or {}
    if not seed.get("recovered"):
        return None
    got = investigate._cached_cuts(b["case"], b)
    if got is None:
        return None
    ref = next(
        (i for i, s in enumerate(b["scans"]) if s["pos"] == seed["seed_pos"]), None
    )
    if ref is None or "error" in got[1][ref]:
        return None
    rec = read_scan(got[1][ref], seed["freq_mhz"], seed["drift"])
    return rec and {"case": cid, "drift": seed["drift"], **rec}


def _work(cid):
    try:
        return cid, measure(cid)
    except Exception as e:  # noqa: BLE001
        return cid, {"case": cid, "skip": f"{type(e).__name__}: {e}"[:120]}


STRENGTHS = (6, 10, 20, 30, 50, 100)


def _planted(cid):
    """Steady tones added in memory to the scan an open signal was found in,
    at four places far from the line: how many are read as a wide burst, for
    each strength. A steady tone is not a burst, so every one is an error."""
    from coldcase import bursts, investigate
    from coldcase import companions as co

    out = {s: [0, 0, 0] for s in STRENGTHS}
    try:
        b = json.loads((EVIDENCE / cid / "evidence.json").read_text())
        seed = b.get("seed") or {}
        got = investigate._cached_cuts(b["case"], b) if seed.get("recovered") else None
        if got is None:
            return out
        ref = next(i for i, x in enumerate(b["scans"]) if x["pos"] == seed["seed_pos"])
        cu = got[1][ref]
        if "error" in cu:
            return out
        data = np.array(cu["data"], dtype=np.float64)
        nt = data.shape[0]
        mad = 1.4826 * np.median(np.abs(data - np.median(data)))
        k = int(round((seed["freq_mhz"] - cu["fch1"]) / cu["foff"]))
        rng = np.random.default_rng(zlib.crc32(cid.encode()))
        starts, sh = bursts._places(cu, k, seed["drift"], 4, rng)
        for k0 in starts:
            f0 = cu["fch1"] + k0 * cu["foff"]
            for s in STRENGTHS:
                d2 = data.copy()
                d2[np.arange(nt), k0 + sh] += s / np.sqrt(nt) * mad
                rec = read_scan({**cu, "data": d2}, f0, seed["drift"])
                if rec is None or not rec["has"]:
                    continue  # only scans with raised samples can err
                out[s][0] += 1
                out[s][1] += rec["full_snr"] > rec["full_control_max_snr"]
                out[s][2] += rec["is"]
    except Exception as e:  # noqa: BLE001
        print(cid, type(e).__name__, e, flush=True)
    return out


def planted():
    ids = sorted(groups()["open"])
    tot = {s: [0, 0, 0] for s in STRENGTHS}
    with ProcessPoolExecutor(4) as ex:
        for got in ex.map(_planted, ids, chunksize=4):
            for s, v in got.items():
                tot[s] = [a + b for a, b in zip(tot[s], v)]
    for s, (n, up, bad) in tot.items():
        print(
            f"a steady tone of S/N {s}: in {n} places with raised samples, {up} stand "
            f"above their controls, {bad} are read as a wide burst",
            flush=True,
        )
    out = ROOT / "cases" / "wide_bursts"
    out.mkdir(parents=True, exist_ok=True)
    (out / "planted.json").write_text(json.dumps(tot, indent=1))


def groups():
    out = {"open": [], "closed by D1": [], "closed by D4": []}
    for name in ("ledger", "second", "third", "missed"):
        for c in json.loads((ROOT / "site_data" / f"{name}.json").read_text())["cases"]:
            if c["status"] != "closed":
                out["open"].append(c["id"])
            elif c.get("rule") in ("D1", "D4"):
                out[f"closed by {c['rule']}"].append(c["id"])
    return out


def main():
    if sys.argv[1:2] == ["planted"]:
        return planted()
    if TRIAL:
        for cid in sys.argv[2:]:
            print(cid, json.dumps(measure(cid)))
        return
    report = {}
    with ProcessPoolExecutor(4) as ex:
        for name, ids in groups().items():
            recs = dict(ex.map(_work, sorted(ids), chunksize=8))
            ok = [r for r in recs.values() if r and "skip" not in r]
            has = [r for r in ok if r["has"]]
            are = sorted(r["case"] for r in ok if r["is"])
            print(
                f"{name}: {len(ids)} signals, {len(ok)} measured, "
                f"{len(has)} have a wide burst, {len(are)} are one",
                flush=True,
            )
            print("   ", " ".join(are), flush=True)
            report[name] = {
                "signals": len(ids),
                "measured": len(ok),
                "have": len(has),
                "are": are,
                "skipped": sorted(k for k, r in recs.items() if r and "skip" in r),
                "records": ok,
            }
    out = ROOT / "cases" / "wide_bursts"
    out.mkdir(parents=True, exist_ok=True)
    (out / "count.json").write_text(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
