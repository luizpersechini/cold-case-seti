"""Test signals for rules D5 (back on another day at the same telescope
frequency) and D7 (the same line toward other stars within half an hour).

For a sample of open events, the event is moved to pretend telescope
frequencies 8 to 15 kHz away, at its own drift, and measured in the same
other-day and other-star scans as the real event:

  null      nothing is added. A sky-only signal is absent there, so every
            closure by D5 or D7 is a false one, made by unrelated lines.
  leak      a tone at the pretend frequency is added (S/N 30): on one other
            day in every scan for D5 (coldcase/repeat.py, inject='local'), and
            in the first two other-star scans that count for D7. D5 or D7
            should close it.

Downloads cutouts at the pretend frequencies; nothing is written to the
ledger or to cases/evidence/. Takes turns with the runner. Writes
cases/d57_test.json.

usage: python tools/d57_test.py [--events 30] [--per-event 4] [--max-gb 15]
"""

import copy
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

from coldcase import ledger, remote, repeat, session, triage

OUT = Path(__file__).resolve().parent.parent / "cases" / "d57_test.json"
SALT = "d57-2026-12-01:"


def rng_for(text):
    return np.random.default_rng(
        int(hashlib.sha1((SALT + text).encode()).hexdigest()[:8], 16)
    )


def sample(n):
    """Half from the open events that have another usable day (only 37 do,
    so D5 needs them), half from the rest that have scans of other stars;
    interleaved, so a download cap leaves both halves alike."""
    ids = [
        r[0]
        for r in ledger.connect().execute(
            "select case_id from queue where status in ('open','open_unread') "
            "order by case_id"
        )
    ]

    def summ(cid, name):
        p = remote.ROOT / "cases" / "evidence" / cid / name
        return json.loads(p.read_text()).get("summary", {}) if p.exists() else {}

    d5 = [i for i in ids if summ(i, "repeat.json").get("days_counted", 0) > 0]
    d7 = [
        i
        for i in ids
        if i not in d5 and summ(i, "session.json").get("scans_counted", 0) > 0
    ]
    g = rng_for("events")
    a = [d5[i] for i in g.permutation(len(d5))[: (n + 1) // 2]]
    b = [d7[i] for i in g.permutation(len(d7))[: n // 2]]
    return [x for pair in zip(a, b) for x in pair] + a[len(b) :] + b[len(a) :]


def one(cid, b, off_hz):
    p = copy.deepcopy(b)
    p["seed"]["freq_mhz"] = b["seed"]["freq_mhz"] + off_hz * 1e-6
    q = dict(verbose=False, save=False, bundle=p)
    rp = repeat.run(cid, **q)
    rp_leak = repeat.run(cid, inject="local", **q)
    ss = session.run(cid, close=False, **q)
    ss_leak = session.run(cid, close=False, inject=2, **q)
    d5, s5 = triage.repeat_rule(p, rp)
    d5l, s5l = triage.repeat_rule(p, rp_leak)
    d7, s7 = triage.session_rule(p, ss)
    d7l, s7l = triage.session_rule(p, ss_leak)
    return {
        "case": cid,
        "offset_hz": round(off_hz, 1),
        "d5_null": {"closed": bool(d5), **s5},
        "d5_leak": {
            "injected": bool(rp_leak.get("injected")),
            "closed": bool(d5l),
            **s5l,
        },
        "d7_null": {"closed": bool(d7), **s7},
        "d7_leak": {
            "injected": len(ss_leak.get("injected") or []),
            "closed": bool(d7l),
            **s7l,
        },
        "net_mb": round(
            rp["summary"]["net_mb"]
            + rp_leak["summary"]["net_mb"]
            + ss["net_mb"]
            + ss_leak["net_mb"],
            1,
        ),
    }


def tally(rows, say=print):
    def rate(key, want):
        xs = [r[key] for r in rows if want(r[key])]
        k = sum(x["closed"] for x in xs)
        return k, len(xs)

    k, n = rate("d5_null", lambda x: x["days_counted"] > 0)
    say(f"D5 null: {k} of {n} pretend events with a usable other day closed (false)")
    k, n = rate("d7_null", lambda x: x["scans_counted"] > 0)
    say(f"D7 null: {k} of {n} pretend events with other-star scans closed (false)")
    k, n = rate("d5_leak", lambda x: x["injected"])
    say(f"D5 leak: {k} of {n} injected tones closed")
    k, n = rate("d7_leak", lambda x: x["injected"] >= 2)
    say(f"D7 leak: {k} of {n} injected tones (two scans) closed")


def leaks_again(only):
    """The leak half again, for the rows already in OUT, at the same pretend
    frequencies (cutouts are in the cache). The first run added its tones at
    S/N 30 before smearing, which for a fast drift is S/N 1 or 2 along the
    track; the first results are kept under *_unsmeared."""
    rows = json.loads(OUT.read_text())
    with repeat._turn():
        for r in rows:
            if "error" in r or (only and r["case"] not in only):
                continue
            cid = r["case"]
            b = json.loads(
                (remote.ROOT / "cases" / "evidence" / cid / "evidence.json").read_text()
            )
            p = copy.deepcopy(b)
            p["seed"]["freq_mhz"] = b["seed"]["freq_mhz"] + r["offset_hz"] * 1e-6
            q = dict(verbose=False, save=False, bundle=p)
            rp = repeat.run(cid, inject="local", **q)
            ss = session.run(cid, close=False, inject=2, cached_only=True, **q)
            d5l, s5l = triage.repeat_rule(p, rp)
            d7l, s7l = triage.session_rule(p, ss)
            for k in ("d5_leak", "d7_leak"):
                r.setdefault(k + "_unsmeared", r[k])
            r["d5_leak"] = {
                "injected": bool(rp.get("injected")),
                "closed": bool(d5l),
                **s5l,
            }
            r["d7_leak"] = {
                "injected": len(ss.get("injected") or []),
                "closed": bool(d7l),
                **s7l,
            }
            r["net_mb_leaks_again"] = round(rp["summary"]["net_mb"] + ss["net_mb"], 1)
            print(
                f"{cid} {r['offset_hz']:+8.0f} Hz | D5 leak {r['d5_leak']['closed']} "
                f"| D7 leak {r['d7_leak']['closed']} | {r['net_mb_leaks_again']} MB",
                flush=True,
            )
            OUT.write_text(json.dumps(rows, indent=1))
    tally([r for r in rows if "error" not in r])


def main():
    args = sys.argv[1:]
    if "--leaks-again" in args:
        return leaks_again([a for a in args if a.startswith("q")])

    def opt(name, default, kind=int):
        return kind(args[args.index(name) + 1]) if name in args else default

    n_ev, per, cap_gb = (
        opt("--events", 30),
        opt("--per-event", 4),
        opt("--max-gb", 15.0, float),
    )
    ids = [a for a in args if a.startswith("q")] or sample(n_ev)
    rows, used = [], 0.0
    with repeat._turn():
        for cid in ids:
            if used / 1e3 >= cap_gb:
                print(f"stopped at {cap_gb} GB; {cid} and later not done", flush=True)
                break
            b = json.loads(
                (remote.ROOT / "cases" / "evidence" / cid / "evidence.json").read_text()
            )
            g = rng_for(cid)
            offs = g.uniform(8e3, 15e3, per) * np.array([(-1) ** i for i in range(per)])
            for off in offs:
                try:
                    r = one(cid, b, float(off))
                except Exception as e:  # recorded, not hidden
                    r = {
                        "case": cid,
                        "offset_hz": round(float(off), 1),
                        "error": repr(e),
                    }
                    print(cid, "error", repr(e)[:200], flush=True)
                else:
                    used += r["net_mb"]
                    print(
                        f"{cid} {off:+8.0f} Hz | D5 null {r['d5_null']['closed']} "
                        f"({r['d5_null']['days_counted']} days) leak {r['d5_leak']['closed']} "
                        f"| D7 null {r['d7_null']['closed']} ({r['d7_null']['scans_counted']} scans) "
                        f"leak {r['d7_leak']['closed']} | {r['net_mb']} MB",
                        flush=True,
                    )
                rows.append(r)
                OUT.write_text(json.dumps(rows, indent=1))
            remote.clear_chunks()
    ok = [r for r in rows if "error" not in r]
    print(f"downloaded {used / 1e3:.2f} GB; {len(rows) - len(ok)} errors", flush=True)
    tally(ok)


if __name__ == "__main__":
    main()
