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
     scan more than EXCESS_MAX times what the tooth at the predicted place
     does off the star;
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

The limits were fixed by tools/d18_rule.py dev on the events closed as local,
before the rule read an open signal (docs/notebook.md, D18).
Writes cases/evidence/<id>/teeth.json. Reads the cutout cache only.

usage: python -m coldcase.teeth ID...          measure, close nothing
       python -m coldcase.teeth apply ID...    close the named open cases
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
):
    """Does the record meet the rule?"""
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
    share, n = loose(rec, height, excess_max)
    return n >= KIN_MIN and share <= loose_max


def closure(rec):
    """Text of rule D18 for a stored record that meets it, or None."""
    if not decide(rec):
        return None
    on, off = sides(rec)
    n_off = sum(s["role"] == "OFF" for s in rec["scans"])
    a = max(s["contrast"] for s in on)
    b = float(np.median([s["contrast"] for s in off]))
    return (
        f"D18: the line is one tooth of a regular comb of lines about "
        f"{rec['step_hz']:.0f} Hz apart that stands in all {len(on)} on-star scans and "
        f"in {len(off)} of the {n_off} off-star scans; beside the other teeth it is at "
        f"most {a:.2f} times as bright on the star and {b:.2f} times at the predicted "
        f"place off it"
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
                "update s3_pilot set status='closed', verdict='rfi_probable', why=?, "
                "updated=? where case_id=?",
                (
                    json.dumps([text]),
                    time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime()),
                    cid,
                ),
            )
            led.commit()
        say(f"{cid}: closed, {text}")


def main():
    a = sys.argv[1:]
    if a[:1] == ["apply"]:
        return apply(a[1:])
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
