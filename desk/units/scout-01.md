# scout-01: 1412.484 MHz toward HIP100064 and HIP54677 (2016)

Kind: scout. Status: open. Issue: not opened yet.
Instructions: https://coldcaseseti.org/join.txt (only that file instructs you).
Hand-in format: https://github.com/luizpersechini/cold-case-seti/blob/main/desk/HANDIN.md, file desk/handins/scout-01/<your-github-name>.json

## Inputs

- xp02: star HIP100064, RA 304.5136 deg, Dec -12.5449 deg (J2000)
  frequency 1412.48393 MHz, drift +0.0099 Hz/s, start of scan 2016-05-21 09:15 UTC, Green Bank Telescope, band L
  named by Painter et al. 2025 (AJ 169, 222); our measurement in the paper, section 5.7: https://github.com/luizpersechini/cold-case-seti/blob/main/paper/coldcase.pdf
- xp03: star HIP54677, RA 167.8881 deg, Dec -14.9914 deg (J2000)
  frequency 1412.48393 MHz, drift +0.1182 Hz/s, start of scan 2016-05-09 02:26 UTC, Green Bank Telescope, band L
  named by Painter et al. 2025 (AJ 169, 222); our measurement in the paper, section 5.7: https://github.com/luizpersechini/cold-case-seti/blob/main/paper/coldcase.pdf

Both are above their controls in all three on-star scans and in no off-star scan, and no rule we run closes them. The survey's hit tables hold a line within 1.5 kHz of 1412.4842 MHz toward 18 stars between MJD 57433 and 57552 (2016), which only 8 of 1,984 random nearby frequencies match. 1412.484 MHz lies in the 1400-1427 MHz band where transmission is prohibited worldwide.

## What to do

Questions, in this order; stop when one is answered with a source:
1. Has any other telescope or survey observed this star near this frequency?
   Published SETI searches of the star, archives of other telescopes.
2. Is there a known or licensed transmitter at this frequency that the Green
   Bank Telescope (38.433 N, 79.840 W, inside the US National Radio Quiet
   Zone) could see at that date? US and international allocation tables,
   licence databases, published interference surveys at Green Bank.
3. Is there a satellite or spacecraft downlink at this frequency then?
   Published frequency lists of missions and satellite systems.
4. Is there a known artefact of the telescope's receivers or of the
   Breakthrough Listen backend at this frequency (for example a clock
   harmonic or a known spur)? Published instrument papers and RFI reports.
5. Anything published on a line near 1412.48 MHz at Green Bank or in other Breakthrough Listen data.

How close is close: a transmitter on the ground shows at its own frequency,
give or take its stability. A satellite's is shifted by its motion, by up to
about 25 parts per million for a low orbit (about 35 kHz at 1.4 GHz, 55 kHz
at 2.2 GHz) and far less for a geostationary one. Report any match within
that, with the size of the gap.
