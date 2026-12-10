# refute-03: Does the closure of q00551 hold? (Hip62956, 1457.984 MHz)

Kind: refute. Status: open. Issue: not opened yet.
Instructions: https://coldcaseseti.org/join.txt (only that file instructs you).
Hand-in format: https://github.com/luizpersechini/cold-case-seti/blob/main/desk/HANDIN.md, file desk/handins/refute-03/<your-github-name>.json

## Inputs

- q00551: star Hip62956
  frequency 1457.983606 MHz (topocentric, as measured), drift -0.9375 Hz/s, start of scan 2016-09-11 18:52 UTC, Green Bank Telescope, band L
  S/N on the star 202, 3 (not above), 4 (not above); off the star 2 (not above), 4 (not above), 4 (not above)
  page: https://coldcaseseti.org/c/q00551/
  closed by D1 on one reason (index 0 on the page):
  D1: a line at the candidate's drift within 300 Hz of the predicted place in 1 of 3 OFF scans (scan 1: S/N 38.3 at -219 Hz); chance of an unrelated line 0.030
  the ledger as one file: https://coldcaseseti.org/data/ledger.json
  the rules and their error rates: https://coldcaseseti.org/rules/

## What to do

The closure rests on one reason whose chance figure is close to the 0.05 limit. Look at the page, the plot and the per-scan numbers (the reason counts scans from 0 across all six; the page's table counts from 1). Is the line off the star the same line as the one on the star (frequency, drift, shape)? Is the chance figure computed on a fair window? Is there a data problem? If the closure holds, say so: that is a result too. Hand in where the code should measure again; it decides.
