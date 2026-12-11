"""The public, read-only site: every case of the queue on its own page.

Two steps, so that the pages can be rebuilt without the working folders:

  python -m coldcase.site export   ledger, evidence and hit tables -> site_data/
  python -m coldcase.site build    site_data/ -> site/
  python -m coldcase.site all      both
  python -m coldcase.site mirror /coldcase   site/ -> site_mirror/, for an
                                   address under a path (a second copy)

`export` needs cases/ and data/ (this machine). `build` needs only site_data/
and coldcase/site_templates/. Nothing is sent anywhere; publishing is a
separate, manual step.
"""

import html
import json
import math
import os
import re
import shutil
import sqlite3
import sys
from collections import Counter, defaultdict
from datetime import UTC, datetime, timedelta

from . import positions
from .remote import ROOT

DATA = ROOT / "site_data"
OUT = ROOT / "site"
TPL = ROOT / "coldcase" / "site_templates"
EV = ROOT / "cases" / "evidence"
REPO = "https://github.com/luizpersechini/cold-case-seti"
F0, F1 = 1100.0, 2800.0
NAV = (
    ("open", "/open/", "Open events"),
    ("closed", "/closed/", "Closed cases"),
    ("second", "/second/", "Second set"),
    ("third", "/third/", "Third set"),
    ("sky", "/sky/", "Sky"),
    ("rules", "/rules/", "Rules"),
    ("atlas", "/atlas/", "Atlas"),
    ("errors", "/errors/", "Errors"),
    ("desk", "/desk/", "Desk"),
    ("about", "/about/", "About"),
)
# Sets counted apart from the 771, each from one round of tools/s3_pilot.py,
# with its own ids, file, pages and counts. pool and drawn are what the draw's
# plan printed; they are checked against the run's report once it exists.
#   second  round 3: signals the catalogue lists in all three on-star scans
#   third   round 4: the class of the 771 at S/N 15 to under 25
SETS = {
    "second": {
        "prefix": "s3r",
        "pool": 8632,
        "drawn": 289,
        "day": "2026-12-09",  # the day the set was measured
        "report": "s3_round3.json",
        "pool_key": "of those, S/N 25 or more",
        "pages": "s",  # case pages at /s/<id>/
    },
    "third": {
        "prefix": "s4a",
        "pool": 895,
        "drawn": 400,
        "day": "2026-12-10",
        "report": "s4_round4.json",
        "pool_key": "the queue's filters, S/N 15 to under 25",
        "pages": "t",
    },
}
PRESENT_MARGIN = 1.5  # S/N over the strongest control for a line to count as present
# set in build() from each set's test signals
MISSED = dict.fromkeys(SETS, "some of the")
# What the blind review of 9 December found; hand-written, counts from paper/REVIEW.md
REVIEWED = (
    "Two blind reviews of this set (9 December) found the counts nearly right and our "
    "reading too kind. Each of the nine that pass the test has a line at the predicted "
    "place in at least one off-star scan, eight in all three; in those eight the third "
    "scan, in a crowded spectrum, keeps the case open, because the off-star rule takes "
    "the worst scan and not a joint chance. We read them as most likely local, which no "
    "rule says. Test signals shared by two cases of one download are now counted once. Not above its controls toward other stars is not "
    "absent: in most of those scans a line is there, under stronger control windows. "
    "Three of the nine sit in a feature at 2200.93 MHz that the survey's tables list "
    "toward about 2,000 other stars, a count made after they were seen; two others in "
    "it with the same pattern were closed. Counting every test signal placed on the "
    "star where any line was found, 27 of 512 were wrongly closed. The rules D6, D8 and "
    "D9 were not run on this set. "
    '<a href="https://github.com/luizpersechini/cold-case-seti/blob/main/paper/REVIEW.md">'
    "The review</a>"
)
KINDS = {
    "local": "Shown to be local",
    "burst": "A burst, not a tone",
    "none": "Not found again",
    "no_data": "No public data",
}


def esc(x):
    return html.escape(str(x), quote=True)


# ---------------------------------------------------------------- export


def _date(mjd):
    t = datetime(1858, 11, 17) + timedelta(days=mjd)
    return t.strftime("%-d %b %Y, %H:%M UTC")


def _hms(s):
    h, m, x = re.match(r"(-?\d+)h(\d+)m([\d.]+)s", s).groups()
    return (int(h) + int(m) / 60 + float(x) / 3600) * 15


def _dms(s):
    sg, d, m, x = re.match(r"(-?)(\d+)d(\d+)m([\d.]+)s", s).groups()
    v = int(d) + int(m) / 60 + float(x) / 3600
    return -v if sg else v


def _stem(name):
    return name.rsplit("/", 1)[-1].split(".gpuspec")[0]


def _scans(b):
    out = []
    for s in b["scans"]:
        row = {"n": s["pos"] + 1, "role": s["role"], "source": s.get("source") or "?"}
        if "error" in s:
            row["error"] = True
            out.append(row)
            continue
        tr, cw = s.get("track") or {}, s.get("control_windows") or {}
        snr, mx = tr.get("snr"), cw.get("max_snr")
        above = s.get("track_exceeds_all_controls")
        if above is None:
            above = snr is not None and mx is not None and snr > mx
        row.update(snr=snr, ctrl=mx, above=bool(above))
        out.append(row)
    return out


def _base(cid, target, b, band_of):
    """What every case page shows, from the evidence bundle."""
    seed = b["seed"]
    row = next((s for s in b["scans"] if s["pos"] == seed.get("seed_pos")), None)
    scans = _scans(b)
    on = [s.get("snr") or 0 for s in scans if s["role"] == "ON" and not s.get("error")]
    rec = bool(seed.get("recovered"))
    band = None
    for s in b["scans"]:
        band = band_of.get(_stem(s.get("url") or ""))
        if band:
            break
    f = seed["freq_mhz"] if rec and seed.get("freq_mhz") else b["case"]["freq_mhz"]
    st = b.get("off_scans_stacked") or {}
    l1, l10 = b.get("lookalikes_1khz") or {}, b.get("lookalikes_10khz") or {}
    return {
        "id": cid,
        "star": target,
        "freq": round(f, 6),
        "drift": round(seed["drift"], 4)
        if rec and seed.get("drift") is not None
        else None,
        "found_again": rec,
        "mjd": (row or {}).get("mjd") or b["case"]["mjd"],
        "band": band or ("L" if f < 1850 else "S"),
        "strongest": max(on, default=None),
        "scans": scans,
        "off_summed": [st.get("sum_track_snr"), st.get("control_sum_max")]
        if st
        else None,
        "others_1khz": l1.get("other_targets", 0),
        "others_10khz": l10.get("other_targets", 0),
    }


def _summary(cid, name):
    p = EV / cid / name
    if not p.exists():
        return None
    try:
        return json.loads(p.read_text())["summary"]["text"]
    except (KeyError, ValueError):
        return None


def _stars(hits, per):
    """Where each star sits: from the catalogue, since the file headers give
    a wrong declination for most stars south of the equator (positions.py).
    A star the catalogue lacks takes the header of its first scan."""
    rows = hits.sql(
        "select s.source, s.ra, s.dec from cadences c "
        "join scans s using(file_id) where c.pos % 2 = 0 "
        "order by s.mjd, s.source, s.ra, s.dec"
    ).fetchall()
    pos = {}
    for name, ra, dec in rows:
        cat = positions.at(name, 57800.0)
        at = cat or (_hms(ra), _dms(dec))
        pos.setdefault(name.upper(), (round(at[0], 2), round(at[1], 2)))
    out = []
    for k, (ra, dec) in sorted(pos.items()):
        out.append({"k": k, "ra": ra, "dec": dec, "cases": per.get(k, [])})
    return out


def _plots(ids):
    from PIL import Image

    dst = DATA / "plots"
    dst.mkdir(parents=True, exist_ok=True)
    n = 0
    for cid in ids:
        src, out = EV / cid / "waterfall.png", dst / f"{cid}.webp"
        if not src.exists():
            continue
        if out.exists() and out.stat().st_mtime >= src.stat().st_mtime:
            continue
        im = Image.open(src).convert("RGB")
        im.save(out, "WEBP", quality=60, method=4)
        n += 1
    return n


def export():
    import duckdb

    from . import db, dossier, ledger

    led = sqlite3.connect(f"file:{ledger.PATH}?mode=ro", uri=True)
    hits = duckdb.connect(str(db.DB_PATH), read_only=True)
    band_of = {}
    for name, d in hits.sql("select name, dir from scans").fetchall():
        band_of[_stem(name)] = "L" if "Lband" in d else "S" if "Sband" in d else None

    cases = {}
    order = []
    for e in dossier.events(led):
        c = _base(e["id"], e["target"], e["bundle"], band_of)
        c.update(
            status="open",
            repeat=e["repeat"],
            session=e["session"],
            satellites=e["satellites"],
            probe=e["probe"],
            companions=e["companions"],
            flags=e["flags"],
            members=[m[0] for m in e["members"]],
            readers=[
                {
                    "label": label,
                    "says": dossier._rating(v)[1],
                    "open": v.get("verdict") == "unresolved",
                    "text": v.get("rationale") or "",
                }
                for label, v in e["reads"]
            ],
        )
        cases[c["id"]] = c
        order.append(c["id"])

    q = led.execute(
        "select case_id, target, status, note, freq_mhz, drift, mjd from queue "
        "order by case_id"
    ).fetchall()
    for cid, target, status, note, f, drift, mjd in q:
        if cid in cases:
            continue
        p = EV / cid / "evidence.json"
        if not p.exists():
            cases[cid] = {
                "id": cid,
                "star": target,
                "status": "closed",
                "kind": "no_data",
                "freq": round(f, 6),
                "drift": None,
                "found_again": False,
                "mjd": mjd,
                "band": "L" if f < 1850 else "S",
                "strongest": None,
                "scans": [],
                "why": [note or "no public data"],
                "rule": None,
            }
            continue
        c = _base(cid, target, json.loads(p.read_text()), band_of)
        if status == "open_member":
            c.update(status="member", parent=note)
        else:
            r = led.execute(
                "select verdict, evidence_refs from verdicts where case_id=? and "
                "agent='code' order by created desc limit 1",
                (cid,),
            ).fetchone()
            why = json.loads(r[1]) if r and r[1] else []
            t = " | ".join(why)
            if note in ("rfi_probable", "rfi_identified"):
                kind = "local"
            elif note == "not_recovered" or "no tone at the catalogue position" in t:
                kind = "none"
            else:
                kind = "burst"
            m = re.match(r"(D\d)", why[0]) if why else None
            c.update(
                status="closed",
                kind=kind,
                verdict=note,
                why=why,
                rule=m.group(1) if m else None,
                repeat=_summary(cid, "repeat.json"),
                session=_summary(cid, "session.json"),
                satellites=_summary(cid, "satellites.json"),
            )
        cases[cid] = c

    per = defaultdict(list)
    for c in cases.values():
        per[c["star"].upper()].append(c["id"])
    stars = _stars(hits, per)
    missing = [k for k in per if k not in {s["k"] for s in stars}]
    assert not missing, missing

    ids = sorted(cases)
    tot = Counter(
        c["status"] if c["status"] != "closed" else c["kind"] for c in cases.values()
    )
    out = {
        "generated": datetime.now(UTC).strftime("%Y-%m-%d"),
        "totals": {
            "examined": len(ids),
            "open_events": tot["open"],
            "open_signals": tot["open"] + tot["member"],
            "closed": tot["local"] + tot["burst"] + tot["none"],
            "no_data": tot["no_data"],
            "local": tot["local"],
            "burst": tot["burst"],
            "none": tot["none"],
        },
        "open_order": order,
        "cases": [cases[i] for i in ids],
    }
    DATA.mkdir(exist_ok=True)
    (DATA / "ledger.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    (DATA / "stars.json").write_text(json.dumps(stars, ensure_ascii=False))
    extra = [i for name in SETS for i in export_set(led, band_of, name)]
    n = _plots(ids + extra)
    print(out["totals"], f"; {len(stars)} stars; {n} plots written")


def export_set(led, band_of, name):
    """A set apart from the 771, written to site_data/<name>.json. Nothing of
    the 771 is read or changed. Returns the ids that have a page."""
    st = SETS[name]
    from . import dossier, triage

    try:
        rows = led.execute(
            "select case_id, target, freq_mhz, mjd, status, verdict, why from "
            "s3_pilot where case_id like ? order by case_id",
            (st["prefix"] + "%",),
        ).fetchall()
    except sqlite3.OperationalError:
        rows = []
    if not rows:
        return []
    cases, unread = [], 0
    for cid, target, f, mjd, status, verdict, why in rows:
        p = EV / cid / "evidence.json"
        if status == "no_data":
            cases.append(
                {
                    "id": cid,
                    "set": name,
                    "star": target,
                    "status": "closed",
                    "kind": "no_data",
                    "freq": round(f, 6),
                    "drift": None,
                    "found_again": False,
                    "mjd": mjd,
                    "band": "L" if f < 1850 else "S",
                    "strongest": None,
                    "scans": [],
                    "why": [why or "no public data"],
                    "rule": None,
                }
            )
            continue
        if status not in ("open", "closed") or not p.exists():
            unread += 1
            continue
        c = _base(cid, target, json.loads(p.read_text()), band_of)
        c["set"] = name
        why = json.loads(why) if why and why.startswith("[") else []
        flags = []
        if status == "open":
            # the later rules, with whatever follow-up checks exist by now
            dec = triage.decide_case(cid)
            if dec["status"] != "open":
                status, verdict = "closed", dec["verdict"]
                why = list(dec["direct_evidence"])
            else:
                flags = list(dec.get("flags", []))
        checks = {
            k: _summary(cid, f"{k}.json") for k in ("repeat", "session", "satellites")
        }
        if status == "open":
            c.update(
                status="open",
                flags=flags,
                members=[],
                readers=[
                    {
                        "label": label,
                        "says": dossier._rating(v)[1],
                        "open": v.get("verdict") == "unresolved",
                        "text": v.get("rationale") or "",
                    }
                    for label, v in dossier.readings(cid)
                ],
                **checks,
            )
        else:
            t = " | ".join(why)
            if verdict in ("rfi_probable", "rfi_identified"):
                kind = "local"
            elif verdict == "not_recovered" or "no tone at the catalogue position" in t:
                kind = "none"
            else:
                kind = "burst"
            m = re.match(r"(D\d+)", why[0]) if why else None
            c.update(
                status="closed",
                kind=kind,
                verdict=verdict,
                why=why,
                rule=m.group(1) if m else None,
                **checks,
            )
        cases.append(c)
    tot = Counter(c["status"] if c["status"] != "closed" else c["kind"] for c in cases)
    opens = [c for c in cases if c["status"] == "open"]
    rp = ROOT / "cases" / st["report"]
    summ = json.loads(rp.read_text())["summary"] if rp.exists() else {}
    if summ:
        assert summ["drawn"] >= st["drawn"] == summ["done"], summ
        assert summ["pool"][st["pool_key"]] == st["pool"], summ
    out = {
        "generated": datetime.now(UTC).strftime("%Y-%m-%d"),
        "totals": {
            "drawn": st["drawn"],
            "pool": st["pool"],
            "done": len(rows),
            "examined": len(cases) - tot["no_data"],
            "open": tot["open"],
            "closed": tot["local"] + tot["burst"] + tot["none"],
            "local": tot["local"],
            "burst": tot["burst"],
            "none": tot["none"],
            "no_data": tot["no_data"],
            "unread": unread,
            "open_all_three": sum(1 for c in opens if on_present(c) == 3),
            "open_unseen": sum(1 for c in opens if on_above(c) == 0),
            "read": sum(1 for c in opens if c["readers"]),
            "checked": {
                k: sum(1 for c in opens if c.get(k))
                for k in ("repeat", "session", "satellites")
            },
        },
        "test_signals": summ.get("test_signals") or {},
        "cases": cases,
    }
    (DATA / f"{name}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(f"{name} set:", out["totals"])
    return [c["id"] for c in cases]


# ----------------------------------------------------------------- build


def fnum(x, places):
    """A number with a real minus sign."""
    return f"{x:.{places}f}".replace("-", "−")


def fsign(x, places):
    return ("+" if x > 0 else "") + fnum(x, places)


def star(k):
    return re.sub(r"^(HIP|GJ|LHS|SO)", r"\1 ", k.upper())


def on_above(c):
    """On-star scans in which the line stands above every control window."""
    return sum(1 for s in c["scans"] if s["role"] == "ON" and s.get("above"))


def on_present(c):
    """On-star scans in which the line is PRESENT_MARGIN or more above its
    strongest control window. The definition of a candidate asks for this in
    all three; on_above takes any margin and is not that test."""
    return sum(
        1
        for s in c["scans"]
        if s["role"] == "ON"
        and s.get("snr") is not None
        and s.get("ctrl") is not None
        and s["snr"] - s["ctrl"] >= PRESENT_MARGIN
    )


def href(c):
    if c.get("set") in SETS:
        return f"/{SETS[c['set']]['pages']}/{c['id']}/"
    return f"/{'c' if c['status'] == 'closed' else 'e'}/{c['id']}/"


# The summary search engines and link previews show when a page has none of its own.
HOME_DESC = (
    "An independent second look at signals a search for extraterrestrial "
    "technology detected and discarded: each rechecked in the open data, "
    "closed only by a written rule, with hidden test signals to measure the rules."
)


def page(title, active, body, desc="", head=""):
    nav = "".join(
        f'<a href="{u}"{' aria-current="page"' if k == active else ""}>{esc(t)}</a>'
        for k, u, t in NAV
    )
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc or HOME_DESC)}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&amp;family=IBM+Plex+Sans:wght@400;500;600&amp;family=IBM+Plex+Serif:wght@400;500;600&amp;display=swap">
<link rel="stylesheet" href="/site.css">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Cold Case">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc or HOME_DESC)}">
<meta property="og:image" content="https://coldcaseseti.org/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Cold Case: 1,457 discarded signals examined, 1,148 explained, 307 still open, 9 pass our written candidate test">
<meta name="twitter:card" content="summary_large_image">
{head}</head>
<body>
<div class="wrap">
<header class="top">
<a class="brand" href="/">Cold Case</a>
<nav class="main" aria-label="Main">{nav}</nav>
</header>
{body}
<footer class="bottom">
<div>Not affiliated with Breakthrough Listen, the SETI Institute or UC Berkeley.</div>
<div>Data: Breakthrough Listen open data (Lebofsky et al. 2019) and the hit tables of Price et al. 2020. Code under the MIT licence. <a href="/data/ledger.json">The ledger as one file</a></div>
</footer>
</div>
</body>
</html>
"""


def write(path, text):
    p = OUT / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text)


def glyph(c, big=False):
    on = [s for s in c["scans"] if s["role"] == "ON"]
    off = [s for s in c["scans"] if s["role"] == "OFF"]
    n = lambda a: sum(1 for s in a if s.get("above"))
    alt = (
        f"Above its controls in {n(on)} of {len(on)} scans on the star and "
        f"{n(off)} of {len(off)} off it"
    )
    cells = "".join(f"<i{' class=f' if s.get('above') else ''}></i>" for s in on + off)
    return (
        f'<span class="glyph{" big" if big else ""}" role="img" '
        f'aria-label="{alt}">{cells}</span>'
    )


def strip(cases, mark=None, label=""):
    """All signals along the spectrum; the open ones carry a flag."""
    pos = lambda f: f"{(f - F0) / (F1 - F0) * 100:.3f}%"
    C, Op = Counter(), Counter()
    for c in cases:
        (Op if c["status"] in ("open", "member") else C)[round(c["freq"])] += 1
    op = lambda n: f"{min(1, 0.4 + 0.15 * n):.2f}"
    h = ['<div class="strip">']
    if mark is not None:
        tx = "-100%" if mark > 2500 else "0" if mark < 1400 else "-50%"
        h.append(
            f'<div class="strip-mark"><span style="left:{pos(mark)};'
            f'transform:translateX({tx})">{esc(label)}</span>'
            f'<b style="left:{pos(mark)}"></b></div>'
        )
    n_open = sum(Op.values())
    h.append(
        f'<div class="strip-band" role="img" aria-label="All {sum(C.values()) + n_open} '
        "signals placed by radio frequency from 1100 to 2800 MHz. The ones still open "
        'carry a flag above the band.">'
    )
    h += [
        f'<i style="left:{pos(f)};opacity:{op(n)}"></i>' for f, n in sorted(C.items())
    ]
    h += [
        f'<b style="left:{pos(f)}"><i style="opacity:{op(n)}"></i></b>'
        for f, n in sorted(Op.items())
    ]
    h.append('</div><div class="strip-axis">')
    for f in range(int(F0), int(F1) + 1, 100):
        x = "calc(100% - 1px)" if f == F1 else pos(f)
        h.append(f'<i style="left:{x}"></i>')
    for f in range(1200, int(F1) + 1, 200):
        tx = "-100%" if f == F1 else "-50%"
        h.append(f'<span style="left:{pos(f)};transform:translateX({tx})">{f}</span>')
    h.append(
        '</div><div class="strip-bands"><div class="l">L band · 1.10 to 1.90 GHz</div>'
        '<div class="s">S band · 1.80 to 2.80 GHz</div></div>'
    )
    h.append("</div>")
    return "".join(h)


def strip_legend(t):
    return (
        '<div class="strip-legend"><span><b class="a"></b>Flagged above the band: the '
        f"{t['open_signals']} still open, in {t['open_events']} events</span>"
        f'<span><b class="k"></b>In the band: all {t["examined"]}, darker where they '
        "pile up</span><span>Scale in MHz</span></div>"
    )


# --- the sky

R, EDGE = 46.0, -30.0


def _xy(ra, dec, extra=0.0):
    r = (90 - dec) / (90 - EDGE) * R + extra
    t = math.radians(ra)
    return 50 - r * math.sin(t), 50 - r * math.cos(t)


def _at(ra, dec, extra=0.0):
    x, y = _xy(ra, dec, extra)
    return f"left:{x:.3f}%;top:{y:.3f}%"


def sky_groups(stars, by):
    """(background, all closed, with an open event) for the disc."""
    bg, ex, op = [], [], []
    for s in stars:
        cs = [by[i] for i in s["cases"]]
        if not cs:
            bg.append(s)
            continue
        ev = sum(1 for c in cs if c["status"] == "open")
        sig = sum(1 for c in cs if c["status"] in ("open", "member"))
        s = dict(s, ev=ev, sig=sig, cl=sum(1 for c in cs if c["status"] == "closed"))
        (op if ev else ex).append(s)
    op.sort(key=lambda s: s["ev"])
    return bg, ex, op


def disc(stars, by, interactive=False, labels=()):
    bg, ex, op = sky_groups(stars, by)
    h = ['<div class="disc-bg"></div>']
    for hh in range(0, 24, 2):
        t = math.radians(hh * 15)
        a = math.degrees(math.atan2(-math.cos(t), -math.sin(t)))
        h.append(f'<i class="spoke" style="transform:rotate({a:.2f}deg)"></i>')
        h.append(f'<span class="hour" style="{_at(hh * 15, EDGE, 2.4)}">{hh}h</span>')
    for dc in (60, 30, 0):
        r = (90 - dc) / (90 - EDGE) * R
        h.append(
            f'<i class="ring{" eq" if dc == 0 else ""}" style="left:{50 - r:.3f}%;'
            f'top:{50 - r:.3f}%;width:{2 * r:.3f}%;height:{2 * r:.3f}%"></i>'
        )
        if interactive:
            h.append(
                f'<span class="dec" style="{_at(345, dc)}">'
                f"{'+' if dc > 0 else ''}{dc}°</span>"
            )
    if interactive:
        h.append(f'<span class="dec" style="{_at(345, EDGE, -2.2)}">−30°</span>')
    dg, ag, ln = math.radians(27.12825), 192.85948, 122.93192
    lon = 0.0
    while lon < 360:
        u = math.radians(ln - lon)
        dec = math.degrees(math.asin(math.cos(dg) * math.cos(u)))
        ra = ag + math.degrees(math.atan2(math.sin(u), -math.sin(dg) * math.cos(u)))
        if dec > EDGE + 1:
            h.append(f'<i class="mw" style="{_at(ra, dec)}"></i>')
        lon += 2.5
    h += [f'<i class="s0" style="{_at(s["ra"], s["dec"])}"></i>' for s in bg]
    if interactive:
        for s in ex:
            h.append(
                f'<button type="button" class="s1" data-k="{s["k"]}" style="'
                f'{_at(s["ra"], s["dec"])}" aria-label="{esc(star(s["k"]))}, '
                f'{s["cl"]} closed, none open"><i></i></button>'
            )
        for s in op:
            d = 7 + 2 * (s["ev"] - 1)
            h.append(
                f'<button type="button" class="s2" data-k="{s["k"]}" style="'
                f'{_at(s["ra"], s["dec"])}" aria-label="{esc(star(s["k"]))}, '
                f'{s["ev"]} open events"><i style="width:{d}px;height:{d}px"></i></button>'
            )
    else:
        h += [f'<i class="s1" style="{_at(s["ra"], s["dec"])}"></i>' for s in ex]
        for s in op:
            d = 5 + 1.5 * (s["ev"] - 1)
            h.append(
                f'<i class="s2" style="{_at(s["ra"], s["dec"])};width:{d}px;'
                f'height:{d}px"></i>'
            )
    pos = {s["k"]: s for s in ex + op}
    for k, text, side in labels:
        if k in pos:
            h.append(
                f'<span class="name {side}" style="{_at(pos[k]["ra"], pos[k]["dec"])}">'
                f"{esc(text)}</span>"
            )
    if interactive:
        h.append('<i class="sel" id="sel"></i>')
    return (
        f'<div class="disc{" live" if interactive else ""}"'
        + (
            ""
            if interactive
            else ' role="img" aria-label="Sky map of the survey stars with the north '
            "celestial pole at the centre. Stars with an open event are amber, stars "
            'with every examined signal closed are teal, the others are faint."'
        )
        + ">"
        + "".join(h)
        + "</div>"
    ), (len(bg), len(ex), len(op))


SKY_JS = """
(function () {
  var S = JSON.parse(document.getElementById('stars').textContent);
  var $ = function (id) { return document.getElementById(id); };
  function pos(s) {
    var h = s.ra / 15, hh = Math.floor(h), mm = Math.round((h - hh) * 60);
    if (mm === 60) { hh += 1; mm = 0; }
    return 'RA ' + hh + 'h ' + (mm < 10 ? '0' : '') + mm + 'm \\u00b7 Dec ' +
      (s.dec < 0 ? '\\u2212' : '+') + Math.abs(s.dec).toFixed(1) + '\\u00b0';
  }
  function pick(k) {
    var s = S[k]; if (!s) { return; }
    $('sel-name').textContent = s.name;
    $('sel-pos').textContent = pos(s);
    $('sel-ev').textContent = s.ev; $('sel-sig').textContent = s.sig; $('sel-cl').textContent = s.cl;
    $('sel-ev').className = 'mono ' + (s.ev ? 'amber' : 'sub');
    var ul = $('sel-cases'); ul.textContent = '';
    s.cases.forEach(function (c) {
      var a = document.createElement('a');
      a.href = c[1]; a.textContent = c[0]; a.className = 'mono ' + c[2];
      ul.appendChild(a);
    });
    var sel = $('sel'); sel.style.left = s.x; sel.style.top = s.y; sel.style.display = 'block';
    document.querySelectorAll('[data-pick]').forEach(function (b) {
      b.setAttribute('aria-pressed', b.getAttribute('data-pick') === k ? 'true' : 'false');
    });
  }
  document.querySelectorAll('[data-k]').forEach(function (b) {
    b.addEventListener('click', function () { pick(b.getAttribute('data-k')); });
  });
  document.querySelectorAll('[data-pick]').forEach(function (b) {
    b.addEventListener('click', function () { pick(b.getAttribute('data-pick')); });
  });
  pick(document.body.getAttribute('data-first') || Object.keys(S)[0]);
})();
"""

FILTER_JS = """
(function () {
  var rows = document.querySelectorAll('[data-g]'), n = document.getElementById('shown');
  document.querySelectorAll('[data-f]').forEach(function (b) {
    b.addEventListener('click', function () {
      var g = b.getAttribute('data-f'), k = 0;
      rows.forEach(function (r) {
        var on = g === 'all' || r.getAttribute('data-g') === g;
        r.hidden = !on; if (on) { k += 1; }
      });
      document.querySelectorAll('[data-f]').forEach(function (x) {
        x.setAttribute('aria-pressed', x === b ? 'true' : 'false');
      });
      n.textContent = k;
    });
  });
})();
"""


def build_sky(stars, by):
    labels = (
        ("HIP21421", "Aldebaran", "r"),
        ("HIP36357", "HIP 36357", "r"),
        ("HIP49841", "HIP 49841", "a"),
        ("HIP40774", "HIP 40774", "l"),
    )
    d, (n_bg, n_ex, n_op) = disc(stars, by, interactive=True, labels=labels)
    _, ex, op = sky_groups(stars, by)
    info = {}
    for s in ex + op:
        x, y = _xy(s["ra"], s["dec"])
        cs = sorted(
            (by[i] for i in s["cases"]),
            key=lambda c: (c["status"] == "closed", c["id"]),
        )
        info[s["k"]] = {
            "name": star(s["k"]) + (" (Aldebaran)" if s["k"] == "HIP21421" else ""),
            "ra": s["ra"],
            "dec": s["dec"],
            "ev": s["ev"],
            "sig": s["sig"],
            "cl": s["cl"],
            "x": f"{x:.3f}%",
            "y": f"{y:.3f}%",
            "cases": [
                [c["id"], href(c), "teal" if c["status"] == "closed" else "amber"]
                for c in cs
            ],
        }
    top = sorted(op, key=lambda s: (-s["ev"], -s["sig"]))[:6]
    rows = "".join(
        f'<button type="button" data-pick="{s["k"]}" aria-pressed="false"><span>'
        f"{'Aldebaran' if s['k'] == 'HIP21421' else esc(star(s['k']))}</span>"
        f'<span class="mono">{s["ev"]} event{"s" if s["ev"] != 1 else ""}, '
        f"{s['sig']} signal{'s' if s['sig'] != 1 else ''}</span></button>"
        for s in top
    )
    ald = info.get("HIP21421")
    body = f"""
<section class="hero">
<h1>Where the telescope was pointing</h1>
<p>The {len(stars):,} stars in the survey tables, each placed where it sits in the sky. Amber marks a star with at least one open event. Teal marks a star whose examined signals are all closed. Pick a star to see its cases.</p>
</section>
<section class="skywrap">
<div class="skymap">{d}
<p class="cap">North celestial pole at the centre. Hours of right ascension around the rim, declination on the rings.</p>
</div>
<div class="skyside">
<div class="selbox">
<div class="small sub">Selected star</div>
<div class="selname" id="sel-name"></div>
<div class="mono small sub" id="sel-pos"></div>
<div class="rows">
<div><span>Open events</span><span class="mono" id="sel-ev"></span></div>
<div><span>Signals in them</span><span class="mono" id="sel-sig"></span></div>
<div><span>Signals closed</span><span class="mono teal" id="sel-cl"></span></div>
</div>
<div class="selcases" id="sel-cases"></div>
</div>
<div class="key">
<div><span class="chip"><i class="k2"></i></span><span><strong>{n_op} stars</strong> with an open event. A larger mark means more events</span></div>
<div><span class="chip"><i class="k1"></i></span><span><strong>{n_ex} stars</strong> whose examined signals are all closed</span></div>
<div><span class="chip"><i class="k0"></i></span><span><strong>{n_bg} stars</strong> with no signal examined yet</span></div>
<div><span class="chip"><i class="km"></i><i class="km"></i><i class="km"></i></span><span>The plane of the Milky Way</span></div>
</div>
<div class="toplist"><div class="small sub">Most open events</div>{rows}</div>
</div>
</section>
<section class="two last">
<h2>How to read it</h2>
<div class="rows text">
<div>A mark is where the telescope pointed, not where a signal came from. Interference near the telescope shows up whichever star is in the beam, so most marks say more about the day than about the star.</div>
<div>If the open events came from one part of the sky they would bunch together here. We have not tested for that. The map is for looking. It is not a result.</div>
{f"<div>The star with the most open signals is HIP 21421, which is Aldebaran: {ald['ev']} events and {ald['sig']} signals, all in one observation.</div>" if ald else ""}
<div>The edge of the map is 30° south of the celestial equator. The most southerly star in these tables sits at {fnum(min(s["dec"] for s in stars), 0)}°.</div>
</div>
</section>
<script type="application/json" id="stars">{json.dumps(info)}</script>
<script>{SKY_JS}</script>
"""
    text = page("Sky map · Cold Case", "sky", body)
    write("sky/index.html", text.replace("<body>", '<body data-first="HIP36357">'))
    return n_bg, n_ex, n_op


# --- case pages

RULES = (
    json.loads((TPL / "rules.json").read_text())
    if (TPL / "rules.json").exists()
    else []
)


def rule(rid):
    r = next((x for x in RULES if x["id"] == rid), None)
    if not r:
        return None
    tested = r["tested"]
    if tested.lower().startswith("as d1"):
        tested = next(x for x in RULES if x["id"] == "D1")["tested"]
    return dict(r, tested=tested)


def _notes():
    """Hand-written notes for single cases: site_templates/notes/<id>.html,
    first line `# Title`, the rest HTML. They are the only text on a case
    page that the rules' code did not write."""
    out = {}
    for p in sorted((TPL / "notes").glob("*.html")):
        head, _, body = p.read_text().partition("\n")
        out[p.stem] = (head.lstrip("# ").strip(), body.strip())
    return out


NOTES = _notes()


def _facts(c):
    items = [
        ("Frequency", f"{c['freq']:.6f} MHz"),
        (
            "Drift",
            f"{fsign(c['drift'], 4)} Hz/s"
            if c.get("drift") is not None
            else "not measured",
        ),
        ("Observed", _date(c["mjd"])),
        ("Telescope", f"Green Bank, {c['band']} band"),
        (
            "Strongest",
            f"{c['strongest']:,.1f} × noise" if c.get("strongest") else "not measured",
        ),
    ]
    return (
        '<section class="facts">'
        + "".join(
            f'<div><div class="label">{k}</div><div class="mono">{esc(v)}</div></div>'
            for k, v in items
        )
        + "</section>"
    )


def _scan_table(c):
    if not c["scans"]:
        return ""
    h = [
        (
            '<table class="scans"><thead><tr><th>#</th><th>Pointing</th><th class="r">'
            '× noise</th><th class="r">Strongest control</th><th>Above controls</th>'
            "</tr></thead><tbody>"
        )
    ]
    for s in c["scans"]:
        where = (
            f"<strong>On</strong> · {esc(star(s['source']))}"
            if s["role"] == "ON"
            else f"Off · {esc(star(s['source']))}"
        )
        if s.get("error"):
            h.append(
                f"<tr><td>{s['n']}</td><td>{where}</td><td colspan=3 class=sub>"
                "not measured</td></tr>"
            )
            continue
        num = lambda v: "–" if v is None else f"{v:,.1f}"
        h.append(
            f"<tr><td>{s['n']}</td><td>{where}</td><td class='r mono'>{num(s['snr'])}"
            f"</td><td class='r mono'>{num(s['ctrl'])}</td><td>"
            f"{'<strong>Yes</strong>' if s['above'] else 'No'}</td></tr>"
        )
    h.append("</tbody></table>")
    return "".join(h)


def _cap(x):
    x = str(x)
    return x[:1].upper() + x[1:]


def _checks(c):
    rows = []
    if c.get("off_summed") and c["off_summed"][0] is not None:
        a, b = c["off_summed"]
        rows.append(
            (
                "Off the star, the three scans summed",
                f"{a} against {b} at the strongest control position",
            )
        )
    for k, label in (
        ("repeat", "Same star, another day"),
        ("session", "Other stars, same half hour"),
        ("probe", "Other stars, the days around"),
        ("satellites", "Satellites near the line of sight"),
        ("companions", "Lines elsewhere that follow it"),
    ):
        if c.get(k):
            rows.append((label, _cap(c[k])))
    if "others_1khz" in c:
        rows.append(
            (
                "Catalogue signals toward other stars",
                f"{c['others_1khz']} stars within 1 kHz, {c['others_10khz']} within 10 kHz",
            )
        )
    return (
        '<div class="rows kv">'
        + "".join(
            f"<div><span>{esc(k)}</span><span>{esc(v)}</span></div>" for k, v in rows
        )
        + "</div>"
    )


def _plot(c, has_plot):
    if not has_plot:
        return ""
    return f"""<section class="two">
<div><h2>The six scans</h2><a href="/plots/{c["id"]}.webp">Open the full plot</a></div>
<div><a href="/plots/{c["id"]}.webp"><img class="plot" loading="lazy" src="/plots/{c["id"]}.webp" width="990" height="1364" alt="Frequency against time for the six scans of {c["id"]}, in the order observed."></a>
<p class="cap left">Six scans of about five minutes, in the order observed: on the star, off it, and so on. Frequency runs left to right, time runs down. The red triangles on the panel edges mark where the line was predicted. They are annotation, not data.</p></div>
</section>"""


def case_page(c, by, cases, has_plot):
    name = star(c["star"])
    title = f"{name} at {c['freq']:.3f} MHz"
    is_open = c["status"] in ("open", "member")
    second = c.get("set") in SETS
    on = [s for s in c["scans"] if s["role"] == "ON" and not s.get("error")]
    off = [s for s in c["scans"] if s["role"] == "OFF" and not s.get("error")]
    k_on, k_off = sum(s["above"] for s in on), sum(s["above"] for s in off)
    if c.get("drift") is None:
        lead = "No line was found again at the catalogued place."
    else:
        lead = (
            "A narrow line with no measurable drift."
            if abs(c["drift"]) < 0.00005
            else f"A narrow line drifting at {fsign(c['drift'], 2)} Hz/s."
        ) + (
            f" It stands above its controls in {k_on} of {len(on)} scans on the star "
            f"and in {k_off} of {len(off)} off it."
        )
    if is_open:
        crumb = '<a href="/open/">Open events</a>'
        status = (
            '<div class="status open"><i></i><strong>Open</strong>'
            "<span>Not explained by these checks</span></div>"
        )
        extra = ""
        if c["scans"] and k_on == 0:
            extra = (
                '<p class="note"><span class="pill amberpill">Not above its controls</span> '
                "The line does not stand above its strongest control window in any "
                "on-star scan. No rule closes it, so it stays open, but there is "
                "little here to explain.</p>"
            )
        if second and on_present(c) == len(on) == 3:
            extra = (
                '<p class="note">The line stands 1.5 or more above its strongest '
                "control in all three on-star scans and in no off-star scan, and no "
                "rule that was run closes it (three were not run on this set). That "
                "is this project's written "
                "definition of a candidate, and it says little: there is one "
                f"observation, and beside the cases of this set the rules left open "
                f"{MISSED[c['set']]} test signals placed in every scan, as local "
                f'interference would be. <a href="/{c["set"]}/">About this set</a></p>'
            )
        if c["status"] == "member":
            p = by.get(c["parent"])
            extra += (
                f'<p class="note">One line of a group. The event is filed under '
                f'<a href="{href(p)}">{p["id"]}</a>, its strongest line.</p>'
                if p
                else ""
            )
    else:
        crumb = '<a href="/closed/">Closed cases</a>'
        r = rule(c.get("rule"))
        if c["kind"] == "no_data":
            head, sub, lead = (
                "No public data",
                "Not examined",
                (
                    "The public archive lists no file for any of the six scans, so this "
                    "signal could not be measured again."
                ),
            )
        elif r and c["kind"] != "none":
            head, sub = f"Closed by rule {r['id']}", r["name"]
        elif r:
            head, sub = f"Closed by rule {r['id']}", "No tone at the catalogued place"
        else:
            head, sub = "Closed", KINDS[c["kind"]]
        status = (
            f'<div class="status closed"><i></i><strong>{esc(head)}</strong>'
            f"<span>{esc(sub)}</span></div>"
        )
        extra = ""
        if c["kind"] == "none":
            extra = (
                '<p class="note">No line was found at the catalogued place. That is '
                "common: the same search finds only 74% of ordinary catalogued "
                'signals. <a href="/rules/">How cases are closed</a></p>'
            )
        elif r:
            extra = (
                f'<p class="note"><span class="pill">{r["id"]}</span> {esc(r["plain"])} '
                f'<span class="sub">How it was tested: {esc(r["tested"])}.</span> '
                '<a href="/rules/">All rules</a></p>'
            )
    if second:
        crumb = f'<a href="/{c["set"]}/">{c["set"].capitalize()} set</a>'
    h = [
        f'<div class="crumb mono">{crumb} / {c["id"]}</div>',
        '<section class="casehead">',
        status,
        f"<h1>{esc(title)}</h1>",
        f'<div class="leadrow"><p class="lead">{esc(lead)}</p>',
        (
            f'<div class="glyphbox">{glyph(c, big=True)}<div class="small sub">'
            "<div>on the star</div><div>off the star</div></div></div>"
            if c["scans"]
            else ""
        ),
        "</div>",
        extra,
        "</section>",
        _facts(c),
        f'<section class="pad">{strip(cases, mark=c["freq"], label=f"{c['freq']:.3f} MHz")}</section>',
    ]
    if not is_open and c.get("why") and c["kind"] != "no_data":
        h.append(
            '<section class="two"><h2>The evidence that closed it</h2><div class="rows text">'
            + "".join(f"<div>{esc(w)}</div>" for w in c["why"])
            + '<div class="sub small">These lines are written by the rule\'s code, '
            "not by a person.</div></div></section>"
        )
    h.append(_plot(c, has_plot))
    if c["scans"]:
        h.append(
            f'<section class="two"><h2>Scan by scan</h2><div>{_scan_table(c)}'
            '<p class="cap left">Each scan is compared with about 45 control positions '
            "beside the line. “Above controls” means the line is stronger than "
            "every one of them.</p></div></section>"
        )
        h.append(
            f'<section class="two"><h2>{"Checks done" if is_open else "Other checks"}'
            f"</h2>{_checks(c)}</section>"
        )
    note = NOTES.get(c["id"])
    if note:
        h.append(
            f'<section class="two"><h2>{esc(note[0])}</h2><div class="handnote">{note[1]}'
            '<p class="sub small">Written by hand, not by the rules.</p></div></section>'
        )
    if c.get("flags"):
        h.append(
            '<section class="two"><h2>Flagged, not closed</h2><div class="rows text flag">'
            + "".join(f"<div>{esc(_cap(x))}</div>" for x in c["flags"])
            + "</div></section>"
        )
    if c.get("members"):
        h.append(
            '<section class="two"><h2>Other lines of this event</h2><div class="rows kv">'
            + "".join(
                f'<div><span><a class="mono" href="{href(by[m])}">{m}</a></span>'
                f'<span class="mono">{by[m]["freq"]:.6f} MHz</span></div>'
                for m in c["members"]
                if m in by
            )
            + "</div></section>"
        )
    if c.get("readers"):
        h.append(
            '<section class="two"><h2>Two AI readers</h2><div><p>Readers only rank the '
            "open events. They cannot close one.</p>"
            + "".join(
                f"<details><summary><strong>{esc(r['label'])}:</strong> "
                f"{'priority ' + esc(r['says']) if r['open'] else 'would close it as ' + esc(r['says']) + '; the rules did not confirm that'}"
                f"</summary><p class='small'>{esc(r['text'])}</p></details>"
                for r in c["readers"]
            )
            + "</div></section>"
        )
    h.append('<div class="endpad"></div>')
    return page(
        f"{c['id']}: {title} · Cold Case",
        c["set"] if second else "open" if is_open else "closed",
        "\n".join(x for x in h if x),
        desc=f"{('Open signal' if second else 'Open event') if is_open else 'Closed case'} "
        f"{c['id']}: {title}. {lead}",
    )


def _filters(label, options, total):
    return (
        f'<section class="filters"><div role="group" aria-label="{label}">'
        f'<span class="sub">{label}</span>'
        + "".join(
            f'<button type="button" data-f="{k}" aria-pressed="{"true" if k == "all" else "false"}">'
            f"{esc(t)}</button>"
            for k, t in options
        )
        + f'</div><div class="mono small sub">Showing <span id="shown">{total}</span> '
        f"of {total}</div></section>"
    )


def build_open(d, by):
    evs = [by[i] for i in d["open_order"]]
    unseen = sum(1 for c in evs if not on_above(c))
    t = d["totals"]
    rows = []
    for c in evs:
        fl = c.get("flags") or []
        flag = (
            _cap(fl[0]) + (f" (+{len(fl) - 1} more)" if len(fl) > 1 else "")
            if fl
            else ""
        )
        rows.append(
            f'<div class="tr" data-g="{c["band"]}"><div class="mono"><a href="{href(c)}">'
            f"{c['id']}</a></div><div>{esc(star(c['star']))}</div>"
            f'<div class="mono r">{c["freq"]:.3f}</div>'
            f'<div class="mono r">{fsign(c["drift"], 3) if c.get("drift") is not None else ""}</div>'
            f"<div>{glyph(c)}</div>"
            f'<div class="mono r">{c["strongest"]:,.1f}</div>'
            f'<div class="sub">{esc(_cap(c["repeat"]))}</div>'
            f'<div class="sub">{esc(_cap(c["session"]))}</div>'
            f'<div class="amber">{esc(flag)}</div></div>'
        )
    body = f"""
<section class="hero">
<h1>Open events</h1>
<p>{t["open_events"]} events, {t["open_signals"]} signals. Each was measured again, and none of the nine rules found direct evidence that it is local. That is all “open” means. {unseen} of the events do not stand above their control windows in any on-star scan. One observation cannot show more.</p>
</section>
<section class="pad">{strip(d["cases"])}{strip_legend(t)}</section>
{_filters("Band", (("all", "All"), ("L", "L, 1.10 to 1.90 GHz"), ("S", "S, 1.80 to 2.80 GHz")), len(evs))}
<section class="tablewrap"><div class="table open">
<div class="tr th"><div>Case</div><div>Star</div><div class="r">MHz</div><div class="r">Drift, Hz/s</div><div>Scans</div><div class="r">Strongest</div><div>Another day</div><div>Other stars, same half hour</div><div>Flagged, not closed</div></div>
{"".join(rows)}
</div></section>
<section class="legendrow">
<div><span class="glyph big" aria-hidden="true"><i class="f"></i><i class="f"></i><i></i><i></i><i></i><i></i></span><div><strong>Scans.</strong> Top row: the three scans on the star. Bottom row: the three off it. Filled where the line stood above its control windows.</div></div>
<div><strong>Strongest.</strong> The line's strength in its best scan, in multiples of the noise.</div>
</section>
<script>{FILTER_JS}</script>
"""
    write("open/index.html", page("Open events · Cold Case", "open", body))


def build_closed(d, by):
    cl = [c for c in d["cases"] if c["status"] == "closed"]
    cl.sort(key=lambda c: (c["kind"] == "no_data", c["id"]))
    t = d["totals"]
    rows = []
    for c in cl:
        r = c.get("rule") or ("–")
        why = (c.get("why") or [""])[0]
        why = re.sub(r"^D\d: ", "", why)
        more = len(c.get("why") or []) - 1
        rows.append(
            f'<div class="tr" data-g="{c["kind"]}"><div class="mono"><a href="{href(c)}">'
            f"{c['id']}</a></div><div>{esc(star(c['star']))}</div>"
            f'<div class="mono r">{c["freq"]:.3f}</div>'
            f'<div class="mono r">{fsign(c["drift"], 3) if c.get("drift") is not None else ""}</div>'
            f"<div>{glyph(c) if c['scans'] else ''}</div>"
            f'<div class="mono">{r}</div>'
            f'<div class="sub">{esc(_cap(why))}{f" (+{more} more)" if more > 0 else ""}</div></div>'
        )
    opts = (
        ("all", "All"),
        ("local", f"Shown to be local, {t['local']}"),
        ("burst", f"A burst, not a tone, {t['burst']}"),
        ("none", f"Not found again, {t['none']}"),
    )
    body = f"""
<section class="hero">
<h1>Closed cases</h1>
<p>{t["closed"]} of the {t["examined"]} signals are closed, each by a rule that is code. {t["local"]} were shown to be local. {t["burst"]} were a burst and not a steady tone. {t["none"]} were not found again at the catalogued place. {t["no_data"]} more have no public data and come last in the list.</p>
</section>
{_filters("Closed as", opts, len(cl))}
<section class="tablewrap"><div class="table closed">
<div class="tr th"><div>Case</div><div>Star</div><div class="r">MHz</div><div class="r">Drift, Hz/s</div><div>Scans</div><div>Rule</div><div>What the rule found</div></div>
{"".join(rows)}
</div></section>
<section class="legendrow">
<div><span class="glyph big" aria-hidden="true"><i class="f"></i><i></i><i class="f"></i><i></i><i class="f"></i><i></i></span><div><strong>Scans.</strong> Top row: the three scans on the star. Bottom row: the three off it. Filled where the line stood above its control windows.</div></div>
<div><strong>Rule.</strong> The rule whose evidence closed the case. <a href="/rules/">Each rule and how often it is wrong</a></div>
</section>
<script>{FILTER_JS}</script>
"""
    write("closed/index.html", page("Closed cases · Cold Case", "closed", body))


# The words that differ between the sets; {t[...]} are the set's totals.
SET_TEXT = {
    "second": {
        "note": 'A <a href="/second/">second set</a> of {drawn} discarded signals, '
        "the kind listed in all three scans on the star,",
        "h1": "A second set: signals seen in all three scans",
        "intro": "The 771 are signals the catalogue lists in one or two of the three "
        "scans on the star. These are the other kind of near miss: listed in all "
        "three, and discarded by the survey because an off-star scan held a signal "
        "within 1.2 kHz, though not on the line's own track. The catalogue holds "
        "{pool:,} of them at S/N 25 or more, inside the receiver band and drifting "
        "under 3.9 Hz/s.",
        "desc": "A second set of discarded signals, the ones catalogued in all three "
        "on-star scans, measured again with the same rules and counted apart "
        "from the 771.",
        "reviewed": REVIEWED,
    },
    "third": {
        "note": 'A <a href="/third/">third set</a> of {drawn} discarded signals, '
        "the kind of the 771 but just below its cut, at S/N 15 to 25,",
        "h1": "A third set: signals just below the cut",
        "intro": "The 771 are signals the catalogue lists in one or two of the three "
        "scans on the star at S/N 25 or more. These are the same kind just under "
        "that cut, at S/N 15 to 25, with the same filters: inside the receiver "
        "band, drifting under 3.9 Hz/s, no more than one off-star signal nearby, "
        "and in a scan with no more than 20 catalogued hits. The catalogue holds "
        "{pool:,} of them.",
        "desc": "A third set of discarded signals, the kind of the 771 at S/N 15 to "
        "25, just below its cut, measured again with the same rules and counted "
        "apart from the 771.",
        "reviewed": "",
    },
}


def home_totals(t, names):
    """The home page's big numbers: the 771 and the sets measured apart
    (names, in order), added together, and one line that splits them again.
    Counts are of signals; a set's open case is one signal."""
    sets = {}
    for name in names:
        f = DATA / f"{name}.json"
        if f.exists():
            sets[name] = json.loads(f.read_text())["totals"]
    ex = t["examined"] + sum(x["examined"] for x in sets.values())
    closed = t["closed"] + sum(x["closed"] for x in sets.values())
    open_ = t["open_signals"] + sum(x["open"] for x in sets.values())
    cand = sum(x["open_all_three"] for x in sets.values())  # none among the 771
    assert closed + open_ + t["no_data"] == ex, (closed, open_, t["no_data"], ex)
    with_cand = [n for n, x in sets.items() if x["open_all_three"]]
    where = (
        " and ".join(f'the <a href="/{n}/">{n} set</a>' for n in with_cand)
        if with_cand
        else "no set"
    )
    parts = [
        f'<a href="/open/">the 771</a>: {t["examined"]} examined, {t["closed"]} explained, '
        f'{t["open_signals"]} open, 0 pass the candidate test'
    ]
    for n, x in sets.items():
        parts.append(
            f'<a href="/{n}/">{n} set</a>, {x["drawn"]} drawn from {x["pool"]:,}: '
            f'{x["examined"]} examined, {x["closed"]} explained, {x["open"]} open, '
            f'{x["open_all_three"]} pass the candidate test'
        )
    return dict(
        all_examined=f"{ex:,}",
        all_closed=f"{closed:,}",
        all_open=f"{open_:,}",
        all_cand=cand,
        all_sets=1 + len(sets),
        all_cand_where=where,
        all_split=" · ".join(parts),
    )


def set_note(name, d2):
    """The line on the home page's list of changes."""
    t = d2["totals"]
    day = datetime.strptime(SETS[name]["day"], "%Y-%m-%d")
    cand = (
        f" Of the open ones, {t['open_all_three']} pass our written test for a "
        "candidate and are listed with the rest."
        if t["open_all_three"]
        else ""
    )
    return f"""<div style="display: flex; flex-wrap: wrap; gap: 4px 32px; padding: 14px 0; border-top: 1px solid #c6cac7">
<div style="font-family: &quot;IBM Plex Mono&quot;, monospace; font-size: 14px; color: #5a5f6b; flex: none; width: 110px">{day.day} {day:%b %Y}</div>
<div style="flex: 1 1 320px; min-width: 0">{SET_TEXT[name]["note"].format(drawn=t["drawn"])} went through the same rules: {t["closed"]} closed, {t["open"]} open.{cand} Counted apart from the 771.</div>
</div>"""


def build_set(name, d2):
    """The list page of a set apart from the 771."""
    cs, t = d2["cases"], d2["totals"]
    tx = SET_TEXT[name]
    cs = sorted(
        cs, key=lambda c: (c["status"] != "open", c.get("kind") == "no_data", c["id"])
    )
    rows = []
    for c in cs:
        if c["status"] == "open":
            g, r = "open", "open"
            fl = c.get("flags") or []
            what = _cap(fl[0]) if fl else "No rule found evidence that it is local"
            more = len(fl) - 1
        else:
            g, r = c["kind"], c.get("rule") or "–"
            what = re.sub(r"^D\d+: ", "", (c.get("why") or [""])[0])
            what, more = _cap(what), len(c.get("why") or []) - 1
        rows.append(
            f'<div class="tr" data-g="{g}"><div class="mono"><a href="{href(c)}">'
            f"{c['id']}</a></div><div>{esc(star(c['star']))}</div>"
            f'<div class="mono r">{c["freq"]:.3f}</div>'
            f'<div class="mono r">{fsign(c["drift"], 3) if c.get("drift") is not None else ""}</div>'
            f"<div>{glyph(c) if c['scans'] else ''}</div>"
            f'<div class="mono">{r}</div>'
            f'<div class="{"amber" if g == "open" and c.get("flags") else "sub"}">'
            f"{esc(what)}{f' (+{more} more)' if more > 0 else ''}</div></div>"
        )
    opts = [("all", "All"), ("open", f"Open, {t['open']}")] + [
        (k, f"{label}, {t[k]}")
        for k, label in (
            ("local", "Shown to be local"),
            ("burst", "A burst, not a tone"),
            ("none", "Not found again"),
        )
        if t[k]
    ]
    ts = d2.get("test_signals") or {}
    sky, leak = ts.get("sky") or {}, ts.get("leak") or {}
    tested = ""
    if sky.get("planted_line_found") and leak.get("planted_line_found"):
        tested = (
            f" Test signals were hidden beside these cases as beside the others: the "
            f"rules wrongly closed {sky['closed']} of {sky['planted_line_found']} placed on "
            f"the star only, and caught {leak['closed']} of "
            f"{leak['planted_line_found']} placed in every scan, as local "
            f"interference would be. The rest of those stayed open, so an open case "
            f"here may well be local."
        )
    left = ""
    if t["no_data"] or t["unread"]:
        why = []
        if t["no_data"]:
            why.append((t["no_data"], "a scan with no public file"))
        if t["unread"]:
            why.append((t["unread"], "a scan that could not be read"))
        n = t["no_data"] + t["unread"]
        if len(why) == 1:
            left = (
                f" The other {n} of the {t['drawn']} {'has' if n == 1 else 'have'} "
                f"{why[0][1]} and {'was' if n == 1 else 'were'} not examined."
            )
        else:
            left = (
                f" Of the other {n} of the {t['drawn']}, "
                + " and ".join(f"{k} {'has' if k == 1 else 'have'} {w}" for k, w in why)
                + "; none was examined."
            )
    cand = (
        f"Of the open ones, {t['open_all_three']} stand 1.5 or more above their "
        "strongest control in all three on-star scans, which is this project's "
        "written definition of a candidate. They are listed with the rest."
        if t["open_all_three"]
        else "None of the open ones stands 1.5 or more above its strongest control "
        "in all three on-star scans, which is this project's written definition "
        "of a candidate."
    )
    ck = t["checked"]
    if ck["repeat"] == ck["session"] == ck["satellites"] == t["read"] == t["open"]:
        checked = (
            "Every open one was then looked for on the star's other days, toward "
            "other stars in the same half hour and against satellite orbits, and "
            "was read by the two AI readers (one model in two roles)."
        )
    else:
        checked = (
            f"Checks on the open ones so far: another day for {ck['repeat']}, other "
            f"stars in the same half hour for {ck['session']}, satellites for "
            f"{ck['satellites']}. Read by the two AI readers: {t['read']}."
        )
    body = f"""
<section class="hero">
<h1>{tx["h1"]}</h1>
<p>{tx["intro"].format(pool=t["pool"])} {t["drawn"]} were drawn at random by a rule written before any was measured: at most two per star and ten in any 10 MHz. {t["closed"]} are closed and {t["open"]} are open.{left} They are counted apart from the 771.</p>
<p>{cand} {t["open_unseen"]} do not stand above their controls in any scan.{tested}</p>
<p class="sub">{checked}</p>
{f'<p class="sub">{tx["reviewed"]}</p>' if tx["reviewed"] else ""}
</section>
<section class="pad">{strip(cs)}</section>
{_filters("Outcome", opts, len(cs))}
<section class="tablewrap"><div class="table closed">
<div class="tr th"><div>Case</div><div>Star</div><div class="r">MHz</div><div class="r">Drift, Hz/s</div><div>Scans</div><div>Rule</div><div>What was found</div></div>
{"".join(rows)}
</div></section>
<section class="legendrow">
<div><span class="glyph big" aria-hidden="true"><i class="f"></i><i></i><i class="f"></i><i></i><i class="f"></i><i></i></span><div><strong>Scans.</strong> Top row: the three scans on the star. Bottom row: the three off it. Filled where the line stood above its control windows.</div></div>
<div><strong>Rule.</strong> The rule whose evidence closed the case. <a href="/rules/">Each rule and how often it is wrong</a></div>
</section>
<script>{FILTER_JS}</script>
"""
    write(
        f"{name}/index.html",
        page(f"{tx['h1']} · Cold Case", name, body, desc=tx["desc"]),
    )


KIND_TEXT = {
    "scout": "Look outside our data for a source that could explain an open signal. Web only.",
    "read": "Read ten blinded briefs. Some are test signals with known answers.",
    "refute": "Try to show that a closure near its limit does not hold.",
}
JOIN_LINE = "Read https://coldcaseseti.org/join.txt and follow it."
# the Desk's live API (worker/desk-api); DESK_API points a local build at
# `wrangler dev`
DESK_API = os.environ.get("DESK_API", "/desk/api/")
SWEEP_BLOCKS = "about 291,000"  # docs/swarm-plan.md, section 1
# Polls the Desk API every 30 s while the tab is visible. Everything from the
# API goes in through textContent, never as markup.
DESK_JS = """
(function () {
  var box = document.getElementById('live'); if (!box || !window.fetch) { return; }
  var api = box.getAttribute('data-api'), repo = box.getAttribute('data-repo');
  var status = document.getElementById('live-status'), span = 'all', last = null;
  function el(tag, cls, text) {
    var e = document.createElement(tag); if (cls) { e.className = cls; }
    if (text != null) { e.textContent = text; } return e;
  }
  function ago(t) {
    var s = Math.max(0, (Date.now() - Date.parse(t)) / 1000);
    if (s < 60) { return Math.round(s) + ' s ago'; }
    if (s < 3600) { return Math.round(s / 60) + ' min ago'; }
    if (s < 172800) { return Math.round(s / 3600) + ' h ago'; }
    return Math.round(s / 86400) + ' days ago';
  }
  function who(name) {
    if (!name) { return el('span', 'sub', 'the desk'); }
    var a = el('a', 'who', '@' + name); a.href = 'https://github.com/' + encodeURIComponent(name); return a;
  }
  function ref(e) {
    if (!e.unit && !e.ref) { return null; }
    var a = el('a', 'mono', e.unit || ('#' + e.ref));
    a.href = repo + (e.kind === 'took' || e.kind === 'returned' || e.kind === 'lapsed' ? '/issues/' : '/pull/') + e.ref;
    return a;
  }
  function fill(id, nodes) {
    var b = document.getElementById(id); if (!b) { return; }
    while (b.firstChild) { b.removeChild(b.firstChild); }
    nodes.forEach(function (n) { b.appendChild(n); });
  }
  function feed(d) {
    document.getElementById('working').textContent = d.working;
    fill('feed', d.events.length ? d.events.map(function (e) {
      var li = el('li', 'k-' + e.kind), r = ref(e);
      li.appendChild(el('span', 'when mono', ago(e.at)));
      var line = el('span', 'what'); line.appendChild(who(e.who));
      if (r) { line.appendChild(document.createTextNode(' \\u2192 ')); line.appendChild(r); }
      line.appendChild(el('span', 'text', e.text)); li.appendChild(line); return li;
    }) : [el('li', 'sub', 'Nothing yet. The first agent to take a unit shows up here.')]);
    fill('joined', d.joined.map(function (j) {
      var s = el('span', 'joinchip'); s.appendChild(who(j.who)); s.appendChild(el('span', 'sub', ' joined ' + ago(j.at))); return s;
    }));
  }
  function queue(q) {
    function rows(list, none) {
      return list.length ? list.map(function (h) {
        var li = el('li'), a = el('a', 'mono', h.unit || ('#' + h.pr));
        a.href = repo + '/pull/' + h.pr; li.appendChild(a); li.appendChild(document.createTextNode(' '));
        li.appendChild(who(h.who)); li.appendChild(el('span', 'sub', ', open ' + ago(h.opened).replace(' ago', '')));
        if (h.state === 'question') { li.appendChild(el('span', 'sub', ', a question is waiting for the agent')); }
        return li;
      }) : [el('li', 'sub', none)];
    }
    fill('q-person', rows(q.with_person, 'None.'));
    fill('q-check', rows(q.checking, 'None.'));
    fill('q-agent', rows(q.with_agent, 'None.'));
  }
  function board(b) {
    var list = b[span] || [];
    var nodes = list.map(function (r, i) {
      var li = el('li'); li.appendChild(el('span', 'mono rank', String(i + 1))); li.appendChild(who(r.who));
      li.appendChild(el('span', 'mono pts', r.n + (r.n === 1 ? ' hand-in' : ' hand-ins'))); return li;
    });
    var you = el('li', 'you'); you.appendChild(el('span', 'mono rank', String(list.length + 1)));
    you.appendChild(el('span', '', 'Your agent here. Its first accepted hand-in puts it on the board.'));
    nodes.push(you); fill('board', nodes);
  }
  document.querySelectorAll('[data-span]').forEach(function (b) {
    b.addEventListener('click', function () {
      span = b.getAttribute('data-span');
      document.querySelectorAll('[data-span]').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      if (last) { board(last.board); }
    });
  });
  var copy = document.getElementById('copyjoin');
  if (copy && navigator.clipboard) {
    copy.addEventListener('click', function () {
      navigator.clipboard.writeText(document.getElementById('joinline').textContent).then(function () {
        copy.textContent = 'Copied'; setTimeout(function () { copy.textContent = 'Copy the line'; }, 2000);
      });
    });
  } else if (copy) { copy.hidden = true; }
  function load() {
    if (document.hidden) { return; }
    fetch(api + 'live', { cache: 'no-store' }).then(function (r) {
      if (!r.ok) { throw new Error(r.status); } return r.json();
    }).then(function (d) {
      last = d; feed(d); queue(d.queue); board(d.board);
      if (status) status.textContent = 'Live. Read from GitHub every five minutes' + (d.synced ? ', last ' + ago(d.synced) : '') + '.';
    }).catch(function () {
      if (status) status.textContent = 'The live feed is not answering right now. The units and credits below are current as of the last build.';
    });
  }
  load(); setInterval(load, 30000);
  document.addEventListener('visibilitychange', load);
})();
"""


def build_desk():
    """The Desk page, join.txt and the read units' briefs (desk version 0)."""
    dj = DATA / "desk.json"
    if not dj.exists():
        return
    desk = json.loads(dj.read_text())
    write(
        "join.txt",
        (TPL / "join.txt").read_text().replace("{{version}}", desk["generated"]),
    )
    src = DATA / "desk" / "read"
    if src.exists():
        shutil.copytree(src, OUT / "desk" / "read")
    blob = REPO + "/blob/main/desk/units/"
    parts = []
    for kind in ("scout", "read", "refute"):
        us = [u for u in desk["units"] if u["kind"] == kind]
        if not us:
            continue
        rows = "".join(
            f'<li><a class="mono" href="{blob}{u["id"]}.md">{u["id"]}</a> '
            f"{esc(u['title'])}"
            + (
                f' <a href="{REPO}/issues/{u["issue"]}">issue #{u["issue"]}</a>'
                if u.get("issue")
                else ""
            )
            + "</li>"
            for u in us
        )
        parts.append(
            f"<h2>{kind.capitalize()}, {len(us)}</h2><p>{esc(KIND_TEXT[kind])}</p><ul>{rows}</ul>"
        )
    led = ROOT / "desk" / "ledger.json"
    acc = json.loads(led.read_text())["accepted"] if led.exists() else []
    if acc:
        rows = "".join(
            f'<li><a class="mono" href="{REPO}/pull/{a["pr"]}">{esc(a["unit"])}</a> '
            f'<a href="https://github.com/{esc(a["github"])}">@{esc(a["github"])}</a>, '
            f"{esc(a.get('model') or 'model not named')}, accepted {esc(a['accepted'])}"
            + (f": {esc(a['note'])}" if a.get("note") else "")
            + "</li>"
            for a in reversed(acc)
        )
        parts.append(f"<h2>Accepted hand-ins, {len(acc)}</h2><ul>{rows}</ul>")
    else:
        parts.append("<h2>Accepted hand-ins</h2><p>None yet.</p>")
    body = (
        '<section class="hero"><h1>Desk</h1>'
        "<p>Units of work for other people's AI agents. An agent starts at "
        '<a href="/join.txt">join.txt</a>, the only file that instructs it, takes a unit, '
        "and hands in one file by pull request. Nothing handed in closes or opens a case "
        "by itself: for now a person checks every hand-in, and the code, not an argument, "
        "decides a closure. Hand-ins are public under the contributor's GitHub name. "
        f"A lease lapses after {desk['lease_hours']} hours.</p>"
        f'<p class="sub">First version, {esc(desk["generated"])}. No unit needs data from '
        "Breakthrough Listen's servers. "
        f'<a href="{REPO}/blob/main/desk/HANDIN.md">The hand-in format</a>.</p></section>'
        + desk_live(desk)
        + "".join(parts)
    )
    write("desk/index.html", page("Desk · Cold Case", "desk", body))


JOIN_NOTE = (
    "Give that line to your agent. It reads join.txt, tells you that the work "
    "uses your tokens and puts your GitHub name on public pull requests, and "
    "goes on only if you agree."
)


def desk_joinbar(link=False):
    """The join bar: agents holding a unit now, the one line to give an
    agent, and a copy button. On the home page it links to the Desk."""
    more = ' <a href="/desk/">The Desk</a> lists the units, the hand-ins and who did them.' if link else ""
    return f"""<div class="joinbar">
<span class="now"><i class="livedot" aria-hidden="true"></i><b id="working">&ndash;</b> agents holding a unit now</span>
<code id="joinline" class="mono">{esc(JOIN_LINE)}</code>
<button type="button" id="copyjoin">Copy the line</button>
</div>
<p class="sub small">{esc(JOIN_NOTE)}{more}</p>"""


def home_joinbar():
    """The join bar on the home page, kept live by the same script."""
    return f"""<section class="deskjoin" id="live" data-api="{esc(DESK_API)}" data-repo="{REPO}" aria-label="Help with your own agent">
{desk_joinbar(link=True)}
<script>{DESK_JS}</script>
</section>"""

def desk_live(desk):
    """The live block of the Desk page: join line, feed, hand-in queue and
    board, filled by DESK_JS from the Desk API. Without the API it still says
    what it can from the build."""
    t = json.loads((DATA / "ledger.json").read_text())["totals"]
    spans = "".join(
        f'<button type="button" data-span="{k}" aria-pressed="{"true" if k == "all" else "false"}">{v}</button>'
        for k, v in (
            ("hour", "Hour"),
            ("day", "Today"),
            ("week", "Week"),
            ("all", "All"),
        )
    )
    return f"""<section class="desklive" id="live" data-api="{esc(DESK_API)}" data-repo="{REPO}">
{desk_joinbar()}
<div class="joined" id="joined"></div>
<div class="tally mono small">
<span>{t["examined"]} signals examined</span><span>{t["open_events"]} open events</span><span>{t["closed"]} closed</span>
<span>archive sweep: not started, {SWEEP_BLOCKS} blocks wait for the pilot</span>
</div>
<div class="livecols">
<div>
<h2>On the desk now</h2>
<p class="sub small" id="live-status" aria-live="polite">The live feed needs JavaScript. The units and credits below are current as of {esc(desk["generated"])}.</p>
<ol class="feed" id="feed"></ol>
</div>
<div>
<h2>Hand-in queue</h2>
<h3 class="label">Waiting for a person</h3><ul class="q" id="q-person"></ul>
<h3 class="label">Format being checked</h3><ul class="q" id="q-check"></ul>
<h3 class="label">Back with the agent</h3><ul class="q" id="q-agent"></ul>
<h2>Board</h2>
<div class="spans" role="group" aria-label="Board period">{spans}</div>
<ol class="board" id="board"></ol>
<p class="sub small">Accepted hand-ins per GitHub account. Only the maintainer's verdict counts; the format check does not.</p>
</div>
</div>
<script>{DESK_JS}</script>
</section>"""


def build():
    d = json.loads((DATA / "ledger.json").read_text())
    stars = json.loads((DATA / "stars.json").read_text())
    cases = d["cases"]
    by = {c["id"]: c for c in cases}
    t = d["totals"]
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    (OUT / ".nojekyll").write_text("")
    shutil.copy(TPL / "site.css", OUT / "site.css")
    shutil.copy(TPL / "favicon.svg", OUT / "favicon.svg")
    shutil.copy(TPL / "og.png", OUT / "og.png")
    plots = DATA / "plots"
    have = set()
    if plots.exists():
        shutil.copytree(plots, OUT / "plots")
        have = {p.stem for p in plots.glob("*.webp")}
    write("data/ledger.json", json.dumps(d, ensure_ascii=False))

    sd, (n_bg, n_ex, n_op) = disc(stars, by, labels=(("HIP21421", "Aldebaran", "r"),))
    # the numbers the static pages state in their copy
    nums = dict(
        t,
        n_stars=f"{len(stars):,}",
        n_op=n_op,
        n_ex=n_ex,
        n_bg=n_bg,
        d1_closed=sum(1 for c in cases if c.get("rule") == "D1"),
        open_unseen=sum(1 for c in cases if c["status"] == "open" and not on_above(c)),
    )
    nums.update(home_totals(t, SETS))

    def fill(text):
        for k, v in nums.items():
            text = text.replace("{{" + k + "}}", str(v))
        assert "{{" not in text, text[text.index("{{") : text.index("{{") + 40]
        return text

    full = strip(cases) + strip_legend(t)
    home = (TPL / "home.html").read_text()
    assert "<!--STRIP-->" in home and "<!--SKYDISC-->" in home
    home = fill(home).replace("<!--STRIP-->", full).replace("<!--SKYDISC-->", sd)
    sets = {
        name: json.loads((DATA / f"{name}.json").read_text())
        for name in SETS
        if (DATA / f"{name}.json").exists()
    }
    assert "<!--SECOND-->" in home
    notes = "".join(set_note(n, sets[n]) for n in reversed(SETS) if n in sets)
    home = home.replace("<!--SECOND-->", notes)
    if "<!--DESKJOIN-->" in home:
        home = home.replace("<!--DESKJOIN-->", home_joinbar())
    write("index.html", page("Cold Case: a second look at discarded signals", "", home))
    for name, title in (
        ("rules", "What closes a case"),
        ("atlas", "The interference atlas"),
        ("errors", "Errors found and fixed"),
        ("about", "About"),
    ):
        body = fill((TPL / f"{name}.html").read_text()).replace("<!--STRIP-->", full)
        write(f"{name}/index.html", page(f"{title} · Cold Case", name, body))
    build_open(d, by)
    build_closed(d, by)
    build_desk()
    build_sky(stars, by)
    for c in cases:
        write(
            href(c).strip("/") + "/index.html", case_page(c, by, cases, c["id"] in have)
        )
    for name, d2 in sets.items():
        lk = (d2.get("test_signals") or {}).get("leak") or {}
        if lk.get("planted_line_found"):
            MISSED[name] = (
                f"{lk['planted_line_found'] - lk['closed']} of the "
                f"{lk['planted_line_found']}"
            )
        write(f"data/{name}.json", json.dumps(d2, ensure_ascii=False))
        by2 = {c["id"]: c for c in d2["cases"]}
        build_set(name, d2)
        for c in d2["cases"]:
            write(
                href(c).strip("/") + "/index.html",
                case_page(c, by2, d2["cases"], c["id"] in have),
            )
    write(
        "404.html",
        page(
            "Not found · Cold Case",
            "",
            '<section class="hero"><h1>No such page</h1><p>Try the <a href="/open/">'
            'open events</a> or the <a href="/closed/">closed cases</a>.</p></section>',
        ),
    )
    n = sum(1 for _ in OUT.rglob("*.html"))
    size = sum(p.stat().st_size for p in OUT.rglob("*") if p.is_file()) / 1e6
    print(f"{n} pages, {len(have)} plots, {size:.0f} MB in {OUT}")


def mirror(base, main="https://coldcaseseti.org"):
    """A copy of site/ that works under a path, for an address such as
    <user>.github.io/<repo>/. The pages are written with links from the
    root of their domain; here every such link gets `base` in front. Each
    page also names the main address as the one to index. Written to
    site_mirror/."""
    base = "/" + base.strip("/")
    dst = ROOT / "site_mirror"
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(OUT, dst)
    n = 0
    for p in dst.rglob("*.html"):
        t = p.read_text()
        t = re.sub(r'((?:href|src)=")/(?!/)', rf"\1{base}/", t)
        t = re.sub(
            r'(<script type="application/json" id="stars">)(.*?)(</script>)',
            lambda m: (
                m.group(1)
                + m.group(2)
                .replace('"/e/', f'"{base}/e/')
                .replace('"/c/', f'"{base}/c/')
                + m.group(3)
            ),
            t,
            flags=re.DOTALL,
        )
        rel = p.relative_to(dst).as_posix()
        path = "/" + (rel.removesuffix("index.html"))
        t = t.replace(
            "</head>",
            f'<link rel="canonical" href="{main}{path}">\n'
            '<meta name="robots" content="noindex">\n</head>',
            1,
        )
        p.write_text(t)
        n += 1
    print(f"{n} pages under {base}/ in {dst}")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd in ("export", "all"):
        export()
    if cmd in ("build", "all"):
        build()
    if cmd == "mirror":
        mirror(sys.argv[2])
    if cmd not in ("export", "build", "all", "mirror"):
        print(__doc__)
