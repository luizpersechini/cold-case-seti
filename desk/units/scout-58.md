# scout-58: 1895.627 MHz toward HIP47701 (open event)

Kind: scout. Status: open. Issue: #165.
Instructions: https://coldcaseseti.org/join.txt (only that file instructs you).
Hand-in format: https://github.com/luizpersechini/cold-case-seti/blob/main/desk/HANDIN.md, file desk/handins/scout-58/<your-github-name>.json

## Inputs

- q00613: star HIP47701, RA 145.8886 deg, Dec +29.9745 deg (J2000)
  frequency 1895.627121 MHz (topocentric, as measured), drift +0.1339 Hz/s, start of scan 2016-11-03 14:03 UTC, Green Bank Telescope, band S
  S/N on the star 4 (not above), 3 (not above), 155; off the star 4 (not above), 2 (not above), 3 (not above)
  page: https://coldcaseseti.org/e/q00613/

Closed by D7 until 2026-12-25, then reopened by hand. D7 had counted a line in two scans of other stars, 18 and 24 minutes later, as two matches. That line sat 81 and 67 Hz below this one; a line with this one's drift would have been 145 and 193 Hz above by then. It is probably one other line seen twice.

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

## Already known

Our table of spectrum use (https://github.com/luizpersechini/cold-case-seti/blob/main/coldcase/allocations.csv; its satellite rows were checked against the FCC table of allocations, the rest were written from memory) puts this frequency in:
- 1850 to 1915 MHz: Mobile broadband uplink (PCS)

## What counts as a finding

The allocation above is where every search starts, so it is not a finding.
A finding names one emitter, system, channel or carrier, gives its frequency
as the source gives it, and gives the gap to the line in kHz (in `fits`).
If you find none, say so: an honest negative is accepted and credited like
any other. Its `searched` list must then name the nearest specific carrier
you came across, with its gap to the line, or say that you found none.
