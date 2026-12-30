# scout-92: 1681.493 MHz toward HIP70956 (comb of lines toward other stars, second set)

Kind: scout. Status: open. Issue: not opened yet.
Instructions: https://coldcaseseti.org/join.txt (only that file instructs you).
Hand-in format: https://github.com/luizpersechini/cold-case-seti/blob/main/desk/HANDIN.md, file desk/handins/scout-92/<your-github-name>.json

## Inputs

- s3r172: star HIP70956, RA 217.6988 deg, Dec -8.6463 deg (J2000)
  frequency 1681.492702 MHz (topocentric, as measured), drift +0.0296 Hz/s, start of scan 2016-05-03 05:53 UTC, Green Bank Telescope, band L
  S/N on the star 125 (not above), 176 (not above), 309; off the star 24 (not above), 27 (not above), 214 (not above)
  page: https://coldcaseseti.org/s/s3r172/
  other stars in the survey's hit tables: 1440 within 1 kHz, 3014 within 10 kHz
  other observations of this star: no other observation in this band
  other stars that session: absent toward other stars in 4 scans within 30 minutes
  allocation: 1675 to 1695 MHz, Meteorological satellite downlink
  note: a line at the signal's drift within 300 Hz of the predicted place in 2 of 3 OFF scans, but up to 27 more such lines in one of them put the chance of an unrelated line at 1.00
  note: a line of S/N 8 or more at the predicted place in 3 of 3 OFF scans (scan 1: S/N 24.0 at +40.6 Hz, where 5 of 46 control windows hold one as strong); chance of an unrelated line that close 0.104
  note: the line sits on a tooth of a comb of lines about 799 Hz apart that fills its window, and the predicted place sits on a tooth in 1 of 1 off-star scan(s) that hold the comb; 1.1% of places on the comb are as bright; not enough to close a case
  note: 34 lines toward 4 other stars within 30 kHz and 30 min share the line's drift (+0.0296 Hz/s, to 0.02 Hz/s): it may be one tooth of a comb of interference; 0.8% of drifts match as many; not enough to close a case
  note: in a satellite downlink band (Meteorological satellite downlink, 1675 to 1695 MHz); listed apart, not closed: the band says satellites transmit here, not that this line is one
  comb check (D13): 34 lines toward 4 of 6 other stars observed within 30 min share its drift within 30 kHz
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
- 1675 to 1695 MHz: Meteorological satellite downlink

## What counts as a finding

The allocation above is where every search starts, so it is not a finding.
A finding names one emitter, system, channel or carrier, gives its frequency
as the source gives it, and gives the gap to the line in kHz (in `fits`).
If you find none, say so: an honest negative is accepted and credited like
any other. Its `searched` list must then name the nearest specific carrier
you came across, with its gap to the line, or say that you found none.
