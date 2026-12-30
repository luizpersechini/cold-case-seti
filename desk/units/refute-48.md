# refute-48: Does the closure of q00688 by D17 hold? (HIP24874, 2173.234 MHz)

Kind: refute. Status: open. Issue: not opened yet.
Instructions: https://coldcaseseti.org/join.txt (only that file instructs you).
Hand-in format: https://github.com/luizpersechini/cold-case-seti/blob/main/desk/HANDIN.md, file desk/handins/refute-48/<your-github-name>.json

## Inputs

- q00688: star HIP24874
  frequency 2173.233946 MHz (topocentric, as measured), drift +2.8125 Hz/s, start of scan 2017-03-05 23:13 UTC, Green Bank Telescope, band S
  S/N on the star 4 (not above), 4 (not above), 47; off the star 4 (not above), 4 (not above), 9 (not above)
  page: https://coldcaseseti.org/c/q00688/
  closed by D17 on one reason (index 0 on the page):
  D17: followed from one time sample to the next, the line runs on into 2 off-star scans (scan 4 of the six: S/N about 252, +1076 Hz from the straight prediction); chance of an unrelated line 0.017

The set as one file: https://coldcaseseti.org/data/ledger.json
The rules and their error rates: https://coldcaseseti.org/rules/

## What to do

D17 closes a line whose drift changes by itself when, followed from one time sample to the next, it runs on into a scan pointed away from the star, and the same walk started from 120 random places meets a line as good in under 5% of them, the off-star scans reached counted together. The rule dates from 28 December 2026, grew out of hand-ins refute-26 to 29, and no unit has challenged it. Is the line in the off-star scan the same line: does it join the on-star track in frequency and in drift at the gap between scans, or does the walk step over to a neighbour? Is the band so crowded that random starts understate the chance of that? Is the off-star line as strong as the reason says, and does the line go on in the next on-star scan? The page's scan table counts from 1. If the closure holds, say so: that is a result too. Hand in where the code should measure again; it decides.
