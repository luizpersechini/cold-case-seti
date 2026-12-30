# refute-50: Does the closure of s3r219 by D14 hold? (HIP10416, 1861.582 MHz)

Kind: refute. Status: open. Issue: not opened yet.
Instructions: https://coldcaseseti.org/join.txt (only that file instructs you).
Hand-in format: https://github.com/luizpersechini/cold-case-seti/blob/main/desk/HANDIN.md, file desk/handins/refute-50/<your-github-name>.json

## Inputs

- s3r219: star HIP10416
  frequency 1861.581744 MHz (topocentric, as measured), drift +0.0000 Hz/s, start of scan 2016-10-08 06:37 UTC, Green Bank Telescope, band S
  S/N on the star 828 (not above), 685, 1102; off the star 146 (not above), 253 (not above), 68 (not above)
  page: https://coldcaseseti.org/s/s3r219/
  closed by D14 on one reason (index 0 on the page):
  D14: the line is one tooth of a comb of lines about 500 Hz apart that fills its window (0.6% of places on the comb are as bright), and the predicted place is on a tooth of the same comb in 2 of the 3 off-star scan(s) that hold it

The set as one file: https://coldcaseseti.org/data/second.json
The rules and their error rates: https://coldcaseseti.org/rules/

## What to do

D14 closes a line that is one tooth of a comb of evenly spaced lines filling its few kilohertz: folded at the comb's spacing, at most 2% of the places are as bright as the line's place, and the predicted place is on a tooth of the same comb in at least half of the off-star scans that hold the comb. No unit has challenged these three closures. Is the comb there off the star at the same spacing, or only on it? Is the line on a tooth, and no brighter than its neighbours? With one off-star scan that does not agree, or does not hold the comb, what does that scan show at the predicted place? The page's scan table counts from 1. If the closure holds, say so: that is a result too. Hand in where the code should measure again; it decides.
