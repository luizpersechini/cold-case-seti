# Cold Case: the full notebook

> This is the project's full lab notebook, the README until 11 December 2026, kept word for word. The short introduction is the [README](../README.md).

A second look at radio signals that searches for alien technology threw away.

**Site: [coldcaseseti.org](https://coldcaseseti.org)** · every case, the rules that close them, and [the Desk](https://coldcaseseti.org/desk/), where you can lend an AI agent to the work.

<p align="center">
  <img src="img/cadence.svg" width="640" alt="Six scans alternating between the star and empty sky. A signal from the star appears only in the three scans on the star; interference appears in all six, fainter when off the star.">
</p>

Telescopes that listen for signals from other civilizations record millions of
candidate "hits". Almost all are our own technology: satellites, aircraft,
phones, the telescope's own electronics. To cope, search programs discard hits
with blunt automatic rules, and nobody records why each one was dropped.

[SETI@home](https://setiathome.berkeley.edu/) used people's idle computers to
find hits. This project uses idle computer and AI time for the step after
that: it goes back through the discard pile one case at a time and writes down
what each one really was.

It works on public data from [Breakthrough Listen](https://breakthroughinitiatives.org/opendatasearch)'s
survey of 1,327 nearby stars with the Green Bank Telescope.

> **Status: a hobby project, not peer-reviewed science.** One person and an AI
> coding assistant built it over about two weeks. The numbers below come from its own
> measurements, with thresholds chosen on small samples. Finding aliens this
> way is extremely unlikely; the point is the audit trail and the method.

## How it works

1. **Pick near-misses.** From the survey's public hit tables (about 47 million
   hits), select the ones that looked promising but were dropped by a rule: a
   signal seen in only one or two of the three on-star scans, or killed by an
   unrelated off-star hit nearby. After cuts, 762 cases went into the queue;
   9 more were added when the selection was made again with the drift sign
   corrected (see "The queue" below).
2. **Fetch a sliver.** The raw files are about 15 GB per scan. The pipeline
   reads only the storage chunk around the candidate with HTTP range requests,
   about 60 MB per scan.
3. **Measure, don't threshold.** For each of the six scans it measures the
   signal along the track predicted from the candidate's frequency and drift,
   and repeats the same measurement at about 46 control positions to know the
   noise floor. Off-star scans get the same careful look, and are also summed.
4. **Close only on direct evidence.** Code closes a case when it finds one of:

   | Evidence                     | Meaning                                                                                                      |
   | ---------------------------- | ------------------------------------------------------------------------------------------------------------ |
   | Seen off the star            | The same signal is measurable in scans pointed at empty sky, on its track or within 300 Hz of it             |
   | A comb at a round clock rate | Companion lines spaced by a round number of hertz: human electronics                                         |
   | Seen toward other stars      | The same frequency and drift while the telescope looked at two or more other stars                           |
   | A burst, not a tone          | The power sits in one instant and nothing is left without it; the search mistook a flash for a tone          |
   | Harmonics of one clock       | Lines of one scan at different whole multiples of one clock rate, all the same fraction off nominal          |
   | A companion that is local    | A line that rises and falls with it elsewhere in the band is itself off the star, a burst, or at other stars |

   The last row compares open events with each other, so it runs over the
   open list after each batch. So does a second pass of the comb test, for
   lines of one scan that came from different downloads. Two more kinds of
   evidence come from steps 5
   and 6: the signal is back at the same telescope frequency on another day,
   or it is there toward other stars in the same half hour.

   The band a signal sits in, or how busy it is, never closes a case. It only
   lowers its rank.

5. **Look again on other days.** When the star was observed again in the same
   band, the same spot is measured on those days at two frequencies: the one
   the telescope saw, where a local emitter would still be, and the one
   shifted by the Earth's motion, where a transmitter fixed in the sky would
   have moved to. A repeat at the first closes the case. A repeat at the
   second is flagged for a human and never decided by code. Seeing nothing
   changes nothing. This step is run by hand for now.
6. **Look at the same half hour.** The telescope moves to another star every
   few minutes. The event's frequency is measured in the scans of other stars
   made in the same band within 30 minutes of it. A line that is still there
   with the telescope pointed degrees away is local, and the case closes when
   it is there in two or more scans and unrelated lines are unlikely to
   explain the match. Seeing nothing changes
   nothing. A second check compares the line of sight, at the moment the
   signal was strongest, with the orbits of catalogued satellites. A close
   pass is flagged and never closes a case. Both are run by hand for now.
7. **Read and rank what stays open.** Two AI readers (an investigator and a
   challenger) write up each open event and rate it for follow-up. A score
   computed by code from the measurements orders the open list.
8. **Check itself continuously.** Every batch gets three hidden synthetic
   signals injected into the same data: two that should stay open and one weak
   leak that should be closed. The running score shows whether the rules still
   behave.

It runs unattended on a Mac when the machine is idle and plugged in, inside
limits for download volume, time and AI spending.

## What it has shown so far

Snapshot of 21 November 2026, after a full pass over the queue and two
full re-measurements (see "A drift-sign error" and "A search that looked too
far" below).

### In short

None of the 771 discarded hits is a candidate (a line 1.5 above its
strongest control in all three on-star scans and in no off-star scan, that
no rule closes), which their selection largely
fixes: a hit catalogued in all three could not enter the queue. Nine other
signals do meet that definition and stay open: five of the survey's own 34
flagged events (f003, f007, f018, f019, f027), two signals named by another
search (xp02, xp03) and two of 100 further hits (s3p021, s3q049). A second
set of 289 hits, drawn on 8 December, adds nine more (see "A second set").
The eighteen did not all go through the same rules: the five flagged events
through D1 to D9, xp02 and xp03 through all but D6 and D8, the eleven others
through D1 to D5 and D7.
None is put forward as a sign of a transmitter beyond the Earth. Of the 771, 602
are explained, 2 have no data, and 167 hits in 129 events are not explained
by these checks. One of
those, toward HIP36357 at 2051.617 MHz, is the hardest to explain.

The numbers below are those of 3 December, after a fault in the off-star
rule was fixed and four hits were opened again (see "Errors found and
fixed"). On 25 November a review of the paper draft (`paper/REVIEW.md`) had
led to 93 weak closures being opened again (see "Weak closures opened
again"). The sections further down tell the story in
the order it happened and still carry the counts of their day.

| Outcome                                              | Hits |
| ---------------------------------------------------- | ---- |
| **Shown to be local**                                | 122  |
| Seen off the star                                    | 97   |
| Lines of human clocks                                | 23   |
| Toward other stars within half an hour, in two scans | 1    |
| Moves with a companion that is seen off the star     | 1    |
| **A burst, not a steady tone**                       | 367  |
| Nothing left of it without its strongest 18 seconds  | 362  |
| Moves with a companion that is a burst               | 5    |
| **Not reproduced**                                   | 113  |
| No line; a strong burst in the same data             | 80   |
| No line at the catalogue position                    | 33   |
| **No public data**                                   | 2    |
| **Not explained by these checks**                    | 167  |

A burst is not shown to be local: a source in the sky could pulse. What it
shows is that the search reported a flash of 18 seconds as a drifting tone.

Not reproduced is common for ordinary catalogued hits too. Given 447 other
hits of the survey's tables from the same scans and cutouts, exactly as a
queue hit is given, the seed search found 74% of them (95% interval 68% to
80%, weighted to the queue's S/N and drift), against 85% of the queue hits
(`tools/seed_recovery.py`, no downloads).

How far to trust it: of 952 hidden sky-only test signals, 914 were left
open and 5 were wrongly closed by a rule; of 469 hidden leaks measured as
injected, 338 were caught. The known answers come out as they should. Two errors were found
and fixed along the way, and every case was measured again after each.

### How the checks were tested

**Known answers**

| Case                                                                                                | What it is                                                                                                                     | Outcome here                                                                                                      |
| --------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------- |
| Voyager 1 (GBT, 2016)                                                                               | A real, distant spacecraft                                                                                                     | Left open, as it should be. Measured drift -0.37 to -0.39 Hz/s against -0.374 predicted from Earth's motion alone |
| BLC1 (Parkes, 2019)                                                                                 | A famous false alarm toward Proxima Centauri, [traced to site electronics](https://www.nature.com/articles/s41550-021-01508-8) | Closed. Five other lines sit exactly where harmonics of one 2 MHz oscillator running 2.5 ppm fast would be        |
| Eight signals of interest from [Ma et al. 2023](https://www.nature.com/articles/s41550-022-01872-z) | Found by a deep-learning search; not re-detected in follow-up                                                                  | Four closed, all measurable off the star; four left open                                                          |

**Blind tests with injected signals**

| Test                                               | Sky-only signals left open | Wrongly closed by a rule | Weak leaks caught |
| -------------------------------------------------- | -------------------------- | ------------------------ | ----------------- |
| Pilot, 31 injections                               | 20 of 21                   | 0                        | 9 of 10           |
| Holdout, 30 fresh injections at random frequencies | 18 of 20                   | 0                        | 4 of 10           |
| Running controls, 1,428 over the whole queue       | 914 of 952                 | 5                        | 338 of 469        |

In the first two tests, every sky-only signal that was not left open was too
weak to recover at all. Over the whole queue, 38 were not left open: 23 too
weak to recover, 10 hidden under a much stronger real signal at the same
place, and 5 closed by a rule. Three of the 5 were closed as seen off the
star, in crowded bands, where real interference sat on or near the track in
an off-star scan. The other two sit in one very crowded stretch near 1868
MHz: one was lost under interference ten times its strength and labelled a
burst, and for the other the search took a weak hit in an on-star scan
where the test signal was absent; in that field the signal in the later
scans is never found, so searching every on-star scan does not help. That
is 0.5% of the 918 recovered.

The count was 13 before the controls were examined one by one. Eight had
been closed as seen toward another star, each on a single weak catalogue hit
toward one other star that happened to lie within 300 Hz. On real signals
that rule alone had closed one case, which is what chance predicts, so it
now needs two other stars and a single one is only flagged. Two more were
scoring errors: the measurement had locked onto a stronger real signal
beside the injection. The two-star threshold was chosen on these same
controls and has not been tested on fresh ones. The known case MLc2 had
been closed on one such star and is open again.

The off-star test was widened after that. It used to look only within tens
of hertz of the predicted track. It now also closes a case when an off-star
scan's own detections hold a line at the candidate's drift within 300 Hz of
the predicted place, and an unrelated line that close is unlikely: under 5%,
counting the other lines of that drift in the off-star scans and never
assuming less than 1% per scan. The strength floor was set on one fixed half
of the controls and checked on the other. In the held-out half it fired on 1
of 453 sky-only signals, one the older test had already closed, and caught 1
more leak. The controls say little about slow drifts, where an ordinary
undrifting line counts as a match: only 66 of them drift that slowly. So the
window was also moved to places around the real cases where nothing is
predicted. There it fired in 16 of 3,642 tries, and in 9 of 402 for slow
drifts, all 9 beside cases that were already closed.

The burst rule was extended next. It closed a case when half or more of the
track's power sat in one time sample of about 18 seconds. Every case was then
measured again with its strongest sample left out. A steady signal barely
changes: no sky-only control kept less than 74% of its strength, and none
less than 82% in the half used to set the rule. The rule now also closes a
case when the track stood above its control windows on the whole scan, does
not without that one sample, and kept less than 70% of its strength. It
fires on none of the 883 recovered sky-only controls, in either half, and it
closed four more hits in the queue. Eight open events lose more than 30% but
still stand above their controls. They vary strongly, which is flagged in
the report and closes nothing.

The off-star test was extended once more on 20 November. A line counted as
present off the star only when it beat the strongest of its 46 control
windows. Where those windows hold lines of their own, such as the other
teeth of a comb the candidate belongs to, it cannot, however plainly it is
there. The test now also takes an off-star track of S/N 8 or more and asks
how likely an unrelated line that strong is to sit that close to the
predicted frequency, given how many of the control windows hold one. The
same unrelated line can be there in every scan, so the scans are not
multiplied together. Under 5%, the case closes. It closed 11 hits in 8
events, at chances of 0.7% to 3.8%. Two of the events (q00316, q00538) are
mirror images 2.538 MHz either side of 1837.5 MHz, each one tooth of a comb
with lines every 500 Hz, at S/N 140 to 260 in all three off-star scans. On
the 882 recovered sky-only controls the new part fires twice, both times on
a control the older parts had already closed, so chance predicts about 0.2
firings among the 97 hits that were open. It caught no leak the older parts
had missed. Four of the eight events rest on a single off-star scan.

On 22 November it was extended a third time, for lines whose drift changes
between scans. The off-star test predicts a straight track; such a line
leaves it. The line itself is now followed from scan to scan: in the next
scan, the strongest line of S/N 10 or more that starts within reach of
where the last one was heading, at any drift up to 4 Hz/s. When the chain
reaches an off-star scan and an unrelated line that strong that close is
unlikely (under 5%), the case closes. Started from places with nothing
catalogued, the chain closed 15 of 4,140 tries (0.4%). It closed two open
events, fast drifters whose lines carry on into an off-star scan at a
changed drift, caught two more leaks, and closed no sky-only test signal.
A line whose frequency jumps between scans breaks the chain. For those the
wide part now also looks within 1 kHz of the track, not only 300 Hz. On the
test signals' off-star scans an unrelated line of the same drift lies that
close in 0.22% of scans (6 of 2,754; at most 0.47%), so the 1% per scan the
wide part assumes still holds. It closed two more open events: the clearest
wandering line in the open list (q00708, S/N 43 in the first off-star scan,
579 Hz from the track) and a weak fast drifter (q00593, S/N 9 at 772 Hz,
the thinnest evidence of the two). It closed no test signal.

Leaks are caught less often in crowded bands, where the control levels are
higher; a missed leak stays on the open list.

### The queue

**How it was chosen.** The 762 cases had been chosen from the hit tables
with the wrong drift sign too (see "Errors found and fixed" below). Chosen again with the right one, the tables alone
explain 2.5 million more tracks as interference, but the queue hardly
moves: 740 cases are selected either way, 41 drop out and 9 are new. Of the
41, 38 were already closed and 3 are open events. The 9 were added: five
closed as seen off the star, one as a burst, one has no public data, and two
lines 8 kHz apart toward HIP93805 stay open.

(Counts of 21 November; today's are under "In short".)
Of the 771 cases, 699 are now closed: 526 bursts, 33 with no signal at the
catalogue position, 102 seen off the star, 5 seen only toward other stars in
the same half hour, 23 lines of human clocks (below), and 10 that rise and
fall with a companion line that is itself explained (a burst, seen off the
star, or the sidebands of one carrier). Two cases have no public data. The
other 70 hits stay open and form 51 events. Thirty-seven of them stand above
their control windows in one on-star scan, 8 in two, 1 in all three and 5 in
none.

**Two clocks.** One group of eight "candidates" turned out to be lines spaced
by 131.07 kHz, within 4 Hz of 2<sup>17</sup> Hz (131.072 kHz): a digital clock rate.
Two more lines of the same scan sat 4 and 5 teeth below the eight, in the
next download, where the comb test could not see them. They had stayed open,
and one reader had rated their event medium. The test now also looks across
downloads and closed both. The survey's own hit table agrees: in that scan,
24 of the 29 catalogued hits within 60 teeth of the comb sit on a tooth, on
24 different teeth, and none do when the grid is shifted. With the grid moved
at random, the rule closes a line in 2 of 1,000 tries.

A second clock was hiding across the whole band. Eleven events that had
stayed open turned out to be one device. In five scans toward three stars,
between 29 February and 3 March 2016, the lines sit at whole multiples of
24 MHz (59, 62, 69 and 77 times). Within a scan every line is the same
fraction below nominal, to 0.1 ppm or better: a 24 MHz crystal running 70 to
103 ppm slow. The comb test had missed it because these lines are 72 to 240
MHz apart, far outside one download. The AI readers had read eight of the
eleven, one line at a time, and left all eight open.

The rule for this was written after the pattern was noticed, so it was
checked on data it had not used. At three other multiples of 24 MHz per scan,
the raw data hold a line at the predicted frequency in 13 of 15 measurements,
11 of them within 10 Hz. The survey's own hit table has a hit at 48 of 144
other predicted multiples, against 3 of 2,880 at shifted control positions.
The lines are also in some off-star scans, 200 to 300 Hz from the track and
outside the narrow window the off-star test followed then. The wider test
added later did not see them either: in 5 of the 11 lines an off-star scan
holds a strong line within 300 Hz, but drifting the other way. That was the
drift-sign error at work: the candidates were being followed the wrong way.

**Companions.** A transmitter seldom sends one line. For each open event the
hit tables were searched for other lines with its drift in the same scans,
anywhere in the band, and the strongest of them were measured in the raw
data. A companion has to stand out in the event's scans and no others, and
rise and fall with the event from one 18-second sample to the next. The hit
tables suggest companions for 36 of 62 events; once measured, almost none
are. Three lines that looked like companions of the HIP36357 event, for
instance, belong to an unrelated forest of lines present in every scan.

The first clear case was a weak line toward HIP105769 at 1635.924 MHz, in a
band used by terminals that talk to satellites. Two lines 11.2 kHz below and
10.6 kHz above it rise and fall with it almost exactly (r = 0.99), in the
same scan only. Measured as cases of their own, both put more than half of
their power in one 18-second sample, the same one in which the event puts
49%: one bursty emitter. A new rule (D8) closes an event when a member of
its group is closed by the off-star, burst or same-half-hour test, and it
closed this one. On cached data, places with nothing catalogued passed as
companions 0 times in 200, and the rule closed 0 of 160 test signals with
nothing beside them. It found about a third of injected sidebands at 0.6
times the tone's strength. The measurement of the other events' leads is
still running.

The AI readers had rated every event that was open before the
re-measurements. Those ratings were made on older measurements, so they are
kept only for the 9 events whose track and lines did not change: none of
the 9 is rated above low. The other 48 open events wait for the next month's
AI budget.

### The events still open

**Two events looked at by hand.** Both readers had rated two events medium.
One (q00707, 2258.417 MHz toward HIP15919) is explained: the hit table lists
a carrier 2.048 MHz above it in all six scans, on and off the star, which
flared a hundredfold in the one scan where the event appears, at the same
drift. The event is a spur of that carrier, about 200 times weaker. In fact
it is one tooth of a comb: three strong lines of the same drift sit at 1, 2
and 3 times 2.048031 MHz from it, the 2.048 MHz telecom clock running 15 ppm
fast. A rule for this now looks in the hit tables for an event with two or
more lines at least ten times stronger, of the same drift, at whole
multiples of a round clock rate from it, one of them also seen off the
star. It closed q00707 and nothing else; at 6,560 shifted places with
nothing there it never fired, nor on any of the 918 sky-only test signals. The other (q00671,
2051.617 MHz toward HIP36357) is the most interesting event so far, and
still unexplained. One line drifts steadily at -0.124 Hz/s through two
on-star scans 12 minutes apart, at S/N 75 and 134, and is absent from all
three off-star scans and from the third on-star scan. It also switches off
and on by itself while the telescope is on the star, so its absence off the
star does not show that it comes from the sky. It was absent three days
later. It sits in a band used for satellite uplinks. It is also absent
toward other stars in the days around it: in 54 scans of 36 stars from 31
hours before to 5.5 hours after, measured in the raw data within 2 kHz of
its telescope frequency, and in the hit tables, where none of 2,484 scans of
other stars within 30 days holds a hit within 2 kHz (see "Other stars in the
days around" below).

Four more checks were made on it on 25 November (`tools/hip36357_checks.py`):

- **Its strength in each 18-second sample** (`paper/figures/lightcurve.pdf`)
  confirms the on-off pattern. The line was still at S/N 76 in the last
  sample of the second on-star scan and absent 45 seconds later in the next
  off-star scan: it either switched off in between, as it had twice before,
  or comes from the star's direction.
- **The bend of its track.** The Earth's rotation bends the track of a sky
  source by about 0.7 Hz over these 16 minutes; a ground transmitter with a
  steady oscillator does not bend. The fit gives -3.7 +- 5.5 x 10^-6 Hz/s^2
  against -2.9 x 10^-6 for the sky: either fits, so the test cannot decide.
- **Lines of the same transmitter.** Lines from one moving transmitter
  share its on-off pattern and have drifts in proportion to their
  frequencies. In the hit tables of the two on-star scans, the only such
  line is the event itself.
- **The downlink.** Spacecraft transponders in this band answer at 240/221
  times the uplink frequency. The event's frequency times 240/221 is
  2228.00007 MHz, within 0.2 kHz of a round number, which a random
  frequency would be about once in 2,500 times. In the same six scans
  nothing of S/N 10 or more lies within 120 kHz of 2228.000 MHz, which is
  expected if the downlink pointed at its own ground station.

The Green Bank Observatory was asked through the NRAO helpdesk (ticket 42714) whether a transmitter near 2051.6 MHz, or an uplink paired with
2228.0 MHz, was active that night.
The helpdesk pointed to the observatory's public RFI monitoring
([DRIFT](https://drift.nrao.edu)). The S-band monitoring scans nearest the night are
from 11 January and 3 April 2017, with channels about 46 kHz wide. Neither
shows anything at 2051.6 MHz. Both show a steady emitter at 2228.46 to
2228.55 MHz, about 8 dB above its surroundings: 0.5 MHz above the predicted
downlink, outside our 120 kHz search. A search of ±200 kHz around
2228.5 MHz in the six scans of the night (`tools/hip36357_checks.py downlink
q00671 2228.5 200`) finds two lines, at 2228.412 MHz (drift −0.22 to
−0.25 Hz/s) and 2228.516 MHz (−0.89 to −0.95 Hz/s), in all six scans, OFF as
strongly as ON. The 2051.6 MHz line is in the first two ON scans only, so the
two do not switch together, and neither drift is the event's scaled by
240/221 (−0.13 Hz/s). The monitored emitter is local and unrelated; the event
stays open.

**Other days.** Before the re-measurement, the star of 22 open events had
been observed again in the same band, and the signal was absent every time,
at the telescope frequency and at the Earth-shifted one. Those measurements
followed the old tracks, so the check was made again on the new ones, for
the 60 events open on 21 November. It closed none. The star of 18 was observed again in
the same band, on 27 other days in all, and the signal was absent every
time, at both frequencies. For the other 42 there is no other day that can
tell a local signal from one in the sky.

**The same half hour.** This check first ran on the 53 events that were open
at the time, on the old tracks. For 43 of them another star had been observed in the same band
within 30 minutes, 170 scans in all. The line was absent in 36 events. In
five it was there toward another star, 3 to 42 degrees away, and those
closed. One of the five has two matching scans; the other four have one
each, at a chance of 4 to 5% that an unrelated line explains it. In two more
events a scan holds a line at the same frequency, but stand-out lines are
common enough near them that one match does not count, and they stay open.
All five closed events had been left open by both AI readers.

After the re-measurement the check was made again, from cached data, for
the 36 cases whose track had changed. Five events are closed by it now. Four
are from the first five. The fifth of those, the weakest, lost its match on
the right track and is open again; one event that had shown nothing on the
wrong track now has a match and closed.

The check then ran on the 38 open events that had not had it, a download of
9.3 GB, and closed one more: a strong line 304 Hz from the event's
frequency toward a star 7 degrees away, six minutes earlier, in one of five
scans, at a chance of 4.9%. Six events are closed by this check in all. Of
the 60 events open on 21 November, 46 were absent toward other stars, 13 had no other
star within half an hour, and 1 has a match that does not count.

The chance of an unrelated line was measured on the same scans: a given
position holds a line that stands out in 0.3% of scans (25 in 7,820 control
windows). The rule uses 1% or the event's own rate, whichever is higher.

**Satellites.** The line of sight of each of those 53 events, at its
strongest moment, was compared with the orbit of every catalogued payload.
In two events a satellite was closer than it is in 95% of other moments of
the same night: Landsat 1 at 0.07 degrees and KazSat-1 at 0.11 degrees. Two
in 53 is what chance gives, and both satellites had been dead for years. So
the check found nothing, and it only flags.

It was made again on the new tracks for the 70 events open on 19 November.
Seven had a pass rarer than 5%, where chance gives three or four; seven or
more turn up by chance about 6% of the time. Six of the seven are still
open. Four of the payloads were launched between 1972 and 1992. The other
three are listed as working today, so they were working then: a GPS
satellite and two military communications satellites, 0.1 to 0.4 degrees
from the line of sight. One of those events is at 2264 MHz, inside the band
such satellites use for telemetry. The check still only flags.

The two military communications satellites are no longer flagged. Both
events are toward stars south of the equator, and the check had used a
declination 0.2 and 0.6 degrees wrong (see "Errors found and fixed"). With
the right one the passes are 0.3 and 0.4 degrees away and not rare for the
night. Two other events are flagged instead: q00243 (OPS 9331, at 0.03
degrees) and q00624 (THEMIS D, at 0.25 degrees). The other angles quoted in
this section for stars south of the equator were computed with the wrong
declination and were not all recomputed.

### The survey's own follow-up list

The 2019 survey published the 6,094 events it inspected, each with a label.
Thirty-four carry "Requires follow up" (32 at L band, 2 at S band), and none
of them is in the queue. `coldcase/followup.py` enters each at its strongest
hit and runs the queue's code on it, unchanged: the seed search, all six
scans, rules D1 to D8, the comb-tooth test, the same half hour and other
days. Three hidden test signals ride on each download. The results are kept
apart, so the queue numbers above do not include them.

| Outcome                                    | Events |
| ------------------------------------------ | ------ |
| Seen off the star                          | 19     |
| A burst, not a tone                        | 3      |
| No signal at the catalogue position        | 2      |
| Seen toward other stars in the half hour   | 1      |
| Moves with a companion that is explained   | 1      |
| Seen toward other stars in the days around | 1      |
| Not explained by these checks              | 7      |

The two with no signal sit near 1420.4 MHz, at drifts of about -1.2 Hz/s.
Five of the seven left open lie between 1538 and 1561 MHz and drift by
0.02 Hz/s or less. The companion search found partners for one event only:
f004 (1691.081 MHz toward HIP17420) has three lines 45 to 172 kHz below it
that switch on and off with it (r 0.97 to 0.99), each at S/N above 400 and
each seen off the star, so it is closed by D8.

Of the 60 sky-only test signals, 59 were found and none was wrongly closed.
Only 14 of 30 leaks were caught, against 72% in the queue: in most of the
missed ones the off-star part was at S/N 3 to 4, below the control windows,
and a few sat in crowded windows. So "open" here is weaker evidence than in
the queue. About 17 GB were downloaded.

### Other stars in the days around

The half-hour check (D7) asks whether an event's line was there toward other
stars within 30 minutes. `coldcase/probe.py` widens that to days. First, at
no cost, the hit tables: for every open event, how many scans of other stars
in the same band within 1, 7 and 30 days hold a hit within 2 kHz of the
event's telescope frequency, against the same count at 20 frequencies 25 to
250 kHz away. Of the 59 open events (51 in the queue, 8 from the follow-up
list), three had more such scans than any of their 20 nearby frequencies,
and two by far:

| Event  | Star, MHz           | Other-star scans with a hit, +-7 days | Most at a nearby frequency |
| ------ | ------------------- | ------------------------------------- | -------------------------- |
| f027   | HIP100064, 1595.878 | 199 of 409                            | 0                          |
| f024   | HIP54677, 1435.943  | 32 of 435                             | 0                          |
| q00677 | HIP25578, 1642.324  | 2 of 385, at the wrong drift          | 1                          |

The raw data then decide. The probe reads the event's telescope frequency
in scans of other stars, nearest in time first, until a 3 GB cap (each scan
costs about 60 MB), in cutouts at least 355 kHz either side.

The first way of reading these cutouts was wrong, and a review of the paper
draft caught it (`paper/REVIEW.md`). It asked in how many scans the event's
window beat its strongest control window, and took the chance of that from
20 nearby frequencies where the hit tables list nothing. Frequencies chosen
clean make the chance too small, since the event's own frequency is not
clean; and where the control windows hold strong lines, neither the event
nor a clean frequency can ever match, so "none of them matched" says
nothing. It gave chances as small as 10^-135.

The reading used now (`coldcase/probe_perm.py`) compares the event's
frequency with every other frequency of the same cutouts, as they are. Each
cutout is cut into windows side by side, one of them on the event. In each
scan the event's window is ranked among the others by its strongest line of
the event's drift. A window's score adds up its ranks over the scans, and
the chance is the share of the other windows that score at least as high as
the event's. A steady unrelated line scores high at its own window, as it
should, so the scans need not be independent. Three window widths are tried
(50, 500 and 2,000 Hz either side) and the smallest chance is multiplied by
three. Rule D9 closes an event when that chance is below 5% and its window
is in the top 1% of its scan in two or more scans. It is applied only by
hand, to cases named. The reading was designed after the data were seen, so
it is not a test fixed in advance.

Nine events were probed: the eight follow-up events the other rules had left
open, and q00671. Two more (q00491, q00513) were probed later, making 11, and
five of the signals named by another search (below) on 7 to 8 December,
making 16. Three more open events of the queue (q00688, q00540, q00677)
were probed on 8 December, after the factor was fixed, because the hit
tables list a line near their frequency toward other stars within seven
days: their chances are 0.051, 0.10 and 1, and none is closed. That makes
19. The chance in the table is per event; D9 needs it below 0.05
after multiplying by a family factor of 32, fixed on 8 December for up to 32
events (`probe_perm.D9_K`); a 33rd event is refused. With the factors of 3
and 32 the smallest chance must be below 0.05/96, which needs 1,920
windows: the cutouts hold 7,000 to 12,000 at 50 Hz but 700 to 1,200 at
500 Hz and 170 to 290 at 2,000 Hz, so only the narrowest width can close an
event, and a line that wanders by more than 50 Hz between scans (f027)
cannot be closed by D9.

| Event  | Star, MHz           | Scans | Scans where it stands out | Chance | Outcome |
| ------ | ------------------- | ----- | ------------------------- | ------ | ------- |
| f027   | HIP100064, 1595.878 | 54    | 43                        | 0.017  | Open    |
| f024   | HIP54677, 1435.943  | 30    | 11                        | 0.0004 | Closed  |
| f007   | HIP100064, 1560.945 | 108   | 10                        | 0.0034 | Open    |
| f003   | HIP109427, 1559.671 | 30    | 7                         | 0.08   | Open    |
| f002   | HIP109427, 1560.003 | 30    | 2                         | 0.16   | Open    |
| f018   | HIP29432, 1556.346  | 47    | 0                         | 0.96   | Open    |
| f019   | HIP42173, 1538.712  | 54    | 0                         | 1      | Open    |
| f034   | HIP87108, 2199.097  | 30    | 0                         | 1      | Open    |
| q00671 | HIP36357, 2051.617  | 54    | 1                         | 0.49   | Open    |

- f027: the line is there toward 28 other stars over the next 27 hours,
  sliding across a 2 kHz window within each night like a drifting
  oscillator. None of the 174 other windows scores as high; 0.017 is the
  smallest chance that many windows can give. With the factor of 32 that
  is 0.55, so since 27 November D9 leaves it open.
- f024: the line is within 40 Hz toward 7 other stars, mostly 10 to 11 hours
  before the event. None of 7,150 other windows scores as high.
- f007: the line is within 51 Hz in seven scans of four stars 27 to 28.5
  hours after the event, at S/N up to 21. Seven of 7,150 other windows score
  as high. The first reading could give it no chance at all, for lack of
  clean frequencies. With the factor of 32 its chance is 0.11, so since 8
  December it is open.
- f003 was closed by the first reading and is open again. A line of its
  drift is within 17 Hz in eleven scans of other stars in the hour and a
  half before, at S/N 67 to 448, but 2.7% of the other windows of those
  crowded spectra hold a line as steady, and the chance comes to 0.08.
- f002 and f018 had been reported as absent toward other stars. They are
  not: f002 has a line 25 to 28 Hz away in two scans, and f018 one in ten
  scans in a row, sliding from 78 to 117 Hz at S/N 35 to 92. In those bands
  a line near any frequency is common, so it proves nothing and they stay
  open.
- q00671 (HIP36357): absent, in clean spectra (no control window above S/N
  6). Still open; absence proves little for a line that switches itself
  off.

Price et al. had already rejected f024 and f027 (and f022, which rule D1
closes here) in the appendix of the survey paper, because similar signals
were catalogued toward other stars. The raw data agree for f024 and f022,
and add for how long and toward how many stars.

f027 was closed by D9 until 27 November. A second review of the paper
pointed out that its chance (0.017) sits at the floor its 174 windows
allow, and that the 2 kHz window was chosen after its offsets were seen.
Rule D9 now also multiplies each event's chance by the number of events
probed (11), because a sky signal risks a chance closure once for every
event tested. That makes f027's chance 0.19, so it is open again, even
though its line is plain toward 28 other stars. On 8 December five outside
signals were probed, the count became 16, and f007 went from 0.037 to
0.054 and opened again. Since a running count lets every new probe change
earlier verdicts, the factor was then fixed at 32 for up to 32 events. 32
was chosen after the 16 results were known, as the smallest round number
that leaves room for more and changes none of them: f024 (0.013) stays
closed, f007 (0.11) and f027 (0.55) stay open.

With these, 27 of the survey's 34 follow-up events are closed and 7 open.

The follow-up list is not spread over the survey. Of its 22 L-band stars,
19 were pointed within 13 degrees of the geostationary belt (median 7
degrees), against 33% of the survey's 890 L-band stars (median 26). They are
also bunched in time: 18 of the 22 were observed between May and July 2016,
when 34% of the L-band stars were. No chance is attached to this. The 13
degrees were picked after looking (the same comparison gives anything from
6% at 5 degrees to one in ten million at 15), a pointing within 13 degrees
of the belt from Green Bank is simply a star at declination -19 to +7, and
stars observed in the same sessions are not independent. What the data show
is that the events flagged for follow-up come mostly from low-declination
stars observed in a few months of 2016, which a satellite near the belt, a
ground source to the south or a seasonal one would all produce. The five
open events between 1538 and 1561 MHz, toward four stars, sit 6 to 13 degrees from the belt, no
closer than the closed events of that band, so the belt does not single
them out. f002 and f003 share a pointing with f001 (HIP109427), which is
explained as local. None of this closes a case. The numbers come from
`paper/paper_numbers.py`.

### Signals named by another search

Painter et al. (2025, AJ 169:222) searched the same archive another way and
named six signals they examined most closely; they judged all six to be
interference. None was among the 771. `tools/external_cases.py` runs them
through the same measurement, rules and checks, unchanged, except that the
seed search is allowed 1 kHz, since the published frequencies lie 0.4 to
0.9 kHz from the nearest catalogued hit. Results in `cases/external.json`
and `cases/evidence/xp0*/`.

| Case | Target    | MHz      | ON, OFF above | Outcome                                          |
| ---- | --------- | -------- | ------------- | ------------------------------------------------ |
| xp01 | GJ412B    | 1151.941 | 3, 1          | Local: two other stars within 30 min (D7, 0.0003) |
| xp04 | HIP21556  | 1359.944 | 3, 0          | Local: other stars within 30 min (D7, 0.001)      |
| xp06 | HIP116215 | 1814.546 | 3, 2          | Local: two OFF scans (D1)                         |
| xp05 | HIP99572  | 1498.445 | 2, 1          | Open                                              |
| xp02 | HIP100064 | 1412.484 | 3, 0          | Open; meets the definition of a candidate         |
| xp03 | HIP54677  | 1412.484 | 3, 0          | Open; meets the definition of a candidate         |

xp02 and xp03 are above their controls in all three ON scans, absent in the
OFF scans, and no rule closes them. We judge them local because they share
one frequency toward two stars twelve days apart, which one transmitter at
either star cannot do; no rule encodes that. In support, the hit tables
list a line within 1.5 kHz of 1412.4842 MHz toward 17 other stars on 11
days between MJD 57433 and 57552, which 68 of 19,868 frequencies drawn
between 1411.1 and 1413.9 MHz (0.3%) match. (An earlier count of "18 stars"
and 8 of 1,984 was of star-days and included HIP100064 itself.) The width
and range of that count were chosen after the signals were seen. The band,
1400 to 1427 MHz, is one where transmission is prohibited; a band is
context and decides nothing. Both lie in the cadences of the flagged events
f007 (open at 0.11) and f024 (closed by D9). D3 finds lines toward other
stars within 300 Hz but sets them aside, since 19 to 63 other targets have
a similar-drift line within 10 kHz; D7 finds none within half an hour; D9
looks within seven days, and the recurrence spans four months. A rule
written now to close them would be fitted to them, so they stay open.

The general form of such a rule was tried on 8 December, on other events,
and dropped (`coldcase/recur.py`, `tools/d10_null.py dev`). It counts the
other stars with a catalogued line within a fixed width of the event's
telescope frequency anywhere in the survey, at any drift, and compares that
with the same count at 20,000 frequencies drawn within 1 MHz. It would close
an event with five or more such stars on two or more days when so few draws
match that the chance, times a fixed factor of 200, is below 0.05. It was
read first on a development set, with everything within 10 kHz of
1412.484 MHz left out: the 122 queue hits and 22 flagged events other rules
had closed as local, and the 1,411 injected controls, which should never be
closed. The plan asked for no control closed.

| Width   | Closes, of 22 flagged | Chance below 0.05, of 22 | Closes, of 122 queue hits | Closes, of 1,411 controls | Chance below 0.05, controls |
| ------- | --------------------- | ------------------------ | ------------------------- | ------------------------- | --------------------------- |
| 0.3 kHz | 0                     | 10                       | 0                         | 1                         | 37 (2.6%)                   |
| 1 kHz   | 1                     | 5                        | 0                         | 1                         | 46 (3.3%)                   |
| 3 kHz   | 2                     | 7                        | 0                         | 3                         | 48 (3.4%)                   |

One control sits within 0.3 kHz of a line catalogued toward 887 stars and
closes at every width; 0.35 closures were expected among the controls. The
reading does tell local lines apart (10 of 22 flagged events below 0.05 at
0.3 kHz, against 2.6% of controls), but the factor of 200 leaves it little
to close, and it cannot act on the queue at all: queue hits were selected
for having no catalogued hit toward another target within about 1 kHz, so
at 0.3 kHz 108 of the 122 have no other star to count. The rule was not
adopted and was never run on an open event or on the six signals above;
`recur.run` refuses to. A first version of this paragraph (8 December) said
the known local signals do not recur more than their neighbours; that
mixed the queue hits, where the answer is fixed by selection, with the
flagged events, and was wrong.

### A second set: hits catalogued in all three scans

The 771 are hits the catalogue lists in one or two of the three on-star
scans; a hit listed in all three could not enter the queue. On the evening
of 8 December (local time) a second set was drawn from that class: a hit in
all three on-star scans at a drift other than zero, with an off-star hit
within 1.2 kHz of it but not on its track (`tools/strata.py`). The class
holds 15,517 hits in band and under 3.9 Hz/s, 8,632 of them at S/N 25 or
more. The draw rule was written in `tools/s3_pilot.py` (round 3) before any
case was measured; the plan file it wrote is the only record older than the
run. A random order from a fixed seed, at most two per star and ten in any
10 MHz, and none of the 100 hits of the two earlier draws. The aim was 300.
The two limits leave 289, on 213 stars. 84% of the 8,632 lie in 1525 to
1610 MHz and 2170 to 2200 MHz, satellite downlink bands; with the limit,
108 of the 289 do, and 27 more lie in 2200 to 2290 MHz.

Each case went through the first stage as it stands (D1 to D4, with the
comb test of D2), with three hidden test signals per download; the test
signals are scored without the comb test. 287 were measured (106 GB, 433
minutes); the other two have a scan with no public file. The off-star rule
(D1) closed 251; 65 of those rest on a chance estimate alone, and their
chances add up to 1.2, the number expected to be coincidences. The 36 left
open then had the other-day (D5), half-hour (D7) and satellite checks and
were read by the two AI readers (one model in two roles, the second reading
the first; 1.45M tokens). D6, D8 and D9 were not run on this set. The
half-hour check closed two (D7, s3r076 and s3r232: the same line toward
other stars in 3 of 5 and 3 of 4 scans). 34 are open:

- Other days: 9 have another observation in the band and the line does not
  stand 1.5 above its controls there; 25 have none.
- Same half hour: not 1.5 above its controls toward other stars for 26, no
  other star for 7, one match that the rule does not count.
- Satellites: three flags, which close nothing. A catalogued payload passed
  0.02 degrees from the line of sight one second from the peak of s3r066
  (TEMPSAT 2), 0.003 degrees one second from the peak of s3r102 (TELSTAR 12,
  a geostationary payload; the star was 0.06 degrees from the geostationary
  ring), and 0.66 degrees from that of s3r171 (COSMOS 2012).
- Readers: both would leave 2 open, one of the two 13, neither 19. Readers
  rank; they close nothing.

Nine of the 34 are 1.5 or more above their strongest control in all three
on-star scans and in no off-star scan, and no rule that was run closes
them, so they meet the written definition of a candidate: s3r078 (HIP43790,
1547.085 MHz), s3r092 (HIP21402, 1380.501), s3r098 (HIP112915, 1538.688),
s3r102 (HIP31167, 1548.663), s3r109 (HIP12530, 1181.179), s3r160
(HIP33955, 2200.923), s3r236 (HIP93805, 2178.812), s3r251 (HIP21556,
2200.929) and s3r287 (HIP19855, 2200.929). They are listed as open with the
rest and none is put forward as anything more. (This page first said ten.
That count took any margin over the controls; s3r220, HIP82588 at 2209.006
MHz, is 1.0 over in its third scan and does not meet the definition.) The
count depends on the margin: at 3 it would be seven, at 5 six. At 1.5 eight
more are present in two on-star scans, seven in one and ten in none; six
are not above their controls by any margin in any scan. Eight of the nine
drift by no more than two steps of the search (about 0.01 Hz/s each).

Two blind reviews of this part of the paper (9 December, `paper/REVIEW.md`)
found the arithmetic right and the reading too kind. What they showed, none
of which is a rule:

- In eight of the nine a line of S/N 8 or more lies at the predicted place
  in all three off-star scans, at times nearly as strong as on the star
  (s3r102: 291, 291, 213 on; 205, 191, 166 off). D1's crowded test takes
  the largest of the three per-scan chances, not a joint one, and asks for
  less than 0.05. In all eight, two of the three off-star scans have a
  chance below 0.05 and the third (0.058 to 0.26) keeps the case open. A
  single scan would close a case only below 0.017; both better scans reach
  that in five of the eight. Had the line been found in the two better scans
  only, five of the eight would close. The ninth, s3r098, has a line of S/N
  34 in its first off-star scan that D1 leaves out beside a stronger line,
  so every one of the nine has a line off the star. We read them as most
  likely local, which no rule says.
- s3r098's one half-hour match is a line of S/N 163, 65 above its
  controls, toward HIP111740 3.4 degrees away 5.6 minutes earlier. D7 needs
  two such scans; with the off-star line, we read it as local.
- "Not above its controls" toward other stars is not "absent": for four of
  the six checked, all 16 other-star scans hold a track of S/N 20 to 454
  within 34 Hz of the predicted place, beside control windows of 85 to
  1,153. s3r092's tracks lie 148 to 304 Hz away; only s3r109's spectra are
  quiet.
- TELSTAR 12 cannot explain s3r102: the telescope tracks the star, so a
  geostationary payload crosses the beam within about a minute.
- Counted after the signals were seen, with the width used for 1412.484
  MHz: three of the nine (s3r160, s3r251, s3r287) sit in one feature of the
  hit tables about 30 kHz wide, 2200.917 to 2200.948 MHz, where every 1.5
  kHz window is listed toward about 1,400 to 2,075 other stars, 2,808 in
  all (71% of the S-band targets), on 147 days. Four more measured hits of
  the draw lie in it and were closed by D1; two of them (s3r259, s3r265)
  have the same pattern and closed at crowded chances of 0.022 and 0.039
  where the three stand at 0.058 to 0.065, so open or closed turns on one
  figure crossing 0.05. A fifth (s3r177) is one of the two not measured.
  The same count for the others: s3r102's line toward 1,797 other stars
  (58% of the L-band targets; 5% of nearby frequencies reach as many),
  s3r236's toward 617 on 25 days (0.3%, as for 1412.484 MHz), the other
  four toward 148 to 1,221 (16 to 36%). No rule encodes this (the
  recurrence rule was tried and dropped), so all stay open.

The hidden test signals say how much an open case of this set is worth.
Cases of one cadence and coarse channel share their downloads and got the
same three test signals, so the 861 are 797 distinct; each is counted once
(the first counts here, 440 and 6 and so on, counted some twice). Of 531
placed on the star only, 409 returned the planted line and the rules
wrongly closed 5 of those (1.2%); 103 returned a real line of the band
instead (32 of them 25 to 60 Hz from the planted place at its drift, maybe
the planted line itself) and 19 were not recovered. Counting every
recovered one, 27 of 512 were closed (5.3%); counting all, 46 of 531
(8.7%). Scored the first way, the queue's running test signals, which
share none, had 3 of 855 closed (0.35%), about a third of this set's rate.
Of 266 placed in every scan, as local interference would be, at 12 to 25%
of their strength on the star, 215 returned the planted line and 119 were
caught (55%). Those are weak
synthetic leaks; D1 closed 251 of the 287 real cases. Even so, an open case
here may well be local.

No rule was changed because of what appeared. The set has its own ids
(s3r001 to s3r289), its own file (`site_data/second.json`) and its own page
on the site (`/second/`); the counts of the 771 are the same everywhere.

```bash
uv run python -I tools/s3_pilot.py plan --round 3     # the draw, no download
uv run python -I tools/s3_pilot.py run --round 3 --max-gb 130
uv run python -I tools/s3_pilot.py report --round 3
```

### Weak closures opened again

The same review looked at what each kind of closure rests on, and three
kinds did not hold up. On 25 November the rules were changed and 93 hits
were opened again (`coldcase/triage.py`; nothing was measured anew).

- **A burst that leaves a line behind (84 hits).** The burst rule closed a
  case when half or more of its power sat in one 18-second sample. In 84 of
  those the track still stands above its control windows with that sample
  taken out: a line with a flash on top, or a line that varies strongly,
  but not a flash. The share now closes a case only when nothing is left
  without the sample.
- **One matching scan in the half hour (4 hits).** The half-hour check
  never assumes less than a 1% chance per scan, so one match closed a case
  exactly when five or fewer scans were read: the 4 to 5% it reported was
  arithmetic, not a measurement. The single matches sat 138 to 304 Hz from
  the event, where the matches of the days-around check sit within tens of
  hertz, and about three were to be expected by chance among sixty events.
  The rule now needs two scans; one is a flag.
- **A carrier and its sidebands (5 hits of one event).** Three equally
  spaced lines that rise and fall together show a modulated transmitter,
  not a local one. Voyager 1 has sidebands. This is now a flag.

No hidden test signal changes outcome under the new rules, and neither does
any of the survey's 34 follow-up events.

Since then all three follow-up checks were run on every open event that
lacked them (14.9 GB downloaded), and none closed anything. The satellite
check was the exception: for 68 events the orbits had been picked but the
check itself was not run until 8 December, when a review found the gap; this
page had said it was done. Over all 129 open events it now flags a close
pass for seven, about what chance gives (6.5). The
half-hour check found the line absent toward other stars for 58 of 68
events, no other star for 8, and a single matching scan, now only a flag,
for 2. For 20 of 72 events the star was observed again on other days (36
in all) and the line was absent every time; the other 52 have no such
day. The two
AI readers read 66 more open events on 25 November, within a budget of two
million tokens, slowest drift first; besides HIP36357 both rated two of
medium interest: a line toward HIP55718 at 1350.092 MHz (S/N 288 in one
on-star scan, q00513) and one toward HIP116819 at 2271.215 MHz (S/N 307,
q00491). They rank and close nothing; the 47 fastest drifters are unread. The queue then stood at 606 closed, 2
without data and 163 hits open in 125 events. Of those events, 94 stood
above their control windows in one on-star scan, 2 in two and 29 in none,
and 77 drifted faster than 1 Hz/s.

### How much the line bends

A source on the sky drifts because the Earth turns, and its drift changes
slowly: at most about 1e-5 Hz/s^2 at 2 GHz. Something moving past the
telescope, like a satellite or an aircraft, changes its drift much faster.
`coldcase/curvature.py` follows the line one 18 s sample at a time through
each on-star scan, fits a curve to its frequency and compares the bend with
the sky's. A case is flagged when the bend is more than five errors from the
sky's and more than ten times as large. It is a flag, not a rule: a
transmitter on a fast-spinning planet would bend as much.

- The bend could be measured in 40 of the 163 open hits (24 events). In
  the rest the line is too weak in single samples.
- 12 hits in 8 events are flagged, at 90 to 15,000 times the sky's bend.
  - The two the AI readers rated medium are among them. The line toward
    HIP116819 (q00491) goes from -2.25 to -0.18 Hz/s within 4.6 minutes
    while it brightens, then vanishes, in a downlink band. That is what an
    oscillator settling after switch-on does. A satellite fits poorly: a
    low orbit would drift far faster, a geostationary one far slower.
  - The line toward Hip55718 (q00513) bends 530 times the sky's, at
    1350 MHz, a radar band.
- Neither of those two is seen toward other stars in the days around
  (corrected P 0.14 and 0.21).
- HIP36357 shows no measurable bend: -0.3 +- 4.1 x 10^-5 against
  -3.0 x 10^-6 for the sky.
- Among closed hits, 9 of the 10 measurable clock lines are flagged, and
  12 of the 83 seen off the source.
- No running test signal is flagged (272 measurable). The fit errors got a
  floor of 3e-5 Hz/s^2 because three of them were flagged without it.
- On 1158 new sky-like tones beside the fast cases (`tools/curvature_controls.py`),
  2 of the 578 measurable are flagged (0.3%), both faster than 2.5 Hz/s.

### Errors found and fixed

**A drift-sign error, found and fixed.** Until 19 November every case was
followed the wrong way. The survey's hit tables give each drift rate with the
opposite sign to the data, and the pipeline trusted that sign. It showed up
while two open events were being checked by hand: one line moved down 89 Hz
between two scans while its catalogue drift pointed up. The hit tables
confirm it on their own: of 1.04 million lines catalogued in two on-star
scans of one cadence, 98.8% moved against the catalogue's sign
(`tools/drift_sign.py`).

This turned out to be known, though not flagged where the data are
published. turboSETI's documentation
([docs/find_event.rst](https://github.com/UCBerkeleySETI/turbo_seti/blob/master/docs/find_event.rst))
notes that hit files made before version 0.8.2 recorded drift rates with the
wrong sign, to be flipped when events are built. The survey did flip it: its
event tables carry the opposite sign to its hit files in all 2,809 entries
compared, so its results are not affected. The hit files on Zenodo carry no
such note. So this is a caution for anyone using those files, not an error
in the survey.

A wrong-way track crosses a steady line for an instant, so a steady line
looked like a burst, and the places predicted in the other five scans were
off. The hidden test signals could not catch it, because they are injected
with the pipeline's own sign. That is the lesson: the controls test the
rules, not the reading of someone else's catalogue.

The seed search now takes the stronger of the two signs, and all 2,181
stored cases (queue, controls, known answers) were measured again from
cached data, with no downloads. The known answers did not change. The
controls moved by one case. In the queue the seed moved to another track in
610 of 761 cases, and 125 changed status:

| Was                                 | Cases | Now                                             |
| ----------------------------------- | ----- | ----------------------------------------------- |
| Burst                               | 43    | Closed, seen off the star                       |
| Burst                               | 23    | Open                                            |
| No signal at the catalogue position | 20    | Open                                            |
| No signal at the catalogue position | 16    | Closed, burst                                   |
| Seen off the star or at other stars | 7     | Open                                            |
| Seen off the star                   | 3     | Closed, burst                                   |
| Open                                | 9     | Closed, seen off the star or toward other stars |
| Open                                | 4     | Closed, burst                                   |

**A search that looked too far.** To follow a catalogued hit, the pipeline
first finds it in the data: the seed. That search took the strongest signal
of the right drift within 100 Hz of the catalogue frequency, plus the drift
over a whole 300-second scan: 1.3 kHz either side for a hit drifting at 4
Hz/s. More than half of the open events drift faster than 1 Hz/s, and no
hidden test signal does, so the controls had never tested this.

A check made for it (`tools/fast_drift_check.py`) ran the search at 484
places of the fast cadences where nothing is catalogued. It came back with a
seed at 43% of them. Where the true position is known, the wide window was
not needed: 99.4% of the injected signals that were found sat within 50 Hz
of it, and 99% within 9 Hz.

The seed is now the signal at the catalogue position: within 50 Hz, plus the
drift over one 18-second time sample. In an on-star scan other than the
catalogue's own, that position is where the hit's drift would have carried
it; the old search looked at the catalogue frequency there, which a drifting
signal has left. Since 22 November every on-star scan is searched and the
strongest hit kept, not the first one found; measured again, that reopened
one case (q00749, toward HIP10644 at 1929.075 MHz: a weak line, S/N 7, that
had been closed as a burst) and changed nothing else. Empty places now give a seed 14% of the time, and injected
fast tones are found more often (84% against 81% at S/N 40, 46% against 40%
at S/N 8), because a stronger neighbour no longer takes their place.

Measured again from cached data, the change found 30 more of the injected
sky-only signals, ones too weak in the catalogue's scan and missed in the
later scans. One signal that had been set aside as hidden under a stronger
one is now followed at the right place, and was then wrongly closed by an
unrelated line in an off-star scan. In the queue, 12 open hits now follow the signal
at the catalogue position where they had followed a neighbour up to 1 kHz
away, and one event closed because nothing is there. The known answers did
not change.

A first attempt did not work and was dropped. It kept the wide window and
asked the seed to beat the same search at other places of the six scans. It
lost 16 injected signals in crowded fields, and empty places still gave a
seed 26% of the time: a scan with a burst in it has too few places of its
own to compare with.

**The off-star rule in crowded bands (3 December).** To see how the rules
behave beyond the 771, 50 hits were drawn from a class the selection had
left out (catalogued in all three on-star scans, with an off-star hit within
1.2 kHz but not on the track), each with three hidden test signals
(`tools/s3_pilot.py`). 42 of the 50 lay in four satellite bands. There the
off-star rule closed 4 of 68 planted sky signals, against 3 of 855 before.
It had made two wrong readings: it counted an off-star measurement that sat
beside a stronger line of another drift, and it let the line followed from
scan to scan end on a line of another drift. Both are fixed in
`coldcase/triage.py`. `tools/d1_replay.py` replays the rule on every stored
test signal with no download: wrong closures go from 7 to 3 of 975, leaks
caught from 331 to 326 of 484. A second draw of 50 that the fix had not
seen: the old rule closes 5 of 71 planted sky signals, the fixed rule 1.
(These counts take once each test signal that two cases of one download
shared; they first said 70, 985, 485 and 73.)
Applied to the queue, four hits were opened again (q00438, q00449, q00576,
q00688) and one moved from local to burst. Of the 100, 76 closed and 24 are
open. Two of the open ones are 1.5 above their controls in all three on-star
scans and in no off-star scan, and so meet the definition of a candidate
(s3p021, HIP69357 at 1527.877 MHz; s3q049, HIP71395 at 1575.025 MHz).
Both are in satellite bands, which is context and closes nothing. The
other-day and half-hour checks were run on them on 9 December: neither
star was observed again in the band, and toward other stars within half an
hour the line does not stand above its controls (HIP69357's scans hold a
track of S/N 65 to 219 there, under controls of 127 to 561). Both stay
open. A first count of 13 of
100 wrongly closed was itself wrong: in 30 of those 100 the search had found
a real line of the band in place of the planted one. The fresh test beside the
real cases was run again on 7 December with the fix: 38 of 1,395 sky-only
signals wrongly closed (2.7%) where it was 41 (2.9%), and 1,438 of 1,457
leaks caught where it was 1,439. These rates leave out the masked signals,
those under a stronger real line, and about half of those are closed (24 of
49 beside the slow cases, 23 of 45 beside the fast ones, 42 of 98 in the
fresh set). Counting every signal the search returned, masked or not, the
rules closed 35 of 377 (9.3%), 58 of 1,135 (5.1%) and 83 of 1,507 (5.5%).

The four reopened events then had the other-day, half-hour and satellite
checks (6 December, 0.3 GB) and were read by the two AI readers. None has
another observing day. The line was absent toward other stars in the same
half hour for two, one had no other star, and for one a single scan
matches, which is a flag. The satellite check flags one: a catalogued payload
(COSMOS 2202, whether it was working is not known) passed within 0.1 degree of the line of sight 31 seconds from
the peak of q00576, closer than at any other time that night. That is a
flag, not a closure. All 129 open events now have all three checks and a
reading.

**Wrong declinations in the file headers (8 December).** Three stars moved
on the site's sky map between two builds. The cause was in the data: a file
header holds the declination as one number, `ddmmss.s`, and in most Green
Bank files of 2016 and 2017 a negative declination was packed with the sign
on the degrees only. -12d32m41s became -120000 + 3241, which reads back as
-12.13 degrees. The error is up to 2 degrees; the beam is 6 to 9 arcminutes.
Compared with SIMBAD, 1,354 of the 1,569 on-star scans of stars south of the
equator (254 stars) hold the wrongly packed value, 12 hold the declination
with no sign, 203 are right, and all 4,404 scans north of the equator are
right. The wrong value is an exact function of the right one, so whatever
wrote it held the right position, and we take the telescope to have pointed
correctly; the public data do not let us test that.

It is an error of ours too. The pipeline took every pointing from the
header, and we had already met and undone the same packing in the Parkes
files without checking Green Bank. The stored pointing was wrong for 195 of
the 771 hits (38 of the 129 open events), 24 of the 34 follow-up events and
five of the six signals of Painter et al. No closure used it: the 147
closed hits among them were closed by D1, D2 or D4 or not reproduced.
`coldcase/positions.py` now compares each header with a catalogue
(`coldcase/star_positions.csv`, 5,115 stars from SIMBAD) and uses the
catalogue where the header holds the wrongly packed value. What had used
the pointing was done again:

- **Satellites.** Redone for 44 events. Two flags fell (q00565, q00622: the
  passes were 0.12 and 0.21 degrees from lines of sight that were 0.23 and
  0.62 degrees off) and two appeared (q00243, q00624). Seven of the 129
  open events are flagged, as before.
- **Other days.** For four open events the Earth-shifted frequency had been
  predicted wrong by more than the 300 Hz searched, up to 1.4 kHz, on nine
  days. Measured again (2.4 GB): absent on all nine.
- **Same half hour.** 218 of 589 angles to other stars changed by more than
  0.05 degrees; no scan crossed the one-degree limit
  (`tools/dec_fix_check.py`).
- **Geostationary belt.** The follow-up stars' median angle is 7.4 degrees
  where it was 7.3; 19 of 22 are still within 13 degrees.

No outcome changed.

### AI readers

**A lesson about AI readers.** With a prompt that asked "what is this signal
most likely?", two AI readers called 12 of 21 injected sky-only signals
interference, arguing from the band and the surroundings. After the rule
became "close only on direct evidence", they kept 20 of 21. The open-or-closed
decision now belongs to code, and the readers only rank.

**A cheaper ranker that did not pay off.** A small typed-judgment model,
[Jev](https://docs.typesafe.ai/), answered six fixed questions about each
open case, as a possible replacement for the readers. The test was how often
it ranks an injected sky-only signal above a real open event (1.00 is
perfect, 0.50 is chance). On the 399 injected signals and 27 real events it
answered, Jev scored 0.80, the score computed by code 0.84, and the two
combined 0.86. On the 20 injections and 18 real events that the readers also
saw, the readers scored 0.99 and Jev 0.84. That reader figure comes from the
cases their instructions were tuned on, so it flatters them. Jev was removed:
it cost tokens and added 0.02 to a score that is free.

It was tried once more on 22 November, for a narrower job: naming the shape
a case's plot shows (a steady tone, a brief burst, a busy panel, a line that
wanders from scan to scan, or nothing distinct), to sort the open list for
review. It was to be kept only if it named each shape right 80% of the time
on 166 cases whose shape is known. On the full plots it did not (5% to 62%
right per shape). On plots zoomed around the predicted track, where a
narrow line is several pixels wide, it named steady tones right 60% of the
time, wandering lines 77% and empty panels 85%, but bursts 0% and busy
panels 5%, calling nearly all of them empty. It was dropped again. The two
runs used about 1.2 million tokens.

<p align="center">
  <img src="img/dashboard.jpg" width="720" alt="The runner's dashboard: queue progress, budget, the cases of the last run as tiles, the latest plot, and the queue laid out along the spectrum.">
</p>

## What the data looks like

Each plot shows frequency across and time down, one panel per scan.

| Voyager 1: one scan, the carrier drifting as the Earth turns                                   | A published signal of interest: clear on the star, and measurable off it                                      |
| ---------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------- |
| <img src="img/voyager1.png" width="380" alt="Voyager 1 carrier drifting across one scan"> | <img src="img/mlc3.png" width="380" alt="Six scans of a candidate, visible in the three on-star panels"> |

## Try it

Needs Python 3.12+, [uv](https://docs.astral.sh/uv/), and about 7 GB of disk.

```bash
uv sync

# 1. The survey's hit tables (2.7 GB, Zenodo record 7600403)
mkdir -p data/zenodo_7600403
curl -L -o data/zenodo_7600403/sband2019.tar.gz \
  "https://zenodo.org/records/7600403/files/sband2019.tar.gz?download=1"

# 2. Load them, find cadences, count near-misses
uv run python -I tools/load_hits.py data/zenodo_7600403/sband2019.tar.gz data/derived/hits
uv run python -I tools/strata.py data/derived/hits data/derived/work
uv run python -I tools/funnel.py data/derived/work/tracks_nonrfi_drifting.parquet

# 3. Investigate a known case and let code decide
uv run python -I -m coldcase.investigate cases/known/voyager1.json
uv run python -I -m coldcase.triage voyager1

# 4. Work the queue
uv run python -I -m coldcase.runner build-queue
uv run python -I -m coldcase.runner run --now --max-groups 1

# 5. Watch it
uv run python -I -m coldcase.serve      # http://localhost:8790

# 6. Look for an open event on the star's other observing days
uv run python -I -m coldcase.repeat CASE_ID

# 7. Look for harmonics of one clock among the open events, and for combs
#    whose lines came from different downloads (dry runs)
uv run python -I -m coldcase.harmonics
uv run python -I -m coldcase.combs
uv run python -I -m coldcase.spurs

# 8. Check which way the hit tables' drift rates point, and measure every
#    stored case again from cached data (stage, then report, then apply)
uv run python -I tools/drift_sign.py
uv run python -I -m coldcase.remeasure stage
uv run python -I -m coldcase.remeasure report

#    Test the seed search at empty places and on injected fast tones
uv run python -I tools/fast_drift_check.py --every 4

#    Add a newer measurement to stored cases from cached data, then see what
#    today's rules make of them (dry runs)
uv run python -I -m coldcase.backfill
uv run python -I -m coldcase.runner recheck

#    Measure how much each open event's line bends within a scan, and test
#    the flag on sky-like tones beside the fast cases (cached data only)
uv run python -I -m coldcase.curvature open
uv run python -I tools/curvature_controls.py

# 9. Review every open event on one page (also linked from the dashboard)
uv run python -I -m coldcase.dossier    # writes report/dossier.html

# 10. Look for an open event's line toward other stars in the same half hour
uv run python -I -m coldcase.session CASE_ID

# 11. Compare an open event with satellite orbits. Needs the yearly element
#     files from Space-Track (free account) and CelesTrak's satcat.csv in
#     data/satellites/
uv run python -I -m coldcase.satellites index
uv run python -I -m coldcase.satellites CASE_ID

# 12. Look for an open event's companions elsewhere in the band: leads from
#     the hit tables, then the raw data, then each companion as a case
uv run python -I -m coldcase.companions leads
uv run python -I -m coldcase.companions measure CASE_ID
uv run python -I -m coldcase.companions members CASE_ID

# 13. Run the unit tests (synthetic data, no network)
uv run pytest -q
```

The AI steps are optional. Copy `.env.example` to `.env` and add an Anthropic
key for the readers; without it the pipeline still gathers evidence and
decides open or closed. Spending limits are in
`runner.toml`. On macOS, `runner/install.sh runner` installs the idle-time
trigger.

## Layout

| Path                                               | What it holds                                                       |
| -------------------------------------------------- | ------------------------------------------------------------------- |
| `coldcase/remote.py`                               | Partial reads of Breakthrough Listen HDF5 and filterbank files      |
| `coldcase/positions.py`                            | Catalogue positions; corrects the declination of the file headers   |
| `coldcase/dedoppler.py`                            | Drift search and forced measurement along a track                   |
| `coldcase/investigate.py`                          | Evidence bundle and plot for one case                               |
| `coldcase/checks.py`                               | Lookalikes, clock harmonics, band use, sky geometry, expected drift |
| `coldcase/triage.py`                               | The direct-evidence rules                                           |
| `coldcase/repeat.py`                               | The repeat check on a star's other observing days                   |
| `coldcase/harmonics.py`                            | The clock-harmonic rule across open events                          |
| `coldcase/combs.py`                                | The comb test for lines of one scan in different downloads          |
| `coldcase/spurs.py`                                | A weak line on a comb of much stronger catalogued lines             |
| `coldcase/companions.py`                           | Lines elsewhere in the band that rise and fall with an open event   |
| `tests/`                                           | Unit tests on synthetic data                                        |
| `coldcase/session.py`                              | The same line toward other stars within half an hour                |
| `coldcase/satellites.py`                           | Catalogued satellites near the line of sight at the signal's peak   |
| `coldcase/backfill.py`                             | Adds a newer measurement to stored evidence from cached cutouts     |
| `coldcase/remeasure.py`                            | Measures every stored case again from cached cutouts and applies it |
| `coldcase/controls.py`                             | Hidden synthetic signals for every batch                            |
| `coldcase/readers.py`, `agents/`                   | The two AI readers and their instructions                           |
| `coldcase/rank.py`                                 | The rank score for open events                                      |
| `coldcase/runner.py`, `runner/`                    | Unattended runner, limits, macOS triggers                           |
| `coldcase/dashboard.py`, `liveview.py`, `serve.py` | The dashboard                                                       |
| `coldcase/dossier.py`                              | Every open event on one page, for a person to review                |
| `tools/`                                           | One-off scripts: load hit tables, find cadences, build test sets    |
| `cases/known/`                                     | Case definitions for the known answers                              |

## Limits

- A signal seen in one observation can never be confirmed from that data
  alone. "Open" means "not explained by the checks here", nothing more.
- The repeat check applies to few events: most stars were observed on one day
  per receiver band. Not seeing a signal again proves little, since a
  transmitter on an orbiting planet would be shifted by an unknown amount.
- The off-star test looks on the track predicted from the on-star scan and
  for a line of the same drift within 300 Hz of it. A local line whose drift
  changes between scans escapes it, and so does a fast drifter (several Hz/s),
  whose place a few minutes later cannot be predicted that well. In a crowded
  band one nearby line is not enough, and the event stays open.
- Where the comparison windows hold lines of their own, the off-star test
  goes by how close the off-star line sits to the predicted frequency. That
  assumes unrelated lines are spread evenly over those windows. Four of the
  eight events it closed rest on one off-star scan, two of them at a chance
  above 3%.
- The satellite check on 68 of the 129 open events was run only on
  8 December; until then this page and the paper said all had it.
- Until 8 December every pointing came from the file header, which is wrong
  by up to 2 degrees for most stars south of the equator. Off-target
  pointings named `..._OFF` are not in the catalogue and keep the header's
  value, as do ten scans that differ from the catalogue in another way.
- The hidden test signals of the queue drift by 0.5 Hz/s at most, and more
  than half of the open events drift faster. A separate test
  (`tools/fast_drift_rules.py`) put 2,316 test signals of 0.5 to 3.9 Hz/s
  beside the real fast cases, with their strength along the track held, and
  ran the first-pass rules on them: of 1,087 sky-only signals found, 33 were
  wrongly closed (3.0%, against 0.4% for the slow ones at random places),
  26 as seen off the star and 7 as bursts; 1,114 of 1,126 leaks were caught.
  A real fast signal is weaker along its track than these, so real leaks
  are caught less often than that. The same test beside the 190 slow cases
  (`--max-drift 0.5`) wrongly closed 10 of 314 sky-only signals (3.2%) and
  caught 316 of 329 leaks. So the higher rate comes from where the signals
  sit, beside real cases, not from their drift: about 3% is the rate that
  applies to the queue.
- After the second review the rules were frozen and a fresh set of test
  signals was made beside every case (`--fresh`: new places 3 and 3.5 kHz
  from the case, new random draws). 41 of 1,395 sky-only signals were
  wrongly closed (2.9%; 6 of 309 slow, 35 of 1,086 fast) and 1,439 of 1,457
  leaks were caught. Run again on 7 December with the off-star rule fixed:
  38 of 1,395 (2.7%; 6 slow, 32 fast) and 1,438 of 1,457 leaks. That is the
  out-of-sample rate.
- Rule D9 was tested on 760 pretend events at random frequencies in the
  cached spectra of the 19 probed events (`tools/d9_null.py`, run again on
  8 December with the factor of 32): 27 (3.6%) had a corrected chance below
  0.05 before the factor, and one was closed (0.13%, at most 0.6%; the
  factor allows 0.16% for each event; counted by event, 1 of 19). The chance
  is a rank among windows of the same spectra, so this checks the code and
  the size of the test, not whether a search's event is like any other
  frequency. It fell on an unrelated line that
  stands out in 54 scans of other stars, 70 kHz from xp01. The first run,
  on the 11 events probed then, closed none of 440. Rules D5 and D7 were tested on 26 open events moved to four pretend
  frequencies each (`tools/d57_test.py`): with nothing added, D5 closed none
  of 52 and D7 none of 92. With an S/N 30 tone added at the pretend
  frequency, D5 closed 24 of 32 (one other day) and D7 78 of 92 (two
  other-star scans). The misses are tones back on one day or one scan
  only, and four beside a very strong line. At places where nothing is catalogued
  the seed search still returns a seed 14% of the time, mostly from bursts.
- Some open events cannot be told from their surroundings: in every on-star
  scan a few of the comparison windows hold a line as strong. They are
  flagged in the dossier, not closed: the same test marked injected
  sky-only tones in crowded fields as often as real events (3 of 914 at the
  level that marked 7 events), so it does not tell interference from a
  signal. How distinct a line is does count a little in the rank:
  added as a feature, it raised how often an injected sky-only signal ranks
  above a real event from 0.815 to 0.823.
- A line whose drift wanders from scan to scan can be plainly present off
  the star and stay open, because the off-star test follows a straight
  track. At least five open events are like that (q00708 is the clearest).
- The wide search for lines of the same drift near each case was made at the
  catalogue's sign and has not been redone; it only feeds the ranking.
- The flash test leaves out one time sample. A signal that is on for two or
  three samples and off for the rest is not caught by it.
- The clock rule tries whole numbers of MHz from 4 to 50 and needs two lines
  in one scan. Four single lines near a multiple of the same clock were
  flagged and stayed open; the session check later closed two of them.
- The comb test across downloads needs a comb that is already closed, or four
  open lines in one scan. A closed comb's grid comes from a few lines, so a
  tooth far from them can fall outside the 120 Hz allowed and be missed.
- The session check needs another star observed within 30 minutes: 13 of the
  60 open events had none. Since 25 November it needs two matching scans;
  the four closures that rested on one were opened again.
- The satellite check knows catalogued payloads only, from orbits published
  up to 7 days from the observation. It cannot tell a working satellite from
  a dead one, and it cannot see one picked up far from the beam by the
  telescope's sidelobes.
- The table of radio band uses was written from memory and is not verified.
- Thresholds were chosen on about ninety labelled test cases. The running
  controls are the real test of them: the rules closed 5 of 918 recovered
  sky-only signals that should have stayed open, and missed 129 of 469 weak
  leaks. The two-star threshold of the other-star rule was chosen on those
  same controls.
- The unit tests (`tests/`) cover the drift sign, the seed search and the
  rules' arithmetic on synthetic data; the pipeline as a whole is tested only
  by the hidden test signals.

## Data and credit

- Breakthrough Listen open data: [Lebofsky et al. 2019](https://arxiv.org/abs/1906.07391).
- Hit tables for the 1,327-star survey: [Price et al. 2020](https://zenodo.org/records/7600403), produced with [turboSETI](https://github.com/UCBerkeleySETI/turbo_seti).
- BLC1 verification framework: [Sheikh et al. 2021](https://www.nature.com/articles/s41550-021-01508-8).
- Deep-learning search and its eight signals: [Ma et al. 2023](https://www.nature.com/articles/s41550-022-01872-z).
- The idea of donating idle time: [SETI@home](https://setiathome.berkeley.edu/).
- Star positions: the [SIMBAD](https://simbad.cds.unistra.fr/simbad/) database, CDS, Strasbourg ([Wenger et al. 2000](https://doi.org/10.1051/aas:2000332)).

Built with [Claude Code](https://claude.com/claude-code). This project is not
affiliated with Breakthrough Listen, the SETI Institute or UC Berkeley.

## License

MIT. See [LICENSE](../LICENSE).
