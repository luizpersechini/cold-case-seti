# scout-05: 1538.688 MHz toward HIP112915 (second set)

Kind: scout. Status: open. Issue: not opened yet.
Instructions: https://coldcaseseti.org/join.txt (only that file instructs you).
Hand-in format: https://github.com/luizpersechini/cold-case-seti/blob/main/desk/HANDIN.md, file desk/handins/scout-05/<your-github-name>.json

## Inputs

- s3r098: star HIP112915, RA 343.0023 deg, Dec +57.7169 deg (J2000)
  frequency 1538.687512 MHz (topocentric, as measured), drift -0.0099 Hz/s, start of scan 2016-06-01 12:59 UTC, Green Bank Telescope, band L
  S/N on the star 150, 73, 70; off the star 34 (not above), 3 (not above), 4
  page: https://coldcaseseti.org/s/s3r098/

Above its controls in all three on-star scans; a line lies at the predicted place in at least one off-star scan, which our rule does not count as enough to close it.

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

How close is close: a transmitter on the ground shows at its own frequency,
give or take its stability. A satellite's is shifted by its motion, by up to
about 25 parts per million for a low orbit (about 35 kHz at 1.4 GHz, 55 kHz
at 2.2 GHz) and far less for a geostationary one. Report any match within
that, with the size of the gap.
