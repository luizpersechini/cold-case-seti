# scout-95: 1722.044 MHz toward HIP113421 (comb of lines toward other stars, third set)

Kind: scout. Status: open. Issue: not opened yet.
Instructions: https://coldcaseseti.org/join.txt (only that file instructs you).
Hand-in format: https://github.com/luizpersechini/cold-case-seti/blob/main/desk/HANDIN.md, file desk/handins/scout-95/<your-github-name>.json

## Inputs

- s4a345: star HIP113421, RA 344.5648 deg, Dec -2.3954 deg (J2000)
  frequency 1722.043827 MHz (topocentric, as measured), drift -0.0296 Hz/s, start of scan 2016-05-22 13:48 UTC, Green Bank Telescope, band L
  S/N on the star 3 (not above), 47, 3 (not above); off the star 90 (not above), 3 (not above), 2 (not above)
  page: https://coldcaseseti.org/t/s4a345/
  other stars in the survey's hit tables: 1 within 1 kHz, 3 within 10 kHz
  other observations of this star: no other observation in this band
  other stars that session: absent toward other stars in 4 scans within 30 minutes
  allocation: 1710 to 1780 MHz, Mobile broadband uplink (AWS)
  note: a line -983 Hz from the predicted place in OFF scan 1 (S/N 159.8) stands at the same place in the on-star scan too: a neighbour of this line, not the line itself
  note: a line of S/N 8 or more at the predicted place in 1 of 3 OFF scans (scan 1: S/N 90.1 at -13.1 Hz, where 2 of 46 control windows hold one as strong); chance of an unrelated line that close 0.087
  note: 58% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 23.83 against 21.11)
  note: the track keeps 51% of its S/N without its strongest time sample (S/N 46.98 on the whole scan, 23.83 without it); steady test signals kept 74% or more
  note: 9 lines toward 1 other stars within 30 kHz and 30 min share the line's drift (-0.0296 Hz/s, to 0.02 Hz/s): it may be one tooth of a comb of interference; 1.2% of drifts match as many; not enough to close a case
  comb check (D13): 9 lines toward 1 of 1 other stars observed within 30 min share its drift within 30 kHz
  the set as one file: https://coldcaseseti.org/data/third.json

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
- 1710 to 1780 MHz: Mobile broadband uplink (AWS)

## What counts as a finding

The allocation above is where every search starts, so it is not a finding.
A finding names one emitter, system, channel or carrier, gives its frequency
as the source gives it, and gives the gap to the line in kHz (in `fits`).
If you find none, say so: an honest negative is accepted and credited like
any other. Its `searched` list must then name the nearest specific carrier
you came across, with its gap to the line, or say that you found none.
