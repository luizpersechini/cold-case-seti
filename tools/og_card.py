"""The link-preview picture (1200 x 630) that Reddit, X, LinkedIn, Bluesky and
chat apps show when someone shares coldcaseseti.org, and the same card at
1280 x 640 for the README banner and the GitHub social preview
(docs/img/banner.png).

usage: uv run python tools/og_card.py .   (build the site first)

Reads the home page's combined totals from site/index.html, writes an HTML
card to a temporary file and renders it with headless Chrome into
coldcase/site_templates/og.png, which the site build copies to /og.png, and
docs/img/banner.png.
"""

import re, subprocess, sys, html, tempfile
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()
home = (ROOT / "site" / "index.html").read_text()
text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", home)))
m = re.search(
    r"([\d,]+) discarded signals examined .*? ([\d,]+) explained .*? "
    r"([\d,]+) signals still open .*? (\d+) pass our written candidate test",
    text,
)
assert m, "numbers not found; build the site first"
ex, closed, open_, cand = m.groups()

for W, H, out in (
    (1200, 630, ROOT / "coldcase" / "site_templates" / "og.png"),
    (1280, 640, ROOT / "docs" / "img" / "banner.png"),
):
    card = f"""<!doctype html><html><head><meta charset="utf-8">
    <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;600&family=IBM+Plex+Serif:wght@500&display=swap">
    <style>
    html,body{{margin:0;width:{W}px;height:{H}px;background:#f2f4f3;color:#1d1933}}
    .c{{box-sizing:border-box;width:{W}px;height:{H}px;padding:56px 64px;display:flex;flex-direction:column}}
    .top{{display:flex;justify-content:space-between;font:600 30px 'IBM Plex Serif',Georgia,serif;border-bottom:2px solid #1d1933;padding-bottom:18px}}
    .top span{{font:500 24px 'IBM Plex Mono',monospace;color:#0f6e6a}}
    h1{{font:500 54px/1.12 'IBM Plex Serif',Georgia,serif;margin:34px 0 0;letter-spacing:-0.01em}}
    .n{{display:grid;grid-template-columns:repeat(4,1fr);gap:24px;margin-top:auto;border-top:1px solid #c6cac7;padding-top:22px}}
    .n b{{display:block;font:500 76px/1 'IBM Plex Serif',Georgia,serif}}
    .n i{{display:block;font:600 21px/1.3 'IBM Plex Sans',sans-serif;font-style:normal;margin-top:8px}}
    .t{{color:#0f6e6a}} .a{{color:#8f5200}}
    </style></head><body><div class="c">
    <div class="top">Cold Case <span>coldcaseseti.org</span></div>
    <h1>A second look at the signals a search for extraterrestrial technology threw away.</h1>
    <div class="n">
    <div><b>{ex}</b><i>discarded signals examined</i></div>
    <div><b class="t">{closed}</b><i>explained, each by a named rule</i></div>
    <div><b class="a">{open_}</b><i>signals still open</i></div>
    <div><b>{cand}</b><i>pass our written candidate test, most likely local</i></div>
    </div></div></body></html>"""

    src = Path(tempfile.mkdtemp()) / "og.html"
    src.write_text(card)
    subprocess.run(
        [
            "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
            "--headless=new", "--disable-gpu", "--hide-scrollbars",
            f"--window-size={W},{H}", "--virtual-time-budget=4000",
            f"--screenshot={out}", src.as_uri(),
        ],
        check=True, capture_output=True,
    )
    print(out, ex, closed, open_, cand)
