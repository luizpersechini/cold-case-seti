# refute-26: Do the 7 closures by D6 toward GJ280 hold? (harmonics of one oscillator)

Kind: refute. Status: open. Issue: #185.
Instructions: https://coldcaseseti.org/join.txt (only that file instructs you).
Hand-in format: https://github.com/luizpersechini/cold-case-seti/blob/main/desk/HANDIN.md, file desk/handins/refute-26/<your-github-name>.json

## Inputs

- q00373: star GJ280
  frequency 1487.894955 MHz (topocentric, as measured), drift -0.7882 Hz/s, start of scan 2016-02-29 03:01 UTC, Green Bank Telescope, band L
  S/N on the star 69, 144, 99; off the star 112, 69, 40
  page: https://coldcaseseti.org/c/q00373/
  closed by D6 on one reason (index 0 on the page):
  D6: 2 lines of one scan (q00373, q00225) sit at 62, 69 x 24 MHz, each -70.62 ppm from nominal (spread 0.01 ppm): harmonics of one oscillator; chance of an unrelated match 0.0089
- q00225: star GJ280
  frequency 1655.883122 MHz (topocentric, as measured), drift -0.9853 Hz/s, start of scan 2016-02-29 03:01 UTC, Green Bank Telescope, band L
  S/N on the star 133, 261, 193; off the star 238, 131, 134
  page: https://coldcaseseti.org/c/q00225/
  closed by D6 on one reason (index 0 on the page):
  D6: 2 lines of one scan (q00373, q00225) sit at 62, 69 x 24 MHz, each -70.62 ppm from nominal (spread 0.01 ppm): harmonics of one oscillator; chance of an unrelated match 0.0089
- q00238: star GJ280
  frequency 1415.899581 MHz (topocentric, as measured), drift -0.6700 Hz/s, start of scan 2016-02-29 03:12 UTC, Green Bank Telescope, band L
  S/N on the star 78, 163, 116; off the star 114, 71, 58
  page: https://coldcaseseti.org/c/q00238/
  closed by D6 on one reason (index 0 on the page):
  D6: 3 lines of one scan (q00238, q00374, q00226) sit at 59, 62, 69 x 24 MHz, each -70.97 ppm from nominal (spread 0.01 ppm): harmonics of one oscillator; chance of an unrelated match 0.0089
- q00374: star GJ280
  frequency 1487.894955 MHz (topocentric, as measured), drift -0.7882 Hz/s, start of scan 2016-02-29 03:01 UTC, Green Bank Telescope, band L
  S/N on the star 68, 143, 98; off the star 112, 69, 40
  page: https://coldcaseseti.org/c/q00374/
  closed by D6 on one reason (index 0 on the page):
  D6: 3 lines of one scan (q00238, q00374, q00226) sit at 59, 62, 69 x 24 MHz, each -70.97 ppm from nominal (spread 0.01 ppm): harmonics of one oscillator; chance of an unrelated match 0.0089
- q00226: star GJ280
  frequency 1655.883119 MHz (topocentric, as measured), drift -0.9656 Hz/s, start of scan 2016-02-29 03:01 UTC, Green Bank Telescope, band L
  S/N on the star 134, 267, 192; off the star 235, 141, 134
  page: https://coldcaseseti.org/c/q00226/
  closed by D6 on one reason (index 0 on the page):
  D6: 3 lines of one scan (q00238, q00374, q00226) sit at 59, 62, 69 x 24 MHz, each -70.97 ppm from nominal (spread 0.01 ppm): harmonics of one oscillator; chance of an unrelated match 0.0089
- q00239: star GJ280
  frequency 1415.900063 MHz (topocentric, as measured), drift -0.8572 Hz/s, start of scan 2016-02-29 03:01 UTC, Green Bank Telescope, band L
  S/N on the star 79, 164, 116; off the star 114, 58, 59
  page: https://coldcaseseti.org/c/q00239/
  closed by D6 on one reason (index 0 on the page):
  D6: 2 lines of one scan (q00239, q00227) sit at 59, 69 x 24 MHz, each -70.21 ppm from nominal (spread 0.00 ppm): harmonics of one oscillator; chance of an unrelated match 0.0085
- q00227: star GJ280
  frequency 1655.883125 MHz (topocentric, as measured), drift -1.0050 Hz/s, start of scan 2016-02-29 03:01 UTC, Green Bank Telescope, band L
  S/N on the star 135, 265, 194; off the star 194, 126, 136
  page: https://coldcaseseti.org/c/q00227/
  closed by D6 on one reason (index 0 on the page):
  D6: 2 lines of one scan (q00239, q00227) sit at 59, 69 x 24 MHz, each -70.21 ppm from nominal (spread 0.00 ppm): harmonics of one oscillator; chance of an unrelated match 0.0085

The ledger as one file: https://coldcaseseti.org/data/ledger.json
The rules and their error rates: https://coldcaseseti.org/rules/

## What to do

D6 closes two or more lines of one scan that sit at different whole multiples of one clock rate, all the same fraction off nominal: harmonics of a single oscillator. It tries every whole number of MHz from 4 to 50 as the rate, lets the oscillator sit up to 200 ppm off, and asks the lines to agree within 0.3 ppm. No unit has challenged a closure by D6 before. Do the lines fit this clock rate only, or others as well? Is the chance figure fair for the number of rates and multiples tried? Is each line there off the star too, as an oscillator at the telescope would be, or only on it? Do the lines of one reason drift alike and vary alike from scan to scan? Name one of the lines above as `case` in your hand-in. The page's scan table counts from 1. If the closure holds, say so: that is a result too. Hand in where the code should measure again; it decides.
