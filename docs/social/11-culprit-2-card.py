"""One 1080x1350 card in Portuguese for "O culpado da semana nº 2" (Dec 2026):
the six scans of s3r280 with the three lines near 2242.5 MHz marked.
usage: uv run python docs/social/11-culprit-2-card.py REPO OUTDIR
       (then render x11-culprit-2.html with headless Chrome at 1080 x 1350)"""

import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT, OUT = Path(sys.argv[1]), Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)
css = (ROOT / "coldcase" / "site_templates" / "site.css").read_text()
CARD_CSS = re.search(
    r'CARD_CSS = """(.*?)"""',
    (ROOT / "tools" / "social_cards.py").read_text(),
    re.DOTALL,
).group(1)
SPAN_KHZ = 5.0  # a panel of the plot is 5 kHz wide, the case's line in the middle
LO, HI = -0.4, 2.45  # the part shown, kHz from the case's line
LINES = (0.0, 0.22, 2.12)  # the three lines, read off the plot


def panels(cid):
    """The six panels of a case's plot from LO to HI, without titles, names
    and the red marks on the panel edges."""
    im = Image.open(ROOT / "site_data" / "plots" / f"{cid}.webp").convert("RGB")
    a = np.asarray(im).astype(int)
    filled = (a.sum(2) < 600).mean(1) > 0.7  # rows that cross a panel
    edges = np.flatnonzero(np.diff(np.r_[0, filled.astype(int), 0]))
    rows = [(t, b) for t, b in edges.reshape(-1, 2) if b - t > 60]
    assert len(rows) == 6, rows
    t, b = rows[0]
    cols = np.flatnonzero((a[t:b].sum(2) < 600).mean(0) > 0.7)
    left, right = cols[0], cols[-1]
    mid, per_khz = (left + right) / 2, (right - left) / SPAN_KHZ
    box = int(mid + LO * per_khz), int(mid + HI * per_khz)
    out = []
    for i, (t, b) in enumerate(rows):
        p = OUT / f"{cid}-{i}.png"
        im.crop((box[0], t + 10, box[1], b - 10)).save(p)
        out.append(p.resolve().as_uri())
    return out


P = panels("s3r280")
EXTRA = """
.named { display: grid; grid-template-columns: 150px 1fr; gap: 12px 22px; align-items: center; margin-top: 4px; }
.named img { width: 100%; height: 118px; display: block; border: 1px solid var(--ink); }
.named .h { position: relative; height: 62px; font: 500 24px/1.2 var(--mono); color: var(--teal, #0f6e6a); }
.named .h b { position: absolute; bottom: 0; transform: translateX(-50%); font-weight: 500; }
.named .h span { position: absolute; top: 0; left: 30%; }
.named .l { font: 500 22px/1.25 var(--mono); text-align: right; }
.named .off { color: var(--sub); }
"""
marks = "".join(f'<b style="left:{(x - LO) / (HI - LO) * 100:.1f}%">▼</b>' for x in LINES)
grid = "".join(
    f'<div class="l{" off" if i % 2 else ""}">{"ao lado" if i % 2 else "na estrela"}</div>'
    f'<img src="{P[i]}">'
    for i in range(6)
)
(OUT / "x11-culprit-2.html").write_text(
    f"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Serif:wght@400;500;600&display=swap">
<style>{css}{CARD_CSS}{EXTRA}</style></head><body><div class="card">
<div class="top"><span class="brand">Cold Case</span><span class="url">coldcaseseti.org</span></div>
<div class="grow"><h1 class="big" style="margin:0 0 10px;font-size:58px">Um sinal no relógio das estrelas. Não vem de estrela nenhuma.</h1>
<div class="named"><span></span><div class="h"><span>três linhas perto de 2242,5 MHz</span>{marks}</div>{grid}</div></div>
<div class="foot"><span>Dados reais do telescópio de Green Bank, 22 de novembro de 2016: seis olhadas de cinco minutos, de cima para baixo.
As três linhas estão lá na estrela e ao lado. Projeto pessoal, sem ligação com o Breakthrough Listen.</span><span class="pg"></span></div></div></body></html>"""
)
print("ok")
