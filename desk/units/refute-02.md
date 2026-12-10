# refute-02: Does the closure of q00544 hold? (Hip14954, 2737.145 MHz)

Kind: refute. Status: open. Issue: not opened yet.
Instructions: https://coldcaseseti.org/join.txt (only that file instructs you).
Hand-in format: https://github.com/luizpersechini/cold-case-seti/blob/main/desk/HANDIN.md, file desk/handins/refute-02/<your-github-name>.json

## Inputs

- q00544: star Hip14954
  frequency 2737.145249 MHz (topocentric, as measured), drift -0.0383 Hz/s, start of scan 2016-09-04 11:49 UTC, Green Bank Telescope, band S
  S/N on the star 3 (not above), 2 (not above), 117; off the star 13 (not above), 3 (not above), 3 (not above)
  page: https://coldcaseseti.org/c/q00544/
  closed by D1 on one reason (index 0 on the page):
  D1: a line of S/N 8 or more at the predicted place in 1 of 3 OFF scans (scan 1: S/N 13.1 at -8.2 Hz, where 2 of 46 control windows hold one as strong); chance of an unrelated line that close 0.038
  the ledger as one file: https://coldcaseseti.org/data/ledger.json
  the rules and their error rates: https://coldcaseseti.org/rules/

## What to do

The closure rests on one reason whose chance figure is close to the 0.05 limit. Look at the page, the plot and the per-scan numbers (the reason counts scans from 0 across all six; the page's table counts from 1). Is the line off the star the same line as the one on the star (frequency, drift, shape)? Is the chance figure computed on a fair window? Is there a data problem? If the closure holds, say so: that is a result too. Hand in where the code should measure again; it decides.
