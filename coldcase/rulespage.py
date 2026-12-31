"""The rules page (/rules/): one card per rule, with a small drawing of what
the rule looks for, one sentence, how many signals it closed and how it did
on test signals.

The cards are written from site_templates/rules_page.json (groups of rules,
in page order). A rule's record there holds its name, a sentence of twenty
words at most (`short`), the drawing to use (`pic`, one of PICS) and its
caption (`cap`), the test figures to draw (`meters`), and the full text of
the rule and of its test, which the card keeps in a fold. Counts are not in
the file: they are counted here from the published cases of every set.

A drawing shows scans as dark bands, time running down, frequency across,
as the site's plots do: on the star (darker) and off it. A yellow line is a
line in our own spectra; a yellow dot is a detection in the survey's list.
"""

import html
import json
from collections import Counter
from pathlib import Path

TPL = Path(__file__).resolve().parent / "site_templates"
SET_WORDS = {"first": "first", "second": "second", "third": "third", "missed": "fourth"}

# geometry of a drawing
W, H = 190, 100
X0, X1 = 34, 188  # the bands
SIX = ("on", "off", "on", "off", "on", "off")


def esc(x):
    return html.escape(str(x), quote=True)


def load():
    return json.loads((TPL / "rules_page.json").read_text())


# --------------------------------------------------------------- drawings


def _bands(labels, top=2, bottom=98, gap=2):
    """Bands for the scans, with their labels in the gutter. Returns the
    SVG and the (y, height) of each band."""
    n = len(labels)
    h = (bottom - top - gap * (n - 1)) / n
    out, ys = [], []
    for i, lab in enumerate(labels):
        y = top + i * (h + gap)
        ys.append((y, h))
        cls = "rp-off" if lab == "off" else "rp-on"
        out.append(
            f'<rect class="{cls}" x="{X0}" y="{y:.1f}" width="{X1 - X0}" height="{h:.1f}"/>'
        )
        if lab:
            out.append(
                f'<text class="rp-lab" x="{X0 - 5}" y="{y + h / 2:.1f}" '
                f'text-anchor="end" dominant-baseline="central">{esc(lab)}</text>'
            )
    return "".join(out), ys


def _line(x, ys, rows=None, w=2.6, op=1.0, slant=0.0, cls="rp-sig"):
    """A line at x through the bands `rows` (all by default); `slant` moves
    it sideways by that much per band."""
    out = []
    for i, (y, h) in enumerate(ys):
        if rows is not None and i not in rows:
            continue
        o = op[i] if isinstance(op, (list, tuple)) else op
        if slant:
            out.append(
                f'<line class="{cls}-l" x1="{x + slant * i:.1f}" y1="{y:.1f}" '
                f'x2="{x + slant * (i + 1):.1f}" y2="{y + h:.1f}" '
                f'stroke-width="{w}" opacity="{o}"/>'
            )
        else:
            out.append(
                f'<rect class="{cls}" x="{x - w / 2:.1f}" y="{y:.1f}" width="{w}" '
                f'height="{h:.1f}" opacity="{o}"/>'
            )
    return "".join(out)


def _dots(xs, ys, rows):
    return "".join(
        f'<circle class="rp-sig" cx="{x}" cy="{ys[i][0] + ys[i][1] / 2:.1f}" r="2.4"/>'
        for i in rows
        for x in xs
    )


def _foot(items):
    return "".join(
        f'<text class="rp-lab" x="{x}" y="{H - 2}" text-anchor="middle">{esc(t)}</text>'
        for x, t in items
    )


def _dash(x1, y1, x2, y2):
    return f'<line class="rp-dash" x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}"/>'


def _pic_off():
    b, ys = _bands(SIX)
    return b + _line(112, ys)


def _pic_wander():
    b, ys = _bands(SIX)
    xs = [96, 101, 112, 108, 119, 128, 124]
    seg = "".join(
        f'<line class="rp-sig-l" x1="{xs[i]}" y1="{y:.1f}" x2="{xs[i + 1]}" '
        f'y2="{y + h:.1f}" stroke-width="2.6"/>'
        for i, (y, h) in enumerate(ys[:4])
    )
    return b + seg


def _pic_stars():
    b, ys = _bands(("star", "A", "B", "C"))
    return b + _line(112, ys)


def _pic_starsdots():
    b, ys = _bands(("star", "A", "B", "C"))
    return b + _dots([112], ys, range(4))


def _pic_days():
    b, ys = _bands(("",) * 9, gap=1.5)
    lab = (
        f'<text class="rp-lab" x="{X0 - 5}" y="50" text-anchor="end" '
        'dominant-baseline="central">days</text>'
    )
    return b + lab + _line(112, ys, rows={0, 1, 3, 4, 6, 7, 8}, w=2.2)


def _pic_sameday():
    b, ys = _bands(("day 1", "day 2"), gap=8)
    return b + _line(112, ys)


def _pic_back():
    b, ys = _bands(("day 1", "day 2"), top=2, bottom=86, gap=8)
    y2, h2 = ys[1]
    return (
        b
        + _line(92, ys, rows={0})
        + _line(132, ys, rows={1})
        + _dash(132, ys[0][0], 132, y2 - 1)
        + _foot([(132, "predicted")])
    )


def _pic_flash(n=1):
    b, ys = _bands(SIX)
    y = ys[0][0] + 3
    marks = "".join(
        f'<rect class="rp-sig" x="109" y="{y + 4.2 * k:.1f}" width="6" height="3.4"/>'
        for k in range(n)
    )
    return b + marks


def _pic_flash2():
    return _pic_flash(2)


def _pic_comb():
    b, ys = _bands(SIX)
    return b + "".join(_line(x, ys) for x in range(58, 180, 26))


def _pic_harmonics():
    b, ys = _bands(SIX, bottom=84)
    xs = [X0 + 34 * k for k in (1, 2, 3, 4)]
    return (
        b
        + "".join(_line(x, ys) for x in xs)
        + _foot([(x, f"×{k}") for k, x in enumerate(xs, 1)])
    )


def _pic_finecomb():
    b, ys = _bands(SIX)
    teeth = "".join(
        _line(x, ys, w=1.6, op=0.7) for x in range(46, 186, 11) if x != 112
    )
    return b + teeth + _line(112, ys)


def _pic_closecomb():
    b, ys = _bands(SIX, bottom=84)
    teeth = "".join(_line(x, ys, w=1.4, op=0.8) for x in range(40, 188, 6))
    return b + teeth + _foot([(112, "the line: one of these")])


def _pic_listcomb():
    b, ys = _bands(SIX, bottom=84)
    xs = list(range(48, 186, 14))
    return b + _dots(xs, ys, [0]) + _foot([(111, "500 Hz apart")])


def _pic_code():
    b, ys = _bands(SIX, bottom=84)
    return (
        b
        + "".join(_line(x, ys, rows={0, 2, 4}, w=2) for x in range(48, 186, 18))
        + _foot([(111, "1 kHz apart")])
    )


def _pic_companion():
    b, ys = _bands(SIX, bottom=84)
    op = [1, 0.25, 0.85, 0.2, 0.95, 0.4]
    return (
        b
        + _line(72, ys, op=op)
        + _line(150, ys, op=op)
        + _foot([(72, "this line"), (150, "explained")])
    )


def _pic_doppler():
    b, ys = _bands(SIX)
    xs = [84, 92, 102, 114, 128, 144, 162]
    pred = "".join(
        _dash(xs[i] + 5, y, xs[i + 1] + 5, y + h) for i, (y, h) in enumerate(ys)
    )
    seg = "".join(
        f'<line class="rp-sig-l" x1="{xs[i]}" y1="{y:.1f}" x2="{xs[i + 1]}" '
        f'y2="{y + h:.1f}" stroke-width="2.6"/>'
        for i, (y, h) in enumerate(ys)
        if i % 2 == 0
    )
    return b + pred + seg


def _pic_nodrift():
    b, ys = _bands(SIX)
    return (
        b
        + _dash(96, ys[0][0], 150, ys[-1][0] + ys[-1][1])
        + _line(96, ys, rows={0, 2, 4})
    )


def _pic_othercomb():
    b, ys = _bands(("star", "A", "B"))
    return (
        b
        + _line(112, ys, rows={0}, slant=8)
        + "".join(_line(x, ys, rows={1, 2}, slant=8, w=2) for x in (72, 90, 104, 126))
    )


PICS = {
    "off": _pic_off,
    "wander": _pic_wander,
    "stars": _pic_stars,
    "starsdots": _pic_starsdots,
    "days": _pic_days,
    "sameday": _pic_sameday,
    "back": _pic_back,
    "flash": _pic_flash,
    "flash2": _pic_flash2,
    "comb": _pic_comb,
    "harmonics": _pic_harmonics,
    "finecomb": _pic_finecomb,
    "closecomb": _pic_closecomb,
    "listcomb": _pic_listcomb,
    "code": _pic_code,
    "companion": _pic_companion,
    "doppler": _pic_doppler,
    "nodrift": _pic_nodrift,
    "othercomb": _pic_othercomb,
}


def picture(kind, caption):
    return (
        f'<svg class="rp" viewBox="0 0 {W} {H}" role="img" '
        f'aria-label="{esc(caption)}">{PICS[kind]()}</svg>'
    )


# ----------------------------------------------------------------- counts


def counts(every):
    """Closed signals by rule and by set: {rule: Counter(set name)}. A case
    whose page names D4 for a burst elsewhere in the scan, with no tone at
    the catalogued place, is counted as not found again ("none"), as the
    site's totals count it; so is one closed with no rule."""
    out = {}
    for c in every:
        if c["status"] != "closed" or c.get("kind") == "no_data":
            continue
        rid = c.get("rule") if c.get("kind") in ("local", "burst") else "none"
        out.setdefault(rid or "none", Counter())[c.get("set") or "first"] += 1
    return out


def example(every, rid):
    """A closed case of a rule, for the link under its card: the first of
    the first set that has one."""
    order = list(SET_WORDS)
    got = sorted(
        (
            c
            for c in every
            if c["status"] == "closed"
            and c.get("rule") == rid
            and c.get("kind") in ("local", "burst")
        ),
        key=lambda c: (order.index(c.get("set") or "first"), c["id"]),
    )
    return got[0] if got else None


# ------------------------------------------------------------------ parts


def waffle(pct, kind):
    """A hundred squares, `pct` of them filled: at least one when the share
    is above zero, none when it is zero."""
    n = 0 if pct <= 0 else min(100, max(1, round(pct)))
    cells = "".join(f'<i class="{"f" if i < n else ""}"></i>' for i in range(100))
    return f'<span class="waffle waffle-{kind}" aria-hidden="true">{cells}</span>'


def meter(m):
    if "of" in m:
        pct = 100 * m["n"] / m["of"]
        share = f"{pct:.1f}%" if 0 < pct < 10 else f"{pct:.0f}%"
        text = f"{m['n']:,} of {m['of']:,}" + ("" if m["n"] == 0 else f" · {share}")
    else:
        pct, text = m["pct"], m["text"]
    return (
        f'<div class="meter"><p class="rule-lab">{esc(m["label"])}</p>'
        f'<p class="meter-val">{esc(text)}</p>{waffle(pct, m["kind"])}</div>'
    )


def by_set(n):
    return " · ".join(f"{SET_WORDS[s]} {n[s]}" for s in SET_WORDS if n.get(s))


def card(r, n, top, ex, href):
    """One rule. n: its closures by set; top: the largest count of any rule,
    for the bar's length; ex: a closed case to link, or None."""
    flag = r["state"] == "Flag"
    total = sum(n.values())
    kind = "burst" if r["id"] in ("D4", "D21") else "local"
    if flag:
        num = '<p class="rule-lab">Closes</p><p class="rule-big">nothing</p>'
    else:
        num = (
            f'<p class="rule-lab">Closed</p><p class="rule-big">{total:,}</p>'
            f'<div class="rule-bar"><span class="seg-{kind}" '
            f'style="width:{100 * total / top:.1f}%"></span></div>'
            + (f'<p class="rule-sets">{by_set(n)}</p>' if total else "")
        )
    num = f'<div class="rule-closed">{num}</div>'
    meters = "".join(meter(m) for m in r["meters"])
    if r.get("meters_note"):
        meters += f'<p class="rule-sets">{esc(r["meters_note"])}</p>'
    link = (
        f'<p class="rule-ex"><a href="{href(ex)}">A real case: {esc(ex["id"])}</a></p>'
        if ex
        else ""
    )
    return (
        f'<article class="rule{" rule-flag" if flag else ""}" id="{esc(r["id"])}">'
        f'<figure class="rule-pic">{picture(r["pic"], r["cap"])}'
        f"<figcaption>{esc(r['cap'])}</figcaption></figure>"
        '<div class="rule-txt">'
        f'<p class="rule-id">{esc(r["id"])}<span>{esc(r["state"])}</span></p>'
        f"<h3>{esc(r['name'])}</h3>"
        f'<p class="rule-short">{esc(r["short"])}</p>'
        f"<details><summary>The full rule and its test</summary>"
        f"<p>{r['evidence']}</p><p>{r['tested']}</p></details>{link}</div>"
        f'<div class="rule-num">{num}{meters}</div></article>'
    )


def cards(every, href):
    n = counts(every)
    top = max(sum(v.values()) for k, v in n.items() if k != "none")
    out = []
    for g in load():
        out.append(
            f'<section class="rule-group"><h2>{esc(g["title"])}</h2>'
            f'<p class="rule-blurb">{esc(g["blurb"])}</p>'
            + "".join(
                card(r, n.get(r["id"], {}), top, example(every, r["id"]), href)
                for r in g["rules"]
            )
            + "</section>"
        )
    return "".join(out)


def summary(every):
    """Which rule closed how many: one bar per rule that closed a signal,
    longest first, and one for the signals not found again."""
    n = counts(every)
    names = {r["id"]: r["name"] for g in load() for r in g["rules"]}
    rows = sorted(
        ((k, sum(v.values())) for k, v in n.items() if k != "none"),
        key=lambda kv: -kv[1],
    )
    none = sum(n.get("none", {}).values())
    top = max([x for _, x in rows] + [none])
    total = sum(x for _, x in rows) + none

    def row(label, x, kind, link=None):
        name = f'<a href="#{link}">{label}</a>' if link else label
        return (
            f'<li><span class="rb-name">{name}</span>'
            f'<span class="rb-bar"><span class="seg-{kind}" '
            f'style="width:{max(0.6, 100 * x / top):.1f}%"></span></span>'
            f'<span class="rb-n">{x:,}</span></li>'
        )

    items = [
        row(
            f"<b>{k}</b><span>{esc(names.get(k, ''))}</span>",
            x,
            "burst" if k in ("D4", "D21") else "local",
            k,
        )
        for k, x in rows
    ]
    items.append(row("No line found again", none, "none"))
    return (
        '<section class="rule-sum"><h2>Which rule closed them</h2>'
        f'<p class="rule-blurb">{total:,} signals are closed, over the four sets. '
        "Each is counted under the rule its page names.</p>"
        f'<ol class="rulebars">{"".join(items)}</ol>'
        '<p class="rule-key"><span><i class="sw seg-local"></i>shown to be local</span>'
        '<span><i class="sw seg-burst"></i>a burst, not a tone</span>'
        '<span><i class="sw seg-none"></i>not found again</span></p></section>'
    )


def left_out(every):
    """The paragraph under the cards on the signals not found again."""
    n = counts(every)
    none = sum(n.get("none", {}).values())
    closed = sum(sum(v.values()) for v in n.values())
    d4 = [c for c in every if c["status"] == "closed" and c.get("rule") == "D4"]
    none_d4 = sum(c.get("kind") == "none" for c in d4)
    burst_d4 = sum(c.get("kind") == "burst" for c in d4)
    return (
        f"{none:,} of the {closed:,} were closed because no line was found at the "
        "catalogued place. That is common: the same search finds only 74% of "
        f"ordinary catalogued signals. In {none_d4:,} of them the scan holds a short "
        "burst and no steady tone; their pages name rule D4, but they are counted "
        f"here, not in D4's {burst_d4:,}."
    )


def key():
    """How to read a card: the drawing, the count, the squares."""
    return (
        '<section class="rule-howto" aria-label="How to read a card"><div>'
        + picture("off", "six scans, the line in all of them")
        + "<p><b>The drawing.</b> A dark band is one scan of five minutes: time "
        "runs down, frequency across. The telescope looks at the star (on), "
        "then away (off), three times. Yellow is the signal: a line in our own "
        "spectra, a dot in the survey's list.</p></div>"
        '<div><p class="rule-big">434</p><div class="rule-bar"><span '
        'class="seg-local" style="width:60%"></span></div>'
        "<p><b>The count.</b> Signals the rule closed, over the four sets, and "
        "how many in each.</p></div>"
        f"<div>{waffle(3, 'wrong')}{waffle(98, 'caught')}"
        "<p><b>The squares.</b> A hundred test signals. Amber: how many the rule "
        "closed that it should not have. Teal: how many it caught of those it "
        "should.</p></div></section>"
    )


def body(text, every, href):
    """The page's template with its generated parts put in."""
    for mark, part in (
        ("<!--RULES-SUMMARY-->", summary(every)),
        ("<!--RULES-KEY-->", key()),
        ("<!--RULES-->", cards(every, href)),
        ("<!--RULES-LEFT-OUT-->", left_out(every)),
    ):
        assert mark in text, mark
        text = text.replace(mark, part)
    return text
