"""The public dataset (Zenodo): CSV tables, the site's JSON and the plots, from
site_data/ and the blind search's tables in the ledger. Reads only; writes to a
new folder under data/, which is never committed. docs/dataset.md is the guide
to every column and goes in as README.md.

    uv run python tools/export_dataset.py data/dataset-v1.2
"""

import csv
import json
import re
import sqlite3
import sys
import zipfile
from collections import Counter
from pathlib import Path

from coldcase import positions
from coldcase.site import href

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "site_data"
RULES = ROOT / "coldcase" / "site_templates" / "rules.json"
GUIDE = ROOT / "docs" / "dataset.md"
LEDGER = ROOT / "cases" / "ledger.sqlite"
SETS = {"first": "ledger", "second": "second", "third": "third", "fourth": "missed"}
SEP = " | "


def load(name):
    return json.loads((SRC / f"{name}.json").read_text())


def joined(xs):
    xs = [str(x) for x in xs or []]
    assert not any(SEP in x for x in xs), xs
    return SEP.join(xs)


def write(out, name, rows):
    """One CSV, its columns in the order of the first row. True and False are
    written as 1 and 0, a missing value as an empty cell."""
    with (out / name).open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        for r in rows:
            w.writerow({k: int(v) if isinstance(v, bool) else v for k, v in r.items()})
    print(f"{name}: {len(rows):,} rows")


def scan_rows(c):
    return [
        {
            "signal_id": c["id"],
            "scan": s["n"],
            "role": s["role"],
            "source": s["source"],
            "snr": s.get("snr"),
            "control_max_snr": s.get("ctrl"),
            "above_controls": s.get("above"),
        }
        for s in c["scans"]
    ]


def signal_row(c, set_name, where):
    no_data = c.get("kind") == "no_data"
    ra, dec = where.get(c["star"].upper(), (None, None))
    off = c.get("off_summed") or [None, None]
    return {
        "signal_id": c["id"],
        "set": set_name,
        "star": c["star"],
        "ra_deg": ra,
        "dec_deg": dec,
        "band": c["band"],
        "mjd": c["mjd"],
        "freq_mhz": c["freq"],
        "drift_hz_s": c["drift"],
        "found_again": None if no_data else c["found_again"],
        "strongest_on_snr": c["strongest"],
        "off_stacked_snr": off[0],
        "off_stacked_control_max_snr": off[1],
        "other_stars_1khz": c.get("others_1khz"),
        "other_stars_10khz": c.get("others_10khz"),
        "status": "no_data"
        if no_data
        else "open"
        if c["status"] == "member"
        else c["status"],
        "event_id": c.get("parent") or (c["id"] if c["status"] == "open" else None),
        "closed_as": None if no_data else c.get("kind"),
        "rule": c.get("rule"),
        "reasons": joined(c.get("why")),
        "closed_with": c.get("closed_with"),
        "flags": joined(c.get("flags")),
        "interference_signs": joined(c.get("rfi_signs")),
        "repeat_check": c.get("repeat"),
        "same_session_check": c.get("session"),
        "satellite_check": c.get("satellites"),
        "page": f"https://coldcaseseti.org{href(c)}",
    }


def test_rows(sets, blind):
    """The planted test signals, as totals. The first set's come from the
    "tested" line of D1 in rules.json, which holds no count of those not found."""
    d1 = next(r for r in json.loads(RULES.read_text()) if r["id"] == "D1")["tested"]
    m = re.search(
        r"with D2-D4: ([\d,]+) of ([\d,]+) sky-only .*?; ([\d,]+) of ([\d,]+) leaks", d1
    )
    a, b, c, d = (int(x.replace(",", "")) for x in m.groups())
    row = lambda s, k, planted, found, closed: {
        "set": s,
        "placed_on": k,
        "planted": planted,
        "found": found,
        "closed_by_rules": closed,
    }
    out = [
        row("first", "star scans only", None, b, a),
        row("first", "all scans", None, d, c),
    ]
    for s in [s for s in SETS if s != "first"]:
        for k, label in (("sky", "star scans only"), ("leak", "all scans")):
            t = sets[s]["test_signals"][k]
            # the fourth set's report keeps no count of those planted
            out.append(row(s, label, t.get("n"), t["planted_line_found"], t["closed"]))
    for k, label in (("sky", "star scans only"), ("leak", "all scans")):
        t = blind["tests"][k]
        out.append(
            row(
                "blind",
                label,
                t["planted"] - t["not_searched"],
                t["found"],
                t["found"] - t["open"],
            )
        )
    return out


def blind_tables(blind):
    led = sqlite3.connect(f"file:{LEDGER}?mode=ro", uri=True)
    more = {c["id"]: c for c in blind["cases"]}
    group = {i: n for n, g in enumerate(blind["groups"], 1) for i in g["cases"]}
    lines = [
        {
            "signal_id": cid,
            "galaxy": target,
            "observation": cad,
            "channel_mhz": block,
            "freq_mhz": freq,
            "drift_hz_s": drift,
            "snr": snr,
            "on_scans_above_controls": on,
            "off_scans_above_controls": off,
            "status": status,
            "verdict": verdict if status == "closed" else None,
            "reasons": joined(json.loads(why)) if status == "closed" else None,
            "open_group": group.get(cid),
            "flags": joined(more.get(cid, {}).get("flags")),
            "interference_signs": joined(more.get(cid, {}).get("rfi_signs")),
        }
        for cid, cad, target, block, freq, drift, snr, status, verdict, why, on, off in led.execute(
            "select case_id, cadence, target, block_mhz, freq_mhz, drift, snr, "
            "status, verdict, why, on_above, off_above from bl_extra "
            "order by target, freq_mhz, case_id"
        )
    ]
    blocks = [
        {
            "observation": cad,
            "channel_mhz": block,
            "galaxy": target,
            **{f"hits_on_scan_{i}": h for i, h in enumerate(json.loads(hits), 1)},
            **{f"crowded_on_scan_{i}": c for i, c in enumerate(json.loads(crowd), 1)},
            "lines": cases,
        }
        for cad, block, target, hits, crowd, cases in led.execute(
            "select cadence, block_mhz, target, hits, crowded, cases "
            "from bl_extra_blocks where error is null order by target, cadence, block_mhz"
        )
    ]
    return lines, blocks


def main(out):
    out.mkdir(parents=True)  # a folder that exists is not written over
    data = {s: load(f) for s, f in SETS.items()}
    blind, stars = load("blind"), load("stars")
    where = {s["k"]: (s["ra"], s["dec"]) for s in stars}
    # stars.json holds the stars of the observations the first search read; a
    # star only of the observations a wrong band label hid (the fourth set)
    # takes its place from the catalogue, as the others do
    for d in data.values():
        for c in d["cases"]:
            k = c["star"].upper()
            if k not in where and (at := positions.at(c["star"], c.get("mjd"))):
                where[k] = (round(at[0], 2), round(at[1], 2))
                stars.append({"k": k, "ra": where[k][0], "dec": where[k][1], "cases": []})
    stars.sort(key=lambda s: s["k"])

    signals, scans, readers = [], [], []
    for s, d in data.items():
        for c in d["cases"]:
            signals.append(signal_row(c, s, where))
            scans += scan_rows(c)
            readers += [
                {
                    "signal_id": c["id"],
                    "reader": n,
                    "says": r["says"],
                    "would_keep_open": r["open"],
                    "text": r["text"],
                }
                for n, r in enumerate(c.get("readers") or [], 1)
            ]
    for c in blind["cases"]:
        scans += scan_rows(c)
    lines, blocks = blind_tables(blind)

    # the tables against the totals the site shows
    n = Counter(r["status"] for r in signals)
    t1 = data["first"]["totals"]
    rest = [data[s]["totals"] for s in SETS if s != "first"]
    assert len(signals) == t1["examined"] + sum(t["examined"] for t in rest)
    assert n["open"] == t1["open_signals"] + sum(t["open"] for t in rest)
    assert n["closed"] == t1["closed"] + sum(t["closed"] for t in rest)
    assert n["no_data"] == t1["no_data"] + sum(t["no_data"] for t in rest)
    b, bt = Counter(r["status"] for r in lines), blind["totals"]
    assert (b["open"], b["closed"]) == (bt["open"], bt["closed"]), (b, bt)
    assert len(blocks) == bt["blocks"], (len(blocks), bt["blocks"])
    assert {r["signal_id"] for r in lines if r["status"] == "open"} == {
        c["id"] for c in blind["cases"]
    }
    ids = [r["signal_id"] for r in signals + lines]
    assert len(ids) == len(set(ids))
    assert all(r["ra_deg"] is not None for r in signals)

    write(out, "signals.csv", signals)
    write(out, "scans.csv", scans)
    write(out, "blind_lines.csv", lines)
    write(out, "blind_channels.csv", blocks)
    write(out, "test_signals.csv", test_rows(data, blind))
    write(
        out,
        "rules.csv",
        [
            {k: r.get(k) for k in ("id", "name", "plain", "tested")}
            for r in json.loads(RULES.read_text())
        ],
    )
    write(out, "ai_readers.csv", readers)
    write(
        out,
        "stars.csv",
        [
            {
                "star": s["k"],
                "ra_deg": s["ra"],
                "dec_deg": s["dec"],
                "signals": joined(s["cases"]),
            }
            for s in stars
        ],
    )

    with zipfile.ZipFile(out / "site_json.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for f in (*SETS.values(), "blind", "stars"):
            z.write(SRC / f"{f}.json", f"{f}.json")
    # one plot a signal, and the six scan strips of an open one; site_data keeps
    # plots of lines that later runs dropped, and those stay out
    shown = [r["signal_id"] for r in signals] + [c["id"] for c in blind["cases"]]
    still_open = {r["signal_id"] for r in signals + lines if r["status"] == "open"}
    n_plots = n_strips = 0
    with zipfile.ZipFile(out / "plots.zip", "w", zipfile.ZIP_STORED) as z:
        for cid in sorted(shown):
            p = SRC / "plots" / f"{cid}.webp"
            if p.exists():
                z.write(p, f"full/{cid}.webp")
                n_plots += 1
            strips = (SRC / "plots" / cid).glob("scan[1-6].webp")
            for q in sorted(strips) if cid in still_open else []:
                z.write(q, f"scans/{cid}/{q.name}")
                n_strips += 1
    assert n_plots == len(shown) - n["no_data"], (n_plots, len(shown))
    print(f"plots.zip: {n_plots:,} full plots, {n_strips:,} scan strips")

    counts = {
        "date": data["first"]["generated"],
        "examined": len(signals),
        "closed": n["closed"],
        "open": n["open"],
        "no_data": n["no_data"],
        "stars_with_signals": len({r["star"].upper() for r in signals}),
        "stars": len(stars),
        "blind_lines": len(lines),
        "blind_closed": b["closed"],
        "blind_open": b["open"],
        "blind_channels": len(blocks),
        "blind_planned": bt["planned"]["blocks"],
        "blind_galaxies": len({r["galaxy"] for r in blocks}),
        "blind_observations": len({r["observation"] for r in blocks}),
        "plots": n_plots,
        "strips": n_strips,
    }
    text = GUIDE.read_text().split("\n\n", 1)[1]  # without the note on top
    for k, v in counts.items():
        text = text.replace("{" + k + "}", f"{v:,}" if isinstance(v, int) else v)
    assert not re.search(r"\{\w+\}", text), re.findall(r"\{\w+\}", text)
    (out / "README.md").write_text(text)
    (out.parent / f"{out.name}.counts.json").write_text(json.dumps(counts, indent=1))
    print(json.dumps(counts))


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
