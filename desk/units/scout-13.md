# scout-13: 2038.438 MHz toward HIP21421 (open event)

Kind: scout. Status: open. Issue: not opened yet.
Instructions: https://coldcaseseti.org/join.txt (only that file instructs you).
Hand-in format: https://github.com/luizpersechini/cold-case-seti/blob/main/desk/HANDIN.md, file desk/handins/scout-13/<your-github-name>.json

## Inputs

- q00177: star HIP21421, RA 68.9802 deg, Dec +16.5093 deg (J2000)
  frequency 2038.438076 MHz (topocentric, as measured), drift -0.0096 Hz/s, start of scan 2017-02-08 01:17 UTC, Green Bank Telescope, band S
  S/N on the star 2144, 3 (not above), 3 (not above); off the star 3 (not above), 3 (not above), 3 (not above)
  page: https://coldcaseseti.org/e/q00177/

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
