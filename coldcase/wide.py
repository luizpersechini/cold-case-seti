"""Wide-burst rule (D22): is the line a burst several kilohertz wide, in
which the survey's search fitted a drifting line?

A search for drifting lines adds the power along slanted paths. When the
whole window is bright for some seconds, every path through those seconds
adds up to something, and the steepest ones most: the hit table then lists
a fast-drifting "line" where the spectra show a band. D4 and D21 ask how a
track's power is spread in time; neither asks whether the samples that
carry it are bright across the window. Counted on 31 December 2026
(tools/wide_bursts.py): 119 of the 264 open signals lose
their track when the samples in which the window is bright are taken out.

The level of a time sample is the middle value of its channels, taken two
ways: across the whole cutout, and within NEAR channels of the track with
the GUARD channels next to it left out. A narrow line moves neither. A
sample is raised when either level is RISE or more above the scan's quiet
level, the lower quartile of that level over the scan's samples.

This rule asks, of the scan the line was found in:

  1. the track stands above its control windows on the whole scan;
  2. at least one sample is raised, at least REST_MIN are not, and in the
     most raised one the level is BIG or more above the quiet level: the
     window at least doubles;
  3. with the raised samples taken out, the track is no higher than its
     control windows measured the same way, and its S/N has fallen to FALL
     of what it was on the whole scan, or less;

and of the other scans of the cadence:

  4. all were read, and wherever the track stands MARGIN or more above its
     control windows it does so by raised samples as well: conditions 2 and
     3 hold there too. A scan where it stands that high without them keeps
     the signal open. A scan where it tops its control windows by less is
     counted as one in which the line was not seen.

The second half of condition 3 was added after the first run of the tests
(31 December 2026, night). Four stored test signals, steady tones, met the
rule as first written: their tone was as strong without the raised samples
as with them, and the rule read them as bursts only because their control
windows were stronger still. In the 78 test tones found in a scan whose
level doubles, the S/N without the raised samples is 0.86 to 8.5 times the
whole scan's; in the 83 open signals the first text would close, it is
0.02 to 0.95 times, below 0.6 in nine of ten. FALL is put between the two.

MARGIN was added to condition 4 on 1 January 2027, after the list of the
first run had been looked at. As first written, any other scan in which the
track was higher than all its control windows kept the signal open, by
however little. A track with nothing in it is the highest of itself and its
46 or so control windows in about one scan in 47, so with five other scans
one signal in ten is kept by chance alone. Of the 20 the first text kept,
18 stood 0.0 to 0.7 above their best control, and ten of those shared their
scan with a line the rule would close. MARGIN is not fitted to the 20: it
is the 1.5 that D1 asks of a line seen off the star (triage.OFF_MARGIN) and
that the site asks of a line present in a scan (site.PRESENT_MARGIN).

A closure says the line was made of moments when the whole window was
bright, or the 2 * NEAR channels around the track where only that level
doubles (its text says which, since 1 January 2027), in every scan it was
seen in: a wide burst, not a tone. It does not
say what sent it. A tone that is also there in the quiet samples of any
scan, MARGIN or more above its control windows, stays open, and so does one
whose cadence has a scan that was not read.

Nothing is downloaded: cutouts come from the cache. Named cases get
cases/evidence/<id>/wide.json; the list of open signals writes nothing.

usage: python -m coldcase.wide               every open signal, close nothing
       python -m coldcase.wide ID...         measure, close nothing
       python -m coldcase.wide apply ID...   close the named open cases
       python -m coldcase.wide planted       tones added in memory
       python -m coldcase.wide signals       the stored test signals
"""

import json
import sys
import zlib
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from . import dedoppler as dd
from .remote import ROOT

NAME = "wide.json"
RULE = "D22"
LABEL = "wide burst"
VERDICT = "not_a_tone"  # as D4 and D21: the site counts it with the bursts
RISE = 0.10  # a tenth above the quiet level marks a sample; noise moves it 1%
BIG = 1.0  # the most raised sample: the level at least doubles
NEAR = 100  # channels to either side of the track
GUARD = 10
REST_MIN = 4  # samples that are not raised
FALL = 0.75  # the track without the raised samples, as a share of the whole
MARGIN = 1.5  # S/N over the best control for a line to count as seen in another scan
DRIFT_SAME = 0.1  # Hz/s: a test signal's track is its own tone within this
STRENGTHS = (6, 10, 20, 30, 50, 100)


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


def read_scan(cu, f_mhz, drift, dt=0.0):
    """Conditions 1 to 3 measured on one cutout, for a line predicted at
    f_mhz at the start of that scan, dt seconds from the scan it was found
    in. None where the track cannot be measured."""
    from . import bursts, investigate
    from . import companions as co

    data = np.array(cu["data"], dtype=np.float64)
    nt, nf = data.shape
    fo = cu["foff"] * 1e6
    k = (f_mhz - cu["fch1"]) / cu["foff"]
    tr, ctrl, ks, ctol, dtol, _ = investigate._track_and_controls(cu, k, dt, drift)
    if tr["snr"] is None or tr["chan"] is None or not len(ctrl):
        return None
    path = np.clip(int(round(tr["chan"])) + co._shifts(cu, tr["drift"], nt), 0, nf - 1)
    wide, near = levels(data, path)
    rise_w = wide / np.percentile(wide, 25) - 1
    rise_n = np.nan_to_num(near / np.nanpercentile(near, 25) - 1)
    raised = np.flatnonzero((rise_w >= RISE) | (rise_n >= RISE))
    rec = {
        "samples": int(nt),
        "tsamp_s": round(float(cu["tsamp"]), 3),
        "raised": [int(i) + 1 for i in raised],
        "max_rise": round(float(max(rise_w.max(), rise_n.max())), 3),
        "rise_window": round(float(rise_w.max()), 3),
        "rise_near": round(float(rise_n.max()), 3),
        "near_hz": int(round(2 * NEAR * abs(fo))),
        "full_snr": round(float(tr["snr"]), 2),
        "full_control_max_snr": round(float(ctrl.max()), 2),
        "snr_without": None,
        "control_max_without": None,
    }
    if len(raised) and nt - len(raised) >= REST_MIN:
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
    return rec


def up(rec):
    """Condition 1: the track stands above its control windows."""
    return bool(rec and rec["full_snr"] > rec["full_control_max_snr"])


def by_raised(rec):
    """Conditions 2 and 3 on a record of read_scan."""
    return bool(
        rec
        and rec["raised"]
        and rec["samples"] - len(rec["raised"]) >= REST_MIN
        and rec["max_rise"] >= BIG
        and rec["snr_without"] is not None
        and rec["snr_without"] <= rec["control_max_without"]
        and rec["snr_without"] <= FALL * rec["full_snr"]
    )


def wide(rec):
    """Conditions 1 to 3 on a record of read_scan."""
    return up(rec) and by_raised(rec)


def decide(rec):
    """Does a record meet rule D22?"""
    return bool(
        wide(rec)
        and rec.get("other_scans")
        and rec["others_read"] == rec["other_scans"]
        and not rec["others_up"]
    )


def closure(rec):
    """Text of rule D22 for a record that meets it, or None."""
    if not decide(rec):
        return None
    n = len(rec["raised"])
    also = (
        f"; in {len(rec['others_wide'])} other scan(s) the track stands by raised "
        f"samples as well, and in the rest it is not {MARGIN} above its control windows"
        if rec["others_wide"]
        else f", and in none of the other {rec['other_scans']} scans is it {MARGIN} "
        f"above its control windows"
    )
    if rec["rise_window"] >= BIG:
        what = (
            f"the whole window is bright in {n} of {rec['samples']} time samples "
            f"(its level rises {rec['rise_window']:.1f} times over the quiet samples)"
        )
    else:  # only the level near the track doubles: say so, and how wide that is
        what = (
            f"the {rec['near_hz']} Hz around the track are bright in {n} of "
            f"{rec['samples']} time samples (their level rises {rec['rise_near']:.1f} "
            f"times over the quiet samples, the whole window's {rec['rise_window']:.1f} "
            f"times)"
        )
    return (
        f"D22: in the scan it was found in, {what}; "
        f"without them the track is no higher than its "
        f"control windows (S/N {rec['full_snr']} on the whole scan, "
        f"{rec['snr_without']} without them, against {rec['control_max_without']})"
        f"{also}: a wide burst, not a tone"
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
    rows, cuts = bundle["scans"], got[1]
    ref = next((i for i, s in enumerate(rows) if s["pos"] == seed["seed_pos"]), None)
    if ref is None or "error" in cuts[ref]:
        return None
    rec = read_scan(cuts[ref], seed["freq_mhz"], seed["drift"])
    if rec is None:
        return None
    rest = [i for i in range(len(rows)) if i != ref]
    read, stand, by, faint = 0, [], [], []
    for i in rest:
        s = rows[i]
        if "error" in s or "error" in cuts[i] or not s.get("track"):
            continue
        read += 1
        if not s.get("track_exceeds_all_controls"):
            continue
        other = read_scan(cuts[i], s["predicted_freq_mhz"], seed["drift"], s["dt_s"])
        if other:
            over = other["full_snr"] - other["full_control_max_snr"]
        else:  # not measured again: the stored reading decides
            over = s["track"]["snr"] - s["control_windows"]["max_snr"]
        if over < MARGIN:
            faint.append([s["pos"], round(float(over), 2)])
        else:
            (by if by_raised(other) else stand).append(s["pos"])
    rec = {
        "case": bundle["case"]["id"],
        "drift": seed["drift"],
        **rec,
        "other_scans": len(rest),
        "others_read": read,
        "others_wide": by,
        "others_up": stand,
        "others_under_margin": faint,
    }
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
    with ProcessPoolExecutor(workers) as ex:
        return dict(ex.map(_work, sorted(ids), chunksize=8))


def open_list(say=print):
    """Every open signal measured; the ones the rule would close are printed
    with the text of their closure. Nothing is written or closed."""
    from . import wander

    recs = run(wander.published(only_open=True))
    ok = [r for r in recs.values() if r and "skip" not in r]
    say(f"{len(recs)} open signals, {len(ok)} measured")
    say(
        f"{sum(bool(r['raised']) for r in ok)} have a raised sample in the scan they were found in"
    )
    say(f"{sum(wide(r) for r in ok)} meet conditions 1 to 3")
    kept = [r for r in ok if wide(r) and not r["closes"]]
    say(f"{len(kept)} of those stay open by condition 4:")
    for r in sorted(kept, key=lambda r: r["case"]):
        why = (
            f"the track stands {MARGIN} or more above its controls without raised "
            f"samples in scan(s) {r['others_up']}"
            if r["others_up"]
            else f"{r['other_scans'] - r['others_read']} scan(s) not read"
        )
        say(f"  {r['case']}: {why}")
    close = [r for r in ok if r["closes"]]
    say(f"{len(close)} meet the rule:")
    for r in sorted(close, key=lambda r: r["case"]):
        say(f"  {r['case']}: {closure(r)}")
    return recs


def _planted(cid):
    """Tones added in memory to the scan an open signal was found in, at four
    places far from the line: steady ones, and ones that are on only in the
    scan's raised samples. For each strength: places, tracks that stand
    above their controls, tracks that meet conditions 1 to 3."""
    from . import bursts, investigate

    steady = {s: [0, 0, 0] for s in STRENGTHS}
    bright = {s: [0, 0, 0] for s in STRENGTHS}
    b = _bundle(cid)
    seed = (b or {}).get("seed") or {}
    got = investigate._cached_cuts(b["case"], b) if seed.get("recovered") else None
    if got is None:
        return steady, bright
    ref = next(i for i, x in enumerate(b["scans"]) if x["pos"] == seed["seed_pos"])
    cu = got[1][ref]
    if "error" in cu:
        return steady, bright
    data = np.array(cu["data"], dtype=np.float64)
    nt = data.shape[0]
    mad = 1.4826 * np.median(np.abs(data - np.median(data)))
    k = int(round((seed["freq_mhz"] - cu["fch1"]) / cu["foff"]))
    rng = np.random.default_rng(zlib.crc32(cid.encode()))
    starts, sh = bursts._places(cu, k, seed["drift"], 4, rng)
    for k0 in starts:
        f0 = cu["fch1"] + k0 * cu["foff"]

        def read(amp, tally):
            d2 = data.copy()
            d2[np.arange(nt), k0 + sh] += amp * mad
            rec = read_scan({**cu, "data": d2}, f0, seed["drift"])
            if rec is None:
                return None
            tally[0] += 1
            tally[1] += up(rec)
            tally[2] += wide(rec)
            return rec

        first = read(np.full(nt, STRENGTHS[0] / np.sqrt(nt)), steady[STRENGTHS[0]])
        for s in STRENGTHS[1:]:
            read(np.full(nt, s / np.sqrt(nt)), steady[s])
        on = [i - 1 for i in (first or {}).get("raised", [])]
        if not on or nt - len(on) < REST_MIN or first["max_rise"] < BIG:
            continue  # no bright moments here for a tone to be on in
        for s in STRENGTHS:
            amp = np.zeros(nt)
            amp[on] = s * np.sqrt(nt) / len(on)
            read(amp, bright[s])
    return steady, bright


def planted(say=print):
    """Steady tones, which the rule must not read as wide bursts, and tones
    that are on only while the window is bright, which it is there to read.
    Conditions 1 to 3 only: nothing is added to other scans."""
    from . import wander

    steady = {s: [0, 0, 0] for s in STRENGTHS}
    bright = {s: [0, 0, 0] for s in STRENGTHS}
    with ProcessPoolExecutor(4) as ex:
        for a, b in ex.map(
            _planted, sorted(wander.published(only_open=True)), chunksize=4
        ):
            for s in STRENGTHS:
                steady[s] = [x + y for x, y in zip(steady[s], a[s])]
                bright[s] = [x + y for x, y in zip(bright[s], b[s])]
    for s, (n, stand, hit) in steady.items():
        say(
            f"a steady tone of S/N {s}: {n} places, {stand} stand above their controls, {hit} read as a wide burst"
        )
    for s, (n, stand, hit) in bright.items():
        say(
            f"a tone of S/N {s} on only while the window is bright: {n} places, {stand} stand above their controls, {hit} read as a wide burst"
        )
    return {"steady": steady, "bright": bright}


def signals(say=print):
    """The stored test signals (cases with a tone added in memory) measured
    like any case. Where the track that was found has the drift of the tone
    that was added (within DRIFT_SAME), it is that tone, a steady one: the
    rule must close none of those. Where it has another drift, the track is
    something of the real spectra the tone was added to, and is counted
    apart."""
    ev = ROOT / "cases" / "evidence"
    ids, added = [], {}
    for d in sorted(ev.iterdir()):
        if d.name.startswith("bx") or not (d / "evidence.json").exists():
            continue
        if '"inject"' in (d / "evidence.json").read_text()[:4000]:
            ids.append(d.name)
    recs = run(ids)
    ok = [r for r in recs.values() if r and "skip" not in r]
    for r in ok:
        inj = _bundle(r["case"])["case"].get("inject") or {}
        added[r["case"]] = inj.get("drift")
    tone = [
        r
        for r in ok
        if added[r["case"]] is not None and abs(r["drift"] - added[r["case"]]) <= DRIFT_SAME
    ]
    rest = [r for r in ok if r not in tone]
    say(f"{len(ids)} test signals, {len(ok)} measured")
    for name, part in (("the track is the added tone", tone), ("the track is something else", rest)):
        close = sorted(r["case"] for r in part if r["closes"])
        say(
            f"{name}: {len(part)}; {sum(bool(r['raised']) for r in part)} have a raised "
            f"sample in the scan they were found in, {sum(wide(r) for r in part)} meet "
            f"conditions 1 to 3, {len(close)} meet the rule: {' '.join(close)}"
        )
    return recs


def apply(ids, say=print):
    """Close the named open cases that the rule closes now. By hand, as D17
    to D21 are, until the blind search ends."""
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
