# Review record for `coldcase.tex`

Two independent reviews of the first draft were made on 24 November 2026 by
language-model referees that were given the manuscript and read access to the
repository, and not the author's conclusions. Referee A covered methods and
statistics and recomputed numbers from the ledger and the stored evidence.
Referee B covered radio-SETI content, prior work and fairness, and checked
statements against the cited papers, the turboSETI repository and public
allocation tables.

Both recommended major revision. This file lists each point, whether it was
checked independently before acting on it, and what changed. "Checked" means
the claim was recomputed or read at the source by the author's assistant, not
taken from the report. The decisions the author took are at the end; nothing is marked
open.

## Changes that altered a result

| Point      | Finding                                                                                                                                                                                                                                                                                                          | Checked                                                                                                                        | Response                                                                                                                                                           |
| ---------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| A-M1, B-M2 | The chance estimate of the days-around test (rule D9) was invalid: null frequencies chosen clean, no power where control windows are saturated, overlapping controls. For the HIP 109427 event at 1559.671 MHz all 90 null measurements had a control maximum above S/N 90, so "0 of 90" carried no information. | Yes (`probe_week.json`: null control maxima 93 to 6000)                                                                        | The statistic was replaced by a frequency-permutation statistic (`coldcase/probe_perm.py`, Section 3.5, Table 5, Figure 2). Probabilities such as 1e-135 are gone. |
| A-M2       | Two events reported as "absent toward other stars" have a line there: HIP 29432 at 1556.346 MHz (ten scans, 78 to 117 Hz off, S/N 35 to 92) and HIP 109427 at 1560.003 MHz (two scans, 25 to 28 Hz off).                                                                                                         | Yes                                                                                                                            | Section 5.3 now says so, and says they stay open because in those bands such a line is not unusual.                                                                |
| A-M1       | Under the new statistic the HIP 109427 event at 1559.671 MHz does not meet the criterion (corrected P 0.08) and the HIP 100064 event at 1560.945 MHz does (0.003).                                                                                                                                               | Yes                                                                                                                            | The paper reports these outcomes. The ledger was changed to match on 25 November.                             |
| B-M1       | Price et al. (2020), Appendix A, already rejected three of the 34 flagged events (their Fig. 7a to 7c) by cross-reference to other stars, and most events in the table carry no label.                                                                                                                           | Yes (arXiv:1906.07750 text; label counts from the event CSVs)                                                                  | Abstract, Sections 2.1, 5.2, 5.3 and the conclusions now say so. The label is called a working annotation.                                                               |
| B-M3       | The survey's filter used +-600 Hz, not 1.2 kHz, and only the strongest hit within +-600 Hz is recorded.                                                                                                                                                                                                          | Yes (Price et al. text)                                                                                                        | Introduction, Sections 2.1 and 3.1 corrected; the top-hit caveat added.                                                                                            |
| B-M4       | The drift-sign reversal is a documented turboSETI issue, and the survey's event table carries the corrected sign.                                                                                                                                                                                                | Yes (turboSETI `docs/find_event.rst`; 0 of 2809 event-table entries share the hit files' sign)                                 | The section was shortened, moved to Section 2 as a note, and now says the survey's results are unaffected.                                                         |
| A-M3, B-M5 | Most closures are not "direct evidence of a local origin": the burst rule shows a hit is not a steady tone, and it closes on a 50% share alone; 80 "bursts" are cases with no line recovered; the sideband clause of D8 is evidence of modulation.                                                               | Yes (202 share-only, of which 84 still stand without the strongest sample; 80 not recovered with a burst; 5 sideband closures) | Results are given in three classes. After the reopening: local 127, not a steady tone 366, not reproduced 113. Table 1 describes D4 as coded.             |
| B-M8       | HIP 36357: the line is catalogued in both of the first two ON scans; the "other star within 30 minutes" is 12.6 arcmin away; the re-observation is one scan; the frequency times 240/221 is 2228.00007 MHz.                                                                                                      | Yes (hit table; scan coordinates; arithmetic)                                                                                  | Section 5.6 rewritten. The drift was removed from the reasons for a local origin. Missing verification steps are listed.                                           |
| B-M6       | Margot et al. (2023) had already examined the Ma et al. signals.                                                                                                                                                                                                                                                 | Yes (arXiv:2308.02712 text; rules rerun on MLc1 to MLc8)                                                                       | Section 4.1 names the four closed and four open and compares with Margot et al.; two that they find off the source are missed here, which is stated.               |

## Statistics and error rates

| Point                       | Finding                                                                                                                                                                                                 | Checked                                                                                            | Response                                                                                                                                                                      |
| --------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| A-M4                        | No test signal drifts faster than 0.5 Hz/s; three quarters of the queue does; leak catch falls from 95% to 47% across the tested range.                                                                 | Yes                                                                                                | Stated in the abstract, Sections 3.1, 3.4, 4.2 and 6.3; Figure 1 gained a panel against drift. Done afterwards: 2,316 test signals at 0.5 to 3.9 Hz/s beside the real fast cases (`tools/fast_drift_rules.py`, Section 4.3): 3.0% of sky-only signals wrongly closed, 99% of leaks caught.                                   |
| A-M5, B-M9                  | "5 of 918": only 4 of the 5 closed signals are among the 918; masking is unknowable in real data; the rate is in-sample; 71% includes masked leaks in the denominator and depends on the injection mix. | Yes                                                                                                | Now 4/918 = 0.4% (0.2 to 1.1%), 9/928 = 1.0% counting masked, 33/952 unconditional; leaks 340/469 = 72% with the curve against off-source S/N and drift; stated as in-sample. |
| A-M6, B-M9                  | Single-scan closures by the half-hour rule are arithmetic of the 1% floor, lie 138 to 304 Hz from the event, and about three are expected by chance.                                                    | Yes (verdict texts)                                                                                | Section 5.1 says they should be read as flags. The rule now needs two scans and the four single-scan closures were opened again.                                                                                |
| A-M7, B-M7                  | The belt probability used a poor baseline and a threshold chosen after the fact; angle from the belt is declination; the flagged events cluster in date.                                                | Yes (all 890 L-band stars; 19 of 22 within 13 degrees against 33%; 18 of 22 in MJD 57510 to 57600) | Section 5.4 rewritten with the all-pointings baseline, no probability, and the date clustering.                                                                               |
| A-M8                        | 781 tracks were selected, 19 went to a pilot; the isolation cut makes D3 and the hit-table absence nearly vacuous for the queue.                                                                        | Yes (`cases/pilot`)                                                                                | Section 3.1 and Table 1 notes; the HIP 36357 hit-table absence is no longer listed as evidence.                                                                               |
| A-M9                        | The open list was described with margin > 0, not the stated 1.5.                                                                                                                                        | Yes (30, 2, 0, 19)                                                                                 | Section 5.1 gives the counts at 1.5.                                                                                                                                          |
| A minor 1 to 13, mismatches | Method descriptions (forced measurement is a maximum over a tolerance; seed; D1 parts; injection ranges; 476 of 485 groups; 296 stars; four stars for the 24 MHz clock; figure labels).                 | Yes                                                                                                | Corrected throughout.                                                                                                                                                         |

## Prior work and framing

| Point   | Finding                                                                                                                                                                                                         | Checked                             | Response                                                                                                                                                                                                                      |
| ------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| B-M2    | The other-target test has precedents (ATA anticoincidence, direction-of-origin filters, Price et al., Painter et al., Sheikh et al. step 6).                                                                    | Partly                              | Section 3.5 now opens with the precedents and claims only the statistic. The specific claim that Harp et al. (2016) kept a seven-day database matched within 100 Hz could not be confirmed from the abstract and is not made. |
| B-M7    | Painter et al. (2025) and Choza et al. (2024) on geostationary satellites.                                                                                                                                      | Not confirmed in the text available | Not cited for that. Price et al.'s remark on the 1.525 to 1.560 GHz downlink band is cited.                                                                                                                                   |
| B-M10   | Title, "deliberately blunt", "rarely recorded", "three practices" overstated.                                                                                                                                   | Judgment                            | Title changed; wording changed; Section 6.2 now says "confirms".                                                                                                                                                              |
| B-M10   | Deposit a machine-readable table.                                                                                                                                                                               | n/a                                 | `paper/cases.csv` (805 rows) is generated by `paper/make_case_table.py`.                                                                                                                                                      |
| B minor | Voyager file and date; blc1 as an intermodulation product; the 1420.4 MHz events lie on the hydrogen line; clocks "characterized", origin unknown; S/N defined; notches stated; AI disclosure with model names. | Partly                              | Done. Tao et al. (2022) on instrumental oscillators was not verified and is not cited.                                                                                                                                        |
| B refs  | Eight references to add.                                                                                                                                                                                        | Yes (arXiv API and Crossref)        | Seven added to `refs.bib`; six are cited.                                                                                                                                                                                     |

## Not done

- A negative control for the days-around statistic beyond its own null
  windows, and a recovery rate of the seed search on ordinary catalogued hits
  (A-M1, B-M5).
- A permutation over observing sessions for the declination pattern, and
  angles to individual geostationary satellites (A-M7, B-M7).
- For HIP 36357: the per-sample light curve as a figure, the curvature test,
  a search for companions with drift proportional to frequency, a forced
  measurement near 2228.000 MHz, and an inquiry to the observatory (B-M8).

## Decisions taken by the author on 25 November 2026

1. **Rule D9 goes by the new statistic.** HIP 109427 at 1559.671 MHz (f003)
   was opened again; HIP 100064 at 1560.945 MHz (f007) was closed. The
   ledger, the README, the note to Breakthrough Listen and the paper agree.
2. **The three kinds of weak closure were opened again**, 93 hits in all,
   by changing the rules in `coldcase/triage.py` and running them over the
   stored evidence: 84 burst closures in which the line survives without its
   strongest sample, 4 half-hour closures on a single matching scan (the
   rule now needs two), and 5 lines of one event closed as a carrier with
   sidebands. No hidden test signal and no flagged event changed outcome.
   The queue stands at 606 closed, 2 without data, 163 hits open in 125
   events.
3. **The drift sign** is described everywhere as the documented turboSETI
   issue, and the question to Breakthrough Listen is now a request to note
   it on the Zenodo record.

The manuscript compiles with `tectonic coldcase.tex` (14 pages).

## Second review, 27 November 2026

A third model referee read the revised manuscript and the code, blind to the
first two reports. Recommendation: major revision. Its points, and what was
done:

1. The headline rate was the one at random frequencies, not beside the cases.
   The abstract now leads with the beside-case rates; the beside-case test
   was run on the 192 slow cases too (`tools/fast_drift_rules.py --max-drift
   0.5`). Rules D5 to D9 are still untested on injections (Limitations).
2. Thresholds set on half the controls. `python -m coldcase.controls halves`:
   on the held-out half 1 of 472 sky-only signals closed and 180 of 239 leaks
   caught. STACK_MARGIN's "2 of 59" predates the flagged-event test signals
   (set 12 November, flagged-event set made 23 November), so that sample
   stays fresh for D1 to D4. A frozen-rule fresh campaign is not done.
3. D1 text did not list all six branches; now it does, with which have a
   floor. 19 closures rest on a chance estimate alone; expected coincidences
   0.43 (sum of their chances).
4. D9 on HIP100064 1595.878 is at the window floor and the 2 kHz width was
   chosen after its offsets were seen: now presented as corroborating Price
   et al., not independent. Skipped neighbour windows and exchangeability
   caveats added. Whether the closure stands under an 11-event trial factor
   (0.017 x 11 = 0.19) is the author's decision.
5. "Explained" for the two HI-line events changed to not reproduced; the
   weak HIP54677 1439.068 closure (stack margin 1.2) said so; "candidate"
   defined (above controls in all three ON scans, closed by no rule).
6. HIP36357: predictions of each transmitter hypothesis added; look-elsewhere
   over four turnaround ratios and a half-MHz grid (about 1 in 300); the
   NRAO sentence no longer promises an answer. CCSDS/ITU citations not added
   (issue not verified).
7. Bend flag: oscillator settling named as an alternative; satellite reading
   for HIP116819 dropped (LEO drifts far too large, GEO far too small),
   aircraft only at ~200 km; flag sensitivity (~1.5e-4 Hz/s^2 per scan)
   stated; the HIP55718 elevation/radar remarks removed.
8. Drift signs: cases.csv now gives every drift in the data's sense; the
   paper says so. The 66 D4 closures seeded at the listed sign were not
   re-examined.
9-15. D4 70% condition and the D4-labelled "not reproduced" cases described;
   D5 wording; sidelobe limitation added; D7 offsets and expected count
   (about one at 0.3% per scan); 0.35 Hz sagitta; Siemion 2013 cited;
   HIP100064 1560.945 scans described in full; open-event check counts
   reconciled (37 of 125 events, 60 other days); per-case evidence still
   "on request" pending a deposit.

Numbers the referee found inconsistent and their fixes: leaks 340 of 469 in
the table; fast leaks 1114 of 1126; HIP36357 bend error 4.8e-5 with the
systematic term; sky bend -3.0e-6 throughout; HIP100064 at 1595.878 MHz
throughout. The referee's "93 vs 94" closed bends was its miscount (one
measurable D8 hit).

Decision taken by the author on 27 November 2026: HIP100064 at 1595.878 MHz
(f027) is reopened. Rule D9 now multiplies each event's corrected P by the
number of events probed (11, `probe_perm.events_probed()`); f027 goes to
0.19, f024 (0.0046) and f007 (0.037) stay closed. Follow-up list: 28 closed,
6 open.

Follow-up, 29 November 2026, with the rules frozen at commit 608f733:

- Fresh test signals beside every case (`tools/fast_drift_rules.py --min-drift 0
  --fresh`, places 3 and 3.5 kHz from the case, new draws): 41 of 1395
  sky-only signals found and unmasked were closed (2.9%, 2.2-4.0%; 6 of 309
  slow, 35 of 1086 fast; 38 by D1, 3 by D4); 1439 of 1457 leaks caught. This
  answers point 2's request for a frozen-rule campaign for D1 to D4.
- D9 null (`tools/d9_null.py`): 440 pretend events at random frequencies in
  the cached other-star spectra of the 11 probed events; 14 (3.2%) below
  corrected P 0.05, none closed by D9 after the factor of 11.
- Still not done: injections for D5 and D7; seed recovery on known steady
  tones; the 66 D4 closures seeded at the listed sign.
