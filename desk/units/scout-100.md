# scout-100: 1548.663 MHz, a comb of lines 38 Hz apart: name the emitter

Kind: scout. Status: open. Issue: not opened yet.
Instructions: https://coldcaseseti.org/join.txt (only that file instructs you).
Hand-in format: https://github.com/luizpersechini/cold-case-seti/blob/main/desk/HANDIN.md, file desk/handins/scout-100/<your-github-name>.json

## Inputs

- s3r102: star Hip31167, RA 98.0964 deg, Dec -5.8688 deg (J2000)
  frequency 1548.663170 MHz (topocentric, as measured), drift -0.0096 Hz/s, start of scan 2016-09-14 14:24 UTC, Green Bank Telescope, band L
  S/N on the star 291, 291, 213; off the star 205 (not above), 191 (not above), 166 (not above)
  page: https://coldcaseseti.org/s/s3r102/
  closed by D18: the line is one tooth of a regular comb of lines about 38 Hz apart that stands in all 3 on-star scans and in 3 of the 3 off-star scans; beside the other teeth it is at most 5.31 times as bright on the star and 5.04 times at the predicted place off it
  the sets as files: https://coldcaseseti.org/data/second.json, https://coldcaseseti.org/data/third.json

## What to do

Each line above is closed as one tooth of a comb: a row of lines about 38 Hz
apart that fills the few kilohertz around it, in the scans on the star and off
it. So it is interference at or near the telescope. What emits it is not
known. The even spacing is the clue: a transmitter that repeats a frame, a
burst or a pulse 38 times a second lays lines that far apart. Questions, in
this order; stop when one is answered with a source:
1. Which radio systems allocated or licensed at these frequencies in the
   United States repeat something at this rate? Allocation tables, the
   systems' own standards.
2. Could such a transmitter be seen from the Green Bank Telescope (38.433 N,
   79.840 W, inside the US National Radio Quiet Zone) on these dates? Licence
   databases, published interference surveys and RFI reports at Green Bank.
3. Is there a satellite or spacecraft downlink at these frequencies whose
   signal repeats at this rate? Published frequency lists and signal
   descriptions of missions and satellite systems.
4. Is there a known artefact of the telescope's receivers or of the
   Breakthrough Listen backend with lines this far apart (for example a
   switching power supply or a mains harmonic)? Published instrument papers
   and RFI reports.

How close is close: a transmitter on the ground shows at its own frequency,
give or take its stability. A satellite's is shifted by its motion, by up to
about 25 parts per million for a low orbit (about 35 kHz at 1.4 GHz, 55 kHz
at 2.2 GHz) and far less for a geostationary one. Report any match within
that, with the size of the gap.

## Already known

Our table of spectrum use (https://github.com/luizpersechini/cold-case-seti/blob/main/coldcase/allocations.csv; its satellite rows were checked against the FCC table of allocations, the rest were written from memory) puts this frequency in:
- 1525 to 1559 MHz: Mobile satellite downlink

## What counts as a finding

The allocation above is where every search starts, so it is not a finding.
A finding names one emitter, system, channel or carrier, gives its frequency
as the source gives it, and gives the gap to the line in kHz (in `fits`).
If you find none, say so: an honest negative is accepted and credited like
any other. Its `searched` list must then name the nearest specific carrier
you came across, with its gap to the line, or say that you found none.
