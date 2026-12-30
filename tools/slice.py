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

A slice that fails is tried again by the next run. `run ... --skip-failed`
writes those still missing into the file as failed, with the reason.

usage: python tools/slice.py run slice-01 GITHUB_NAME [--first N] [--skip-failed]
       python tools/slice.py check HANDIN.json [--redo]
"""

import hashlib
import json
import math
import os
import secrets
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]

UNITS = ROOT / "desk" / "units"
OURS = ROOT / "cases" / "slices"
# every file that decides a slice's numbers: a copy that differs in one of
# them would measure differently and be thrown out as a disagreement
CODE = (
    "tools/bl_extra.py",
    "tools/slice.py",
    "coldcase/controls.py",
    "coldcase/dedoppler.py",
    "coldcase/investigate.py",
    "coldcase/triage.py",
    "coldcase/remote.py",
    "coldcase/checks.py",
    "coldcase/positions.py",
    "coldcase/star_positions.csv",
    "coldcase/curvature.py",
    "coldcase/driftcheck.py",
    "coldcase/finecomb.py",
)
FREQ_HZ, DRIFT, SNR_SHARE, ONE_IN = 3.0, 0.011, 0.02, 10
STATUS = {"open", "closed"}
TEST_WHY = ("not found by the search", "not searched: its ON scans crowded")
TESTS = {"leak", "sky_persistent", "sky_intermittent"}
VERDICTS = {  # coldcase/ledger.py; a test keeps the two the same
    "known_spacecraft",
    "rfi_identified",
    "rfi_probable",
    "instrumental",
    "not_recovered",
    "not_a_tone",
    "unresolved",
}
MAX_HITS = 21  # the search stops counting one past the crowding limit of 20
FAILS_IN_A_ROW = 2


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


def asks_for_pause(url, opener=urllib.request.urlopen):
    """Asked after a slice failed: does the archive answer one small request
    with 429 or 503? The search's own error does not say so reliably: it
    crosses a process pool, and the library that downloads words it its own
    way."""
    req = urllib.request.Request(
        url, headers={"Range": "bytes=0-0", "User-Agent": "cold-case-seti slice"}
    )
    try:
        with opener(req, timeout=30):
            return False
    except urllib.error.HTTPError as e:
        return e.code in (429, 503)
    except Exception:  # noqa: BLE001  (no answer at all is not a refusal)
        return False


def save(path, h):
    """Write the hand-in whole or not at all: a full disk or a kill half-way
    must not cost the slices already done."""
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(h, indent=1))
    os.replace(tmp, path)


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


def run(uid, name, first=None, say=print, skip_failed=False):
    from coldcase import remote

    free_to_run()
    unit = json.loads((UNITS / f"{uid}.json").read_text())
    if code() != unit["code"]:
        raise SystemExit(
            f"this copy of the program is {code()}, the unit asks for {unit['code']}: "
            f"git checkout {unit['commit']} -- tools coldcase && "
            "git restore --staged tools coldcase"
        )
    path = ROOT / "desk" / "handins" / uid / f"{name}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        old = json.loads(path.read_text()) if path.exists() else None
    except ValueError:
        raise SystemExit(f"{path} is damaged: move it away and run again") from None
    h = (
        old
        if old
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
    # a slice written down as failed is tried again
    h["slices"] = [s for s in h["slices"] if "failed" not in s]
    done = {s["block_mhz"] for s in h["slices"]}
    todo = [f for f in unit["observation"]["blocks"] if f not in done][:first]
    probe, why, row = unit["observation"]["scans"][0]["url"], {}, 0
    for f_c in todo:
        say(f"{unit['observation']['target']} {f_c:.4f} MHz", flush=True)
        try:
            h["slices"].append(search(unit["observation"], f_c, say))
            row = 0
        except Exception as e:  # noqa: BLE001
            why[f_c] = f"{type(e).__name__}: {e}"[:200]
            say(f"  not done: {why[f_c]}", flush=True)
            if busy(e) or asks_for_pause(probe):
                raise SystemExit(
                    "Berkeley's server asks for a pause: run again in an hour"
                ) from None
            row += 1
            if row == FAILS_IN_A_ROW:
                raise SystemExit(
                    f"{row} slices in a row failed: stopped. Run again later"
                ) from None
            continue
        finally:
            remote.clear_chunks()
        save(path, h)
    got = {s["block_mhz"] for s in h["slices"]}
    left = [f for f in unit["observation"]["blocks"] if f not in got]
    if left and skip_failed and first is None:
        h["slices"] += [
            {"block_mhz": f, "failed": why.get(f, "failed in an earlier run")}
            for f in left
        ]
        save(path, h)
        say(f"{len(left)} slices written as failed in {path}")
        left = []
    else:
        say(
            f"{len(got)} slices in {path}"
            + (f", {len(left)} left: run again" if left else "")
        )
    if not left:
        say("now fill in agent, owner_agreed and notes, and change nothing else")


def _num(x):
    return type(x) in (int, float) and math.isfinite(x)


def _line_ok(x, f_c):
    return (
        all(_num(x.get(k)) for k in ("freq_mhz", "drift", "snr"))
        and x["snr"] > 0
        and abs(x["freq_mhz"] - f_c) <= 1.5
        and x.get("status") in ("open", "closed")
        and x.get("verdict") in tuple(VERDICTS)
        and isinstance(x.get("why"), list)
        and all(isinstance(w, str) for w in x["why"])
        and type(x.get("scan")) is int
        and x["scan"] in (0, 2, 4)
    )


def problems(h, unit):
    """What is wrong with the form of a slice hand-in: a list, empty if fine.
    Nine slices in ten are compared with nothing, so this is all that stands
    between them and a value the program never writes."""
    errs = []
    if h.get("code") != unit["code"]:
        errs.append(f"code is {h.get('code')!r}, the unit asks for {unit['code']!r}")
    ss = h.get("slices")
    if not isinstance(ss, list) or not all(isinstance(s, dict) for s in ss):
        return errs + ["slices must be a list of objects"]
    if not all(_num(s.get("block_mhz")) for s in ss):
        return errs + ["every slice needs block_mhz, a number"]
    if sorted(s["block_mhz"] for s in ss) != sorted(unit["observation"]["blocks"]):
        errs.append("slices must cover each block of the unit once")
    for s in ss:
        at = f"slice {s['block_mhz']}"
        if "failed" in s:
            if not (
                set(s) == {"block_mhz", "failed"}
                and isinstance(s["failed"], str)
                and 0 < len(s["failed"]) <= 300
            ):
                errs.append(f"{at}: a failed slice holds block_mhz and the reason only")
            continue
        hits, crowded, lines = s.get("hits"), s.get("crowded"), s.get("lines")
        if not (
            isinstance(hits, list)
            and len(hits) == 3
            and all(type(n) is int and 0 <= n <= MAX_HITS for n in hits)
        ):
            errs.append(f"{at}: hits must be three whole numbers, 0 to {MAX_HITS}")
            continue
        if crowded != [n > 20 for n in hits]:
            errs.append(f"{at}: crowded does not follow from hits")
        tests = s.get("tests")
        if not (
            isinstance(tests, dict)
            and set(tests) == TESTS
            and all(v in ("open", "closed", *TEST_WHY) for v in tests.values())
        ):
            errs.append(f"{at}: tests must give the three test signals their outcome")
        if not all(_num(s.get(k)) and s[k] >= 0 for k in ("net_mb", "seconds")):
            errs.append(f"{at}: net_mb and seconds must be numbers")
        if not isinstance(lines, list) or not all(isinstance(x, dict) for x in lines):
            errs.append(f"{at}: lines must be a list of objects")
            continue
        if len(lines) > sum(n for n in hits if n <= 20):
            errs.append(f"{at}: more lines than hits")
        for i, x in enumerate(lines):
            if not _line_ok(x, s["block_mhz"]):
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
    raw = Path(path).read_bytes()
    h = json.loads(raw)
    unit = json.loads((UNITS / f"{h['unit']}.json").read_text())
    errs = problems(h, unit)
    for e in errs:
        say("error:", e)
    if errs:
        return False
    cad = unit["observation"]
    folder = OURS / h["unit"] / h["github"]
    folder.mkdir(parents=True, exist_ok=True)
    pick, sha = folder / "to_redo.json", hashlib.sha256(raw).hexdigest()
    was = json.loads(pick.read_text()) if pick.exists() else None
    if not isinstance(was, dict) or was.get("sha") != sha:
        # drawn after the hand-in, from the system's randomness, so nobody
        # could know which; and drawn again for a hand-in that changed, or its
        # sender would know which slices are safe to change
        rest = [
            s["block_mhz"]
            for s in h["slices"]
            if "failed" not in s
            and known(cad["key"], s["block_mhz"]) is None
            and all(x["status"] != "open" for x in s["lines"])
        ]
        n = -(-len(rest) // ONE_IN)
        was = {"sha": sha, "drawn": secrets.SystemRandom().sample(rest, n)}
        pick.write_text(json.dumps(was))
    drawn, good = was["drawn"], True
    if redo:
        free_to_run()
    for s in sorted(h["slices"], key=lambda s: s["block_mhz"]):
        f_c = s["block_mhz"]
        if "failed" in s:
            say(f"{f_c:.4f}: failed on their side ({s['failed'][:80]}); nothing to use")
            continue
        opens = sum(x["status"] == "open" for x in s["lines"])
        ours, mine = known(cad["key"], f_c), folder / f"ours_{f_c:.4f}.json"
        # a slice searched again here for an earlier version stays compared
        if ours is None and (opens or f_c in drawn or mine.exists()):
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
        run(
            a[1],
            a[2],
            int(a[a.index("--first") + 1]) if "--first" in a else None,
            skip_failed="--skip-failed" in a,
        )
    elif a[:1] == ["check"] and len(a) >= 2:
        sys.exit(0 if check(a[1], "--redo" in a) else 1)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
