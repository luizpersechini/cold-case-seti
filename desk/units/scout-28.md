# scout-28: 1989.830 MHz toward HIP32851 (comb of lines toward other stars)

Kind: scout. Status: withdrawn, do not take it: its signal, q00684, was closed on 22 December 2026 by rule D14, as one tooth of a comb of lines about 868 Hz apart that stands on the star and off it (https://coldcaseseti.org/c/q00684/). Issue: #44.
Instructions: https://coldcaseseti.org/join.txt (only that file instructs you).
Hand-in format: https://github.com/luizpersechini/cold-case-seti/blob/main/desk/HANDIN.md, file desk/handins/scout-28/<your-github-name>.json

## Inputs

- q00684: star HIP32851, RA 102.7076 deg, Dec -0.5409 deg (J2000)
  frequency 1989.829515 MHz (topocentric, as measured), drift +0.0287 Hz/s, start of scan 2016-11-30 09:17 UTC, Green Bank Telescope, band S
  S/N on the star 20 (not above), 65, 24 (not above); off the star 57 (not above), 47 (not above), 12 (not above)
  page: https://coldcaseseti.org/e/q00684/
  closed since this unit was written, by rule D14: the line is one tooth of a comb of lines about 868 Hz apart that is there off the star too. The emitter is still not named.
  comb check (D13): 19 lines toward 3 of 6 other stars observed within 30 min share its drift within 30 kHz

Comb check (D13): toward other stars observed within 30 minutes, in the same
band, lines lie within 30 kHz of this one and share its drift (within
0.02 Hz/s). A satellite downlink with several carriers looks like this. The
code flags this and closes nothing: 4 of 1,386 test signals are flagged, and
43 of 5,840 times that an event closed as local is moved to another day
(0.7%; until 30 December 2026 this said 1 of 720, from a draw too small).
Notebook, D13:
https://github.com/luizpersechini/cold-case-seti/blob/main/docs/notebook.md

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
For this unit, take question 3 before 1 and 2: lines that share the drift toward other stars at the same time point to a satellite downlink with several carriers near this frequency.

How close is close: a transmitter on the ground shows at its own frequency,
give or take its stability. A satellite's is shifted by its motion, by up to
about 25 parts per million for a low orbit (about 35 kHz at 1.4 GHz, 55 kHz
at 2.2 GHz) and far less for a geostationary one. Report any match within
that, with the size of the gap.

## Already known

Our table of spectrum use (https://github.com/luizpersechini/cold-case-seti/blob/main/coldcase/allocations.csv; its satellite rows were checked against the FCC table of allocations, the rest were written from memory) puts this frequency in:
- 1930 to 1995 MHz: Mobile broadband downlink (PCS)

## What counts as a finding

The allocation above is where every search starts, so it is not a finding.
A finding names one emitter, system, channel or carrier, gives its frequency
as the source gives it, and gives the gap to the line in kHz (in `fits`).
If you find none, say so: an honest negative is accepted and credited like
any other. Its `searched` list must then name the nearest specific carrier
you came across, with its gap to the line, or say that you found none.
