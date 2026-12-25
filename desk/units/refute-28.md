# refute-28: Do the 2 closures by D6 toward HIP37766 hold? (harmonics of one oscillator)

Kind: refute. Status: open. Issue: #187.
Instructions: https://coldcaseseti.org/join.txt (only that file instructs you).
Hand-in format: https://github.com/luizpersechini/cold-case-seti/blob/main/desk/HANDIN.md, file desk/handins/refute-28/<your-github-name>.json

## Inputs

- q00510: star HIP37766
  frequency 1655.878296 MHz (topocentric, as measured), drift -0.5715 Hz/s, start of scan 2016-02-29 04:18 UTC, Green Bank Telescope, band L
  S/N on the star 3 (not above), 3 (not above), 251; off the star 3 (not above), 15 (not above), 25 (not above)
  page: https://coldcaseseti.org/c/q00510/
  closed by D6 on one reason (index 0 on the page):
  D6: 2 lines of one scan (q00510, q00673) sit at 69, 77 x 24 MHz, each -73.60 ppm from nominal (spread 0.10 ppm): harmonics of one oscillator; chance of an unrelated match 0.0111
- q00673: star HIP37766
  frequency 1847.864181 MHz (topocentric, as measured), drift -0.5912 Hz/s, start of scan 2016-02-29 04:18 UTC, Green Bank Telescope, band L
  S/N on the star 3 (not above), 3 (not above), 107; off the star 3 (not above), 2 (not above), 9 (not above)
  page: https://coldcaseseti.org/c/q00673/
  closed by D6 on one reason (index 0 on the page):
  D6: 2 lines of one scan (q00510, q00673) sit at 69, 77 x 24 MHz, each -73.60 ppm from nominal (spread 0.10 ppm): harmonics of one oscillator; chance of an unrelated match 0.0111

The ledger as one file: https://coldcaseseti.org/data/ledger.json
The rules and their error rates: https://coldcaseseti.org/rules/

## What to do

D6 closes two or more lines of one scan that sit at different whole multiples of one clock rate, all the same fraction off nominal: harmonics of a single oscillator. It tries every whole number of MHz from 4 to 50 as the rate, lets the oscillator sit up to 200 ppm off, and asks the lines to agree within 0.3 ppm. No unit has challenged a closure by D6 before. Do the lines fit this clock rate only, or others as well? Is the chance figure fair for the number of rates and multiples tried? Is each line there off the star too, as an oscillator at the telescope would be, or only on it? Do the lines of one reason drift alike and vary alike from scan to scan? Name one of the lines above as `case` in your hand-in. The page's scan table counts from 1. If the closure holds, say so: that is a result too. Hand in where the code should measure again; it decides.
