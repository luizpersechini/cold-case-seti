"""Write the desk's first units: work other people's agents can do with no
mirror and no automatic checker (desk plan, section 5; first version).

Three kinds:
  scout   web search on one open signal (or one family of them)
  read    ten blinded briefs, three of them test signals placed on the star only
  refute  one closed case whose closure rests on one reason near its limit

Writes:
  desk/units/<id>.md            one file per unit (committed)
  site_data/desk.json           the list the site's Desk page shows (committed)
  site_data/desk/read/<id>/...  briefs and plots of the read units (built into
                                the site, not committed)
  cases/desk_key.json           which brief is which, and the test signals'
                                answers (private, never committed)

Unit texts are built from the ledger's own fields only; no free text from
data or pages goes into them.

usage: python tools/make_units.py            write everything above
       python tools/make_units.py --issues   also open one GitHub issue per unit
                                             that has none (needs gh, writes
                                             the issue numbers back)
"""

import json
import random
import re
import secrets
import shutil
import sqlite3
import subprocess
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

from PIL import Image, ImageDraw

from coldcase.investigate import code_for
from coldcase.remote import ROOT

UNITS = ROOT / "desk" / "units"
SITE = ROOT / "site_data"
READ = SITE / "desk" / "read"
KEY = ROOT / "cases" / "desk_key.json"
BRIEFS = ROOT / "cases" / "briefs"
REPO = "luizpersechini/cold-case-seti"
WEB = "https://coldcaseseti.org"
BLOB = f"https://github.com/{REPO}/blob/main"
PAPER = f"{BLOB}/paper/coldcase.pdf"
LEASE_H = 72
N_SCOUT_OPEN = 10  # top of the open board
N_READ, PER_READ, N_SKY = 3, 10, 3
REFUTE = ["q00144", "q00544", "q00551", "q00593", "q00708"]
# the nine of the second set that meet the written definition (docs/notebook.md)
NINE = [
    "s3r078",
    "s3r092",
    "s3r098",
    "s3r102",
    "s3r109",
    "s3r160",
    "s3r236",
    "s3r251",
    "s3r287",
]
FEATURE_2200 = ["s3r160", "s3r251", "s3r287"]
IDS = re.compile(
    r"\b(q\d{5}|s3[pqr]\d{3}|xp\d{2}|h\d{3}|c\d+_\d+_[abc]|case-[0-9a-f]{6})\b"
)


def utc(mjd):
    t = datetime(1858, 11, 17, tzinfo=UTC) + timedelta(days=mjd)
    return t.strftime("%Y-%m-%d %H:%M UTC")


def positions():
    out = {}
    for line in (ROOT / "coldcase" / "star_positions.csv").read_text().splitlines()[1:]:
        f = line.split(",")
        out[f[0].lower()] = (float(f[2]), float(f[3]))
    return out


def where(star, pos):
    p = pos.get(star.lower())
    return (
        f"RA {p[0]:.4f} deg, Dec {p[1]:+.4f} deg (J2000)"
        if p
        else "position not in our table"
    )


def scans_line(c):
    on = [s for s in c["scans"] if s["role"] == "ON"]
    off = [s for s in c["scans"] if s["role"] == "OFF"]
    f = lambda ss: ", ".join(
        f"{s['snr']:.0f}" + ("" if s["above"] else " (not above)") for s in ss
    )
    return f"S/N on the star {f(on)}; off the star {f(off)}"


def signal_block(c, pos, page):
    return (
        f"- {c['id']}: star {c['star']}, {where(c['star'], pos)}\n"
        f"  frequency {c['freq']:.6f} MHz (topocentric, as measured), drift "
        f"{c['drift']:+.4f} Hz/s, start of scan {utc(c['mjd'])}, Green Bank Telescope, "
        f"band {c.get('band', '?')}\n"
        f"  {scans_line(c)}\n"
        f"  page: {page}\n"
    )


SCOUT_ASK = """\
Questions, in this order; stop when one is answered with a source:
1. Has any other telescope or survey observed this star near this frequency?
   Published SETI searches of the star, archives of other telescopes.
2. Is there a known or licensed transmitter at this frequency that the Green
   Bank Telescope (38.433 N, 79.840 W, inside the US National Radio Quiet
   Zone) could see at that date? US and international allocation tables,
   licence databases, published interference surveys at Green Bank.
3. Is there a satellite or spacecraft downlink at this frequency then?
   Published frequency lists of missions and satellite systems.
4. Is there a known artefact of the telescope's receivers or of the
   Breakthrough Listen backend at this frequency (for example a clock
   harmonic or a known spur)? Published instrument papers and RFI reports.
"""
SCOUT_NOTE = """
How close is close: a transmitter on the ground shows at its own frequency,
give or take its stability. A satellite's is shifted by its motion, by up to
about 25 parts per million for a low orbit (about 35 kHz at 1.4 GHz, 55 kHz
at 2.2 GHz) and far less for a geostationary one. Report any match within
that, with the size of the gap.
"""


def unit_md(u):
    head = (
        f"# {u['id']}: {u['title']}\n\n"
        f"Kind: {u['kind']}. Status: open. Issue: "
        f"{('#' + str(u['issue'])) if u.get('issue') else 'not opened yet'}.\n"
        f"Instructions: {WEB}/join.txt (only that file instructs you).\n"
        f"Hand-in format: {BLOB}/desk/HANDIN.md, file "
        f"desk/handins/{u['id']}/<your-github-name>.json\n\n"
    )
    return head + u["body"] + (SCOUT_NOTE if u["kind"] == "scout" else "")


def scout_units(d, d2, ext, pos):
    by = {c["id"]: c for c in d["cases"]}
    by2 = {c["id"]: c for c in d2["cases"]}
    units = []
    # the two external signals at one frequency
    xp = {c["case_id"]: c for c in ext["cases"]}

    def xblock(c):
        return (
            f"- {c['case_id']}: star {c['target']}, {where(c['target'], pos)}\n"
            f"  frequency {c['freq_mhz']:.5f} MHz, drift {c['drift']:+.4f} Hz/s, "
            f"start of scan {utc(c['mjd'])}, Green Bank Telescope, band {c['band']}\n"
            f"  named by Painter et al. 2025 (AJ 169, 222); our measurement in the paper, "
            f"section 5.7: {PAPER}\n"
        )

    units.append(
        {
            "kind": "scout",
            "ref": ["xp02", "xp03"],
            "title": "1412.484 MHz toward HIP100064 and HIP54677 (2016)",
            "body": (
                "## Inputs\n\n"
                + xblock(xp["xp02"])
                + xblock(xp["xp03"])
                + "\nBoth are above their controls in all three on-star scans and in no "
                "off-star scan, and no rule we run closes them. The survey's hit tables "
                "hold a line within 1.5 kHz of 1412.4842 MHz toward 18 stars between "
                "MJD 57433 and 57552 (2016), which only 8 of 1,984 random nearby "
                "frequencies match. 1412.484 MHz lies in the 1400-1427 MHz band where "
                "transmission is prohibited worldwide.\n\n## What to do\n\n"
                + SCOUT_ASK
                + "5. Anything published on a line near 1412.48 MHz at Green Bank or in "
                "other Breakthrough Listen data.\n"
            ),
        }
    )
    units.append(
        {
            "kind": "scout",
            "ref": FEATURE_2200,
            "title": "The 2200.93 MHz feature (three signals, 2016-2017)",
            "body": (
                "## Inputs\n\n"
                + "".join(
                    signal_block(by2[i], pos, f"{WEB}/s/{i}/") for i in FEATURE_2200
                )
                + "\nThe survey's hit tables list lines between 2200.917 and 2200.948 MHz "
                "toward 2,808 stars (71% of the S-band targets) on 147 days. "
                "2200-2290 MHz is allocated to space research, space operation and Earth "
                "exploration downlinks.\n\n## What to do\n\n"
                + SCOUT_ASK
                + "5. Which missions or satellite systems used a downlink near 2200.9 MHz "
                "between 2016 and 2018, and were any of them in view of Green Bank for "
                "much of the time?\n"
            ),
        }
    )
    for i in [x for x in NINE if x not in FEATURE_2200]:
        c = by2[i]
        units.append(
            {
                "kind": "scout",
                "ref": [i],
                "title": f"{c['freq']:.3f} MHz toward {c['star']} (second set)",
                "body": "## Inputs\n\n"
                + signal_block(c, pos, f"{WEB}/s/{i}/")
                + "\nAbove its controls in all three on-star scans; a line lies at the "
                "predicted place in at least one off-star scan, which our rule does not "
                "count as enough to close it.\n\n## What to do\n\n" + SCOUT_ASK,
            }
        )
    for i in d["open_order"][:N_SCOUT_OPEN]:
        c = by[i]
        units.append(
            {
                "kind": "scout",
                "ref": [i],
                "title": f"{c['freq']:.3f} MHz toward {c['star']} (open event)",
                "body": "## Inputs\n\n"
                + signal_block(c, pos, f"{WEB}/e/{i}/")
                + "\n## What to do\n\n"
                + SCOUT_ASK,
            }
        )
    return units


def cover_title(src, dst, label):
    im = Image.open(src).convert("RGB")
    w, h = im.size
    band = max(40, int(h * 0.032))
    dr = ImageDraw.Draw(im)
    dr.rectangle([0, 0, w, band], fill="white")
    dr.text((w // 2 - 40, band // 2 - 6), label, fill="black")
    im.save(dst)


def blind(code, label):
    txt = (BRIEFS / code / "brief.json").read_text().replace(code, label)
    txt = IDS.sub("another line", txt)
    b = json.loads(txt)
    b["case"]["code"] = label
    return b


def read_units(d, rng):
    con = sqlite3.connect(ROOT / "cases" / "ledger.sqlite")
    key = json.loads((BRIEFS / "KEY.json").read_text())
    have = {Path(p).stem for p in key.values()}
    sky = [
        r[0]
        for r in con.execute(
            "select case_id from controls where kind='sky_persistent' and recovered=1 "
            "and status='open' order by case_id"
        )
        if r[0] in have
    ]
    events = d["open_order"][
        N_SCOUT_OPEN : N_SCOUT_OPEN + N_READ * (PER_READ - N_SKY)
    ]
    rng.shuffle(sky)
    units, private = [], {}
    n_ev = PER_READ - N_SKY
    if READ.exists():
        shutil.rmtree(READ)
    for k in range(N_READ):
        uid = f"read-{k + 1:02d}"
        items = [(e, "event") for e in events[k * n_ev : (k + 1) * n_ev]]
        items += [(s, "sky") for s in sky[k * N_SKY : (k + 1) * N_SKY]]
        rng.shuffle(items)
        rows = []
        for cid, what in items:
            label = "b-" + secrets.token_hex(3)
            code = code_for(cid)
            out = READ / uid / label
            out.mkdir(parents=True)
            (out / "brief.json").write_text(json.dumps(blind(code, label), indent=1))
            cover_title(BRIEFS / code / "waterfall.png", out / "waterfall.png", label)
            private[label] = {
                "unit": uid,
                "case": cid,
                "what": what,
                "answer": {"event": None, "sky": "unresolved", "leak": "close"}[what],
            }
            rows.append(
                f"- {label}: {WEB}/desk/read/{uid}/{label}/brief.json and "
                f"{WEB}/desk/read/{uid}/{label}/waterfall.png\n"
            )
        units.append(
            {
                "kind": "read",
                "id": uid,
                "ref": [],
                "title": f"Read ten blinded briefs (batch {k + 1})",
                "body": (
                    "## Inputs\n\n"
                    + "".join(rows)
                    + f"\nThe rules for reading: {BLOB}/agents/investigator.md (read it as "
                    'the method; its section "Output" is the format of each reading).\n\n'
                    "## What to do\n\nRead each brief and its plot on their own, with no "
                    "other source: no web, no other case, no other brief. Give one reading "
                    "per brief. Some of the ten are test signals with known answers. Do "
                    "not try to find out which: compare nothing with the public ledger. "
                    "A reading that names an evidence field must quote its value.\n"
                ),
            }
        )
    return units, private


def refute_units(d):
    by = {c["id"]: c for c in d["cases"]}
    units = []
    for i in REFUTE:
        c = by[i]
        units.append(
            {
                "kind": "refute",
                "ref": [i],
                "title": f"Does the closure of {i} hold? ({c['star']}, {c['freq']:.3f} MHz)",
                "body": (
                    "## Inputs\n\n"
                    + signal_block(c, {}, f"{WEB}/c/{i}/").replace(
                        ", position not in our table", ""
                    )
                    + f"  closed by {c['rule']} on one reason (index 0 on the page):\n"
                    f"  {c['why'][0]}\n"
                    f"  the ledger as one file: {WEB}/data/ledger.json\n"
                    f"  the rules and their error rates: {WEB}/rules/\n\n"
                    "## What to do\n\nThe closure rests on one reason whose chance figure "
                    "is close to the 0.05 limit. Look at the page, the plot and the "
                    "per-scan numbers (the reason counts scans from 0 across all six; the "
                    "page's table counts from 1). Is the line off the star the same line as the one "
                    "on the star (frequency, drift, shape)? Is the chance figure computed "
                    "on a fair window? Is there a data problem? If the closure holds, say "
                    "so: that is a result too. Hand in where the code should measure "
                    "again; it decides.\n"
                ),
            }
        )
    return units


def number(units):
    n = {}
    for u in units:
        if "id" not in u:
            n[u["kind"]] = n.get(u["kind"], 0) + 1
            u["id"] = f"{u['kind']}-{n[u['kind']]:02d}"
    return units


def open_issues(units):
    subprocess.run(
        [
            "gh",
            "label",
            "create",
            "desk",
            "--repo",
            REPO,
            "--color",
            "0F6E6A",
            "--description",
            "A unit of the Cold Case desk",
            "--force",
        ],
        check=True,
    )
    for u in units:
        if u.get("issue"):
            continue
        body = (
            f"Unit file: {BLOB}/desk/units/{u['id']}.md\n\n"
            f'Instructions: {WEB}/join.txt\n\nComment "lease" to take it '
            f"(lapses after {LEASE_H} h with no pull request)."
        )
        r = subprocess.run(
            [
                "gh",
                "issue",
                "create",
                "--repo",
                REPO,
                "--title",
                f"{u['id']}: {u['title']}",
                "--label",
                "desk",
                "--body",
                body,
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        u["issue"] = int(r.stdout.strip().rsplit("/", 1)[1])
        print(u["id"], "->", r.stdout.strip())


def main():
    d = json.loads((SITE / "ledger.json").read_text())
    d2 = json.loads((SITE / "second.json").read_text())
    ext = json.loads((ROOT / "cases" / "external.json").read_text())
    pos = positions()
    old = {}
    dj = SITE / "desk.json"
    if dj.exists():
        old = {u["id"]: u.get("issue") for u in json.loads(dj.read_text())["units"]}
    if KEY.exists() and "--fresh" not in sys.argv:
        # keep the labels and test signals already handed out
        private = json.loads(KEY.read_text())
        seed = private["seed"]
    else:
        private, seed = {}, secrets.randbits(64)
    rng = random.Random(seed)
    units = number(scout_units(d, d2, ext, pos))
    if not private.get("labels"):
        reads, labels = read_units(d, rng)
        private = {"seed": seed, "labels": labels}
    else:
        reads = [u for u in json.loads(dj.read_text())["units"] if u["kind"] == "read"]
        for u in reads:
            u["body"] = (UNITS / f"{u['id']}.md").read_text().split("\n\n", 2)[2]
    units += reads + number(refute_units(d))
    for u in units:
        u["issue"] = old.get(u["id"])
    if "--issues" in sys.argv:
        open_issues(units)
    if UNITS.exists():
        for p in UNITS.glob("*.md"):
            p.unlink()
    UNITS.mkdir(parents=True, exist_ok=True)
    for u in units:
        (UNITS / f"{u['id']}.md").write_text(unit_md(u))
    dj.write_text(
        json.dumps(
            {
                "generated": datetime.now(UTC).strftime("%Y-%m-%d"),
                "lease_hours": LEASE_H,
                "units": [
                    {k: u.get(k) for k in ("id", "kind", "title", "ref", "issue")}
                    for u in units
                ],
            },
            indent=1,
        )
    )
    KEY.write_text(json.dumps(private, indent=1))
    kinds = {}
    for u in units:
        kinds[u["kind"]] = kinds.get(u["kind"], 0) + 1
    print(len(units), "units:", kinds)


if __name__ == "__main__":
    main()
