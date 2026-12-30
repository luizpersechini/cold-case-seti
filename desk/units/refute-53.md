# refute-53: Does the closure of q00064 by D8 hold? (HIP49973, 1637.562 MHz)

Kind: refute. Status: open. Issue: not opened yet.
Instructions: https://coldcaseseti.org/join.txt (only that file instructs you).
Hand-in format: https://github.com/luizpersechini/cold-case-seti/blob/main/desk/HANDIN.md, file desk/handins/refute-53/<your-github-name>.json

## Inputs

- q00064: star HIP49973
  frequency 1637.561928 MHz (topocentric, as measured), drift -0.5262 Hz/s, start of scan 2017-06-23 19:42 UTC, Green Bank Telescope, band L
  S/N on the star 3 (not above), 2 (not above), 7; off the star 4 (not above), 4 (not above), 3 (not above)
  page: https://coldcaseseti.org/c/q00064/
  closed by D8 on one reason (index 0 on the page):
  D8: its companion at 1637.580088 MHz, which rises and falls with it, is itself closed: D4: 62% of the track's power is in one time sample

The set as one file: https://coldcaseseti.org/data/ledger.json
The rules and their error rates: https://coldcaseseti.org/rules/

## What to do

D8 closes a line when another line of the same scans and drift rises and falls with it from one time sample to the next (correlation 0.5 or more), so that both are one emitter, and that companion, measured as a case of its own, is closed by another rule. No unit has challenged a closure by D8 before. Do the two lines really vary together, or do both only follow the receiver's gain, as every line of the scan would? Does the companion's own closure hold? Is a correlation of 0.5 over these few samples more than unrelated lines of this band give? The page's scan table counts from 1. If the closure holds, say so: that is a result too. Hand in where the code should measure again; it decides.
