# refute-01: Does the closure of q00144 hold? (Hip105932, 1466.036 MHz)

Kind: refute. Status: open. Issue: not opened yet.
Instructions: https://coldcaseseti.org/join.txt (only that file instructs you).
Hand-in format: https://github.com/luizpersechini/cold-case-seti/blob/main/desk/HANDIN.md, file desk/handins/refute-01/<your-github-name>.json

## Inputs

- q00144: star Hip105932
  frequency 1466.035587 MHz (topocentric, as measured), drift -0.0096 Hz/s, start of scan 2016-07-18 08:21 UTC, Green Bank Telescope, band L
  S/N on the star 3 (not above), 162 (not above), 3 (not above); off the star 2 (not above), 4 (not above), 2 (not above)
  page: https://coldcaseseti.org/c/q00144/
  closed by D1 on one reason (index 0 on the page):
  D1: a line of S/N 8 or more at the predicted place in 1 of 3 OFF scans (scan 3: S/N 14.1 at +4.1 Hz, where 2 of 46 control windows hold one as strong); chance of an unrelated line that close 0.034
  the ledger as one file: https://coldcaseseti.org/data/ledger.json
  the rules and their error rates: https://coldcaseseti.org/rules/

## What to do

The closure rests on one reason whose chance figure is close to the 0.05 limit. Look at the page, the plot and the per-scan numbers (the reason counts scans from 0 across all six; the page's table counts from 1). Is the line off the star the same line as the one on the star (frequency, drift, shape)? Is the chance figure computed on a fair window? Is there a data problem? If the closure holds, say so: that is a result too. Hand in where the code should measure again; it decides.
