# refute-29: Does the closure of q00661 by D6 hold? (HIP87108, 1415.847 MHz)

Kind: refute. Status: open. Issue: #188.
Instructions: https://coldcaseseti.org/join.txt (only that file instructs you).
Hand-in format: https://github.com/luizpersechini/cold-case-seti/blob/main/desk/HANDIN.md, file desk/handins/refute-29/<your-github-name>.json

## Inputs

- q00661: star HIP87108
  frequency 1415.847079 MHz (topocentric, as measured), drift -0.0690 Hz/s, start of scan 2016-03-03 14:50 UTC, Green Bank Telescope, band L
  S/N on the star 102, 3 (not above), 3 (not above); off the star 3 (not above), 3 (not above), 3 (not above)
  page: https://coldcaseseti.org/c/q00661/
  closed by D6 on one reason (index 0 on the page):
  D6: 3 lines of one scan (q00661 companion 1391.8497 MHz, q00661, q00661 companion 1487.8393 MHz) sit at 58, 59, 62 x 24 MHz, each -108.00 ppm from nominal (spread 0.00 ppm): harmonics of one oscillator; chance of an unrelated match 0.0136

The ledger as one file: https://coldcaseseti.org/data/ledger.json
The rules and their error rates: https://coldcaseseti.org/rules/

## What to do

D6 closes two or more lines of one scan that sit at different whole multiples of one clock rate, all the same fraction off nominal: harmonics of a single oscillator. It tries every whole number of MHz from 4 to 50 as the rate, lets the oscillator sit up to 200 ppm off, and asks the lines to agree within 0.3 ppm. No unit has challenged a closure by D6 before. Do the lines fit this clock rate only, or others as well? Is the chance figure fair for the number of rates and multiples tried? Is each line there off the star too, as an oscillator at the telescope would be, or only on it? Do the lines of one reason drift alike and vary alike from scan to scan? The page's scan table counts from 1. If the closure holds, say so: that is a result too. Hand in where the code should measure again; it decides.
