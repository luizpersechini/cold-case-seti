# refute-44: Does the closure of s4a364 by D18 hold? (HIP108782, 1928.905 MHz)

Kind: refute. Status: open. Issue: not opened yet.
Instructions: https://coldcaseseti.org/join.txt (only that file instructs you).
Hand-in format: https://github.com/luizpersechini/cold-case-seti/blob/main/desk/HANDIN.md, file desk/handins/refute-44/<your-github-name>.json

## Inputs

- s4a364: star HIP108782
  frequency 1928.904565 MHz (topocentric, as measured), drift -0.0096 Hz/s, start of scan 2018-04-15 16:34 UTC, Green Bank Telescope, band S
  S/N on the star 33 (not above), 58 (not above), 60; off the star 31 (not above), 12 (not above), 26 (not above)
  page: https://coldcaseseti.org/t/s4a364/
  closed by D18 on one reason (index 0 on the page):
  D18: the line is one tooth of a regular comb of lines about 100 Hz apart that stands in all 3 on-star scans and in 3 of the 3 off-star scans; beside the other teeth it is at most 1.08 times as bright on the star and 0.99 times at the predicted place off it

The set as one file: https://coldcaseseti.org/data/third.json
The rules and their error rates: https://coldcaseseti.org/rules/

## What to do

D18 closes a line that is one tooth of a comb of evenly spaced lines 100 Hz apart or closer, where D14 has too few places to count. The comb must stand in the three on-star scans and in at least two off-star scans; the line must sit on a tooth; and beside the other teeth of its scan it may be at most 1.15 times as bright on the star as the tooth at the predicted place is off the star, on a comb whose other teeth keep within half of that. The rule dates from 30 December 2026 and no unit has challenged it. Its own test names what it cannot see: a signal from the star fainter than a quarter of a tooth, on a tooth, closes with it (27 of 320 planted tones of our usual test strength did). Is there a comb at this spacing in all six scans, and does it keep its spacing and its place from scan to scan? Is the line on a tooth or between two? Beside its neighbours, is it as bright off the star as on it? Is there anything at the line's place that the comb does not explain: another width, another drift, a tooth that comes and goes with the pointing? The page's scan table counts from 1. If the closure holds, say so: that is a result too. Hand in where the code should measure again; it decides.
