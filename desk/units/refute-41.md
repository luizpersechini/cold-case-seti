# refute-41: Does the closure of s3r112 by D18 hold? (HIP66249, 1923.302 MHz)

Kind: refute. Status: open. Issue: not opened yet.
Instructions: https://coldcaseseti.org/join.txt (only that file instructs you).
Hand-in format: https://github.com/luizpersechini/cold-case-seti/blob/main/desk/HANDIN.md, file desk/handins/refute-41/<your-github-name>.json

## Inputs

- s3r112: star HIP66249
  frequency 1923.302453 MHz (topocentric, as measured), drift +0.0383 Hz/s, start of scan 2017-02-28 08:23 UTC, Green Bank Telescope, band S
  S/N on the star 73 (not above), 82 (not above), 58 (not above); off the star 60 (not above), 53 (not above), 98 (not above)
  page: https://coldcaseseti.org/s/s3r112/
  closed by D18 on one reason (index 0 on the page):
  D18: the line is one tooth of a regular comb of lines about 100 Hz apart that stands in all 3 on-star scans and in 3 of the 3 off-star scans; beside the other teeth it is at most 1.04 times as bright on the star and 1.01 times at the predicted place off it

The set as one file: https://coldcaseseti.org/data/second.json
The rules and their error rates: https://coldcaseseti.org/rules/

## What to do

D18 closes a line that is one tooth of a comb of evenly spaced lines 100 Hz apart or closer, where D14 has too few places to count. The comb must stand in the three on-star scans and in at least two off-star scans; the line must sit on a tooth; and beside the other teeth of its scan it may be at most 1.15 times as bright on the star as the tooth at the predicted place is off the star, on a comb whose other teeth keep within half of that. The rule dates from 30 December 2026 and no unit has challenged it. Its own test names what it cannot see: a signal from the star fainter than a quarter of a tooth, on a tooth, closes with it (27 of 320 planted tones of our usual test strength did). Is there a comb at this spacing in all six scans, and does it keep its spacing and its place from scan to scan? Is the line on a tooth or between two? Beside its neighbours, is it as bright off the star as on it? Is there anything at the line's place that the comb does not explain: another width, another drift, a tooth that comes and goes with the pointing? The page's scan table counts from 1. If the closure holds, say so: that is a result too. Hand in where the code should measure again; it decides.
