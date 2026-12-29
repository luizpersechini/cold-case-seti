"""Slices of the blind search of galaxies, searched on another machine.

A slice is one block of tools/bl_extra.py: 2.93 MHz of one observation, six
scans, about 400 MB to download. This runs the same functions on the same
data and writes one result file; what it measures goes to a ledger of its
own (cases/slices/scratch.sqlite), never to ours.

  run    what a helper runs. Reads desk/units/slice-NN.json, writes a hand-in.
         Stopped and started again, it goes on where it was.
  check  what we run on a hand-in before any of it counts. The slices already
         searched here must agree. Every slice with an open line, and one in
         ten of the others drawn after the hand-in, are listed to be searched
         again here; with --redo they are, and compared. One disagreement
         that cannot be explained and none of the hand-in is used.

Needs 45 GB of free disk, of which about 5 are used: the cutout budget of
coldcase/remote.py stops downloads under 40.

usage: python tools/slice.py run slice-01 GITHUB_NAME [--first N]
       python tools/slice.py check HANDIN.json [--redo]
"""

import hashlib
import json
import secrets
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]

UNITS = ROOT / "desk" / "units"
OURS = ROOT / "cases" / "slices"
CODE = (
    "tools/bl_extra.py",
    "coldcase/controls.py",
    "coldcase/dedoppler.py",
    "coldcase/investigate.py",
    "coldcase/triage.py",
)
FREQ_HZ, DRIFT, SNR_SHARE, ONE_IN = 3.0, 0.011, 0.02, 10
STATUS = {"open", "closed"}
TEST_WHY = ("not found by the search", "not searched: its ON scans crowded")


def code():
    """Which version of the search ran: a hash of the files that decide."""
    h = hashlib.sha1()
    for f in CODE:
        h.update((ROOT / f).read_bytes())
    return h.hexdigest()[:12]


def busy(e):
    """Did the archive's server ask us to stay away (429 or 503)?"""
    return getattr(e, "code", None) in (429, 503) or any(
        f"HTTP Error {n}" in str(e) for n in (429, 503)
    )


def free_to_run():
    """The blind search empties its download folder; so does this. Refuse to
    share one with it."""
    import subprocess

    from coldcase import remote, runner

    if remote.DATA.resolve() == (ROOT / "data").resolve() and runner.LOCK.exists():
        pid = runner.LOCK.read_text().strip()
        if (
            pid.isdigit()
            and not subprocess.run(["kill", "-0", pid], capture_output=True).returncode
        ):
            raise SystemExit(f"pid {pid} is using data/chunks: set COLDCASE_DATA")


def scratch(fn, *args):
    """Run fn with a ledger of its own: investigate.run files every line it
    measures, and a slice's lines are not cases of ours until accepted."""
    from coldcase import ledger

    ours, ledger.PATH = ledger.PATH, OURS / "scratch.sqlite"
    try:
        return fn(*args)
    finally:
        ledger.PATH = ours


def search(cad, f_c, say=print):
    """One slice: what bl_extra.do_block does, returned and not stored."""
    import bl_extra as bx

    t0 = time.time()
    scans, tests, hits, n_hits, crowded, mb = bx.search_block(cad, f_c, say)
    tag = hashlib.sha1(cad["key"].encode()).hexdigest()[:6]
    plain = [{k: s[k] for k in ("name", "source", "role", "url")} for s in scans]
    lines, seen = [], {}
    for i, h in enumerate(hits):
        t = bx.match(h, tests)
        case = {
            "id": f"sl{tag}_{int(round(f_c * 1000))}_{'t' if t else 'h'}{i + 1:02d}",
            "origin": "slice: blind search, galaxies at L band",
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
        b, dec = scratch(bx.one_case, case)
        if dec is None:
            raise RuntimeError("a scan could not be read")
        if t:
            seen[t["kind"]] = dec["status"]
            continue
        lines.append(
            {
                "freq_mhz": case["freq_mhz"],
                "drift": case["drift"],
                "snr": round(h["snr"], 1),
                "scan": h["scan"],
                "status": dec["status"],
                "verdict": dec["verdict"],
                "why": dec["direct_evidence"],
            }
        )
        say(f"  {case['freq_mhz']:.6f} MHz S/N {h['snr']:.0f}: {dec['status']}")
    out = {}
    for t in tests:
        on = [p for p, c in zip(t["inject"]["present_on"], crowded) if p and not c]
        out[t["kind"]] = seen.get(t["kind"]) or TEST_WHY[0 if on else 1]
    return {
        "block_mhz": f_c,
        "hits": [int(n) for n in n_hits],
        "crowded": [bool(c) for c in crowded],
        "tests": out,
        "lines": lines,
        "net_mb": round(mb, 1),
        "seconds": round(time.time() - t0, 1),
    }


def run(uid, name, first=None, say=print):
    from coldcase import remote

    free_to_run()
    unit = json.loads((UNITS / f"{uid}.json").read_text())
    if code() != unit["code"]:
        raise SystemExit(
            f"this copy of the program is {code()}, the unit asks for {unit['code']}: "
            f"git checkout {unit['commit']} -- tools coldcase"
        )
    path = ROOT / "desk" / "handins" / uid / f"{name}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    h = (
        json.loads(path.read_text())
        if path.exists()
        else {
            "unit": uid,
            "kind": "slice",
            "github": name,
            "agent": {"model": "", "harness": ""},
            "date": time.strftime("%Y-%m-%d"),
            "owner_agreed": False,
            "notes": "",
            "code": code(),
            "slices": [],
        }
    )
    done = {s["block_mhz"] for s in h["slices"]}
    todo = [f for f in unit["observation"]["blocks"] if f not in done][:first]
    for f_c in todo:
        say(f"{unit['observation']['target']} {f_c:.4f} MHz", flush=True)
        try:
            h["slices"].append(search(unit["observation"], f_c, say))
        except Exception as e:  # noqa: BLE001
            say(f"  not done: {type(e).__name__}: {e}"[:300], flush=True)
            if busy(e):
                raise SystemExit(
                    "Berkeley's server asks for a pause: run again in an hour"
                ) from None
            continue
        finally:
            remote.clear_chunks()
        path.write_text(json.dumps(h, indent=1))
    left = len(unit["observation"]["blocks"]) - len(h["slices"])
    say(
        f"{len(h['slices'])} slices in {path}"
        + (f", {left} left: run again" if left else "")
    )
    if not left:
        say("now fill in agent, owner_agreed and notes, and change nothing else")


def problems(h, unit):
    """What is wrong with the form of a slice hand-in: a list, empty if fine."""
    errs, num = [], (int, float)
    if h.get("code") != unit["code"]:
        errs.append(f"code is {h.get('code')!r}, the unit asks for {unit['code']!r}")
    ss = h.get("slices")
    if not isinstance(ss, list) or not all(isinstance(s, dict) for s in ss):
        return errs + ["slices must be a list of objects"]
    if sorted(str(s.get("block_mhz")) for s in ss) != sorted(
        str(f) for f in unit["observation"]["blocks"]
    ):
        errs.append("slices must cover each block of the unit once")
    for s in ss:
        at = f"slice {s.get('block_mhz')}"
        hits, crowded, lines = s.get("hits"), s.get("crowded"), s.get("lines")
        if not (
            isinstance(hits, list)
            and len(hits) == 3
            and all(type(n) is int for n in hits)
        ):
            errs.append(f"{at}: hits must be three whole numbers")
            continue
        if crowded != [n > 20 for n in hits]:
            errs.append(f"{at}: crowded does not follow from hits")
        if not isinstance(s.get("tests"), dict) or len(s["tests"]) != 3:
            errs.append(f"{at}: tests must name the three test signals")
        if not isinstance(lines, list) or not all(isinstance(x, dict) for x in lines):
            errs.append(f"{at}: lines must be a list of objects")
            continue
        if len(lines) > sum(n for n in hits if n <= 20):
            errs.append(f"{at}: more lines than hits")
        for i, x in enumerate(lines):
            ok = (
                all(type(x.get(k)) in num for k in ("freq_mhz", "drift", "snr"))
                and x.get("status") in STATUS
                and isinstance(x.get("why"), list)
                and x.get("scan") in (0, 2, 4)
            )
            if not ok or abs(x["freq_mhz"] - s["block_mhz"]) > 1.5:
                errs.append(f"{at}: line {i + 1} has a wrong or missing field")
            elif (x["status"] == "closed") != bool(x["why"]):
                errs.append(
                    f"{at}: line {i + 1} is {x['status']} with {len(x['why'])} reasons"
                )
    return errs


def compare(a, b):
    """How two searches of one slice differ, in words; empty if they agree.
    `a` is ours. Lines pair up within a channel, a drift step and 2% in S/N."""
    out = []
    for k in ("hits", "crowded", "tests"):
        if a[k] != b[k]:
            out.append(f"{k}: ours {a[k]}, theirs {b[k]}")
    left = list(b["lines"])
    for x in a["lines"]:
        near = [
            y
            for y in left
            if abs(y["freq_mhz"] - x["freq_mhz"]) * 1e6 <= FREQ_HZ
            and abs(y["drift"] - x["drift"]) <= DRIFT
            and abs(y["snr"] - x["snr"]) <= SNR_SHARE * x["snr"] + 0.1
        ]
        if not near:
            out.append(f"missing: {x['freq_mhz']:.6f} MHz S/N {x['snr']}")
            continue
        y = near[0]
        left.remove(y)
        if (y["status"], y["verdict"]) != (x["status"], x["verdict"]):
            out.append(
                f"{x['freq_mhz']:.6f} MHz: ours {x['status']} ({x['verdict']}), "
                f"theirs {y['status']} ({y['verdict']})"
            )
    out += [f"not found here: {y['freq_mhz']:.6f} MHz S/N {y['snr']}" for y in left]
    return out


def known(key, f_c):
    """A slice as the ledger holds it, or None if it was not searched here."""
    from coldcase import ledger

    led = ledger.connect()
    at = (key, f_c - 1e-3, f_c + 1e-3)
    where = "where cadence = ? and block_mhz between ? and ?"
    row = led.execute(
        f"select hits, crowded from bl_extra_blocks {where} and error is null", at
    ).fetchone()
    if row is None:
        return None
    lines = led.execute(
        "select freq_mhz, drift, snr, seed_scan, status, verdict, why "
        f"from bl_extra {where} order by case_id",
        at,
    ).fetchall()
    tests = led.execute(
        f"select kind, status from bl_extra_controls {where} order by case_id", at
    ).fetchall()
    names = ("freq_mhz", "drift", "snr", "scan", "status", "verdict", "why")
    return {
        "block_mhz": f_c,
        "hits": json.loads(row[0]),
        "crowded": json.loads(row[1]),
        "tests": dict(tests),
        "lines": [dict(zip(names, x[:6] + (json.loads(x[6]),))) for x in lines],
    }


def check(path, redo=False, say=print):
    """Compare a hand-in with our own searches. True when all agree and
    nothing is left to search again."""
    h = json.loads(Path(path).read_text())
    unit = json.loads((UNITS / f"{h['unit']}.json").read_text())
    errs = problems(h, unit)
    for e in errs:
        say("error:", e)
    if errs:
        return False
    cad = unit["observation"]
    folder = OURS / h["unit"] / h["github"]
    folder.mkdir(parents=True, exist_ok=True)
    pick = folder / "to_redo.json"
    if not pick.exists():
        # drawn once, after the hand-in, from the system's randomness, so
        # nobody could know which
        rest = [
            s["block_mhz"]
            for s in h["slices"]
            if known(cad["key"], s["block_mhz"]) is None
            and all(x["status"] != "open" for x in s["lines"])
        ]
        n = -(-len(rest) // ONE_IN)
        pick.write_text(json.dumps(secrets.SystemRandom().sample(rest, n)))
    drawn, good = json.loads(pick.read_text()), True
    if redo:
        free_to_run()
    for s in sorted(h["slices"], key=lambda s: s["block_mhz"]):
        f_c = s["block_mhz"]
        opens = sum(x["status"] == "open" for x in s["lines"])
        ours, mine = known(cad["key"], f_c), folder / f"ours_{f_c:.4f}.json"
        if ours is None and (opens or f_c in drawn):
            if not mine.exists() and redo:
                from coldcase import remote

                try:
                    mine.write_text(json.dumps(search(cad, f_c, say), indent=1))
                finally:
                    remote.clear_chunks()
            if not mine.exists():
                say(f"{f_c:.4f}: to search again here ({opens} open)")
                good = False
                continue
            ours = json.loads(mine.read_text())
        if ours is None:
            say(f"{f_c:.4f}: {len(s['lines'])} lines, not drawn")
            continue
        diff = compare(ours, s)
        good &= not diff
        say(f"{f_c:.4f}: " + ("agrees" if not diff else "DIFFERS"))
        for d in diff:
            say("   ", d)
    say("every slice compared agrees" if good else "not ready: see above")
    return good


def main():
    a = sys.argv[1:]
    if a[:1] == ["run"] and len(a) >= 3:
        run(a[1], a[2], int(a[a.index("--first") + 1]) if "--first" in a else None)
    elif a[:1] == ["check"] and len(a) >= 2:
        sys.exit(0 if check(a[1], "--redo" in a) else 1)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
