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

## Between the reviews, 1 to 8 December 2026

- 1 December: rules D5 and D7 tested on 26 open events moved to pretend
  frequencies (`tools/d57_test.py`): D5 closed none of 52 (13 events) and D7
  none of 92 (23 events); with a tone added, 24 of 32 and 78 of 92 caught.
  This was the injection test for D5 and D7 listed above as not done.
- 3 December: a third error of our own. The off-star rule D1 made two wrong
  readings in crowded bands; fixed, four hits reopened, and the fresh set
  run again on 7 December (38 of 1395 closed, 2.7%).
- 7 to 8 December: six signals named by Painter et al. (2025) run through
  the rules (`tools/external_cases.py`): three closed, one open with two ON
  scans above its controls, two open that meet the definition of a candidate
  (1412.484 MHz).
- 8 December: probing five of them raised D9's running factor from 11 to
  16, which reopened HIP100064 at 1560.945 MHz (f007; 0.037 to 0.054). The factor was then fixed at 32
  (`probe_perm.D9_K`). Three more open events were probed; none closed. The
  D9 null test was run again on all 19 probed events: 1 of 760 pretend
  events closed.
- 8 December: a recurrence rule was specified, read on a development set
  and not adopted (`coldcase/recur.py`, `tools/d10_null.py`).

## Third review, 8 December 2026

Two more model referees (the fourth and fifth reports) read the manuscript
blind to the earlier reports and to the author's notes. One read only the
manuscript, for method and statistics; the other checked every repeated
number against the README, the case table and the site data. Both asked for
major revision. Commit bad4049 calls this the fourth review; it is the third
round. Each point was checked against the stored data before
acting on it.

Points that changed what the paper claims:

1. "No candidate" contradicted the paper's own definition. Checked: at the
   margin of 1.5 the paper uses for presence, five of the seven open flagged
   events (f003, f007, f018, f019, f027) are above their controls in all
   three ON scans and closed by no rule, as are two of the 100 further hits
   (s3p021, s3q049) and the two outside signals at 1412.484 MHz. None of the
   771 is, which the selection largely fixes. The abstract, introduction,
   Section 4.2 and the conclusions now say so and name the nine.
2. The satellite comparison was said to cover all 129 open events. Checked:
   for 68 the orbits had been picked but the comparison was never run. It
   was run on 8 December: 7 of 129 flagged, 6.5 expected, nothing closed.
3. The paragraph on the recurrence rule gave a wrong reason. Checked: 122 of
   its 144 "known local" cases are queue hits, selected for having no
   catalogued hit toward another target within about 1 kHz; the 10 with a
   chance below 0.05 are all among the 22 flagged events. Rewritten; the
   comparison "0.4% where it asks for 0.025%" removed.
4. The count behind the two 1412.484 MHz signals ("18 stars", 8 of 1984) was
   of star-days and included HIP100064 itself. Recounted: 17 other stars on
   11 days, 68 of 19,868 draws (0.3%). The
   prohibited band is no longer given as a reason.
5. The headline rates beside real cases left out masked test signals, about
   half of which are closed. Counting every signal the search returned:
   35 of 377 (9.3%), 58 of 1135 (5.1%), 83 of 1507 (5.5%). Stated in the
   abstract, Section 3.4 and the conclusions.

Points of method, now stated in the text:

6. With the factors of 3 and 32, D9 needs 1920 windows; only the 50 Hz
   width has them, so a line that wanders more than 50 Hz cannot be closed.
7. The D9 null test checks the implementation and the size of the test, not
   exchangeability; by event, 1 of 19 has a closure.
8. The corrected P of the five outside signals probed is now given; "about
   3% at every drift" became 1.1% to 3.9% by drift; the D5 tone could be
   placed for 32 of 52 trials, and the text says why.

Numbers found stale and corrected: the lines saying the spectra confirm
Price et al. for 1595.878 MHz (it is open); "the four" open events between
1538 and 1561 MHz (five, toward four stars); the clock comb toward HIP17420
(ten hits, S band, 131.07 kHz); leaks by half 179 of 239 and 159 of 230;
the drift scaled by 240/221 (-0.13 Hz/s); burst closures above 0.5 Hz/s
(85%); 62 other days; "ten times" the Earth's bend (fifteen); the figure
caption (35 stars observed, 28 with the line); rules.json on the site
(D1 97, D4 362).

Referee points that did not hold: "33 of 952" sky-only signals not left
open is right (5 masked signals stayed open); 93 measurable closed hits is
right (one is a D8 closure).

Not done: the leak-catching rates with masked signals counted; the 985, 485
and 331 of the D1 replay cannot be derived from Table 2 and are not
reconciled there; the 66 D4 closures seeded at the listed sign. The abstract
was cut to 250 words afterwards.

## After the reviews, 9 December 2026

A second set of 289 hits from the class the selection left out was measured
with the rules frozen and is now Section 5.8 and a row of Table 2: 287
measured, 253 closed, 34 open. No referee has read this section.

The site and the README, published the same morning, said ten of the open
ones meet the definition of a candidate. That count took a track above its
strongest control by any margin. At the margin of 1.5 the paper uses for
presence there are nine: the tenth (HIP82588 at 2209.006 MHz, s3r220) is
1.0 over its controls in the third ON scan. The paper says nine, so
eighteen signals outside the 771 meet the definition, eleven of them among
387 further hits. The nine earlier ones were counted at 1.5 and stand.

The count of other stars near 2200.93 MHz (2075 and 1915 within 1.5 kHz, 0
and 23 of 19,856 draws) was made after the three signals were seen, with
the width of the 1412.484 MHz count and a range of 1.4 MHz either side.

## Fifth review, 9 December 2026: Section 5.8 only

One blind referee (a model instance given the section, the code and the
data, and no opinion of ours) read Section 5.8, Table 8, the new row of
Table 2 and the sentences that depend on them. Verdict: the arithmetic
reproduces; the interpretation does not hold as written. Each point below
was checked again by us against the evidence files, the ledger and the hit
tables, and holds. No text has been changed yet; the decisions are the
author's.

1. The "chance" of Table 8 is not a joint chance. It is the largest of the
   three per-scan chances (`triage.off_crowded`). In all eight cases two of
   the three OFF scans are below 0.05 on their own (e.g. HIP31167: 0.003,
   0.005, 0.074) and one scan keeps the case open. The rule is not
   monotone: had the line been found in the two better OFF scans only, it
   would close five of the eight. The table gives ON as margins and OFF as
   raw S/N, which hides that the OFF line is often as strong as the ON one
   (HIP31167: ON 291, 291, 213; OFF 205, 191, 166).
2. "No rule closes them" holds for the rules that were run. On the second
   set D6, D8 and D9 were not run. On the two signals of the earlier 100
   (s3p021, s3q049) nothing after D1 to D4 was run. So the eighteen were
   examined at four levels: five flagged events (D1 to D9), two outside
   signals (D1 to D5, D7, D9), nine here (D1 to D5, D7), two (D1 to D4).
   D3 cannot fire where a line is common, and Table 1 does not say so.
3. The 2200.93 MHz paragraph. The feature is about 30 kHz wide (every
   1.5 kHz window from 2200.920 to 2200.945 MHz is listed toward 1700 to
   1950 stars), not one line; the draws that match are inside the same
   feature; the count is post hoc and the section does not say so; a fifth
   hit of the draw on it (s3r177) is one of the two not measured. The same
   count on the other six: HIP31167 at 1548.663 MHz is listed toward 1797
   other stars (58% of the L-band targets; 5% of draws as many), HIP93805
   at 2178.812 toward 617 (0.3% of draws). The paragraph singles out three
   of nine.
4. "Absent" toward other stars and on other days means "not 1.5 above the
   strongest control". For HIP33955 the other-star scans have control
   maxima of 276 to 544; the check has no power there.
5. Test signals. Of the 134 sky-only signals not counted, 21 were not
   recovered at all (all closed) and 113 returned another line. Counting
   every recovered sky-only signal, 33 of 553 were closed (6.0%); counting
   all, 54 of 574 (9.4%). The section gives only 1.4%. The matched
   comparison is the queue's running signals scored the same way, 3 of 855
   (0.35%), not the sets beside the cases. "Leaves open nearly half of what
   it should close" is true of synthetic leaks at 12 to 25% of the ON
   strength; on the real cases D1 closed 251 of 287. Sixty-six of the 251
   rest on chance estimates alone.
6. "84% in a few satellite bands; 108 of the 289" reproduces only with
   1525 to 1610 and 2170 to 2200 MHz, which the text does not define and
   which leaves out 2200 to 2290 MHz, called a downlink band in the same
   section. The 84% is of the 8632, not of the class.
7. The draw was made on the evening of 8 December local time (plan file
   21:50:54, five seconds before the run log), not on 9 December. The plan
   file is the only record that predates the run; the round's code was
   first committed after it. The current code reproduces the plan line for
   line.
8. The definition is worded three ways in the paper (with and without the
   margin and the OFF condition). The nine meet the strict form. The count
   depends on the absolute 1.5: seven at a margin of 3, six at 5.
9. Table 8 has no drift column (eight of nine are within two steps of
   zero), does not define its MJD, and the text omits that HIP31167 lies
   0.06 to 0.1 degrees from the geostationary belt as seen from Green Bank.
10. "The two language models" are one model in two roles, the second
    reading the first.
11. Minor: 387 is not defined; the class excludes zero-drift catalogue
    hits; "D1 to D4 and the comb test" names D2 twice; the test signals do
    not pass through the comb test.

Found correct by the referee: every count of the draw, the run, the checks
and the readers; every cell of Table 8; the test-signal counts and
intervals; that no rule file changed around the run; that the nine earlier
signals pass at 1.5.

Not checked by anyone: the measurements themselves (nothing was re-measured
from spectra), and the satellite geometry.

### Response, 9 December 2026

The author chose to correct the text on every point and to run D5 and D7
on the two signals of the earlier 100. No rule was changed and nothing was
re-measured except by those two checks.

1. Table 8 now gives the raw ON and OFF S/N, the ON margins, the drift and
   the three per-scan chances, the one D1 uses in bold. The text says the
   rule takes the largest, not a joint chance, that two of three scans are
   below 0.05 in all eight, that the rule is not monotone (five of eight),
   and that we read the eight as most likely local, a judgement no coded
   rule makes.
2. The section says D6, D8 and D9 were not run on the set; the
   introduction, the limitations and the conclusions say how far each
   group of the eighteen was examined. Table 1's note says D3 cannot fire
   where a line is common. D5 and D7 were run on s3p021 and s3q049 (below).
3. The other-star paragraph is marked as made after the nine were seen,
   describes the feature (2200.917 to 2200.948 MHz, 1440 to 2040 stars per
   1.5 kHz window, no more than 1472 elsewhere), says the matching draws lie
   inside it, names s3r177, and gives the same count for all nine with the
   paper's recipe (seed 7): HIP31167 1797 (5.4% of draws), HIP93805 617
   (0.31%), the other four 148 to 1221 (16 to 36%).
4. "Absent" is replaced by "does not stand 1.5 above its controls", and
   the section says that for five of the six, 20 of 21 other-star scans
   hold a track of S/N 20 to 454 at the predicted place beside control
   windows of 85 to 3307; only HIP12530's are quiet.
5. The test-signal paragraph gives 6 of 440, 33 of 553 and 54 of 574,
   the 21 not recovered, the queue's running signals scored the same way
   (3 of 855), and says the leaks are synthetic at 12 to 25% of the ON
   strength. Table 2 note e changed to match. Correction to the report:
   the closures of the set that rest on chance estimates alone are 65, not
   66 (counted from the ledger and again with the current code; the sum of
   their chances is 1.2).
6. The bands are named (1525 to 1610 and 2170 to 2200 MHz), the 84% is
   said to be of the 8632, and the 27 hits in 2200 to 2290 MHz are given.
7. The draw is dated the evening of 8 December, local time, and the plan
   file is named as the only record older than the run.
8. Abstract, Section 4.4 and Section 5.7 now use the definition of Section
   5.2; the section gives the count at margins of 3 and 5.
9. Table 8 has a drift column and its MJD is defined; the text says
   HIP31167 lay 0.06 degrees from the geostationary ring and that
   TELSTAR 12 is a geostationary payload.
10. "The two language models" is now "the two readers ..., one model in
    two roles, the second reading the first".
11. 387 is defined in the introduction; the class is said to exclude zero
    drift; the comb test is named as part of D2 and the test signals are
    said to be scored without it.

D5 and D7 on s3p021 (HIP69357) and s3q049 (HIP71395), run 9 December
(0.25 GB): neither star has another observation in the band; toward other
stars within half an hour the line does not stand above the strongest
control (three scans and one), though HIP69357's scans hold a track of S/N
65 to 219 beside controls of 127 to 561. Both stay open. Section 4.4 says so.

## Sixth review, 9 December 2026: Section 5.8 after the corrections

A fresh blind referee (a model instance that had not seen the fifth review
or our response) read Section 5.8 as corrected in e0d92d0, with Table 8,
Table 2's row and note e, and the dependent sentences. Verdict: the counts
reproduce almost exactly; the interpretation is still stronger than the
evidence, one sentence of the conclusions is false, and the test signals of
the set are double-counted. Each point below was checked again by us; all
hold unless noted. No text has been changed yet.

1. Duplicate test signals. Two cases of one cadence and coarse channel get
   the same three injections (`followup._controls` calls `controls.make`
   with the group key). In the second set 64 injections appear twice (128
   of 861 signals): distinct sky-only signals with the planted line found
   are 409, not 440, and distinct closures 5, not 6. The same holds, on a
   smaller scale, for the flagged events' set (102 rows, 90 distinct; 52
   distinct planted sky-only, none closed) and the two earlier draws (300
   rows, 279 distinct). The queue's running signals have no duplicates
   (1428 distinct). Table 2 and every rate built on these sets need
   recounting by distinct injection.
2. Conclusions: "two of the three OFF scans would each be enough for D1" is
   false. With the line in one OFF scan D1's chance is 3p, so a scan alone
   suffices only below 0.0167: both better scans do so in five of eight
   (HIP21402, 31167, 12530, 19855, 93805), one in HIP43790 and HIP33955,
   neither in HIP21556 (0.019, 0.027). The section's "below 0.05 on their
   own" is a per-scan chance, not a D1 decision, and should say so.
3. The nine meet the definition only under the rules that were run, and
   every one has a line at the predicted place in at least one OFF scan
   (HIP112915: S/N 34 at -7.5 Hz in OFF scan 1, dropped by the neighbour
   veto). Two hits of the draw in the same 2200.93 MHz feature with the
   same pattern, s3r259 (HIP20635) and s3r265 (HIP18267), were closed by
   D1 at a crowded chance of 0.022 and 0.039, against 0.058 to 0.065 for
   the three left open: inside the feature, open or closed turns on one
   chance figure crossing 0.05. The abstract and introduction count the
   eleven beside the five flagged events without saying either.
4. HIP112915's one D7 match is a line of S/N 163 at -2.6 Hz, 64.9 above
   its controls, toward HIP111740 3.4 degrees away 5.6 minutes earlier.
   With its vetoed OFF line that is direct evidence of a local origin,
   though D7 needs two scans. The section gives only "a match in one of
   five scans, at a chance of 0.10".
5. "20 of their 21 scans hold a track of S/N 20 to 454 at the predicted
   place" is wrong for HIP21402: its four tracks are 148 to 304 Hz from the
   predicted place. One HIP33955 track is 19.8.
6. Timing. `cases/s3_round3_plan.txt` (file time 2026-12-08 21:50:54)
   holds the pool counts and the 289-case list, not the rule (seed, caps).
   The rule was first committed in 48923f5 at 08:07 on 9 December, after
   the run. The protection is that the committed code reproduces the plan
   list exactly; the plan file's age rests on a file time, not a commit.
7. Chance-only closures: 65 confirmed, but 22 rest on two chance items;
   1.2 uses the smaller of each pair, the larger gives 1.6, all items 1.9.
   "Expected to be coincidences" assumes calibration not tested in these
   bands.
8. "Four times the rate of the queue's running signals" (conclusions):
   against the matched 3 of 855 it is 3.9 times with 6 of 440, 3.5 with
   the 5 of 409 distinct; the conclusions give only the planted rate.
   (The referee's 3.1 compares with the table's other scoring, 4 of 918.)
9. The 2200.93 MHz paragraph: "1440 to 2040" stars per window came from a
   2.5 kHz grid; at 0.5 kHz steps it is about 1430 to 2080, and the text
   quotes 2075 for a line inside the feature. The feature spans 149 days;
   141 is the count at the two lines. HIP33955's line is 6.6 kHz from
   2200.93; the three are within 6 kHz of one another. The line listed
   toward 1472 other stars is at 2199.999 MHz, a second common line 1 MHz
   away. Small count differences (2077 vs 2075, HIP93805 26 vs 25 days,
   0.37 vs 0.3%) come from excluding the own star only or all three, and
   from the seed.
10. TELSTAR 12: the telescope tracks the star, so a geostationary payload
    crosses the beam in about a minute; it cannot account for a line in
    all three ON scans and in the OFF scans. The text should say so or drop
    the sentence.
11. Note e: 33 of the 113 sky-only signals said to have returned "a real
    line of the band" lie 25 to 60 Hz from the planted place at the planted
    drift (31 of them open), plausibly the planted line just outside the
    25 Hz cut; `d1_replay`'s docstring describes a strength test that
    `planted()` does not apply. Not re-checked by us.

Found correct by the referee: every cell of Table 8; the pool, band and
draw counts; 287 measured, 105.9 GB; D1 251, D7 two, 36 then 34 open; the
D5 and D7 tallies; the satellite flags; the readers (19/13/2; 4/4/1); the
9/8/7/10 split and the counts at margins 3 and 5; the test-signal tallies
as counted; that no rule file changed between the draw and the paper.

Not checked by anyone: whether D6, D8 or D9 would close any of the nine
(they need downloads); the satellite propagation; the readers' reasoning;
whether file times can be trusted.

### Response, 9 December 2026

The author chose to correct the text and recount the test signals by
distinct injection. No rule changed and nothing was re-measured.

1. Recount (scratchpad script, read-only; duplicates have identical
   status in every case). Second set: 797 distinct of 861; sky-only 531,
   planted 409, closed 5 (1.2%, 0.5-2.8%); other line 103 (22 closed),
   not recovered 19 (all closed); every recovered 27 of 512 (5.3%); all 46
   of 531 (8.7%); leaks 266, planted 215, caught 119 (55.3%), another line
   50, none 1. Earlier draws: round 1 planted sky 68 (was 70), round 2 71
   and 40 leaks (were 73 and 41). Replay of D1 on all stored signals: 3 of
   975 (was 985) and 7 before the correction; leaks 326 of 484 (was 485).
   The flagged events' row of Table 2 was already counted per download
   group (`followup.report`) and does not change. Table 2's second-set row
   now reads 485 of 531, 5, 119 of 215 (its first column had been 440 - 6
   "of 574", mixing two denominators). `tools/s3_pilot.test_signals` now
   counts each shared signal once, so the site follows.
2. Conclusions rewritten: each of the nine has a line in at least one OFF
   scan, eight in all three; in five of the eight either clearer scan would
   have been enough for D1 alone. The section gives the 0.017 threshold and
   which cases reach it.
3. Section and introduction say every one of the nine has an OFF line
   (HIP112915's vetoed); the abstract says "checked less fully"; the two
   closed hits in the 2200.93 MHz feature (s3r259, s3r265, 0.022 and 0.039)
   are named.
4. HIP112915's D7 match is described and read as evidence of a local
   origin that no rule counts.
5. The other-star tracks: four of six, 16 scans, S/N 20 to 454 within 34
   Hz, controls 85 to 1153; HIP21402's tracks 148 to 304 Hz away.
6. Timing stated as found: rule committed after the run; tie is the
   committed code reproducing the plan list; plan time is a file time.
7. Chance-only closures: 65, 22 on two items, sum 1.2 to 1.9, calibration
   in these bands not tested.
8. "Three to four times" the queue's running rate, with the 5.3% also
   given.
9. Feature: about 1400 to 2075 per window, 2808 stars in all (71%), 147
   days; the 1472 line at 2199.999 MHz named; "within 6 kHz of one
   another".
10. TELSTAR 12: the text says a payload on the ring crosses the beam
    within about a minute and cannot account for the line.
11. The 32 near-misses of 103 (25-60 Hz, planted drift; 30 open) are
    given. The `d1_replay` docstring mismatch is left as found.

README, site (second page, case notes, errors page: a fourteenth entry
for the double count) and `site_data/second.json` follow the paper.
