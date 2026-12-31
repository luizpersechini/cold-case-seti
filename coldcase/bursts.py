"""Two-sample burst rule (D21): is the line a burst that fell on two time
samples side by side, in one scan only?

D4 closes a track whose power is in one time sample: it takes the strongest
sample out and asks whether anything is left above the control windows. A
burst shorter than one sample (about 18 s) still falls on two of them more
often than on one, and when it splits nearly evenly the half that stays keeps
the track above its controls, so D4 leaves the signal open. Counted on
31 December 2026 (docs/notebook.md), 82 of the 307 open signals have nine
tenths of their power in two samples side by side.

This rule asks, of the scan the line was found in:

  1. the track's S/N on the whole scan is at least SNR_MIN, and it stands
     above its control windows there;
  2. with every time sample set to its own noise level (as D8 does), at
     least SHARE_MIN of the power above noise along the track is in two
     samples side by side, and each of the two stands at UP or more: one
     sample alone is D4's case, not this one;
  3. with those two samples taken out, the track is no higher than its
     control windows measured the same way, and the middle one of the other
     samples along the levelled track is at REST_MAX or less: at noise;

and of the other scans of the cadence:

  4. all were read, and in none does the track stand above its control
     windows.

A closure says the line was there for two samples of one scan and at no
other time in half an hour: a burst, as D4 says of one sample. It does not
say what sent it. A line that is in another scan as well stays open, and so
does one whose cadence has a scan that was not read.

Tested on 31 December 2026 (docs/notebook.md, D21). Steady tones added in
memory at S/N 10 to 200, at 616 places of the scans the open signals were
found in, read as bursts in 0 places at every strength; tones on for two
samples are read as bursts in 9% of places at S/N 20, 46% at 50 and 75% at
200 (`planted`). Of 4,243 stored test signals, steady tones all, none meets
conditions 1 to 3 (`signals`).

Nothing is downloaded: cutouts come from the cache. Named cases get
cases/evidence/<id>/burst.json; the list of open signals writes nothing.

usage: python -m coldcase.bursts               every open signal, close nothing
       python -m coldcase.bursts ID...         measure, close nothing
       python -m coldcase.bursts apply ID...   close the named open cases
       python -m coldcase.bursts planted       steady and two-sample tones added in memory
       python -m coldcase.bursts signals       the stored test signals
"""

import json
import sys

import numpy as np

from . import dedoppler as dd
from .remote import ROOT

NAME = "burst.json"
RULE = "D21"
LABEL = "burst on two samples"
VERDICT = "not_a_tone"  # as D4: the site counts it with the bursts
SNR_MIN = 20.0
SHARE_MIN = 0.9
UP = 3.0  # noise units: each of the two samples stands at least this high
REST_MAX = 1.5  # noise units: the middle one of the other samples is at noise
SAMPLES_MIN = 8  # a scan with fewer time samples is not judged


def pair(profile):
    """The two samples side by side that hold most of the power above noise
    along a levelled track: (index of the first, their share), or None."""
    pos = np.clip(np.asarray(profile, dtype=float), 0, None)
    if len(pos) < 2 or pos.sum() <= 0:
        return None
    two = pos[:-1] + pos[1:]
    i = int(two.argmax())
    return i, float(two[i] / pos.sum())


def without_samples(data, idx):
    """A copy of the cutout in which the time samples `idx` hold the bandpass
    level of the others, so that they add nothing to any track."""
    out = np.array(data, dtype=np.float64)
    out[list(idx)] = dd.bandpass(np.delete(out, list(idx), axis=0).mean(axis=0))
    return out


def read_scan(cu, f_mhz, drift):
    """Conditions 1 to 3 measured on one cutout, for a line at f_mhz (start
    of the scan) with the given drift. None where the track cannot be
    measured."""
    from . import companions as co
    from . import investigate

    nt = cu["data"].shape[0]
    fo = cu["foff"] * 1e6
    k = (f_mhz - cu["fch1"]) / cu["foff"]
    tr, ctrl, ks, ctol, dtol, _ = investigate._track_and_controls(cu, k, 0.0, drift)
    if tr["snr"] is None or tr["chan"] is None or not len(ctrl):
        return None
    prof = co._profile(cu, int(round(tr["chan"])), tr["drift"])
    got = pair(prof)
    if got is None:
        return None
    i, share = got
    res = dd.track_multi(
        without_samples(cu["data"], (i, i + 1)),
        fo,
        cu["tsamp"],
        ks,
        drift,
        chan_tol=ctol,
        drift_tol=dtol,
    )
    left = [r["snr"] for r in res[1:] if r["in_cutout"]]
    if res[0]["snr"] is None or not left:
        return None
    return {
        "samples": int(nt),
        "tsamp_s": round(float(cu["tsamp"]), 3),
        "first_sample": i + 1,
        "share": round(share, 3),
        "levels": [round(float(prof[i]), 1), round(float(prof[i + 1]), 1)],
        "rest_median": round(float(np.median(np.delete(prof, [i, i + 1]))), 2),
        "full_snr": round(float(tr["snr"]), 2),
        "full_control_max_snr": round(float(ctrl.max()), 2),
        "snr_without": round(float(res[0]["snr"]), 2),
        "control_max_without": round(float(max(left)), 2),
    }


def others(rows, seed_pos):
    """Condition 4 from the stored rows of a cadence: how many other scans
    there are, how many were read, and those where the track stands above
    its control windows."""
    rest = [s for s in rows if s["pos"] != seed_pos]
    read = [s for s in rest if "error" not in s and s.get("track")]
    up = [s["pos"] for s in read if s.get("track_exceeds_all_controls")]
    return {"other_scans": len(rest), "others_read": len(read), "others_up": up}


def burst(rec):
    """Conditions 1 to 3 on a record of read_scan."""
    return bool(
        rec
        and rec["samples"] >= SAMPLES_MIN
        and rec["full_snr"] >= SNR_MIN
        and rec["full_snr"] > rec["full_control_max_snr"]
        and rec["share"] >= SHARE_MIN
        and min(rec["levels"]) >= UP
        and rec["snr_without"] <= rec["control_max_without"]
        and rec["rest_median"] <= REST_MAX
    )


def decide(rec):
    """Does a record meet rule D21?"""
    return bool(
        burst(rec)
        and rec.get("other_scans")
        and rec["others_read"] == rec["other_scans"]
        and not rec["others_up"]
    )


def closure(rec):
    """Text of rule D21 for a record that meets it, or None."""
    if not decide(rec):
        return None
    a = rec["first_sample"]
    return (
        f"D21: in the scan it was found in, {rec['share']:.0%} of the track's power "
        f"is in two time samples side by side (samples {a} and {a + 1} of "
        f"{rec['samples']}); without them the track is no higher than its control "
        f"windows (S/N {rec['full_snr']} on the whole scan, {rec['snr_without']} "
        f"without them, against {rec['control_max_without']}), and it is in none "
        f"of the other {rec['other_scans']} scans: a burst of "
        f"{2 * rec['tsamp_s']:.0f} seconds at most"
    )


def measure(bundle):
    """The record of a stored case, from the cache. None without a recovered
    seed, with a cutout no longer in the cache, or where the scan the line
    was found in cannot be measured."""
    from . import investigate

    seed = bundle.get("seed") or {}
    if not seed.get("recovered"):
        return None
    got = investigate._cached_cuts(bundle["case"], bundle)
    if got is None:
        return None
    rows = bundle["scans"]
    ref = next((i for i, s in enumerate(rows) if s["pos"] == seed["seed_pos"]), None)
    if ref is None or "error" in got[1][ref]:
        return None
    rec = read_scan(got[1][ref], seed["freq_mhz"], seed["drift"])
    if rec is None:
        return None
    rec = {"case": bundle["case"]["id"], **rec, **others(rows, seed["seed_pos"])}
    return {**rec, "closes": decide(rec)}


def _bundle(cid):
    path = ROOT / "cases" / "evidence" / cid / "evidence.json"
    return json.loads(path.read_text()) if path.exists() else None


def _work(cid):
    try:
        b = _bundle(cid)
        return cid, measure(b) if b else None
    except Exception as e:  # noqa: BLE001
        return cid, {"case": cid, "skip": f"{type(e).__name__}: {e}"[:120]}


def run(ids, workers=4):
    from concurrent.futures import ProcessPoolExecutor

    with ProcessPoolExecutor(workers) as ex:
        return dict(ex.map(_work, sorted(ids), chunksize=8))


def open_list(say=print):
    """Every open signal measured; the ones the rule would close are printed
    with the text of their closure. Nothing is written or closed."""
    from . import wander

    recs = run(wander.published(only_open=True))
    ok = [r for r in recs.values() if r and "skip" not in r]
    say(f"{len(recs)} open signals, {len(ok)} measured")
    shape = [r for r in ok if r["share"] >= SHARE_MIN and min(r["levels"]) >= UP]
    say(f"{len(shape)} with {SHARE_MIN:.0%} of the power in two samples side by side")
    say(f"{sum(burst(r) for r in ok)} of them meet conditions 1 to 3")
    close = [r for r in ok if r["closes"]]
    say(f"{len(close)} meet the rule:")
    for r in sorted(close, key=lambda r: r["case"]):
        say(f"  {r['case']}: {closure(r)}")
    return recs


def _places(cu, k, drift, n, rng, clear=150):
    """n start channels far from the line, with room for the track."""
    from . import companions as co

    nt, nf = cu["data"].shape
    sh = co._shifts(cu, drift, nt)
    lo, hi = 60 - int(sh.min()), nf - 60 - int(sh.max())
    ok = [x for x in range(lo, hi) if abs(x - k) > clear]
    return (rng.choice(ok, size=n, replace=False) if len(ok) >= n else []), sh


def planted(say=print, places=4, snrs=(10, 20, 30, 50, 200)):
    """Tones added in memory to the scans the open signals were found in, at
    places far from the line: steady ones, which the rule must not read as
    bursts, and ones that are on for two samples side by side, which it is
    there to read. Conditions 1 to 3 only: nothing is added to other scans."""
    from . import investigate, wander

    rng = np.random.default_rng(21)
    steady = {s: [0, 0] for s in (0, *snrs)}
    two = {s: [0, 0] for s in snrs}
    for cid in sorted(wander.published(only_open=True))[::2]:
        b = _bundle(cid)
        seed = (b or {}).get("seed") or {}
        got = investigate._cached_cuts(b["case"], b) if seed.get("recovered") else None
        if got is None:
            continue
        ref = next(i for i, s in enumerate(b["scans"]) if s["pos"] == seed["seed_pos"])
        cu = got[1][ref]
        if "error" in cu:
            continue
        data = np.array(cu["data"], dtype=np.float64)
        nt = data.shape[0]
        mad = 1.4826 * np.median(np.abs(data - np.median(data)))
        k = int(round((seed["freq_mhz"] - cu["fch1"]) / cu["foff"]))
        starts, sh = _places(cu, k, seed["drift"], places, rng)
        for k0 in starts:
            f0 = cu["fch1"] + k0 * cu["foff"]

            def read(amp):
                d2 = data.copy()
                d2[np.arange(nt), k0 + sh] += amp * mad
                return burst(read_scan({**cu, "data": d2}, f0, seed["drift"]))

            for s in steady:
                steady[s][0] += 1
                steady[s][1] += read(np.full(nt, s / np.sqrt(nt)))
            j = int(rng.integers(0, nt - 1))
            for s in two:
                amp = np.zeros(nt)
                amp[j : j + 2] = s * np.sqrt(nt) / 2
                two[s][0] += 1
                two[s][1] += read(amp)
    for s, (n, hit) in steady.items():
        what = f"a steady tone of S/N {s}" if s else "nothing added"
        say(f"{what}: read as a burst in {hit} of {n} places")
    for s, (n, hit) in two.items():
        say(f"a tone of S/N {s} on for two samples: read as a burst in {hit} of {n}")
    return {"steady": steady, "two": two}


def signals(say=print):
    """The stored test signals (cases with a tone added in memory) measured
    like any case. They are steady tones: the rule must close none."""
    ev = ROOT / "cases" / "evidence"
    ids = []
    for d in sorted(ev.iterdir()):
        if d.name.startswith("bx") or not (d / "evidence.json").exists():
            continue
        if '"inject"' in (d / "evidence.json").read_text()[:4000]:
            ids.append(d.name)
    recs = run(ids)
    ok = [r for r in recs.values() if r and "skip" not in r]
    say(f"{len(ids)} test signals, {len(ok)} measured")
    say(f"{sum(r['full_snr'] >= SNR_MIN for r in ok)} at S/N {SNR_MIN:g} or more")
    say(f"{sum(burst(r) for r in ok)} meet conditions 1 to 3")
    close = sorted(r["case"] for r in ok if r["closes"])
    say(f"{len(close)} meet the rule: {' '.join(close)}")
    return recs


def apply(ids, say=print):
    """Close the named open cases that the rule closes now. By hand, as D17
    to D20 are, until the blind search ends."""
    from . import gpscode

    return gpscode.apply(ids, say, rule=sys.modules[__name__])


def main():
    a = sys.argv[1:]
    if not a:
        return open_list()
    if a[0] == "apply":
        return apply(a[1:])
    if a[0] == "planted":
        return planted()
    if a[0] == "signals":
        return signals()
    for cid in a:
        b = _bundle(cid)
        rec = measure(b) if b else None
        if rec is None:
            print(
                cid, "not measured: no recovered seed, or a cutout is not in the cache"
            )
            continue
        (ROOT / "cases" / "evidence" / cid / NAME).write_text(json.dumps(rec, indent=1))
        print(cid, closure(rec) or f"open: {json.dumps(rec)}")


if __name__ == "__main__":
    main()
