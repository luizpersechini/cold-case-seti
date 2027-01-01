"""Parkes 10 cm trial: ten of the survey's 60 published event groups as cases.

The Parkes half of Price et al. 2020 has no public hit table, only the 60
event groups of `pks10cm2019_events.csv`. This takes ten of them and runs the
first pass as it stands (investigate.run without hit tables, then
triage.decide), to see whether the reader and the rules work on Parkes files.
See docs/other-surveys.md.

The rule, written before anything was measured (2026-12-31):
- A case is an event group at its strongest hit, frequency taken as exact.
- Its six scans are the target (`_S`, on) and reference (`_R`, off) scans of
  that star in the archive's index, in time order, S R S R S R, under 15
  minutes apart, holding the event's own scan.
- A group is left out when no such six are listed or one of the six files
  does not answer.
- Ten of the rest are drawn with seed 20261231.

Nothing here touches the project's records: cutouts and chunks go to
data/parkes_trial, cases, evidence and a ledger of its own to
cases/parkes_trial.

usage: python tools/parkes_trial.py plan          pick the ten, write the cases
       python tools/parkes_trial.py run [ID ...]  measure and decide
       python tools/parkes_trial.py report
"""

import csv
import json
import os
import random
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TRIAL = ROOT / "cases" / "parkes_trial"
# before coldcase is imported, and inherited by the download workers
os.environ.setdefault("COLDCASE_DATA", str(ROOT / "data" / "parkes_trial"))
sys.path.insert(0, str(ROOT))

EVENTS_URL = "http://seti.berkeley.edu/listen2019/pks10cm2019_events.csv"
API = "http://seti.berkeley.edu/opendata/api/query-files"
SEED, N_CASES, MAX_GAP_S = 20261231, 10, 15 * 60


def _get(url, path, timeout=120):
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(url, headers={"User-Agent": "python-urllib"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            path.write_bytes(r.read())
    return path


def events():
    rows = []
    with open(_get(EVENTS_URL, TRIAL / "pks10cm2019_events.csv")) as fh:
        for n, r in enumerate(csv.DictReader(fh)):
            num = lambda s: [float(x) for x in re.findall(r"-?\d+\.?\d*(?:e-?\d+)?", s)]  # noqa: E731
            f, d, s = num(r["Freqs"]), num(r["DriftRates"]), num(r["SNR"])
            i = max(range(len(s)), key=lambda k: s[k])
            m = re.search(r"guppi_(\d{5})_(\d{5})_", r["FileID"])
            rows.append(
                {
                    "row": n,
                    "source": r["Source"],
                    "star": r["Source"].rsplit("_", 1)[0],
                    "day": int(m.group(1)),
                    "sec": int(m.group(2)),
                    "freq_mhz": f[i],
                    "drift": d[i],
                    "snr": s[i],
                    "n_hits": len(f),
                    "file": r["FileID"],
                }
            )
    return rows


def index(star):
    """The star's 10 cm fine-resolution scans in the archive, in time order."""
    q = urllib.parse.urlencode(
        {
            "target": star,
            "telescopes": "Parkes",
            "file-types": "HDF5",
            "grades": "fine",
            "limit": 5000,
        }
    )
    rows = json.loads(_get(f"{API}?{q}", TRIAL / "index" / f"{star}.json").read_text())
    out = {}
    for r in rows["data"]:
        m = re.search(r"/Parkes_(\d{5})_(\d{5})_(.+)_fine\.h5$", r["url"])
        if m and m.group(3).rsplit("_", 1)[0] == star:
            day, sec = int(m.group(1)), int(m.group(2))
            out[(day, sec)] = {
                "day": day,
                "sec": sec,
                "t": day + sec / 86400.0,
                "source": m.group(3),
                "url": r["url"],
            }
    return [out[k] for k in sorted(out)]


def six_scans(ev):
    scans = index(ev["star"])
    at = next(
        (
            i
            for i, s in enumerate(scans)
            if (s["day"], s["sec"]) == (ev["day"], ev["sec"])
        ),
        None,
    )
    if at is None:
        return None, "the event's scan is not in the index"
    for start in (at, at - 2, at - 4):
        w = scans[start : start + 6] if start >= 0 else []
        if (
            len(w) == 6
            and all(s["source"].endswith("_S") for s in w[0::2])
            and all(s["source"].endswith("_R") for s in w[1::2])
            and all((w[k + 1]["t"] - w[k]["t"]) * 86400 < MAX_GAP_S for k in range(5))
        ):
            return w, None
    return None, "no six scans S R S R S R around the event's scan"


def answers(url):
    req = urllib.request.Request(
        url, headers={"Range": "bytes=0-0", "User-Agent": "python-urllib"}
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status in (200, 206)
    except Exception:
        return False


def plan():
    ok, left_out = [], []
    for ev in events():
        try:
            w, why = six_scans(ev)
        except Exception as e:
            w, why = None, f"index not read: {type(e).__name__}"
        if w and not all(answers(s["url"]) for s in w):
            w, why = None, "a file of the six does not answer"
        if w is None:
            left_out.append({"row": ev["row"], "source": ev["source"], "why": why})
        else:
            ok.append((ev, w))
    picked = sorted(
        random.Random(SEED).sample(ok, min(N_CASES, len(ok))), key=lambda p: p[0]["row"]
    )
    out = TRIAL / "cases"
    out.mkdir(parents=True, exist_ok=True)
    for ev, w in picked:
        case = {
            "id": f"pks{ev['row']:02d}",
            "origin": f"Parkes 10 cm event group #{ev['row']} of pks10cm2019_events.csv",
            "target": ev["star"],
            "site": "Parkes",
            "freq_mhz": ev["freq_mhz"],
            "drift": ev["drift"],
            "mjd": ev["day"] + ev["sec"] / 86400.0,
            "freq_exact": True,
            "use_hit_tables": False,
            "snr": ev["snr"],
            "n_hits": ev["n_hits"],
            "file": ev["file"],
            "scans": [
                {
                    "role": "ON" if s["source"].endswith("_S") else "OFF",
                    "source": s["source"],
                    "url": s["url"],
                }
                for s in w
            ],
        }
        (out / f"{case['id']}.json").write_text(json.dumps(case, indent=1))
    summary = {
        "event_groups": len(ok) + len(left_out),
        "usable": len(ok),
        "left_out": left_out,
        "picked": [f"pks{ev['row']:02d}" for ev, _ in picked],
    }
    (TRIAL / "plan.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary, indent=1))


def _apart():
    """Point the modules at the trial's own folders."""
    from coldcase import investigate, ledger, remote, triage

    remote.ROOT = TRIAL
    ledger.PATH = TRIAL / "ledger.sqlite"
    triage.ROOT = TRIAL
    return investigate, triage


def run(ids):
    investigate, triage = _apart()
    paths = sorted((TRIAL / "cases").glob("pks*.json"))
    for p in paths:
        case = json.loads(p.read_text())
        if ids and case["id"] not in ids:
            continue
        folder = TRIAL / "cases" / "evidence" / case["id"]
        if (folder / "decision.json").exists():
            continue
        investigate.run(case)
        d = triage.decide_case(case["id"])
        (folder / "decision.json").write_text(json.dumps(d, indent=1))
        print(f"  -> {d['status']}", d.get("verdict", ""), flush=True)
        for line in d.get("direct_evidence", []):
            print("     ", line, flush=True)


def report():
    rows = []
    for p in sorted((TRIAL / "cases").glob("pks*.json")):
        case = json.loads(p.read_text())
        folder = TRIAL / "cases" / "evidence" / case["id"]
        if not (folder / "decision.json").exists():
            rows.append({"id": case["id"], "status": "not run"})
            continue
        b = json.loads((folder / "evidence.json").read_text())
        d = json.loads((folder / "decision.json").read_text())
        seed = b["seed"]
        rows.append(
            {
                "id": case["id"],
                "target": case["target"],
                "freq_mhz": case["freq_mhz"],
                "drift_catalogue": case["drift"],
                "snr_catalogue": case["snr"],
                "recovered": seed.get("recovered"),
                "snr": seed.get("snr"),
                "drift": seed.get("drift"),
                "offset_hz": seed.get("offset_from_catalogue_hz"),
                "track_snr": [
                    s.get("track", {}).get("snr") if "error" not in s else None
                    for s in b["scans"]
                ],
                "status": d["status"],
                "verdict": d.get("verdict"),
                "direct_evidence": d.get("direct_evidence", []),
            }
        )
    (TRIAL / "report.json").write_text(json.dumps(rows, indent=1))
    print(json.dumps(rows, indent=1))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "plan":
        plan()
    elif cmd == "run":
        run(set(sys.argv[2:]))
    elif cmd == "report":
        report()
    else:
        raise SystemExit(__doc__)
