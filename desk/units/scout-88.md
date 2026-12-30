# scout-88: 1575.664 MHz toward HIP71395 (comb of lines toward other stars, second set)

Kind: scout. Status: open. Issue: not opened yet.
Instructions: https://coldcaseseti.org/join.txt (only that file instructs you).
Hand-in format: https://github.com/luizpersechini/cold-case-seti/blob/main/desk/HANDIN.md, file desk/handins/scout-88/<your-github-name>.json

## Inputs

- s3r020: star HIP71395, RA 219.0023 deg, Dec +9.7465 deg (J2000)
  frequency 1575.664051 MHz (topocentric, as measured), drift -0.5616 Hz/s, start of scan 2016-05-03 07:02 UTC, Green Bank Telescope, band L
  S/N on the star 44 (not above), 67, 145; off the star 12 (not above), 15 (not above), 14 (not above)
  page: https://coldcaseseti.org/s/s3r020/
  other stars in the survey's hit tables: 2253 within 1 kHz, 3016 within 10 kHz
  other observations of this star: no other observation in this band
  other stars that session: absent toward other stars in 1 scans within 30 minutes
  allocation: 1559 to 1610 MHz, Radionavigation satellite
  note: a line +435 Hz from the predicted place in OFF scan 5 (S/N 91.4) stands at the same place in the on-star scan too: a neighbour of this line, not the line itself
  note: a line of S/N 8 or more at the predicted place in 3 of 3 OFF scans (scan 1: S/N 12.1 at -32.9 Hz, where 9 of 41 control windows hold one as strong); chance of an unrelated line that close 0.081
  note: the line sits on a tooth of a comb of lines about 997 Hz apart that fills its window, and the predicted place sits on a tooth in 3 of 3 off-star scan(s) that hold the comb; 4.5% of places on the comb are as bright; not enough to close a case
  note: 11 lines toward 2 other stars within 30 kHz and 30 min share the line's drift (-0.5616 Hz/s, to 0.02 Hz/s): it may be one tooth of a comb of interference; 1.4% of drifts match as many; not enough to close a case
  note: in a satellite downlink band (Radionavigation satellite, 1559 to 1610 MHz); listed apart, not closed: the band says satellites transmit here, not that this line is one
  comb check (D13): 11 lines toward 2 of 4 other stars observed within 30 min share its drift within 30 kHz
  the set as one file: https://coldcaseseti.org/data/second.json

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
- 1559 to 1610 MHz: Radionavigation satellite

## What counts as a finding

The allocation above is where every search starts, so it is not a finding.
A finding names one emitter, system, channel or carrier, gives its frequency
as the source gives it, and gives the gap to the line in kHz (in `fits`).
If you find none, say so: an honest negative is accepted and credited like
any other. Its `searched` list must then name the nearest specific carrier
you came across, with its gap to the line, or say that you found none.
