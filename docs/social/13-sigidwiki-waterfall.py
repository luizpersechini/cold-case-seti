"""Waterfall image with real axes for a wiki entry, from the first panel of a case's plot.
usage: python wf.py REPO CASE FREQ_MHZ LO_KHZ HI_KHZ "TITLE" OUT.png"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

root, cid, f0, lo, hi, title, out = Path(sys.argv[1]), sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]), sys.argv[6], sys.argv[7]
im = Image.open(root / "site_data" / "plots" / f"{cid}.webp").convert("RGB")
a = np.asarray(im).astype(int)
filled = (a.sum(2) < 600).mean(1) > 0.7
edges = np.flatnonzero(np.diff(np.r_[0, filled.astype(int), 0]))
rows = [(t, b) for t, b in edges.reshape(-1, 2) if b - t > 60]
t, b = rows[0]
cols = np.flatnonzero((a[t:b].sum(2) < 600).mean(0) > 0.7)
left, right = cols[0], cols[-1]
mid, per = (left + right) / 2, (right - left) / 5.0
x0, x1 = int(mid + lo * per), int(mid + hi * per)
panel = np.asarray(im.crop((x0, t + 10, x1, b - 10)))
frac = 10 / (b - t)  # the part of the 5 minutes cut off at each end with the red marks
fig, ax = plt.subplots(figsize=(9, 4.2), dpi=150)
ax.imshow(panel, aspect="auto", extent=[f0 * 1e3 + lo - int(f0) * 1e3, f0 * 1e3 + hi - int(f0) * 1e3, 300 * (1 - frac), 300 * frac])
ax.set_xlabel(f"frequency, kHz above {int(f0)} MHz (as received at the telescope)")
ax.set_ylabel("time, s")
ax.set_title(title, fontsize=11)
fig.tight_layout()
fig.savefig(out)
print(out, panel.shape)
