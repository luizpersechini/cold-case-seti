"""Comb-tooth rule (D18): is the line one ordinary tooth of a regular comb of
evenly spaced lines, on the star and off it?

The fine-comb rule (D14) asks how few places on the comb are as bright as the
line's. A comb closer than about 140 Hz has too few places for that: at 100 Hz
one channel is already 2.8% of them, so D14 cannot decide (s3r112, s3r143, and
the four closures of D7 that rested on such combs). This rule asks something
that does not depend on the step:

  1. the scan the line was found in holds a comb (finecomb's step and height),
     and so do the other on-star scans and at least OFF_MIN off-star scans,
     with teeth bright enough to measure (FLOOR);
  2. the line's place is on the comb: within one channel of the phase the
     other teeth give, and at least TOOTH_MIN times as bright as they are;
  3. beside the other teeth of its scan, the line stands out in no on-star
     scan more than EXCESS_MAX times what stands at the predicted place off
     the star; and the same of the line's own tooth, followed from scan to
     scan along the comb's own drift (see below);
  4. the comb is regular: asked the same of the other places of the comb, in
     the scan the line was found in, at most LOOSE_MAX of at least KIN_MIN
     come out under EXCESS_MAX / 2.

A signal from the star adds to the on-star scans only, so it raises the
on-star side of 3. Number 4 is what makes that safe. In many real combs a
tooth changes several times in brightness from one scan to the next, and
there a tone as bright as a tooth is within what teeth do by themselves. A
tone as bright as the middle tooth about doubles the on-star side, so it
passes 3 only at a place where the comb by itself would give half the limit:
4 closes nothing where the comb has such places.

A tone much fainter than the teeth cannot be told from the tooth it sits on
by this or any other check of these six scans. Planted on real combs of open
signals (tools/d18_rule.py open), no tone of half a middle tooth or more was
closed (0 of 320 each at a half, one, two and four teeth) and 2 of 320 at a
quarter. A closure says the line found is a tooth like the others; it does
not say nothing fainter hides under it.

That limit is counted in middle teeth, and a ratio alone does not keep it on
a tooth brighter than the rest: on a tooth five times the middle one, 1.15
times leaves room for three quarters of a middle tooth (refute-40, 31
December 2026: s3r102, a tooth 4.8 to 5.3 times the others; on made-up combs
the rule closed a star-only tone of half a middle tooth on such a tooth six
times of six). So 3 is asked of the difference too: the line may stand out on
the star by at most SURPLUS_MAX of a middle tooth more than off it, at the
predicted place and along the tooth. SURPLUS_MAX is what the ratio allows a
tooth as bright as the middle one, EXCESS_MAX - 1; it was not fitted, the
closures' own numbers were already known when it was written.

The comb does not have to move as the line was listed to. Where it does not,
the place the line's drift predicts in another scan is off the tooth, and 3
asked there alone compares a gap with gaps (refute-42 and refute-43, 30
December 2026: s3r143, s3r205). So each scan's comb is fitted by itself, its
drift within DRIFT_MAX of the line's and its phase, and the line's own tooth is followed
from the scan it was found in: the tooth nearest where the last scan's tooth
would be, if that is nearer than FOLLOW of a step. Both must hold, the
predicted place and the tooth: a tone of the star that keeps its own drift
shows at the first, one that sits on the tooth at the second. A scan where
the tooth cannot be followed gives no number, and without one in every
on-star scan and OFF_MIN off-star scans the rule closes nothing. So it closes
nothing either where a brighter comb of the same step stands beside the
line's own: the fit takes the brighter, which does not pass through the line
(s3r025 and s3p032, closed by D14, 30 December 2026).

The limits were fixed by tools/d18_rule.py dev on the events closed as local,
before the rule read an open signal (docs/notebook.md, D18).
Writes cases/evidence/<id>/teeth.json. Reads the cutout cache only.

usage: python -m coldcase.teeth ID...          measure, close nothing
       python -m coldcase.teeth apply ID...    close the named open cases
       python -m coldcase.teeth reword ID...   word again the reasons of its closures
"""

import json
import sys

import numpy as np

from . import dedoppler as dd
from . import finecomb as fc
from .remote import ROOT

NAME = "teeth.json"
OFF_MIN = 2  # off-star scans that must hold the comb
FLOOR = 1.5  # noise units: fainter teeth than this are no comb to compare with
KIN_MIN = 8  # other places of the comb needed to say it is regular
# fixed by tools/d18_rule.py dev
HEIGHT, EXCESS_MAX, LOOSE_MAX, TOOTH_MIN = 0.4, 1.15, 0.05, 0.5
# middle teeth: the most the line may stand out on the star beyond what it
# does off it. Not fitted: what EXCESS_MAX allows an ordinary tooth
SURPLUS_MAX = round(EXCESS_MAX - 1, 2)
DRIFT_MAX = 0.2  # Hz/s: how far from the line's drift the comb's own is looked for
FOLLOW = 0.25  # of a step: a tooth farther than this from where it should be is lost


def _sum3(x):
    """Each channel with its two neighbours: a line between two channels, or
    smeared by its drift, keeps its whole brightness."""
    return np.convolve(x, np.ones(3), "same")


def contrast(off, x, place, step_hz, slack):
    """The brightest value within slack channels of place (Hz) beside the
    middle tooth of the comb it would belong to: (line, teeth, line / teeth),
    in noise units of the time average, each summed over three channels. None
    with too few other teeth."""
    ch = abs(off[1] - off[0])
    x3 = _sum3(x)
    near = np.flatnonzero(np.abs(off - place) <= (slack + 0.5) * ch)
    if not len(near):
        return None
    j = near[x[near].argmax()]
    n = int(2 * fc.W_HZ / step_hz) + 1
    kin = []
    for i in range(-n, n + 1):
        w = np.flatnonzero(np.abs(off - off[j] - i * step_hz) <= 2.5 * ch)
        if i and len(w) == 5:
            kin.append(x3[w[x[w].argmax()]])
    if len(kin) < fc.TEETH_MIN:
        return None
    teeth = max(float(np.median(kin)), FLOOR)
    return round(float(x3[j]), 3), round(teeth, 3), round(float(x3[j]) / teeth, 3)


def comb_fit(cut, f_mhz, step_hz, near=0.0):
    """(drift Hz/s, phase Hz) of the comb about f_mhz in one cutout: the
    drift, within DRIFT_MAX of near (the line's), at which the spectrum folded
    at step_hz is sharpest, and the offset from f_mhz modulo the step of its
    brightest fold. None where the window does not fit."""
    flat = dd.flatten(cut["data"])
    med = np.median(flat)
    mad = 1.4826 * np.median(np.abs(flat - med)) or 1.0
    foff = cut["foff"] * 1e6
    ch = abs(foff)
    rows = flat.shape[0]
    i0 = int(round((f_mhz - cut["fch1"]) * 1e6 / foff))
    w = int(fc.W_HZ / ch)
    pad = int((abs(near) + DRIFT_MAX) * rows * cut["tsamp"] / ch) + 2
    a, b = i0 - w - pad, i0 + w + pad + 1
    if a < 0 or b > flat.shape[1]:
        return None
    # clipped, so that one bright tooth is not the comb
    z = np.clip((flat[:, a:b] - med) / mad, -2.0, fc.CLIP)
    off = (np.arange(a, b) - i0) * foff
    keep = slice(pad, len(off) - pad)
    nb = max(fc.LAG_MIN, int(round(step_hz / ch)))
    fold = np.floor((off[keep] % step_hz) / step_hz * nb).astype(int) % nb
    count = np.maximum(np.bincount(fold, minlength=nb), 1)
    half = 0.5 * dd.drift_step(ch, cut["tsamp"], rows)
    best = None
    n = int(DRIFT_MAX / half)
    for d in near + np.arange(-n, n + 1) * half:
        x = np.zeros(z.shape[1])
        for i in range(rows):
            x += np.roll(z[i], -int(round(d * (i + 0.5) * cut["tsamp"] / foff)))
        m = np.bincount(fold, weights=x[keep] / rows, minlength=nb) / count
        # the sharpest fold is the one that varies most from place to place
        # (its brightest place alone can be one odd drift's doing: s3r143,
        # last scan); equal drifts are settled by the one nearer the line's
        h = round(float(m.std()), 3)
        if best is None or (h, -abs(d - near)) > (best[0], -abs(best[1] - near)):
            best = (h, float(d), (int(m.argmax()) + 0.5) * step_hz / nb)
    return best[1], best[2]


def _tooth(phase, step_hz, at):
    """The place of the comb nearest to at (Hz)."""
    return phase + step_hz * np.round((at - phase) / step_hz)


def follow(scans, cuts, seed_pos, f0_mhz, drift, step_hz, at, usable):
    """The line's own tooth in each scan of `usable` (positions), followed
    from the scan it was found in: {pos: (comb drift, profile along it, the
    tooth's offset from the predicted place at the start of the scan)}."""
    i = next(n for n, s in enumerate(scans) if s["pos"] == seed_pos)
    t0 = cuts[i]["tstart"]
    fits = {}
    for n, (s, c) in enumerate(zip(scans, cuts)):
        if s["pos"] not in usable or "error" in c:
            continue
        dt = (c["tstart"] - t0) * 86400.0
        fp = f0_mhz + drift * dt * 1e-6
        got = comb_fit(c, fp, step_hz, drift)
        if got is None:
            continue
        half_scan = 0.5 * c["tsamp"] * c["data"].shape[0]
        fits[n] = dict(dt=dt, fp=fp, d=got[0], phase=got[1], half=half_scan)
    if i not in fits:
        return {}
    a = fits[i]
    ch = abs(cuts[i]["foff"]) * 1e6
    # in its own scan the tooth is where the line is, mid-scan
    shift = (a["d"] - drift) * a["half"]
    a["own"] = _tooth(a["phase"], step_hz, at - shift)
    if abs(a["own"] + shift - at) > 1.5 * ch:
        return {}
    for order in (range(i + 1, len(scans)), range(i - 1, -1, -1)):
        prev = i
        for n in order:
            if n not in fits:
                continue
            a, b = fits[prev], fits[n]
            # where the last tooth would be at the start of this scan (Hz)
            hz = (
                a["fp"] * 1e6 + a["own"] + 0.5 * (a["d"] + b["d"]) * (b["dt"] - a["dt"])
            )
            want = hz - b["fp"] * 1e6
            b["own"] = _tooth(b["phase"], step_hz, want)
            if abs(b["own"] - want) > FOLLOW * step_hz:
                del b["own"]
                break
            prev = n
    out = {}
    for n, f in fits.items():
        if "own" not in f:
            continue
        p = fc.profile(cuts[n], f["fp"], f["d"], np.inf)
        if p is not None:
            out[scans[n]["pos"]] = (f["d"], p, f["own"], (f["d"] - drift) * f["half"])
    return out


def measure_cuts(scans, cuts, seed_pos, f0_mhz, drift):
    """The record of a line at f0_mhz (start of scan seed_pos) and drift.
    `kin` holds, for each other place of the comb, its contrast in the scans
    of `scans`, in their order (None where it could not be measured)."""
    base = fc.measure_cuts(scans, cuts, seed_pos, f0_mhz, drift)
    out = {"seed_pos": seed_pos, "step_hz": base["step_hz"], "scans": [], "kin": {}}
    step = base["step_hz"]
    if not step:
        return out
    i = next(n for n, s in enumerate(scans) if s["pos"] == seed_pos)
    t0 = cuts[i]["tstart"]
    height = {s["pos"]: s["height"] for s in base["scans"]}
    height[seed_pos] = base["height"]
    ch0 = abs(cuts[i]["foff"]) * 1e6
    out.update(share=base["share"], phases=max(fc.LAG_MIN, int(round(step / ch0))))
    # the line's own place in its scan, and the other places of the comb
    off, x = fc.profile(cuts[i], f0_mhz, drift, np.inf)
    near = np.flatnonzero(np.abs(off) <= 1.5 * ch0)
    at = float(off[near[x[near].argmax()]])
    edge = np.abs(off).max() - 5 * ch0
    n = int(fc.W_HZ / step) + 1
    ms = [m for m in range(-n, n + 1) if m and abs(at + m * step) <= edge]
    kin = {m: [] for m in ms}
    for s, c in zip(scans, cuts):
        if "error" in c or s["pos"] not in height:
            continue
        dt = (c["tstart"] - t0) * 86400.0
        p = fc.profile(c, f0_mhz + drift * dt * 1e-6, drift, np.inf)
        if p is None:
            continue
        ch = abs(c["foff"]) * 1e6
        # the drift is known to half a search step
        err = 0.5 * dd.drift_step(ch, c["tsamp"], c["data"].shape[0]) * abs(dt)
        slack = 1 + int(np.ceil(err / ch))
        got = contrast(*p, at, step, slack)
        if got is None:
            continue
        out["scans"].append(
            {
                "pos": s["pos"],
                "role": s["role"],
                "height": height[s["pos"]],
                "line": got[0],
                "teeth": got[1],
                "contrast": got[2],
            }
        )
        for m in ms:
            g = contrast(*p, at + m * step, step, slack)
            kin[m].append(None if g is None else g[2])
    out["kin"] = {str(m): v for m, v in kin.items()}
    # the line's own tooth, along the comb's own drift
    own = follow(
        scans, cuts, seed_pos, f0_mhz, drift, step, at, {s["pos"] for s in out["scans"]}
    )
    for s in out["scans"]:
        if s["pos"] not in own:
            continue
        d, p, place, shift = own[s["pos"]]
        got = contrast(*p, place, step, 1)
        s["comb_drift"] = round(d, 4)
        # where the tooth is from the predicted place, in the middle of the scan
        s["own_at"] = round(float(place + shift), 1)
        if got is not None:
            s["own_line"], s["own_teeth"], s["own"] = got
    return out


def sides(rec, height=HEIGHT):
    """(on-star scans, off-star scans that hold the comb) of a record."""
    on = [s for s in rec["scans"] if s["role"] == "ON"]
    off = [
        s
        for s in rec["scans"]
        if s["role"] == "OFF" and s["height"] >= height and s["teeth"] > FLOOR
    ]
    return on, off


def excess(rec, height=HEIGHT):
    """How much more the line stands out from the teeth on the star than off
    it: its largest contrast in an on-star scan over the middle one of the
    off-star scans that hold the comb. None without both."""
    on, off = sides(rec, height)
    if not on or not off:
        return None
    b = float(np.median([s["contrast"] for s in off]))
    return max(s["contrast"] for s in on) / max(b, 1e-3)


def surplus(rec, height=HEIGHT):
    """As excess, the difference and not the ratio: middle teeth by which the
    line stands out more on the star than off it. None without both."""
    on, off = sides(rec, height)
    if not on or not off:
        return None
    return max(s["contrast"] for s in on) - float(
        np.median([s["contrast"] for s in off])
    )


def own_sides(rec, height=HEIGHT, off_min=OFF_MIN):
    """(the tooth's contrasts on the star, off it), followed along the comb,
    or None where it could not be followed in every on-star scan and in
    off_min off-star scans that hold the comb."""
    on = sides(rec, height)[0]
    if not on or any(s.get("own") is None for s in on):
        return None
    off = [
        s["own"]
        for s in rec["scans"]
        if s["role"] == "OFF"
        and s["height"] >= height
        and s.get("own") is not None
        and s["own_teeth"] > FLOOR
    ]
    if len(off) < off_min:
        return None
    return [s["own"] for s in on], off


def own_excess(rec, height=HEIGHT, off_min=OFF_MIN):
    """As excess, for the line's own tooth followed from scan to scan."""
    got = own_sides(rec, height, off_min)
    if got is None:
        return None
    return max(got[0]) / max(float(np.median(got[1])), 1e-3)


def own_surplus(rec, height=HEIGHT, off_min=OFF_MIN):
    """As surplus, for the line's own tooth followed from scan to scan."""
    got = own_sides(rec, height, off_min)
    if got is None:
        return None
    return max(got[0]) - float(np.median(got[1]))


def loose(rec, height=HEIGHT, excess_max=EXCESS_MAX):
    """(share of the other places of the comb where the scan the line was
    found in gives less than half the limit, by itself; how many places)."""
    idx = {s["pos"]: n for n, s in enumerate(rec["scans"])}
    if rec["seed_pos"] not in idx:
        return None, 0
    seed = idx[rec["seed_pos"]]
    offs = [idx[s["pos"]] for s in sides(rec, height)[1]]
    low = n = 0
    for v in rec.get("kin", {}).values():
        if v[seed] is None or any(v[j] is None for j in offs) or not offs:
            continue
        n += 1
        low += (
            v[seed] / max(float(np.median([v[j] for j in offs])), 1e-3)
            <= excess_max / 2
        )
    return (low / n if n else None), n


def decide(
    rec,
    height=HEIGHT,
    excess_max=EXCESS_MAX,
    loose_max=LOOSE_MAX,
    tooth=TOOTH_MIN,
    off_min=OFF_MIN,
    surplus_max=SURPLUS_MAX,
):
    """Does the record meet the rule? surplus_max=None asks the ratio only,
    as the rule did until 31 December 2026."""
    if not rec or not rec.get("step_hz"):
        return False
    on, off = sides(rec, height)
    seed = next((s for s in on if s["pos"] == rec["seed_pos"]), None)
    if seed is None or len(on) < 3 or len(off) < off_min:
        return False
    if any(s["height"] < height for s in on):
        return False
    # on the comb: one of the three phases about the brightest, and a tooth
    if rec["share"] * rec["phases"] > 3.5 or seed["contrast"] < tooth:
        return False
    if excess(rec, height) > excess_max:
        return False
    own = own_excess(rec, height, off_min)
    if own is None or own > excess_max:
        return False
    if surplus_max is not None and (
        surplus(rec, height) > surplus_max
        or own_surplus(rec, height, off_min) > surplus_max
    ):
        return False
    share, n = loose(rec, height, excess_max)
    return n >= KIN_MIN and share <= loose_max


def closure(rec):
    """Text of rule D18 for a stored record that meets it, or None."""
    if not decide(rec):
        return None
    on, off = sides(rec)
    n_off = sum(s["role"] == "OFF" for s in rec["scans"])
    own_on, own_off = own_sides(rec)
    a, b = max(own_on), float(np.median(own_off))
    far = max(abs(s["own_at"]) for s in rec["scans"] if "own_at" in s)
    return (
        f"D18: the line is one tooth of a regular comb of lines about "
        f"{rec['step_hz']:.0f} Hz apart that stands in all {len(on)} on-star scans and "
        f"in {len(off)} of the {n_off} off-star scans; followed from scan to scan "
        f"(the comb moves up to {far:.0f} Hz from the place the line's drift "
        f"predicts), its tooth is at most {a:.2f} times as bright as the other teeth "
        f"on the star and {b:.2f} times off it"
    )


def measure(bundle):
    """The record of a stored case, or None without a recovered seed or with
    a cutout no longer in the cache."""
    from . import investigate

    seed = bundle.get("seed") or {}
    if not seed.get("recovered"):
        return None
    got = investigate._cached_cuts(bundle["case"], bundle)
    if got is None:
        return None
    scans, cuts, _ = got
    rec = measure_cuts(scans, cuts, seed["seed_pos"], seed["freq_mhz"], seed["drift"])
    return {"case": bundle["case"]["id"], **rec, "closes": decide(rec)}


def apply(ids, say=print):
    """Close the named open cases that the rule closes now. By hand, as D17
    is, until the blind search ends and the rule can enter triage."""
    import time

    from . import ledger, runner, wander

    tables = wander.published(only_open=True)
    for cid in ids:
        path = ROOT / "cases" / "evidence" / cid / "evidence.json"
        rec = measure(json.loads(path.read_text())) if cid in tables else None
        text = closure(rec)
        if not text:
            say(f"{cid}: not closed by D18 (or not open)")
            continue
        (path.parent / NAME).write_text(json.dumps(rec, indent=1))
        led = ledger.connect()
        if tables[cid] == "ledger":
            ledger.add_verdict(
                led,
                {
                    "case_id": cid,
                    "role": "triage",
                    "agent": "code",
                    "verdict": "rfi_probable",
                    "confidence": 1.0,
                    "rationale": text,
                    "evidence_refs": [text],
                },
            )
            runner.set_status(runner.queue_db(), cid, "closed", "rfi_probable")
            runner.log(f"{cid} closed: rfi_probable (comb tooth)")
        else:
            led.execute(
                f"update {wander.TABLE[tables[cid]]} set status='closed', "
                "verdict='rfi_probable', why=?, updated=? where case_id=?",
                (
                    json.dumps([text]),
                    time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime()),
                    cid,
                ),
            )
            led.commit()
        say(f"{cid}: closed, {text}")


def reword(ids, say=print):
    """Measure again the named cases that D18 closed and write the reason as
    the rule words it now. One that no longer meets the rule is reported and
    left as it is: nothing reopens here."""
    from . import ledger

    led = ledger.connect()
    for cid in ids:
        table = "missed" if cid.startswith("ms") else "s3_pilot"
        row = led.execute(
            f"select why from {table} where case_id=? and status='closed'", (cid,)
        ).fetchone()
        if not row or not json.loads(row[0] or "[]")[0].startswith("D18:"):
            say(f"{cid}: not a D18 closure of a set apart from the 771")
            continue
        path = ROOT / "cases" / "evidence" / cid / "evidence.json"
        rec = measure(json.loads(path.read_text()))
        text = closure(rec)
        if not text:
            say(f"{cid}: NO LONGER MEETS D18, left as it is")
            continue
        (path.parent / NAME).write_text(json.dumps(rec, indent=1))
        led.execute(
            f"update {table} set why=? where case_id=?", (json.dumps([text]), cid)
        )
        led.commit()
        say(f"{cid}: {text}")


def reopen(ids, say=print):
    """Open again the named cases that D18 closed and that no longer meet the
    rule, measured again from the cutouts. One that still meets it is left
    closed. By hand, on Luiz's word for each case."""
    import time

    from . import ledger

    led = ledger.connect()
    for cid in ids:
        table = "missed" if cid.startswith("ms") else "s3_pilot"
        row = led.execute(
            f"select why from {table} where case_id=? and status='closed'", (cid,)
        ).fetchone()
        if not row or not json.loads(row[0] or "[]")[0].startswith("D18:"):
            say(f"{cid}: not a D18 closure of a set apart from the 771")
            continue
        path = ROOT / "cases" / "evidence" / cid / "evidence.json"
        rec = measure(json.loads(path.read_text()))
        if rec is None:
            say(f"{cid}: no seed, or a cutout is missing; left closed")
            continue
        if closure(rec):
            say(f"{cid}: still meets D18, left closed")
            continue
        (path.parent / NAME).write_text(json.dumps(rec, indent=1))
        led.execute(
            f"update {table} set status='open', verdict='unresolved', why='[]', "
            "updated=? where case_id=?",
            (time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime()), cid),
        )
        led.commit()
        say(
            f"{cid}: open again; surplus {surplus(rec, HEIGHT):+.2f} at the predicted "
            f"place, {own_surplus(rec, HEIGHT, OFF_MIN):+.2f} along the tooth, "
            f"limit {SURPLUS_MAX}"
        )


def main():
    a = sys.argv[1:]
    if a[:1] == ["apply"]:
        return apply(a[1:])
    if a[:1] == ["reword"]:
        return reword(a[1:])
    if a[:1] == ["reopen"]:
        return reopen(a[1:])
    for cid in a:
        path = ROOT / "cases" / "evidence" / cid / "evidence.json"
        rec = measure(json.loads(path.read_text()))
        if rec is None:
            print(cid, "no seed, or a cutout is missing")
            continue
        (path.parent / NAME).write_text(json.dumps(rec, indent=1))
        brief = {k: v for k, v in rec.items() if k != "kin"}
        print(cid, closure(rec) or f"open: {json.dumps(brief)[:300]}")


if __name__ == "__main__":
    main()
