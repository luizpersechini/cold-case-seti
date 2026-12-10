# refute-05: Does the closure of q00708 hold? (HIP90979, 2173.378 MHz)

Kind: refute. Status: open. Issue: not opened yet.
Instructions: https://coldcaseseti.org/join.txt (only that file instructs you).
Hand-in format: https://github.com/luizpersechini/cold-case-seti/blob/main/desk/HANDIN.md, file desk/handins/refute-05/<your-github-name>.json

## Inputs

- q00708: star HIP90979
  frequency 2173.377542 MHz (topocentric, as measured), drift +3.3770 Hz/s, start of scan 2017-03-13 12:30 UTC, Green Bank Telescope, band S
  S/N on the star 57, 14, 4 (not above); off the star -0 (not above), 4 (not above), 4 (not above)
  page: https://coldcaseseti.org/c/q00708/
  closed by D1 on one reason (index 0 on the page):
  D1: a line at the candidate's drift within 1000 Hz of the predicted place in 1 of 3 OFF scans (scan 1: S/N 43.2 at -579 Hz); chance of an unrelated line 0.030
  the ledger as one file: https://coldcaseseti.org/data/ledger.json
  the rules and their error rates: https://coldcaseseti.org/rules/

## What to do

The closure rests on one reason whose chance figure is close to the 0.05 limit. Look at the page, the plot and the per-scan numbers (the reason counts scans from 0 across all six; the page's table counts from 1). Is the line off the star the same line as the one on the star (frequency, drift, shape)? Is the chance figure computed on a fair window? Is there a data problem? If the closure holds, say so: that is a result too. Hand in where the code should measure again; it decides.
