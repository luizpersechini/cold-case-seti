"""Instagram cards (1080 x 1350) made from the built site's own parts.

usage: uv run python tools/social_cards.py . OUT_HTML_DIR

Then render each page at 1080 x 1350 with headless Chrome into docs/social/
(see docs/social-posts.md). Build the site first: the cards reuse its sky
disc, spectrum strip, stylesheet and the q00671 plot.
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
OUT = Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(ROOT))

from coldcase import site  # noqa: E402

SITE = ROOT / "site"
css = (ROOT / "coldcase" / "site_templates" / "site.css").read_text()
home = (SITE / "index.html").read_text()
plot = (SITE / "plots" / "q00671.webp").resolve().as_uri()


def element(html, start_pat, tag="div"):
    """The whole element whose opening tag matches start_pat."""
    m = re.search(start_pat, html)
    a = m.start()
    depth = 0
    for t in re.finditer(rf"<{tag}\b|</{tag}>", html[a:]):
        depth += 1 if not t.group(0).startswith("</") else -1
        if depth == 0:
            return html[a : a + t.end()]
    raise ValueError(start_pat)


disc = element(home, r'<div class="disc" role="img"')
strip = element(home, r'<div class="strip">')

d = json.loads((ROOT / "site_data" / "ledger.json").read_text())
stars = json.loads((ROOT / "site_data" / "stars.json").read_text())
by = {c["id"]: c for c in d["cases"]}
t = d["totals"]
n_bg, n_ex, n_op = (len(x) for x in site.sky_groups(stars, by))

CARD_CSS = """
html, body { margin: 0; width: 1080px; height: 1350px; overflow: hidden; }
body { background: var(--paper); }
.card { box-sizing: border-box; width: 1080px; height: 1350px; padding: 72px 80px 64px;
  display: flex; flex-direction: column; }
.top { display: flex; justify-content: space-between; align-items: baseline;
  padding-bottom: 18px; border-bottom: 2px solid var(--ink); }
.top .brand { font: 600 34px var(--serif); color: var(--ink); }
.top .url { font: 400 22px var(--mono); color: var(--teal); }
.grow { flex: 1; display: flex; flex-direction: column; justify-content: center; min-height: 0; }
.foot { display: flex; justify-content: space-between; gap: 24px; padding-top: 18px;
  border-top: 1px solid var(--ink); font: 400 19px var(--sans); color: var(--sub); }
.foot .url { font-family: var(--mono); color: var(--teal); }
h1.big { font: 500 64px/1.08 var(--serif); letter-spacing: -0.01em; margin: 40px 0 24px; }
h1.huge { font: 500 84px/1.08 var(--serif); letter-spacing: -0.015em; margin: 0; }
.lede { font: 400 27px/1.45 var(--sans); color: var(--ink); margin: 0; max-width: 900px; }
.lede.sub { color: var(--sub); }
.discwrap { width: 650px; align-self: center; margin: 8px 0 18px; }
.key { gap: 14px; font-size: 25px; margin-top: 8px; }
.key .chip { width: 30px; height: 30px; }
.key .chip .k2 { width: 14px; height: 14px; }
.key .chip .k1 { width: 9px; height: 9px; }
.key .chip .k0 { width: 4px; height: 4px; }
.nums { display: grid; grid-template-columns: 1fr 1fr; gap: 44px 40px; margin: 8px 0 40px; }
.num { display: flex; flex-direction: column; gap: 6px; }
.num b { font: 500 150px/1 var(--serif); letter-spacing: -0.02em; }
.num span { font: 600 27px var(--sans); }
.num i { font: 400 20px var(--mono); color: var(--sub); font-style: normal; }
.teal { color: var(--teal); } .amberT { color: var(--amber-t); }
.stripwrap { margin: 8px 0 28px; }
.status { margin: 32px 0 8px; }
.status strong { font-size: 32px; } .status span { font-size: 22px; } .status i { width: 20px; height: 20px; }
.plotrow { display: flex; gap: 40px; align-items: flex-start; min-height: 0; }
.plotrow img { height: 860px; width: auto; border: 1px solid var(--ink); background: #fff; display: block; }
.plotrow .side { display: flex; flex-direction: column; gap: 24px; font: 400 24px/1.45 var(--sans); }
.plotrow .side .glyph.big { grid-template-columns: repeat(3, 26px); gap: 7px; }
.plotrow .side .glyph.big i { width: 26px; height: 26px; border-width: 2.5px; }
.plotrow .side .gl { display: flex; gap: 16px; align-items: center; font-size: 19px; color: var(--sub); }
.plotrow .side .gl div div { line-height: 33px; }
blockquote { margin: 0; font: 500 92px/1.12 var(--serif); letter-spacing: -0.015em; }
blockquote .amberT { font-style: normal; }
"""


def page(body):
    return f"""<!doctype html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Serif:wght@400;500;600&display=swap">
<style>{css}{CARD_CSS}</style></head><body>{body}</body></html>"""


def frame(lang, inner):
    foot = {
        "en": "Independent. Public data. Not affiliated with Breakthrough Listen.",
        "pt": "Independente. Dados públicos. Sem vínculo com o Breakthrough Listen.",
    }[lang]
    return page(
        f'<div class="card"><div class="top"><span class="brand">Cold Case</span>'
        f'<span class="url">coldcaseseti.org</span></div>{inner}'
        f'<div class="foot"><span>{foot}</span></div></div>'
    )


def num_pt(n):
    return f"{n:,}".replace(",", ".")


T = {
    "en": {
        "sky_h": "Where the telescope was pointing",
        "sky_l": f"{len(stars):,} stars in the survey's tables, each placed where it sits in the sky.",
        "k2": f"<strong>{n_op} stars</strong> with a signal still open",
        "k1": f"<strong>{n_ex} stars</strong> where every examined signal is explained",
        "k0": f"<strong>{n_bg} stars</strong> with no signal examined yet",
        "num_h": "The signals a SETI search threw away, looked at again",
        "n1": ("discarded signals examined", "of 47 million the survey logged"),
        "n2": ("explained", "each by a rule that is code"),
        "n3": ("events still open", f"{t['open_signals']} signals"),
        "n4": ("candidates", "among the 771"),
        "num_l": "None of the 771 is a candidate. “Open” means only “not explained by these checks”.",
        "st": ("Open", "Not explained by these checks"),
        "ev_h": "HIP 36357 at 2051.617 MHz",
        "ev_side": [
            "Six five-minute scans, in the order observed: on the star, off it, on, off, on, off.",
            "A narrow line, strong in the first two scans on the star, absent in the third, never seen off it.",
            "Red marks show where the line was predicted. They are annotation, not data.",
            "Every check found nothing local. One observation cannot show more.",
        ],
        "gl": ("on the star", "off the star"),
        "q": "<span class='amberT'>“Open”</span> means only “not explained by these checks”.",
        "q_l": f"{t['closed']} of {t['examined']} signals explained, each by a rule that is code, with its error rate beside it. None of the 771 is a candidate.",
    },
    "pt": {
        "sky_h": "Para onde o telescópio apontava",
        "sky_l": f"{num_pt(len(stars))} estrelas das tabelas da busca, cada uma no seu lugar no céu.",
        "k2": f"<strong>{n_op} estrelas</strong> com um sinal ainda em aberto",
        "k1": f"<strong>{n_ex} estrelas</strong> em que todo sinal examinado foi explicado",
        "k0": f"<strong>{n_bg} estrelas</strong> sem nenhum sinal examinado ainda",
        "num_h": "Os sinais que uma busca SETI descartou, revisados",
        "n1": ("sinais descartados examinados", "de 47 milhões registrados"),
        "n2": ("explicados", "cada um por uma regra em código"),
        "n3": ("eventos ainda em aberto", f"{t['open_signals']} sinais"),
        "n4": ("candidatos", "entre os 771"),
        "num_l": "Nenhum dos 771 é candidato. “Em aberto” quer dizer apenas “não explicado por estas verificações”.",
        "st": ("Em aberto", "Não explicado por estas verificações"),
        "ev_h": "HIP 36357 em 2051,617 MHz",
        "ev_side": [
            "Seis varreduras de cinco minutos, na ordem: na estrela, fora dela, na estrela, fora, na estrela, fora.",
            "Uma linha estreita, forte nas duas primeiras varreduras na estrela, ausente na terceira, nunca vista fora dela.",
            "As marcas vermelhas mostram onde a linha era prevista. São anotação, não dado.",
            "Nenhuma verificação achou origem local. Uma única observação não mostra mais que isso.",
        ],
        "gl": ("na estrela", "fora da estrela"),
        "q": "<span class='amberT'>“Em aberto”</span> quer dizer apenas “não explicado por estas verificações”.",
        "q_l": f"{t['closed']} de {t['examined']} sinais explicados, cada um por uma regra em código, com a taxa de erro ao lado. Nenhum dos 771 é candidato.",
    },
}

ev = by["q00671"]
for lang, x in T.items():
    n = (lambda v: num_pt(v)) if lang == "pt" else (lambda v: f"{v:,}")
    sky = f"""<h1 class="big">{x["sky_h"]}</h1><p class="lede sub">{x["sky_l"]}</p>
<div class="grow"><div class="discwrap">{disc}</div></div>
<div class="key" style="margin-bottom:28px">
<div><span class="chip"><i class="k2"></i></span><span>{x["k2"]}</span></div>
<div><span class="chip"><i class="k1"></i></span><span>{x["k1"]}</span></div>
<div><span class="chip"><i class="k0"></i></span><span>{x["k0"]}</span></div></div>"""
    nums = f"""<h1 class="big">{x["num_h"]}</h1>
<div class="grow"><div class="nums">
<div class="num"><b>{n(t["examined"])}</b><span>{x["n1"][0]}</span><i>{x["n1"][1]}</i></div>
<div class="num"><b class="teal">{n(t["closed"])}</b><span>{x["n2"][0]}</span><i>{x["n2"][1]}</i></div>
<div class="num"><b class="amberT">{n(t["open_events"])}</b><span>{x["n3"][0]}</span><i>{x["n3"][1]}</i></div>
<div class="num"><b>0</b><span>{x["n4"][0]}</span><i>{x["n4"][1]}</i></div>
</div><div class="stripwrap">{strip}</div></div>
<p class="lede" style="margin-bottom:28px">{x["num_l"]}</p>"""
    cells = "".join(
        f"<i{' class=f' if s.get('above') else ''}></i>"
        for s in [s for s in ev["scans"] if s["role"] == "ON"]
        + [s for s in ev["scans"] if s["role"] == "OFF"]
    )
    event = f"""<div class="status open"><i></i><strong>{x["st"][0]}</strong><span>{x["st"][1]}</span></div>
<h1 class="big" style="margin-top:8px">{x["ev_h"]}</h1>
<div class="grow" style="justify-content:flex-start"><div class="plotrow"><img src="{plot}" alt="">
<div class="side"><div class="gl"><span class="glyph big">{cells}</span><div><div>{x["gl"][0]}</div><div>{x["gl"][1]}</div></div></div>
{"".join(f"<div>{p}</div>" for p in x["ev_side"])}</div></div></div>"""
    quote = f"""<div class="grow"><blockquote>{x["q"]}</blockquote>
<p class="lede sub" style="margin-top:48px">{x["q_l"]}</p>
<div class="stripwrap" style="margin-top:56px">{strip}</div></div>"""
    for i, (name, inner) in enumerate(
        (("sky", sky), ("numbers", nums), ("event", event), ("open", quote)), 1
    ):
        (OUT / f"{i}-{name}-{lang}.html").write_text(frame(lang, inner))
print(sorted(p.name for p in OUT.glob("*.html")), n_op, n_ex, n_bg, t)
