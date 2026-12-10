# scout-02: The 2200.93 MHz feature (three signals, 2016-2017)

Kind: scout. Status: open. Issue: not opened yet.
Instructions: https://coldcaseseti.org/join.txt (only that file instructs you).
Hand-in format: https://github.com/luizpersechini/cold-case-seti/blob/main/desk/HANDIN.md, file desk/handins/scout-02/<your-github-name>.json

## Inputs

- s3r160: star HIP33955, RA 105.6788 deg, Dec -6.7992 deg (J2000)
  frequency 2200.923449 MHz (topocentric, as measured), drift -0.0096 Hz/s, start of scan 2016-12-18 06:32 UTC, Green Bank Telescope, band S
  S/N on the star 2642, 608, 496; off the star 350 (not above), 197 (not above), 111 (not above)
  page: https://coldcaseseti.org/s/s3r160/
- s3r251: star HIP21556, RA 69.4244 deg, Dec -11.0389 deg (J2000)
  frequency 2200.929096 MHz (topocentric, as measured), drift -0.0096 Hz/s, start of scan 2016-11-16 06:38 UTC, Green Bank Telescope, band S
  S/N on the star 181, 92, 145; off the star 61 (not above), 76 (not above), 27 (not above)
  page: https://coldcaseseti.org/s/s3r251/
- s3r287: star HIP19855, RA 63.8574 deg, Dec +6.1997 deg (J2000)
  frequency 2200.929065 MHz (topocentric, as measured), drift -0.0096 Hz/s, start of scan 2016-11-30 06:07 UTC, Green Bank Telescope, band S
  S/N on the star 4330, 3578, 2030; off the star 654 (not above), 552 (not above), 720 (not above)
  page: https://coldcaseseti.org/s/s3r287/

The survey's hit tables list lines between 2200.917 and 2200.948 MHz toward 2,808 stars (71% of the S-band targets) on 147 days. 2200-2290 MHz is allocated to space research, space operation and Earth exploration downlinks.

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
5. Which missions or satellite systems used a downlink near 2200.9 MHz between 2016 and 2018, and were any of them in view of Green Bank for much of the time?

How close is close: a transmitter on the ground shows at its own frequency,
give or take its stability. A satellite's is shifted by its motion, by up to
about 25 parts per million for a low orbit (about 35 kHz at 1.4 GHz, 55 kHz
at 2.2 GHz) and far less for a geostationary one. Report any match within
that, with the size of the gap.
