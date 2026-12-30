# refute-54: Does the closure of q00767 by D8 hold? (HIP93805, 1974.325 MHz)

Kind: refute. Status: open. Issue: not opened yet.
Instructions: https://coldcaseseti.org/join.txt (only that file instructs you).
Hand-in format: https://github.com/luizpersechini/cold-case-seti/blob/main/desk/HANDIN.md, file desk/handins/refute-54/<your-github-name>.json

## Inputs

- q00767: star HIP93805
  frequency 1974.325165 MHz (topocentric, as measured), drift +0.0690 Hz/s, start of scan 2016-04-26 10:27 UTC, Green Bank Telescope, band S
  S/N on the star 248, 78 (not above), 188 (not above); off the star 10 (not above), 16 (not above), 163 (not above)
  page: https://coldcaseseti.org/c/q00767/
  closed by D8 on one reason (index 0 on the page):
  D8: its companion at 1974.349164 MHz, which rises and falls with it, is itself closed: D1: the line followed from scan to scan reaches off-star scan 1 (S/N 12.6, drift +0.049 Hz/s, -6 Hz from where it was heading); chance of an unrelated line that close 0.036

The set as one file: https://coldcaseseti.org/data/ledger.json
The rules and their error rates: https://coldcaseseti.org/rules/

## What to do

D8 closes a line when another line of the same scans and drift rises and falls with it from one time sample to the next (correlation 0.5 or more), so that both are one emitter, and that companion, measured as a case of its own, is closed by another rule. No unit has challenged a closure by D8 before. Do the two lines really vary together, or do both only follow the receiver's gain, as every line of the scan would? Does the companion's own closure hold? Is a correlation of 0.5 over these few samples more than unrelated lines of this band give? The page's scan table counts from 1. If the closure holds, say so: that is a result too. Hand in where the code should measure again; it decides.
