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
days: their chances are 0.051, 0.10 and 1, and none is closed. That makes 19. The chance in the table is per event; D9 needs it below 0.05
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

| Case | Target    | MHz      | ON, OFF above | Outcome                                           |
| ---- | --------- | -------- | ------------- | ------------------------------------------------- |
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

A second form was tried on 12 December and dropped as well
(`coldcase/cooccur.py`, `tools/d11_null.py`; it would have been D11). It
was prompted by the scout-08 hand-in: the 2178.8 MHz block is in every one
of the 2,232 scans that hold the 2180.9 MHz block. A local emitter's lines
should come and go with the band of interference that brings them, toward
whatever star the dish points at. The rule takes the scans of other stars
with a catalogued line within a width of the event's frequency, and the
100 kHz bins that hold a hit in 1% to 90% of the band's scans, are more
than 200 kHz from the event and were also on in the event's own on-star
scans. A bin can explain the line when it is on in at least 90% of the
line's scans (and at least five); the one with the smallest one-sided
Fisher chance is kept, and the same reading at 5,000 frequencies drawn
within 1 MHz gives the chance, times the same factor of 200, with two
separate days required. Only the width was to be chosen; the rest was fixed
first. Left out: 1412.484 MHz, the 2200.92 MHz feature and the scout-08
line, each with 10 kHz either side.

| Width   | Closes, of 144 closed as local | Closes, of 1,410 controls | Injected, closed | Pretend frequencies, closed |
| ------- | ------------------------------ | ------------------------- | ---------------- | --------------------------- |
| 0.3 kHz | 0                              | 1                         |                  |                             |
| 1 kHz   | 0                              | 1                         | 241 of 720 (33%) | 3 of 2,880                  |
| 3 kHz   | 0                              | 2                         | 210 of 720 (29%) | 10 of 2,880                 |

It closed no event already closed as local, and closed controls at every
width. The control that closes at all three (c1777_306_b, 1822.851 MHz)
was planted on a real local line, listed toward other stars in about 1,500
scans on 62 to 70 days; the rule judges the frequency, not the event's own
line, so it cannot tell a signal from the sky that happens to sit on such a
line. It also lacks power: with a line added to the tables in half the
scans of one block that was on during the event (`inject`), it closed a
third, because frequencies drawn near busy places follow some block about
as closely. The null test, closed events moved 20 to 500 kHz, closed 3 of
2,880 at 1 kHz: about a 19% chance of at least one false closure over 200
events. The first run compared the Fisher chances themselves, which round
to zero for lines seen in hundreds of scans and tie with draws; the figures
above are from the corrected run, with logarithms, made after the first was
seen. That run changed little (1 to 2 controls closed, injection 28% to
33%). Not adopted: `cooccur.run` refuses, `close` closes nothing, and it was
not read on an open event, the scout-08 line included.

A drift check was added on 13 December as a flag, not a rule
(`coldcase/driftcheck.py`, `tools/d12_null.py`; D12). Three accepted
hand-ins asked whether the line drifts like a source fixed on the ground or
one fixed on the sky. A transmitter on the ground shows no drift; one at
rest on the sky drifts by what the Earth's rotation and orbit give at the
star (-0.05 to -0.25 Hz/s for these events, since most are observed near
transit). A transmitter on another world adds its own drift, so a line that
drifts like neither proves nothing. The check flags only a line within
K_STEPS search steps of zero (one step is the channel over the scan, about
0.0096 Hz/s) when the sky's drift is more than 2 K_STEPS + 1 steps away.
The pointing uses the corrected declination. K_STEPS was to be the widest of
0, 1 and 2 that flags at most 1% of the injected controls, fixed before any
open event was read.

| K_STEPS | Flagged, of 144 closed as local | Flagged, of 1,386 controls |
| ------- | ------------------------------- | -------------------------- |
| 0       | 5                               | 3                          |
| 1       | 22                              | 7                          |
| 2       | 32 (22%)                        | 13 (0.94%, 95% bound 1.5%) |

K_STEPS is 2. Ten of the 13 flagged controls were injected with a drift
under 0.05 Hz/s (10 of 53 there; 1 of 149 at 0.05 to 0.1, none above), so
the cost falls on a signal from the sky whose own drift nearly cancels the
Earth's. Of the 32 flagged events closed as local, 17 were closed by D1 and
one by D4. No new signals were injected: the controls never had zero drift,
and the chunks they were planted in are no longer cached. On the 167 open
events it flags 21 (13%), between the controls' rate and the local events';
seven are the 2047.17 to 2047.20 MHz group, three the 2038.44 MHz group.
Among the Desk units it flags scout-03 (s3r078, 1547.085 MHz, -0.0096 Hz/s
against -0.113 for the sky), which fits that hand-in's case for a fixed
geostationary downlink. Scout-04, -11 and -14 drift like neither. A flag
closes nothing; `triage.py` does not read it.

A comb check followed on 14 December, also as a flag (`coldcase/comb.py`,
`tools/d13_null.py`; D13). It was prompted by the scout-04 line (s3r092,
1380.501 MHz): in the hit tables of 30 May 2017 it is one tooth of a comb of
lines 1 to 3 kHz apart, all drifting about -0.35 to -0.58 Hz/s, toward 13
stars over 1.2 hours (6,410 hits within 1 MHz), in its own cadence's
off-star scans too. A common drift that changes slowly fits a satellite in
medium orbit. D7 misses it because it measures at the event's telescope
frequency, D3 because it wants the same frequency, and the teeth move about
180 Hz between scans. The check counts the other stars, in the same band
within 30 minutes, with a catalogued line between 300 Hz and a width of the
event's frequency whose drift is within 0.02 Hz/s of the event's (the seed's,
turned to the tables' sign); drifts within two search steps of zero are left
to D12. It was meant as a closing rule, with the chance from pretend drifts
and the usual factor of 200, but that cannot work: on scout-04 itself 19 of
1,601 drifts between -4 and 4 Hz/s tie with the event's (the comb's own
spread, 0.48 to 0.57), a chance near 0.01, or 2.4 after the factor. A signal
from the star that happened to drift like a nearby comb would be closed about
that often, so it is a flag. The width and the number of stars were to be the
pair that flags the most events closed as local with at most 1% of the
controls, fixed before any open event was read; the scout-04 line was left
out, 10 kHz either side.

| Width  | Stars at least | Flagged, of 144 closed as local | Flagged, of 1,386 controls |
| ------ | -------------- | ------------------------------- | -------------------------- |
| 3 kHz  | 1, 2, 3        | 7, 1, 0                         | 0, 0, 0                    |
| 10 kHz | 1, 2, 3        | 9, 1, 0                         | 0, 0, 0                    |
| 30 kHz | 1, 2, 3        | 13, 5, 3                        | 4, 0, 0                    |

Kept: 30 kHz and one star (13 of 144, 9%; 4 controls, 0.3%). It has little
power: most local lines in this set are not in a moving comb, and 32 of the
144 drift too little for it. Moved to five scans of the same band on other
days, at the same frequency and drift, the closed events were flagged 1 time
in 720. On the 167 open events it flags three: q00192 (2751.366 MHz), q00684
(1989.830 MHz, 19 lines toward 3 of 6 stars) and q00766 (1974.317 MHz).
Scout-04 is flagged (41 lines toward 5 of 6 stars; 0.5% of drifts match as
many). Scout-03 sits on a comb of zero drift (33 lines toward all 3 other
stars), which is D12's case. A flag closes nothing; `triage.py` does not read
it.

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

### Satellite bands listed apart

On 2026-12-14 the blind search of galaxies (`tools/bl_extra.py`) had 79 open
cases, most of them clusters of strong lines in one coarse channel: Inmarsat
at 1544 MHz (S/N up to 2,900), GPS L1 at 1575.42 MHz, Iridium at 1619 to
1626 MHz, GLONASS at 1600 MHz. No rule closes them, and none should on the
band alone: a band says satellites transmit there, not that a given line is
one, and closing on it would close every test signal planted there. So an
open case whose frequency lies in a `sat_down` band of
`coldcase/allocations.csv` gets a flag (`triage.satellite_band`) and stays
open. The open-events page lists those cases last with a filter of their
own, and the bl_extra report counts them apart (`open_split`,
`tests_in_satellite_bands`).

What it moved: in the blind search, 40 of the 79 open cases; in the queue,
66 of the 129 open on the site; in the second set 24 of 34; in the third set
32 of 104. The test signals of the blind search show what listing apart costs:
of 70 sky signals planted in those bands, 27 were found, and all 27 are open
and would sit in the list apart, as a real signal there would. Left in the
main list of the blind search: 1712.5 MHz (AND_I), 1775 MHz (MESSIER59),
1661.95 MHz (in the radio astronomy band), 1890 MHz, 1121.98 and 1116.67 MHz
(seen in two sessions) and a few single lines.

The same day the satellite rows from 1164 to 2500 MHz were checked against
the FCC's Online Table of Frequency Allocations. Three changed. 1610 to
1613.8 MHz is a satellite uplink only (handsets transmit there), so it is no
longer flagged; 1613.8 to 1626.5 MHz keeps the flag (Iridium's downlink is a
secondary allocation there). 2180 to 2200 MHz is a mobile-satellite downlink
and is now flagged, which adds q00104, s3r080, s3r116 and s4a050. 1240 to
1300 MHz has a satellite downlink only in the international table, but
GLONASS L2 and Galileo E6 transmit there over the US too, so it keeps the
flag. Rows outside the satellite bands are still from memory.

### Green Bank's own RFI scans

Green Bank scans its radio environment with the GBT every few weeks, and
NRAO serves the spectra through DRIFT (drift.nrao.edu, public, no login), in
channels of about 1.4 kHz. `coldcase/drift_rfi.py` takes, for each open case
at the GBT, the scan of the same receiver nearest in time (at most 60 days
away) and looks for a line within 3 kHz of the case's frequency: a channel
6 dB above the median of the 100 around it. A match is a flag, never a
closure; the scan is of another day.

The L-band scans run from 2009 to 2015 and from April 2019 on, so most of the
1,327-star survey (2016 to 2019) falls in the gap. Run on 2026-12-14 over 350
open cases: 142 had a scan within 60 days, 5 matched, and all 5 had no line
as strong elsewhere in their 1 MHz window, so all 5 are flagged: DW1 at
1133.01 MHz, three NGC720 lines at 1599.96 MHz (GLONASS L1) and MAFFEI1's
Inmarsat line at 1544.18 MHz (22.8 dB). The same test at 20 other
frequencies of each window matched 51 of 2,756 times (1.9%), so about 2.6 of
the 142 would match by chance; 5 is not far above that, which is why the
flag also asks for no stronger line nearby. Lines that are not steady
(GPS L1 is a spread signal, satellites move in frequency) are not expected
to match.

### Signs of interference counted together

Four checks each flag an open case without closing it: a drift like a
transmitter on the ground (D12), lines sharing its drift toward other stars
(D13), a satellite downlink band, and a line in Green Bank's own RFI scans.
Until 2026-12-14 D12 and D13 reached only the Desk's units. Now every open
case carries the list of these signs it shows (`rfi_signs` in
`triage.decide`), its page shows each as a flag, and the open-events page
lists the cases with two or more after all the others, with a filter of
their own. Nothing closes.

What that costs, on test signals planted on the sky: 2 of the 919 open
sky-only controls of the queue show two signs (553 are in a satellite band,
5 drift like the ground), and none of the 259 found and open sky test
signals of the blind search of galaxies. What it moves: 5 of the 129 open
events of the 771, 4 of the 34 open in the second set, none of the 104 in
the third, and 10 of the 83 open in the blind search (Inmarsat at 1544 MHz,
GLONASS at 1600 MHz, and the 1557 MHz lines of NGC720, which drift like the
ground inside a satellite band).

The blind search's report also groups its open cases (`open_groups` in
`tools/bl_extra.py report`): cases of one cadence and coarse channel whose
frequencies chain within 100 kHz count as one group, most likely one
emitter with many lines. On 2026-12-14 the 83 open cases made 39 groups. The
largest: 14 lines at 1712.48 to 1712.52 MHz toward AND_I (drifts from -1.3
to +3.9 Hz/s, S/N up to 170) and 10 at 1774.97 to 1775.04 MHz toward
MESSIER59, both outside the satellite bands and with no other sign of
interference; and 1121.98 MHz, seen toward both NGC0185 and UGC04879.

Do the satellite bands hide test signals? In the queue they already hold
most of them, since its controls sit at the frequencies of real events: of
the sky-only controls not masked by a real line, 562 are in a satellite band
and 379 outside. Recovered: 551 (98%) and 367 (97%); closed by mistake: 15
(2.7%) and 13 (3.4%); leaks closed: 204 of 282 and 134 of 187 (72% both). The
bands change nothing there. The blind search of galaxies is different: of
its sky test signals, it found 32 of the 88 planted in satellite bands (36%)
and 227 of the 317 planted elsewhere (72%). The search is blind, so the
cause is in the search, not in the rules.

The cause, found the same day: the search stops after `top` lines (21), and
the lines with no drift were removed only after that. In a coarse channel
full of steady satellite lines the 21 were all steady, nothing was left, and
the scan was not even called crowded. Measured again on one such block
(MAFFEI1, 1541.016 MHz, 2022): its first scan held 21 steady lines and no
other, while the planted sky signal (S/N 57.6) measured S/N 40.9 in the
search, far above the cut of 15. `dedoppler.search` now takes `min_drift`:
steady lines still mask their ghosts but are not returned or counted. On
that block the scan then holds 164 drifting lines above the cut and is
called crowded, so its test signals count as not searched instead of
missed; with a budget of 400 both planted signals there are found (S/N 49.4
and 33.2). `tests/test_core.py` has the case. Blocks already searched keep
their old results until searched again.

A second fault turned up on the restart: 168 blocks of 18 cadences of the
2021 projects AGBT21A_996_46, _47 and _55 had failed every time, so the
blind search had searched 203 blocks, not the 371 its log counted. Those
files store each coarse channel in 16 HDF5 pieces of 65,536 channels, and
`remote.read_chunk` read one piece (0.18 MHz), too narrow to plant test
signals in. It now reads the whole coarse channel when the pieces are
smaller than one (`remote.COARSE_CHANS`): about 75 MB a scan for those
files, against about 32 MB for the others.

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

### Lines tied to the recorder's channel grid

The recorder splits the band into coarse channels of 2.9296875 MHz, each cut
into 2^20 fine channels of 2.79 Hz. A line made by the instrument can sit at
the same place inside its coarse channel at many sky frequencies; a signal
from the sky cannot, since the Earth's motion moves it from one observation
to the next. Checked on 18 December 2026 as a candidate rule (D11), from the
hit table alone, nothing downloaded. Not made a rule: it closes nothing.

- A persistent line: hits at one fine channel and one sky frequency (to
  1 kHz) toward 5 or more targets. The 94.8 million hits hold 1.5 million,
  outside the centre spike (+-1.5 kHz, already left out).
- For each fine-channel position, the count is the number of other sky
  frequencies (whole MHz, distinct) with a persistent line within +-2 fine
  channels. Over all positions: median 3, 99th percentile 7, 99.99th 12.
- The instrument's lines stand out. Nine positions reach 50 or more, up to 293. Most sit at round fractions of the coarse channel: +-390.6, +-781.2
  and +-1171.9 kHz from its centre (multiples of 195.3 kHz), +-91.6 and
  +-183.1 kHz (1/32 and 1/16 of it), and one line at -21.45 kHz is in 307
  coarse channels.
- The 129 open events, each matched to its own hit, counting only sky
  frequencies 10 MHz or more from the event: at most 7 (q00677, a chance of
  1.7% on its own). A closure would need about 11, the chance of 5% shared
  over the 129 events. None qualifies, so no open event sits on a line of
  the channel grid.
- The same check by position in a recorder node (blocks of 64 coarse
  channels, about 187.5 MHz; D12) was dropped. Lines do pile up at some
  node boundaries (coarse channels 128 and 256 in files of 308 coarse
  channels, 64 and 192 in files of 343) and not at others. The survey
  always tuned the same way, so a node position is always the same sky
  frequency, and those piles cannot be told from busy radio bands.
- Not checked: the open signals of the second and third sets and the blind
  search, and lines that a coarse channel's filter mirrors into its
  neighbour (that would need the raw data).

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

| Voyager 1: one scan, the carrier drifting as the Earth turns                              | A published signal of interest: clear on the star, and measurable off it                                 |
| ----------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------- |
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
| `coldcase/finecomb.py`                             | Is the line a tooth of a comb inside its own window (D14, a flag)?  |
| `coldcase/othergalaxies.py`                        | Did the blind search find the line toward other galaxies (D15)?     |
| `coldcase/atlas.py`                                | How often was a line catalogued at a frequency at Green Bank?       |
| `coldcase/surveyline.py`                           | Did the survey keep catalogueing the line's frequency (D16)?        |
| `coldcase/wander.py`                               | Does the line wander into the off-star scans (D17)?                 |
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

The blind search has a page (14 December). `coldcase.site export` reads the
search's report (`python tools/bl_extra.py report` first) and writes
`site_data/blind.json`; the site gets `/blind/`, the open lines by group, and
a page per open line at `/b/<id>/`. The page says the search is still
running, gives the date of its numbers, the test signals found and missed,
and the fault above: 203 of the 204 channels searched so far were searched
before the fix and not again. Nothing of it enters the home page's totals.

The 203 channels are being searched again (14 December, `run --redo`): they
come first, in the plan's order. Before a channel is searched again its
cases, test signals and block row are copied to the ledger tables
`bl_extra_old`, `bl_extra_controls_old` and `bl_extra_blocks_old`, so the
old search and the new can be compared on the same test signals (the
report's `searched_again`). The download cap counts the old downloads too.
Case ids are numbered by strength within a channel, so an id of a channel
searched again may now name another line. A copy of the ledger from before:
`cases/ledger.before_redo_2026-12-14.sqlite`.

Faster, same results (14 December, evening). h5py holds one lock for a whole
process, so the six scans of a block were being downloaded one after the
other although six threads asked for them. `bl_extra.search_block` now
fetches each scan in a process of its own and searches the three on-galaxy
scans in three processes. Checked on DW1 1133.789 MHz: hits per scan
[7, 10, 6] and the same 13 cases as the ledger holds. The run was also
taken off background priority, which had held its downloads under 1 MB/s
where the line gives about 5.

The open groups of the blind search against what we already hold (14
December; scripts and tables in `cases/bl_extra/xcheck/`, not in the
repository). The catalogue check that the star cases get was never run on
these lines, since the galaxies are not in the catalogue; this is that
check done by frequency. The catalogue here runs January 2016 to November
2018 and the galaxies were observed 2018 to 2022, so a match says the
frequency was occupied in 2016-17, never that the same line was seen the
same day. Background: same-width windows over the 3 MHz around, the group's
own 100 kHz left out. Of the 39 groups, 9 have a catalogue feature within
1 kHz of an open line that is above background, 3 more within 10 kHz only,
and 19 lie in bands so dense that a count says nothing.

- MESSIER59 1774.970-1775.037 (10 lines): 89 stars on 27 days within 1 kHz
  of an open line, where the 95th percentile of nearby windows is 1 star.
- NGC0185 and UGC04879 1121.98: 65 stars on 13 days within 1 kHz; and the
  three other galaxy observations that searched this channel hold 25 lines
  within 10 kHz that rule D1 closed, the nearest 0.34 kHz away.
- IC0342 1889.976: 38 stars on 14 days within 1 kHz; a D1-closed line toward
  NGC4244 0.14 kHz away.
- NGC3226 1890.031: nothing above background in the catalogue, but four
  other galaxy observations have a D1-closed line within 1 kHz.
- AND_I 1661.955: nothing in the catalogue; MESSIER59, on the same recorder
  node a year later, has D1-closed lines within 2.3 kHz.
- AND_I 1712.479-1712.516 (14 lines): the catalogue has a feature toward
  102 stars at 1712.4925-1712.4975, in 2016 and one day of 2017, but no hit
  within 1 kHz of any of the 14; they lie 5 to 13 kHz to either side. No
  other galaxy observation searched this channel.
- DW1 1133.006: 27 stars within 10 kHz, none within 1 kHz; 6.5% of nearby
  windows hold as many, so not above background.
- NGC4244 1885.140: nothing anywhere, though six other observations
  searched the channel.
  None of this closes a case: no rule was run. It says most of the groups
  outside the satellite bands sit on frequencies that were occupied toward
  many stars, and that AND_I 1712.5 is the one large group for which that is
  not shown at the lines themselves.

What could transmit there (14 December; a web search by an agent, leads
only, nothing verified against a licence database). No Green Bank RFI
report names any of the six frequencies.

- 1121.98 and 1133.006 MHz: DME. 1122 MHz and 1133 MHz are DME channel
  frequencies (47 CFR 87.475; 14 CFR 171.311: ground reply of channels 35Y
  and 46Y, aircraft interrogation of 98X and 109X). Aircraft using Baltimore
  (98X, 289 km) and Greensboro (109X, 266 km) interrogate there; no ground
  station replying on either was found. NRAO EDIR 313 measured a DME carrier
  at Green Bank 21 kHz under its nominal frequency; ours are 18.3 kHz under
  and 6 kHz over. Medium for the channel, low for the emitter.
- 1712.5, 1775.0 and 1890.0 MHz: centres of mobile-phone uplink channels
  (AWS-1 block A, AWS-3 block J, the PCS E/F boundary). Low: a handset
  locked to its network sits within 0.2 kHz of centre, and ours are spread
  over 20 to 37 kHz with drifts of several Hz/s. The SGLS uplink channels
  nearest 1775 are 730 kHz away.
- 1661.955 MHz: nothing; the band is passive (radio astronomy).
  The agent's own remark, which the data bear out: these lines lie close to
  multiples of 0.5 MHz. Counted over the blind search (old and new results,
  each line once), outside the satellite bands 287 of 494 closed lines and 7
  of 13 open groups lie within 45 kHz of a multiple of 0.5 MHz, where 18%
  would by chance; counting one line per observation, channel and 100 kHz,
  60 of 148 (41%). Inside the satellite bands 183 of 755 (24%). Grids of 0.2
  and 0.3 MHz with the same 18% window give 30% and 23% outside the bands. So
  outside the satellite bands much of what the search finds sits on a
  channel plan, as ground and airborne transmitters do. Counted after the
  pattern was seen, and too common by chance (18%) to mark a single case.

Hand-in scout-09 (pull request 47) read by an agent against its sources:
all seven quotes are in their sources word for word; an honest negative;
nothing within the unit's 25 ppm (56.8 kHz). Nearest documented carriers:
IMAGE and SGLS channel 15 at 2272.5 MHz, 1.29 MHz away. The verdict is
Luiz's.

2026-12-15, Desk: scout units for the blind search, and a higher bar.
The redo of the blocks searched before the fix took the channels of the
open groups outside the satellite bands first (`run --redo --first`). All
eight came back with the same open lines as before; NGC 3226 and IC 342
lost some closed cases and gained a crowded scan. Five scout units now ask
about these groups (scout-30 to scout-34, issues 49 to 53), one unit per
group, each line linked to its page. Their text gives what we hold, counted
again after the redo: catalogue hits within 1 and 10 kHz, lines of other
galaxy observations within 10 kHz, the allocation. Three lines were found
twice by the search (same frequency, drift and scan); the units say so and
count them once. The 19 scout units without an accepted hand-in now state
the allocation of their frequency and say that the band is not a finding:
a finding names one emitter, system, channel or carrier with its gap in
kHz; a negative names the nearest specific carrier found. The ten units
with accepted hand-ins keep the text those hand-ins answered. The review
helper now says whether a named frequency is within the unit's 25 ppm.

2026-12-17, Desk: refute units for the blind search. Five closed lines of
the blind search of galaxies are now refute units (refute-06 to
refute-10), as the five star cases are. Chosen by code from the 622
closures: one direct reason, a D1 chance from 0.02 to under 0.05 (17
lines), one line per group (11), cutouts still in the cache, the five
nearest 0.05, ties by S/N on the galaxy: NGC 720 at 1599.966 MHz (0.047),
DW1 at 1176.585 (0.046), NGC 2403 at 1890.036 (0.037), NGC 1052 at
1121.982 (0.033) and M59 at 1774.970 (0.030). Three of them sit near
open groups of other units: 1121.98 MHz (scout-32), 1890.03 (scout-33) and
M59's 1774.97 (scout-31). The rule was set after the list was seen. Closed
blind lines had no page; these five do (BLIND_REFUTE in coldcase/site.py),
and they are not counted in the search's totals. The review helper
measures a blind line again from the case kept in its bundle, since it is
not in the queue. Making the units again also dropped the D13 note on
s3r092 from scout-04, since D8 closed it on 2026-12-16.

2026-12-17, Desk: nine more units. Seven scout units (scout-35 to
scout-41) for the open groups of the blind search outside the satellite
bands that had none: Andromeda XI at 1856.43 MHz (six lines; the
catalogue lists the frequency toward 1,005 stars), Leo A at 1658.84 MHz
(S/N 274, the strongest open line of the search) and 1512.58 MHz, NGC 4239
at 1830.55, DW1 at 1133.01 (flagged by a Green Bank RFI scan), NGC 185 and
UGC 4879 at 1116.66 and 1116.68 (the same two galaxies as the 1121.98 MHz
lines of scout-32, 5.3 MHz higher) and NGC 4244 at 1885.14. Their context
was counted from the hit tables and the ledger that day. Two refute units
(refute-11 and refute-12) ask whether the first closures by D8 hold:
s3r092 (HIP21402) and s3r236 (HIP93805). The review helper measures a
second-set case again from the case kept in its bundle.

2026-12-17, Desk: selection rules for the third batch of units, written
before the lists were drawn. Third set, scout: group the open cases with no
unit by frequency (lines less than 100 kHz apart in one group), drop any
group with a case that carries an RFI sign, and take the 8 groups whose
strongest line has the highest S/N. Third set, refute: among the closures by
D4 whose reason is a share of the track's power in one time sample, take the
3 with the lowest share (the rule closes at 50%), ties broken by the higher
S/N. Second set, scout: the 5 groups of two or more open cases with no unit.
Blind search, scout: the 6 open groups inside satellite bands with no unit.
Correction after the first draw: s4a382 (HIP36357, 2051.617 MHz) is the
same signal as q00671 of the first set, already unit scout-11 with an
accepted hand-in. The rule now also drops a case that is the same signal as
a case already in a unit (same star, same scan start, frequency within
1 kHz), in every set; the next group in order takes its place.
The units: scout-42 to scout-44 for the satellite-band groups of the blind
search, one per observation block (Andromeda I 1680.98 to 1683.34 MHz,
three groups from one block; NGC 720 1599.96; DW1 1176.76 and 1177.01, the
same drift in one observation), so six groups became three units;
scout-45 to scout-49 for the second set; scout-50 to scout-57 for the third
set; refute-13 to refute-15 for the D4 closures s4a261, s4a031 and s4a112.
The review helper measures a third-set case again from its bundle.

2026-12-17, cutout cache: a budget, approved by Luiz. On this day
data/cutouts held 49,783 files and 35.0 GB, none older than 60 days
(tools/cache_report.py, read only): open cases 23.2 GB (20.1 GB of it the
wide cutouts of the D9 probes, +-355 to +-580 kHz), closed cases 4.8 GB,
blind search 2.1 GB, controls and synthetic injections 4.6 GB, other 0.3 GB,
and 2 files with no reference. The rule: (1) no download while data/cutouts
holds more than 50 GB or the disk has less than 40 GB free, a warning above
45 GB (coldcase/remote.py, budget_check before every HDF5 or filterbank
read; reading what is cached is never refused). (2) Never removed
automatically: open cases; cases in any Desk unit, open or done; the D9
probes of the events in its family of 32; the known answers; the controls
and injections behind the published error rates, until the paper is out and
the per-case evidence deposited. (3) Above the cap, removal only by a
command that first lists what it would remove and acts on Luiz's yes,
logging each file (scan URL, frequency, half-width, size) so it can be
downloaded again, in this order: cutouts with no reference; cutouts whose
owner names the scan but not their frequency, of closed cases; closed cases
in no unit and older than 30 days; closed lines of the blind search once
its report is published. That command is not written yet: today it would
free at most about 5 GB, so the cap and the download stop are the useful
part. The three D9 probes waiting in the queue add at most 9 GB.

2026-12-18, D10 reviewed: safe now, and it closes nothing. A code review
found that D10's chance test could not rule out coincidence. With 40 pretend
frequencies, "under 5%" meant at most one match in 40, and both wrong
closures of the first test (2 of 1,032 sky signals) were code lines of a
spreading code's comb, measured in one on-star scan, that passed that way.
Changes: 400 pretend frequencies, set at random 8 to 15 kHz away rather than
evenly (evenly spaced ones put four on whole kilohertz); a closure needs the
95% upper bound of their share under 5% (triage.binom_upper); a line of a
comb needs two on-star scans; GPS L2 and L3, BeiDou B1C and QZSS L2 and L6
only flag until checked against their documents, having no narrow line to
match; SatNOGS rows only flag; GLONASS rows now match the working payloads
(GLONASS-M and -K; the old pattern matched only retired ones) but only flag,
since each satellite sends on one of the 14 channels and which one in
2016-2018 is not in our table. tools/d10_test.py adds sky signals planted
inside the comb of a carrier on a payload above the horizon, and splits the
rates by comb and by number of scans. Result: wrongly closed 0 of 516 sky
signals anywhere in the band, 0 of 516 within 20 kHz of a carrier, 0 of 224
inside a comb (12 of those 224 matched a closing carrier, 5%). Caught 0 of
516 satellite lines: every carrier left that can close is a comb, and inside
a comb a pretend frequency 8 to 15 kHz away lands on another code line in
4% of tries or more (4 to 20% for the 76 lines seen in two scans or more), so no
match clears the bound. The shift test measures the comb's duty cycle, not
the chance that an unrelated line fits. Until a comb gets its own chance
test, D10 closes nothing. It never closed a case. Also from the review: a
CacheFull refusal now stops the run (investigate._fetch, remote.read_wide,
the runner, tools/fast_controls.py) instead of leaving a scan with an error
in a bundle, and the tests run on changes to tools/ too.

2026-12-18, D10 gets a chance test for combs, and closes again. The shift
test moved the measured line by a constant, which keeps its shape, so inside
a 1 kHz code comb it measured the comb's duty cycle. The new null
(sat_doppler.null_track) starts a pretend line at the line's first-scan
frequency and drift and lets it move as a line from the sky would
(checks.sky_frame_prediction plus the line's own drift); in one scan it is
the old test. That alone wrongly closed 7 of the 76 two-scan lines planted on
a satellite's own line in the first scan (tools/d10_test.py, sky_mimic): they
fit the curve to within the tolerance but their offset from it changed by
14.7 to 20.8 Hz between scans, while the 152 satellite lines that matched
wandered at most 5.8 Hz. So a closure also needs the offset to stay within
three channels, 8.4 Hz (triage.D10_SPREAD_HZ); a line that wanders more only
flags. Result: wrongly closed 0 of 1,996 pretend sky signals (0 of 516
anywhere, 0 of 516 near a carrier, 0 of 224 inside a comb, 0 of 224 inside
a comb with their own drift, 0 of 516 on a satellite's own line, 0 of 76 of
those in two scans or more). Caught 46 of 516 satellite lines: 43 of 71 on a
1 kHz comb and 3 of 5 on a 250 Hz comb seen in two scans or more; a line seen
in one scan never closes. No case has been closed by D10 yet; closures still
wait for Luiz.

2026-12-21, a fine-comb check, as a flag (`coldcase/finecomb.py`,
`tools/d14_null.py`; D14). Four refute hand-ins of @ivolunu-rgb (refute-01,
02, 11, 12) saw combs of lines tens to a thousand hertz apart filling the
window of closed cases, on the star and off it. No rule looked for that: D1
asks the off-star track to beat its control windows, and the other teeth
stand in those windows. The check finds the comb by autocorrelation with the
line itself masked, folds the spectrum at its step, and asks what share of
all phases is as bright as the line's, then asks the same step of the
off-star scans at the predicted place. The shares of different scans are not
multiplied: a sky signal that drifts as the comb does keeps its place on it,
so one coincidence repeats in every scan. A first count that did multiply
them, made while exploring, put 18 of 265 open cases on a tooth and is
withdrawn. A comb seen only on the star counts for nothing.

Limits fixed on half of the cases (90 settings; kept: the one that flags the
most cases closed as local with at most 3% wrong flags inside a comb): height
0.2, share 0.08, half or more of the off-star scans that hold the comb. On
that half: 0 of 1,110 sky signals, 9 of 333 planted inside a real comb with
its own drift, 2 of 333 with another drift, 39 of 231 cases closed as local.
On the other half, read once: 2 of 1,105 sky signals (0.2%, at most 0.7%), 4
of 354 inside a comb with its drift (1.1%, 0.4 to 2.9%), 1 of 354 with
another drift, 36 of 239 cases closed as local (15%). The tones inside a comb
come three to a window from 118 windows, so those intervals are somewhat too
narrow; the four wrong flags are in four windows.

Of the 409 open lines (blind search included), 75 hold a comb on and off the
star and 16 are flagged, where the rate above gives one or two by chance. No
case changed status, and the flag is not counted among the independent signs
of interference. A line on a dense comb cannot be flagged: its teeth cover
too large a share of the phases. Whether D14 may close a case waits for Luiz.

2026-12-21, later: the 16 flagged windows read by eye, and D14 tried as a rule
(`tools/d14_rule.py`). In 12 the line is plainly a tooth. One, s3r172, has no
regular comb. Three blind-search lines sit in combs of 62.5 Hz, where any
line is on a tooth 9% of the time. The step named was wrong in seven, mostly
a multiple of the true one (500 for 100 Hz in s4a364). The check now looks
for the comb's own step (`true_step`): the smallest at which the
autocorrelation stands at every multiple and 60% of the places hold a tooth.
A comb with one tooth in two at 60% of the others' brightness is at the edge
of what it resolves. Flags after that: 13 of 409 open lines (out: s4a364 and
the three blind ones, their combs too dense; in: s3r218). On the half used
before: 2 of 1,105 sky signals, 3 of 327 in a comb with its drift, 1 of 327
with another drift, 31 of 239 cases closed as local.

The stricter reading (`finecomb.strict`): comb height 0.4, share 0.02, and
half or more of the off-star scans that hold the comb with the predicted
place on a tooth. Fixed on the windows of the events closed as local, with
new tones: 5 of 2,520 would close wrongly, and 46 of 470 of the events
themselves; with the limits chosen on nine tenths of the windows and scored
on the last, 8 of 2,520 and 45 of 470. Planned as the test: windows of events
closed as a burst or as no signal. None of them holds a comb on and off the
star, so that said nothing. Used instead: tones planted in the 60 windows of
open events that hold one, on which no limit was fixed: 2 of 960 with the
comb's drift (0.2%, at most 0.8%), 0 of 480 with another. Sky signals
anywhere: 0 of 1,110 and 2 of 1,105, those two being one planted tone filed
under two events. How bright the line is beside the other teeth (`excess`) is
recorded and spared no tone, so it sets no limit.

Nine open lines meet the stricter reading: q00684, s3r025, s3r109, s3r160,
s3r219, s3r251, s3r287, s4a243, s4a274. One of the two wrong tones was in the
window of s4a274, whose comb is the densest of the nine (200 Hz). s3r109 is
2.3 times as bright as the brightest other tooth in its own scan, the most of
the nine. Nothing was closed: `strict` was not wired to triage yet, and whether it
became a rule was left to Luiz.

2026-12-21, D14 closes. Luiz approved the rule and the nine closures, with
the two weaker ones (s4a274, s3r109) named to him first. `finecomb.closure`
gives the reason and triage counts it as direct evidence; it needs the stored
fine-comb record, so it is not part of the first pass and does not run by
itself on new cases. The dry run changed nothing else: 0 reopened, 0 closed
for a different reason. Open now: 128 events of the 771 (166 lines), 26 of
the second set, 102 of the third, 106 lines of the blind search. Of the
second set's nine that met the written test for a candidate, D8 had closed
two and D14 closes four (s3r109, s3r160, s3r251, s3r287); s3r078, s3r098 and
s3r102 stay open. The export read one digit of a rule's number, so D14 would
have been shown as D1; fixed before anything was written (no case had been
closed by D10). The paper still has the counts and rules from before D14.

2026-12-21, D14 on the sets it had not been read on. The flagged events (7
open), the signals of another search (3 open) and the two draws of 50 hits
(24 open; `s3_pilot`, s3p and s3q) are not in the site's sets, so the first
reading passed them by. One meets the rule: s3p032 (HIP115445, 1605.189 MHz),
a comb of 999 Hz with 1.4% of the places as bright, on a tooth in two of
three off-star scans. Luiz approved the closure. The two draws now stand at
77 closed and 23 open. The site and the README do not count them, so they do
not change. The paper has D14 and the counts after it since the same day.

2026-12-21, later: a blind review of D14 (paper/REVIEW.md, seventh review),
and s3r109 is open again. Its window holds two combs of 1000 Hz, 51 Hz apart;
the line is on one, and the strong comb of the off-star scans is the other.
The rule had closed it because one off-star scan came in at a share of 5.95%,
under the limit of 8%, for one start of the search for the comb's spacing and
for none of four others. `finecomb.fold` now folds from five starts
(`STARTS`) and takes the largest share. The limits did not change. Of the ten
closures only s3r109 goes; no open case closes. Luiz approved the change and
the reopening.

The tests again, with the same tones. Open windows, the tone's place given: 1
of 960 with the comb's drift, 0 of 480 with another; where the comb has
enough phases for the rule to act (a spacing over 140 Hz, 30 of the 60
windows) 1 of 435. Windows of cases closed as local: 5 of 2,520 tones and 45
of 470 cases. Sky signals anywhere: 0 of 1,110 and 2 of 1,105, as before. New
(`d14_rule.py chain`): the seed search looks for the tone first, as it does
for a hit. Then 40 of 960 are closed (4.2%; 1.8 to 7.0% drawing whole
windows), 30 of them because another line, more than 25 Hz away, was found;
2 of 480 with another drift. Where the rule can act on what was found it is 40
of 398. A hit-table entry is the strongest line within 600 Hz, so a tone like
these would mostly not have been a case at all, but a sky signal under a
comb's line is lost to this rule. Run again today, the choice of limits on the closed windows would take
an autocorrelation of 0.2 and not 0.4 (56 cases, 6 of 2,520 tones); the
written 0.4 stays, being the stricter. D14-closed cases no longer count as
"closed as local" in either test script. Ledger backup:
cases/ledger.before-s3r109.sqlite. Counts now: second set 260 closed, 27
open; all three sets 1,160 closed, 295 open; thirteen signals meet the
written test for a candidate.

2026-12-22, D1 corrected; 78 cases open again. Two refute hand-ins of
@ivolunu-rgb (refute-09 and refute-10, blind-search lines) found two faults in
the wide part of D1 (`triage.off_wide`), both confirmed in the data. The
chance was a binomial tail over the off-star scans, as if each drew new
unrelated lines; a crowded band holds the same ones in every scan, and with
six lines kept per scan 3 of 3 scans could never quote more than 0.0325, so
they always closed. And an off-star line counted although the same line stood
beside the candidate in the on-star scan. Now one set of lines counts once
(the chance of the off-star scan with most other same-drift lines, times one
more than the number of off-star scans without the line), and an off-star line
within 60 Hz (`SELF_HZ`) of a neighbour in the on-star scan is set aside and
flagged. The new chance is never smaller than the old one, so nothing open can
close by it.

Every stored case was decided again. 82 closures had rested on that part
alone: 65 lines of the blind search (among them the lines of the two units), 12
of the second set (s3r092 through two companions, D8), s3p046, s3q014, s3q018,
q00593 and s4a297. The same-half-hour and other-day checks were then run on the 15 of
the star sets that had none: D7 closes s3r093, s3r139, s3r203 and s3r206. The
other 78 are open, approved by Luiz with the list before him. The satellite,
fine-comb, drift and Green Bank checks were run on them; none closes, and D14 only
flags s3p046. The 65 blind lines have no same-half-hour or other-day check,
like every line of that search. The two AI readers have not read the reopened
star cases other than s3r092. Reasons that quoted the old chance were written
again in 2,072 closed cases. q00593 had been the subject of refute-04, whose
closure we said held; under the corrected rule it does not.

On the stored test signals: sky-only 11 of 2,203 wrongly closed, as before;
leaks 709 of 1,106 caught (712 before). Beside real cases (the fresh set; the 19
cases where the change can matter and 25 others run again, the rest kept):
sky-only 37 of 1,395 (38 before), leaks 1,433 of 1,457 (1,438 before), nothing
changed in the 25; file cases/fresh_beside_rules_d1wide.json.

Counts after D1: 602 of the 771 closed and 167 open (129 events); second set 252 and
35; third 296 and 103; all three sets 1,150 closed, 305 open. Fifteen signals
meet the written test for a candidate: s3r092 is back and s3q018 is new. The
pages had looked at the on-star scans only and would have counted s3r234,
which also stands out in its last off-star scan; `site.is_candidate` now asks for
both. The blind search's page counted observations whose download had
been refused; it now counts the searched ones (115 observations, 82 galaxies).
The home page has a counter: open now, and closed since 2 December, net of
reopenings. Ledger backup: cases/ledger.before-d1-2026-12-22.sqlite.

Found on the way: q00122 and q00167 were closed by D8 (22 and 23 November)
through companions closed as bursts by a part of D4 that became a flag in the
first review; the companions had not been decided again. Measured again from
the cache, with the same-half-hour and other-day checks (303 MB), the three
companions (q00122_c0, q00122_c2, q00167_c0) are open. With Luiz's ok both
cases are open again, and so are q00168 and q00169, lines of q00167's event
closed only along with it. Satellite, fine-comb, drift, bend and Green Bank
checks: nothing closes. The other cases closed by D8 (q00064, q00767, f004,
s3r236) keep a companion that today's rules close. `runner.recheck` does not decide
companions again when a rule changes: do that by hand.

Counts then: 598 of the 771 closed and 171 open (131 events); all three sets
1,146 closed, 309 open.

## D1 again: the count of unrelated lines stopped at six (22 December)

Desk hand-in refute-21 (@ivolunu-rgb, s3r029) said the 0.030 of that closure was
the floor of the formula and not a measured chance, and named a tooth of the
comb the count had not seen. Measured: S/N 159 there. The blind list of a scan
kept its six strongest lines, and in a crowded scan those six can hold none
of the candidate's drift, so the chance came out at its floor.

`investigate.measure` now keeps every line of S/N 8 or more, up to 200
(`lines_in_cutout`), and `triage.off_wide` counts the unrelated lines and looks for
neighbours there. The line taken as the candidate must still be among the six
strongest (`WIDE_RANK`): the 1% floor was measured on lists of six. A first
version without that limit closed an open blind line on a line of S/N 8.5 and
one more sky-only test signal. As it stands the change can only withdraw a
closure. 1,089 stored bundles whose lists were full, and whose verdict could
depend on it, were counted again from the cache; the first six lines came out
the same in all. Lists under six are complete: of 159 with a strong line, two gained
a line and neither verdict moved.

Four closures lost their only reason: q00708, s3r029, bx57ea43_1775977_h24 and
bxb1d3e3_1139648_h18. Nine others dropped this reason and keep another. The
same-half-hour, other-day, satellite, fine-comb, drift and Green Bank checks close
none of the first two; the blind lines had the last three. All four are open again with
Luiz's ok. All four have lines off the star and are most likely local.
Neither of the two AI readers has read s3r029.

On the test signals nothing moved: sky-only 11 of 2,203 and leaks 709 of 1,106
stored; 37 of 1,395 and 1,433 of 1,457 beside real cases (5 cases where it can
matter and 17 others run again, the rest kept).

The blind search's report was rebuilt on the blocks of the last published one:
the run in progress still decides with the old count, and its new closures have to
be counted again when it ends. Ledger backup:
cases/ledger.before-d1-lines-2026-12-22.sqlite.

Counts now: 597 of the 771 closed and 172 open (132 events); second set 251 and
36; third 296 and 103; all three sets 1,144 closed, 311 open. Blind search:
2,809 lines, 2,635 closed, 174 open.

## The blind search's run of 22 December, counted again (23 December)

The run ended at 01:52 on 23 December, at 512.85 GB of the 600 planned: the disk
had fallen under the 40 GB that the cutout cache leaves free. It had searched 52 more
blocks since the last report, with 183 new lines: 176 closed and 7 open. It decided
with the count of unrelated lines from before the correction above. Of the 176, 77 use
the wide part of D1, two of them alone. Counted again from the cache with full
lists, the first lines came out the same and no verdict changed.

The seven open lines: no fine comb in any. Drift: one as a fixed point on the sky
would (bx2baf2c_1122070_h14), four like neither the sky nor the ground, two where
the two cannot be told apart. The Green Bank scans could not be checked: NRAO's
service was off for maintenance. Five of the seven stand within 10 kHz of lines
toward 5 to 15 other galaxies of this search, most of them closed; no rule uses that. The
other two, toward NGC 2787 near 1715.98 MHz, have none. None is a candidate.

Counts now: 1,104 blocks in 123 observations of 82 galaxies; 2,992 lines, 2,811
closed, 181 open in 91 groups. The star sets are unchanged. The nightly runner's
two readers read q00122, q00167, q00593 and q00708, which had been reopened; all four stay open.

## D15, the same line toward other galaxies: tried, not yet in use (24 December)

D3 closes a star's case when the hit tables list its frequency and drift toward
two or more other stars. The blind search has no hit tables, so D3 never ran on it.
D15 (`coldcase/othergalaxies.py`) puts the search's own lines in their place, with
D3's limits: 300 Hz, drift within 0.05 Hz/s plus a quarter of the line's own, chance
under 5%. The galaxies must lie 1 degree or more from each other and from the line's
own, since some share a beam. Planted signals are never counted as lines.

First version, with the limits written down before any line was scored with the rule.
On the held-back half of the planted signals: 0 of 832 sky signals closed (bar 0.5%);
real lines moved by 20 to 500 kHz closed 18 times in 37,280 (bar 1%). It passed, and
closed 2 of the 213 open lines. In 42 others the galaxies matched and the chance was
over 5%: D3's formula, copied as it stood, gives the chance of one unrelated match,
and the rule asks for two.

Second version: the chance of two or more unrelated matches (Poisson). This was
decided after seeing those counts, and that it would close 36 of the 213, so the old
halves cannot judge it. On the development half it closes 0 of 829 planted signals,
0.1% of the lines moved by 20 to 500 kHz and 3.2% of those moved by 1 to 10 kHz (0.4%
with the first version): it is looser in a crowd.

Set now, before the data exist: the second version is scored once, by
`tools/d15_rule.py fresh`, on the blocks searched after 13:21:54 UTC on 24 December,
when the run now going has ended, with at least 400 planted signals. Bars: 0.5% of
the planted signals, 1% of the lines moved by 20 to 500 kHz, 5% of those moved by 1 to
10 kHz. If one fails, D15 closes nothing. If all pass, the list of closures goes to Luiz
first. Until then no verdict uses it.

## The interference atlas: built and checked, not published (24 December)

The search rules ask of one case whether its line is local. The atlas
(`coldcase/atlas.py`) asks of the spectrum: for every 1 kHz of the two receiver bands
and every calendar month, in how many scans, on how many days and toward how many
targets a hit was catalogued, beside how many were observed. It is built in 11 seconds
from data already on disk: 46.7 million hits of the 1327-star search in 13,286 scans
(L band 6,541 scans on 176 days, S band 6,745 on 157, January 2016 to December 2018)
and, as a second layer, the lines and searched blocks of our own search of the
galaxies. 202 scans labelled L hold hits up to 2800 MHz and are counted as S band.
`python -m coldcase.atlas lookup 1575.42 --date 2017-03-10` prints what it holds.
No verdict reads it.

Four checks (`tools/atlas_check.py`), their pass rules written before the first run:

1. Known transmitters: passed. The share of scans with a hit, averaged over the 1 kHz
   bins of a range, is 0.77% over L band; 23.7% at GPS L1, 1.3% at Iridium, 0.05% in
   the protected band at 1400 to 1427 MHz. Iridium passes narrowly: its bursts leave
   few narrow hits.
2. Halves of the observing days: failed in S band. The rank correlation between the
   halves is 0.73 in L band and 0.48 in S band, against the 0.5 asked for. The classes
   hold in both bands: a bin with a hit in 5 to 25% of the scans of one half shows
   11 to 12% in the other, and one with 25% or more shows 40 to 42%. Most bins with any
   hit have one in under 1% of scans, and there the atlas does not repeat. So it
   is reliable where it says a frequency is busy, and not where it says nearly quiet.
3. Groups, each case's own target left out. A planted signal sits in a 1 kHz with a
   hit in 1% or more of the scans 2% of the time. A line of the blind search closed as
   interference does 35% of the time, and an open one 26%, though those lines are from
   2021 and 2022 and the atlas ends in 2018. The second set: closed 71%, open 40%.
   The flagged events: closed 14 of 22, open 4 of 7. The first set is empty by
   construction: it was selected for having no catalogued hit toward another target
   nearby.
4. Lookup: 1,000 in 2 to 5 seconds. 116 open lines of the blind search have no stored Green
   Bank interference check (the NRAO service is down); each now has an atlas line in
   `report/atlas/blind_unchecked.txt`, and 24 of them sit in a 1 kHz with a hit in 1%
   or more of the survey's scans.

What it is not: a rule. One in four open blind lines on a busy bin is a reason to
look, and no more, since a transmitter on the sky could share a frequency with one
on the ground. A rule would need its own plan, with limits fixed before testing. The
lookup page on the site and the file in the dataset wait for the search now running
to end, because it re-imports the site's code.

## D16, a line the survey kept catalogueing: written, not in use (25 December)

The look the atlas asked for (24 December; table in `report/atlas/open_on_busy.txt`):
51 of the 225 open lines of the blind search sat in a 1 kHz with a survey hit in 1% or
more of the scans. About 23 are fixed lines that the survey catalogued within 100 Hz,
at no drift, for years: 1716.670 MHz in 2,591 scans toward 1,071 stars, 1149.996 MHz
in up to 1,186 scans toward 856. About 20 are in the satellite navigation bands.

A pattern nobody had asked about: lines pile up within 5 kHz of whole multiples of
10.23 MHz, the clock of GPS, whose carriers are multiples of it (L1 is 154 times, L5
115 times). 137 of 3,408 lines closed as interference (4.0%), 7 of 225 open ones and 1
of 1,781 planted signals (0.1%, which is chance). The multiples are 113 to 117, 153,
155 and 156; in the survey those, and 135, 152 and 154, have a hit in 4 to 32% of the
scans per 1 kHz, against a median of 0.02% for the other multiples. Why a satellite
would leave narrow lines there was not established. It is a finding, not a rule: all 7
open lines there meet D16's limits anyway.

D16 (`coldcase/surveyline.py`) has two parts. The survey has an L-band hit within
100 Hz of the line in 100 scans or more, toward 10 targets or more, on 3 days or more.
And the line stands out: 5 times as many scans as the median of the same count at
eight places, 2, 4, 6 and 8 kHz to either side (or as one scan, where that median is
none). Drift is not compared; the lines it is for are the ones the drift comparisons
left open. Lines of the blind search only.

The second part was added on 25 December, before any fresh block was scored. With the
first part alone, on the blocks already seen, 953 of 82,420 lines moved by 20 to 500
kHz closed (1.2%, above the bar of 1%), nearly all in two places: 1170 to 1180 MHz
(552 of 2,645, GPS L5 and Galileo E5a) and 1680 to 1690 MHz (153 of 2,427, weather
satellites). The survey's hits there are drifting satellite signals spread over the
whole band, and nearly any frequency has one within 100 Hz in 100 scans: the count
spoke of the band and not of the line. The factor hardly matters to real lines (554
closed as interference at 2, 506 at 10), which are narrow spikes over a quiet
neighbourhood.

All the limits were chosen after looking, so the lines looked at cannot judge them.
`tools/d16_rule.py fresh` scores them once, after the search run ends, on blocks
searched after 02:15:00 UTC on 25 December, with 400 planted signals or more. The
bars: at most 0.5% of planted signals closed; at most 1% of real lines closed after
each is moved by 20 to 500 kHz; and lines already closed as interference closed at
least 10 times as often as planted signals. Until then no verdict reads its file, and
`apply` closes nothing.

On the blocks already seen (`tools/d16_rule.py seen`, no bar scored there):

- planted: 2 of 1,914 (0.1%)
- moved by 20 to 500 kHz: 328 of 82,240 (0.4%)
- closed as interference: 529 of 3,633 (14.6%); closed as not a tone: 28 of 234
- open: 17 of 245. With the first part alone it was 22; the 5 dropped are at 1177.010
  MHz and near 1599.96 MHz, where the neighbours are as busy as the line.

Blemishes on the split. The second part was written about a quarter of an hour after
the cutoff; two blocks had finished by then, and nothing of them was used. Three
fresh lines, all closed by D1, were read in the search's log while checking that it
still ran. A block still being searched is in neither set.

## q00613 reopened by hand: D7 counted one line twice (25 December)

@ivolunu-rgb questioned D7 on pull request 147, and a read-only check of
q00613 (HIP47701, 1895.627121 MHz) agreed. Its two matches, HIP46592 at +18
min (-81 Hz, 3.2 over controls) and HIP47741 at +24 min (-67 Hz, 12.4 over
controls), look like one faint line running through two neighbouring scans:
one coincidence, not two. The event's drift (+0.1339 Hz/s) would put it at
+145 and +193 Hz by then. The event is a burst of about four samples and 0 of
196 shifted places nearby match, so it may still be local; D7 does not show
it. With Luiz's ok the case is open again (queue status open_unread, a triage
verdict that says so). Scripts and plots: report/d2-d7-check-2026-12-25/.

D7 itself is not changed: `triage.decide_case` still closes q00613 from its
session.json, so `runner.recheck --apply` would close it again. Do not apply
that closure until D7 is changed. What the check found about the rule: at
shifted places it passes at 51 of 9,312 (0.55%, 97 of the 286 cases with
other-star scans), against the 0.06% it stated for this case, because
neighbouring scans are not independent. A change needs a spec. Ledger backup:
cases/ledger.before-q00613.sqlite. Counts now: 596 of the 771 closed, 173
open (133 events).

## Cutout cap raised to 90 GB (26 December)

The blind search stops when a download is refused (since 26 December it
skips nothing). Its run of 26 December ended at 08:33 UTC because the disk
fell under 40 GB free, with data/cutouts at 46.5 GB of the 50 allowed. The
4,235 blocks still to search should add 17 to 37 GB (4 to 9 MB a block, from
tools/cache_report.py: 7.1 GB of blind-search cutouts and up to 8.3 GB of
controls for 1,780 blocks), ending at 63 to 83 GB. With Luiz's ok the cap is
90 GB and the warning 85 GB (coldcase/remote.py). The disk minimum stays at
40 GB free.

## Lines that wander off the straight prediction: D17 (28 December)

Hand-ins refute-26 to 29 (@ivolunu-rgb) pointed at off-star scans where a page
of ours shows S/N of about 3 and the data hold the line at 80 to 219. The
drift of those lines changes by itself, from 0.5 to 2 Hz/s and back within half
an hour, and rule D1 looks where a straight line would be. `follow_line` steps
from scan to scan, but with the last drift, and a line that arrives at another
drift only makes a flag.

A count over the 1,457 published signals, from the cache, following each line
from one time sample to the next (`coldcase/wander.py`): 518 are strong enough
to follow, 779 are not, 158 were never found again and 2 have no evidence
file. In 33 the page misses the line in at least one scan: 27 closed, 6 open.
No closure is weakened by it, and no line closed as a burst turned out to be a
wandering one, among those that could be followed. In five of the six open
cases the line runs on into off-star scans, seen by eye too: q00416, q00495,
q00576, q00688 and s3r220. The sixth, s3r050, sits in a crowd of parallel
lines, and nothing can be said.

D17 would close such a case when the chance of meeting an unrelated line, from
the same walk begun at 120 random places in each scan, times the off-star scans
reached, is under 5%. It was scored once on planted signals (`tools/d17_rule.py`),
with bars written before the run:

| Planted | Bar | Result |
| --- | --- | --- |
| 501 test signals toward the star only | at most 2 closed | 0 closed (363 could be followed): pass |
| 400 new wandering lines in all six scans | at least 70% closed | 224, 56%: **fail** |
| the same 400 toward the star only | at most 0.5% closed | 1, 0.25%: pass |

The third bar was not in the plan; it was added before the run. One bar failed,
so D17 closed nothing then.

Looked at afterwards, which cannot change the result: 130 of the 176 lines that
did not close never reached the rule. They wander or are smeared so much that a
straight search, the survey's kind, finds nothing of S/N 10 near their start
(118 of 130) or finds it farther off than the test allowed: no catalogue would
have listed them, and they should not have been in the count. Of the 270 that a
search finds, 224 closed (83%). The one wrong closure is not of the planted line:
the test took for it the receiver's own spike at the centre of the channel
(1822.851 MHz, no drift, in every scan). 
The second test was planned the same day, after seeing the first, and agreed
before it was run. The rule, the shapes, the strengths and the two shares asked
for stayed the same. What changed: new random draws; 700 lines planted at the
places of test signals the first test had not used; only lines that a straight
search finds are counted, 300 at least; and a line is counted apart when what
the search found is in the untouched recording too. The code was frozen by its
checksum before the run and it was run once:

| Planted | Bar | Result |
| --- | --- | --- |
| 464 wandering lines in all six scans | at least 70% closed | 361, 77.8%: pass |
| the same 464 toward the star only | at most 0.5% closed | 0 (95% upper limit 0.6%): pass |

Of the 700, 229 were not found by the search and 7 were another line (none of
those closed). The first failure stands in the record: the second test asks the
rule about lines that could have become cases, which the first did not. The
shapes come from lines this walk could follow, so 78% is for lines like those.

What did change: 31 case pages (not s3r050, and one other where the chance over
all scans together is not low enough) now say (built, not yet published) beside the scan that the line is there,
how far from the predicted place, and about how strong.

With Luiz's yes, D17 closed the five the same day: q00416, q00495, q00576, q00688 and
s3r220. The 771 have 600 closed and 169 open now, the second set 252 and 35. A
recheck (`runner.recheck`) leaves closures by D17 alone, as it does those by D6;
`triage.decide` does not know the rule yet, because the blind search is running
on that file.

## The printed reasons of D6 (28 December)

@ivolunu-rgb pointed out in refute-26 that the reason printed for q00238 does
not follow from its page: 0.32 and 0.34 ppm from its partners, where D6 allows
0.3. The reasons held frequencies from before the drift-sign fix of November
(D6's closures were left as they were); the pages show the newer measurements,
some from another scan. Five pages were affected: q00238, q00374, q00226,
q00239 and q00227.

The lines of all six families, 12 closures, were followed sample by sample
(`tools/d6_recheck.py`) and compared at the same instants. Within a family the
typical difference is 0.0005 to 0.0012 ppm and the largest of any one sample
0.020 ppm. The lines wander together, by 0.38 to 1.50 ppm, with a slope of
0.997 to 1.002 in ppm against ppm, as harmonics of one oscillator must. The
rate itself is 24 MHz or a divisor of it. All 12 closures hold, and their 12
printed reasons now give these figures. The chance figures did not change.

## The line at 1694.297 MHz has a probable name (28 December)

scout-82, by @marbelous-hub: s3r151 is probably NOAA's backup pilot of the
GOES data collection system, sent up at 401.7 MHz and relayed down by a
GOES-N/O/P satellite. The hand-in predicted a second carrier 150 kHz higher,
the main pilot. The survey's hit tables, within 100 Hz of 1694.297374 MHz, list
the line in 2,559 scans from January 2016 to November 2017 (1,309 stars), and
the second carrier in all 2,559; in 2,515 the distance is 150,000 Hz, give or
take 3. A twin line about 200 Hz lower is listed in 3,897 scans until April
2018, with a second carrier in 3,883 of them. The tables never list both twins
in one scan, though the plot of s3r151 shows both in all six: a scan where only
one is listed does not show that the other was off. The twin may come through
another satellite; not shown. First counted within 300 Hz, which mixed the
twins (6,440 of 6,516 scans), and the page says 3,017 other stars within 1 kHz
for the same reason. Neither twin is listed in the 24 scans of 30 November
2018, unexplained. NOAA's site was offline: the documents
were not opened, only read in part through search results, and none gives the
date the backup pilot was switched on. `site_templates/notes/s3r151.html`.

## The usual suspects (28 December)

`coldcase/suspects.py` lists the lines the survey's hit tables show in at least
75% of the scans of their band: 236 lines, 206 of them between 1525 and 1559
MHz (mobile satellite downlinks) and 30 elsewhere. A scan counts when it lists
a hit within 300 Hz. Each line must also stand 25 points above the median share
at 40 places 3 to 30 kHz away, so that a crowded band does not make lines. The
list closes no case; the rules do not read it.

- Names: 1544.5, 1694.0 and 2209.086 MHz match downlinks that WMO's OSCAR lists
  for GOES-13 and GOES-15 (pages opened on 28 December). The two pilot carriers
  near 1694.3 and 1694.45 MHz are from scout-82, probable.
- 17 of the 30 are whole multiples of 10 MHz, within 300 Hz. By chance none
  would be. Electronics is the likely reason; no source found names any.
- First counts were wrong three times. The first, 49 lines, made before the page
  was built, came from fixed 200 Hz bins that split a line in two, and from
  merging neighbours in a chain. Then a window laid on a rounded place cut
  2209.086 MHz from 98% to 86%. Then S-band scans counted as L (next item).

**203 S-band scans are labelled L in our database.** `tools/strata.py` calls a
scan L when the median of its hits is below 1950 MHz, and S-band scans crowded
near 1930 MHz fall under that. Their hits run from 1798 to 2801 MHz. This page
sorts scans by the lowest frequency they hold instead. The other modules still
use the label. Two effects, read from the tables on 28 December:

- `find_cadences` wants six scans of one band in a row, so one wrong label
  drops the observation. The database holds 1,991 on/off observations; with the
  right labels there are 2,086: 96 gained, toward 93 stars, and one lost. The 96
  were never searched for events.
- Checks that compare with other scans of the same band miss 203 of 6,744
  S-band scans, 3%. What that changes in a verdict has not been measured. No
  case of the main set, the follow-up or the "seen three times" sets lies in an
  observation with a wrong label.

The database was not touched, because the blind search is running.

## Slices for helpers (28 December)

The blind search takes weeks here, and the time goes on downloads. A trial lets
one helper's machine search some of it. `tools/slice.py run` calls the same
functions as `tools/bl_extra.py` on one observation, ten slices, and writes one
result file; it does not touch our ledger. `tools/slice.py check` compares a hand-in
with our own searches:

- slices searched here before must agree, and the task says openly that some
  were, without saying which;
- every slice with an open line is searched again here, and one in ten of the
  others, drawn at random after the hand-in. Of the 1,883 slices done here so
  far, 142 (8%) hold an open line;
- the planted test signals are no proof of work: their places follow from the
  public code.

The checker was tried on 25 finished observations rebuilt from the ledger. It
passed the 25 true files and refused all 100 with one change each: an open line
closed, a line dropped, a line made up, a test signal's result altered.

Then `run` itself, from a fresh copy of the repository with nothing stored,
searched three finished slices again (MAFFEI1 1482.4219, NGC4136 1889.6484 and
NGC5846 1116.2109 MHz). All 29 lines, their verdicts and reasons, and the nine
test signals came out as in our ledger. Each took 16 to 18 minutes here, beside
three other downloads.

## Test signals from the sky that the blind search closed (29 December)

The blind page of 23 December says that none of 1,395 recovered sky test signals
was closed. That was right then. Since then 5 were: now 5 of 2,459 (0.2%). All
2,459 were decided again from their stored evidence with today's rules, and no
verdict changed. A sixth, bx4a8c6b_1883789_t03, was planted at S/N 13 and not
recovered; that is a miss of the measurement, not a closure by a rule.

Each of the five was measured on its stored cutouts with and without the planted
signal. The off-star scans are the same both ways, so the planted signal did not
leak into them:

| test signal | why it was closed |
| --- | --- |
| bx86550f_1195312_t03 | a real line (S/N 33) in off-star scan 5, 3.8 Hz from the place |
| bx3917b6_1678711_t01 | a real line (S/N 10) in off-star scan 1, 21.8 Hz from the place |
| bxf38a21_1157227_t05 | a real line (S/N 27) in off-star scan 5, 2.7 Hz from the place |
| bx4bdd0d_1494141_t04 | noise: the stack of the off-star scans 1.3 over its controls |
| bx4d65ce_1889648_t09 | noise: the stack 1.1 over its controls; the rule asks for 1.0 |

The first three are the unrelated line close by that D1 allows for, with chances
of 0.042, 0.043 and 0.005 printed in their reasons. The last two rest on a margin
that noise can reach. Of the 5,086 real lines closed, 15 rest on that part of D1
alone, and 2 of those with a margin under 2: bx37dc98_1374023_h23 and
bx01f1af_1696289_h06. No rule was changed.

## Four closures by D7 rest on a comb (29 December)

refute-30 to refute-36 (@ivolunu-rgb, pull requests 216 to 222) went through the
eight closures by D7. All eight hold. For s3r076, s3r232, s4a068 and s4a174 the
matches are the line itself. s4a068 and s4a174 run on through the scans of other
stars on one track, at -23 and -26 minutes too, outside D7's window or under its
limit.

The other four, s3r093, s3r139, s3r203 and s3r206, are teeth of combs 100.0 Hz
apart. D7's window of 300 Hz to each side holds several teeth, so the chance it
prints does not apply, and most of its matches are neighbouring teeth. Measured
in every cutout (time average, autocorrelation at 100 to 400 Hz): the comb stands
at 0.85 to 0.93 in all 12 off-star scans, all 12 on-star scans and all 19 scans
of other stars (14 different ones, since s3r139 and s3r203 share theirs), against
0.35 at most halfway between teeth. The line is 0.87 to 1.03 times as bright as the
brightest other tooth of its scan.

The pages now give the comb as the reason (site_templates/reworded.json, which
the export puts in place of D7's text while D7 is the only reason). No verdict
changed, and D7 itself is as it was. The drift of s3r139, -0.0191 Hz/s, has the
wrong sign: the comb moves at +0.016 Hz/s over the six scans and at about +0.02
within the line's own scan. The stored number stays, with a note on the page.

s3r112 and s3r143 are open and sit in combs of 100 Hz in all six scans. D14
cannot decide them: it asks that 2% or less of the places on the comb be as
bright as the line, and at 100 Hz one channel is already 2.8%.

## The comb check had skipped most open signals (30 December)

A review of the code found two faults; measuring them found a third, larger
one. Scripts and outputs are in `cases/band_2026-12-30/` (private). Everything
was measured on the corrected copy of the hit tables (`COLDCASE_DATA=data/fixed`).

The band in the comb check (D13, `coldcase/comb.py`). It took the band from the
frequency, L under 1950 MHz. The two receivers overlap from 1.7 to 1.95 GHz.
Of the 1,457 published cases, 62 are S-band observations under 1950 MHz, and
for 50 of them the check saw no other star at all, because it looked among
L-band scans. The band is now that of the case's own observation
(`comb.band_of`); the guess stays only for a line with no observation in the
tables. `tools/d13_null.py` follows.

The band label. The rule of 28 December (the lowest hit of the scan, not yet
committed then) gets one scan wrong: `guppi_57683_75695_HIP86087_0029`, L band,
in two copies (file ids 3847 and 11169), whose only hit is at 1926.0 MHz. That
took the observation of HIP86087 it belongs to (cadence 938) out of the
corrected copy. The folder the survey filed each scan in (`Lband_headquarters`,
`Sband_headquarters`) agrees with the lowest hit on every other scan of the
26,607, so the label now goes by the folder, and by the lowest hit where the
folder says nothing (`db.by_folder`, `db.BAND_SQL`). No published case is toward
HIP86087. Still to do: put that observation back in the copy, and the query in
`tools/missed.py`, which is running and is not in this commit.

The check had not been run. It was run by hand on 14 December on the open
events of the 771 and never became part of a run. Of the 307 signals open
today (members of events counted), 170 had a record: 165 of 169 in the 771,
5 of 35 in the second set, none of 103 in the third.

The calibration again, on the same 144 events closed as local and 1,386
controls, with the right band: at one star, 3 kHz flags 8 events (was 7),
10 kHz flags 10 (was 9), 30 kHz flags 14 (was 13). The controls and the cells
for two and three stars are as they were. Eleven records changed, all S-band
lines under 1950 MHz. The pair kept by the rule is the same, 30 kHz and one
star.

The chance figure was too low, for another reason. This notebook gave 1 flag
in 720 moves to other days. The same test today gives 7 in 730 (146 events
now), with the old band rule and with the new one alike. With 40 moves an
event and not 5: 43 in 5,840, 0.7%, from 9 of the 146 events, and 36 of the 43
from four of them: f025 (1595.883 MHz, 14 of 40), f011 (1437.505 MHz, 11),
q00516 (1437.492 MHz, 6) and f033 (2257.477 MHz, 5). A rate carried by so few
events cannot be read from five moves each. The units of the Desk still say 1
of 720.

Run on the 307 with the right band, the check flags 23; the site showed 3
(q00192, q00766, s3r092). The 20 new ones: q00167 and its member q00168;
s3r020, s3r045, s3r050, s3r054, s3r073, s3r110, s3r112, s3r128, s3r143, s3r171,
s3r172, s3r205 and s3r233; s4a205, s4a218, s4a235, s4a283 and s4a345. Four of
them needed the right band: s3r112, s3r143, s3r205 and s4a205. Three rest on
one line toward one star: q00167, q00168 and s3r050. No published flag went
away or changed its text.

The 19 pages carry the flag now (q00168 has none of its own). The flags went
into `site_data` by a script that adds what an export would write and nothing
else; an export would also have taken the blind search's newer report. An
export today would differ in one more place, q00613, which stays as it is. The
records of closed cases were not written again: flags show only on open pages,
and 12 closed cases of the 771 hold a record from before the parameters were
fixed that says no flag where the check now says flag.

No case opened or closed. s3r112 and s3r143, the two open signals in combs of
100 Hz, are among the flagged.

## The 96 observations the wrong labels hid (30 December)

The 96 on/off observations that a wrong band label kept out of the search
(28 December) were searched with the selections already in use, unchanged and
written down before anything was measured (`tools/missed.py`): the rule of the
771 (47 signals), "seen three times" (14) and S/N 15 to 25 (31). 92 signals
toward 36 stars, a set of their own (ms001 to ms092), each run through the
first pass with three hidden test signals. It used a corrected copy of the hit
tables (`COLDCASE_DATA=data/fixed`); the tables of the blind search were not
touched.

| | signals | closed | open |
|---|---|---|---|
| rule of the 771 | 47 | 38 (35 a burst, 1 off the star, 2 not found again) | 9 |
| seen three times | 14 | 8 (off the star) | 6 |
| S/N 15 to 25 | 31 | 25 (20 a burst, 3 off the star, 2 not found again) | 6 |
| all | 92 | 71 | 21 |

The test signals: of 92 planted on the sky in all three on-star scans, none was
closed. Of 92 planted in one or two, 90 were found and 9 closed, all as a burst
(D4), the known weakness for a signal seen in one scan. Of 92 leaks, 75 were
closed.

The 21 open ones, looked at one by one (plots, and the numbers in
`cases/missed_96_2026-12-28/open_look.json`): none is a steady tone on the star
only. Six are teeth of combs at 1921 to 1929 MHz that stand in all six scans
(ms049, ms050, ms052, ms053, ms055, ms059), the place of s3r112, s3r143 and
s3r205. Fourteen are wide bursts or steps that hop in frequency within one
scan: ms001, ms002, ms028, ms035 and ms073 at 2200 to 2290 MHz; ms003, ms011,
ms012, ms013, ms077 and ms088 at 2483.5 to 2500 MHz; ms066 and ms081 in the
2.4 GHz band; ms040 at 2500.47 MHz. One, ms067 at 2282.06 MHz, is a curved line
that runs on into an off-star scan, the kind D17 was written for; D17 has not
been run on it. Nothing was closed by hand, and the set is not on the site.

The cases already published were checked again with the right labels, without
changing anything stored. The session check (D7) gains scans for 12 cases; 11
were measured again and none changed its outcome, and the twelfth, s4a274,
cannot be finished because one scan has no public file (the two that could be
read are also empty). The repeat check gains one observation for s4a122 and
still finds nothing. D9 touches no closed case; five open ones gain scans
(q00671, s3r160, s3r219, s3r251, s3r287) and were not run again. So among all
cases checked again the wrong labels changed no verdict.

The observation of HIP86087 that the first corrected rule had dropped (30
December, above) is back in the copy, which now holds 2,087 observations, and
no label in it differs from the folder rule. The query in `tools/missed.py`
follows the same rule.

## A rule for combs too close for D14 (30 December)

s3r112 and s3r143 sit in combs of lines 100 Hz apart in all six scans, and six
signals of the missed observations do too. D14 cannot decide them. A new check,
`coldcase/teeth.py` (D18), asks something that does not hang on the step. In
each scan the line's brightness is set beside the middle one of the other teeth
of its comb (three channels summed, so a tooth that falls between two channels
keeps its brightness). The rule is met when:

1. the comb stands in all three on-star scans and in at least two of the three
   off-star scans, with teeth bright enough to measure;
2. the line's place is on the comb's phase and holds a tooth;
3. beside the other teeth, the line stands out in no on-star scan more than
   1.15 times what the tooth at the predicted place does off the star;
4. the comb is regular: the same question asked of the other places of the
   comb (at least 8) comes out under half the limit, by the comb alone, for at
   most 5% of them.

Number 4 came from a first version that failed. That one compared the middle
on-star scan with the off-star scans and had no number 4. Tones were planted on
the star only, on real teeth, in the windows of events closed as local
(`tools/d18_rule.py dev`), and it closed 84 of 709 tones as bright as their
tooth. In many real combs a tooth changes several times in brightness from one
scan to the next, so there a tone as bright as a tooth is within what teeth do
by themselves. The rule now measures that on the comb's other places and
closes nothing where they do it. Part of the first version's scatter was the
channel grid alone: at 100 Hz the teeth fall on a different part of a channel
every time, the pattern moves between scans, and one channel taken alone made
teeth of s3r093 differ by a fifth between the star and off it.

The limits (comb height 0.4, 1.15, 5%) were picked on the events closed as
local, as the setting that closes the most bare places of the comb while
wrongly closing at most 0.5% of the tones as bright as the middle tooth or
brighter. No open signal had been read. Tones are planted at any place of the
comb, 100 to 2,000 Hz from the event's line, drifting as it does, toward the
star only; their brightness is counted in middle teeth of the scan the event
was found in.

| planted toward the star only | closed windows (limits picked here) | open windows (the test) |
|---|---|---|
| 4 times the middle tooth | 0 of 589 | 0 of 320 |
| 2 times | 0 of 589 | 0 of 320 |
| as bright as the tooth | 0 of 589 | 0 of 320 |
| half as bright | 7 of 589 | 0 of 320 |
| a quarter | 19 of 589 | 2 of 320 |
| nothing planted (a right closure) | 111 of 589 | 147 of 320 |

The open windows are those of the 25 open signals that hold a comb on and off
the star; their own records were not read for the test. It was first run with
100 tones of each brightness (none closed), then with 320, the same draw
continued, with the limits as they were. The test signals planted anywhere on
the sky: 0 of 1,110 closed in the half used for the limits, 0 of 1,105 in the
other half.

What the rule cannot see. The same tones planted at the strength of ordinary
test signals (S/N 15 to 80) are mostly far fainter than these teeth: half of
them under a third of the middle tooth. Of 320 in the open windows 27 were
closed, every one under a quarter of the tooth (18 of the 49 under a tenth, 9
of the 92 between a tenth and a quarter, none of the 179 above). In the closed
windows 21 of 589, all but one under half. So D18 says that the line found is a
tooth like the others, on the star and off it. It does not say that no fainter
signal hides under that tooth, and no check of these six scans could.

Of the four combs D7 had closed (29 December), the rule is met by s3r093 and
s3r203. s3r206 misses the limit by 0.02 and s3r139 gives 1.39. Both stay closed
by D7. Of the 469 events closed as local the rule is met by 31.

Run on the 288 open signals (`cases/d18_2026-12-30/apply.py`, read only): 68
hold a comb in the scan they were found in, and 10 meet the rule: s3r102
(1548.663 MHz, 38 Hz apart, where the line is five times the middle tooth in
all six scans alike), s3r112, s3r143, s3r205 and s4a364 (1921 to 1929 MHz, 100
Hz apart), and ms049, ms050, ms052, ms053 (100 Hz) and ms055 (200 Hz). ms059
does not (1.78). The eight signals this was written for had been seen before
the rule existed, so they are not a test of it; the planted tones are.

Like D17, the rule is not part of `triage.py` while the blind search runs; it
is applied by hand to cases named by Luiz (`python -m coldcase.teeth apply`),
and the recheck in `runner.py` leaves a closure that starts with "D18:" alone.

30 December, with Luiz's ok: the five published ones closed, s3r102, s3r112,
s3r143 and s3r205 in the second set (now 31 open of 287) and s4a364 in the
third (102 open of 399). The five of the `ms` set stay open: Luiz was asked
about the published five only. Ledger as it was before:
`ledger_before_d18.sqlite`, kept in `cases/d18_2026-12-30/`.

## What others published about the open signals (30 December)

Luiz asked whether other papers or repositories mention the open signals, or
have closed them. Searched: about 30 papers on the Green Bank nearby-star data
or re-analyses of it, and the public code and data that go with them (GitHub,
Zenodo, Kaggle, Hugging Face, Zooniverse, the tables of the 2017 paper on
Berkeley's site). The lists and the comparisons are in
`cases/literature_2026-12-30/`.

No open signal is published anywhere. The papers give 64 entries with a star
and a frequency (Enriquez 2017 eleven; Price 2020 five; Ma 2023 eight, five of
them again in Margot 2023 with corrected frequencies; Painter 2025 thirteen in
the text and 21 in figures; Sheikh 2022 one). None is toward the star of an
open signal within 0.1 MHz. Against the survey's own
6,094 inspected events (`*_events.csv`): none on the same star and observation
within 1 kHz, two between 1 and 10 kHz (s3r020, s3r172, both unlabelled
events), and 244 of the 262 open entries have no event within 10 kHz toward
any star. The raw hit tables of the 2017 search and a Zooniverse project built
from them hold the same detections as some open signals, with no label. The
raw output of Ma's network marks the window of 36 open signals, as it marks
thousands of windows in each observation; only s3r073 is above the paper's cut
of 0.9, and it is not one of the eight the paper names. (The last two
sentences are the search agents' reading of those files, not rechecked here.)

Two leads, both checked here, neither a closure.

1381 MHz. Five open signals lie between 1380.50 and 1381.07 MHz: s3r029,
s3r092, s3r128, s3r133, s3r166. Enriquez 2017 discarded eight of its eleven
events, 1379.3 to 1384.2 MHz, as radar or GPS, on their look and their
frequency; one of the eight is toward HIP74981 in the observation of s3r166,
at 1384.208 MHz. Jacobson-Bell 2024 call a comb near 1381 MHz consistent with
GPS L3 (1381.05 MHz). The survey's hit table agrees that the band holds one
wide source: 314,214 hits between 1380.4 and 1381.2 MHz in 1,695 of 6,532
L-band scans (458 hits in 67 scans at 1390.4 to 1391.2), and in bins of 20 kHz
the count falls from thousands to under 20 near 1379.03, 1380.03, 1382.08 and
1383.09 MHz. A code of 1.023 MHz chip rate centred on 1381.05 has nulls at
1379.004, 1380.027, 1382.073 and 1383.096. The next null, 1384.119, is not
there: the count rises to 1384.27 and stops dead at 1384.28, which looks like
an edge of the instrument and was not looked into. The allocation table
already named L3 for 1350 to 1390 MHz. What is new is the shape. It names a
likely source for the band and measures nothing about the five lines.

Scans set aside in 2017. `data_logs/bad_data.lst` in the 2017 paper's code
(github.com/jeenriquez/Lband_seti, committed 12 April 2017) lists 130 scans of
28 April to 3 May 2016 (132 lines, two scans twice), and
`processing/remove_bad_data.sh` removes their files. No reason is given, in
the repository or in the paper. The 2019 tables hold 91 of the 130. Beside the
53 other scans of the same nights in those tables they show no difference:
same resolution, 3,640 hits a scan at the median against 3,908, header
positions as close to the catalogue. Nineteen published cases use listed
scans; sixteen are closed, and three are open: q00720 (all six scans listed),
q00667 and s3r172 (five of six, the three on the star among them).

Each of the eight pages got a note (`site_templates/notes/`). Nothing was
closed or reopened.

Not seen: the full 2017 hit table (10.8 GB), the list of Painter's 75
candidates (the paper shows 24), the figures of Price's appendix, one paper
behind a paywall (Houston 2025), and most of seti.berkeley.edu, which stopped
answering.

## A rule for the code at 1381.05 MHz (30 December)

The literature check left five open signals between 1380.50 and 1381.07 MHz
in a band whose hit counts have the nulls of a code of 1.023 MHz chip rate
centred on 1381.05 MHz (GPS L3). A code that repeats every millisecond has a
spectrum of lines at multiples of 1 kHz. The hit table shows them: in the
scans of the five signals, 500 to 670 hits between the two inner nulls
(1380.027 and 1382.073 MHz) stand 2, 3, 4 kHz from one another and share one
frequency modulo 1 kHz to a few hertz. Between the on-star scans of HIP74981
that phase moves 200 Hz in 700 s, the drift of s3r166. The comb is not tied
to the star: in these observations it is missing from some off-star scans and
strong in others (555 hits in the last off-star scan of HIP116106), so it
goes with where the telescope points. D14 and D18 want the comb off the star
and never saw these.

D19 (`coldcase/gpscode.py`) asks, in the survey's hit table and only of the
scan the line was found in: the line between 1379.004 and 1383.096 MHz; a
hit within 10 Hz of it; 100 other hits of the main lobe within 5 Hz of its
frequency modulo 1 kHz; its drift within the 5th to 95th percentile of those
teeth's drifts, 0.02 Hz/s either side; and no brighter than the brightest of
them. The 5 Hz and the 100 were written in the spec after looking at the
scans of the five open signals, so those five are no test of it.

The test is what chance gives (`tools/d19_rule.py share`). A line from the sky
has no reason to share the comb's phase. Of 6,743 L-band scans in the table,
1,313 have 100 hits or more in the main lobe, and in 1,147 some phase finds
100 teeth. In those, the share of all phases (steps of 0.5 Hz) that meet the
teeth condition is 0.0158 at the mean, 0.0145 at the median and 0.0355 at
most; it is over 0.02 in 256 scans, where two combs of different phase stand
together. The drift and the brightness were taken as met, so this is an upper
bound: under the bar of 0.02 set in the spec at the mean, over it in the
worst scans. Over every L-band scan the share is 0.0027. The other way round
(`teeth`): of 48,450 real hits of the main lobe in those scans, 40,745 (84%)
meet the whole rule.

On the cases of the band. Closed already, and met by D19 too: s3r125 (D1, the
scan of s3r128), s3r076 (D7), s3r097 (D1, 1382.469 MHz, in the next lobe).
s3r118 and s3r138 have no hit within 10 Hz in the scan they are filed under,
so nothing is measured. Of the five open ones four meet it, each with the
chance of its own scan:

    s3r029  1381.0514  653 lines  brightest other tooth 2.0 times  chance 0.0165
    s3r128  1380.7497  672 lines  3.1 times                        chance 0.0135
    s3r133  1380.7594  653 lines  4.2 times                        chance 0.0165
    s3r166  1381.0693  406 lines  1.5 times                        chance 0.0165

s3r092 (1380.5013 MHz) does not: 34 of the 548 hits of its scan share its
phase. Its scan holds the comb at another phase, and a second, fainter set of
lines at this one. It stays open.

The rule does not name the satellite. That would take the GPS almanac of the
day: a satellite near where the telescope pointed, with the Doppler shift the
comb's phase shows. Not done. Nor does it say why the hits stop at 1384.28
MHz. As with D18, a tone fainter than the tooth it sits on cannot be told
from the tooth.

Like D17 and D18 the rule is not part of `triage.py` while the blind search
runs; it is applied by hand to cases Luiz names (`python -m coldcase.gpscode
apply`), and the recheck in `runner.py` leaves a closure that starts with
"D19:" alone.

30 December, with Luiz's ok: s3r029, s3r128, s3r133 and s3r166 closed (the
second set now has 27 open of 287). s3r092 stays open. Ledger as it was
before: `ledger_before_d19.sqlite`, kept in `cases/d19_2026-12-30/`.

## D19 for other navigation codes (30 December)

The comb of D19 is not special to 1381.05 MHz. Asked around each of the 258
open signals, in the scan it was found in (1 kHz, 5 Hz, 1.023 MHz either side
of the line; `cases/d19_2026-12-30/count.py`, read only), eight more share
their phase with 100 hits or more, and three with 72 to 94. All eleven are of
the second set, and they sit where navigation satellites transmit: 1181 to
1183 MHz (GPS L5 and Galileo E5a are centred on 1176.45), 1575.85 (GPS L1,
1575.42) and 1597.9 to 1604.1 (GLONASS L1, channels 562.5 kHz apart from
1598.0625). The teeth of the GLONASS combs have their median within 0.1 MHz
of a channel centre and span about 0.7 MHz.

`gpscode.py` now holds a table of codes (centre and chip rate): GPS L3, GPS
L1, the 14 channels of GLONASS L1, and GPS L5 with Galileo E5a. A line is
measured against each code whose band holds it, and the one with most teeth
is kept (the GLONASS channels overlap). One condition is new: the teeth must
also be 5 times what the hits of the lobe would give spread evenly, since the
lobe at 1176.45 is 20 MHz wide and holds thousands of hits. Under 2,000 hits
in the lobe that asks nothing more than the 100, and the cases at 1381 MHz
come out to the digit as before (s3r029, s3r128, s3r133, s3r166 closed,
s3r092 not).

The chance test, one band at a time (`tools/d19_rule.py share`): the share of
all phases that find the teeth, in the scans that hold the comb, with a phase
counted as met if any channel of the group meets it.

    band      scans with the comb   mean     median   highest   over 0.02
    GPS L3          1,147           0.0158   0.0145   0.0355       256
    GPS L1          6,427           0.0146   0.0125   0.0460       905
    GLONASS L1      4,136           0.0117   0.0105   0.0425       303
    L5 / E5a        3,448           0.0269   0.0250   0.0900     2,200

The bar written in the spec was 0.02 at the mean. L5 is over it and is not in
use (`IN_USE`): the lobe is too crowded for a count of phases to mean much,
and the 5 times did not mend that. So s3r109 (2,171 teeth of 4,176 hits, all
at zero drift) and s3r190 (403 teeth, lines 10 kHz apart, not centred on
1176.45) stay open, measured and unexplained by this rule. GPS L1 holds the
comb in 6,427 of 6,743 L-band scans. Of real hits of the lobes in scans with
the comb, the whole rule is met by 83% at L1, 54% in the GLONASS channels and
89% at L5.

Six open signals meet the rule in the two new bands:

    s3r038  1575.8458  GPS L1               143 lines  brightest other 4.0 times  chance 0.0210
    s3r073  1598.2850  GLONASS channel -7   234 lines  2.5 times                  chance 0.0105
    s3r045  1599.5526  GLONASS channel -4   142 lines  1.9 times                  chance 0.0180
    s3r014  1599.6566  GLONASS channel -4   126 lines  1.2 times                  chance 0.0055
    s3r062  1599.7306  GLONASS channel -4   129 lines  1.1 times                  chance 0.0055
    s3r011  1600.4266  GLONASS channel -3   127 lines  1.6 times                  chance 0.0085

s3r014 and s3r062 are of one scan. s3r017 (93 teeth), s3r066 (75) and s3r028
(72) are under the 100 and stay open; the 100 was not lowered for them. The
eleven had been seen by the count before the rule was widened, so they are no
test of it; the test is the table above. Only 1 kHz was asked: codes with
other periods (250, 100, 50 Hz) were not looked for.

30 December, with Luiz's ok: the six closed (the second set now has 21 open of
287). s3r109, s3r190, s3r017, s3r066 and s3r028 stay open. Ledger as it was
before: `ledger_before_d19_other_codes.sqlite`, kept in `cases/d19_2026-12-30/`.

## Combs of other spacings, and D20 (30 December)

D19 asked only for lines 1 kHz apart. The same count was made for eleven
spacings from 10 kHz to 50 Hz, around each of the 252 signals open after D19
(239 with their hit found), in the scan each was found in, among the survey's
hits within 1.023 MHz, 100 kHz and 10 kHz of the line
(`cases/d19_2026-12-30/count2.py`, read only). Besides the 1 kHz combs
already known, these stand out:

    s3r116  2188.3925  500 Hz  31 of 31 hits within 100 kHz; the comb is in all six scans, on and off the star
    q00706  2612.0904  500 Hz  30 of 30; the other five scans hold no hit within 100 kHz
    s4a286  2612.1034  500 Hz  25 of 25; same scan as q00706, 13 kHz away
    s4a342  1925.2687  100 Hz  45 of 46 hits within 1.023 MHz; also off the star
    s4a340  1926.8956  100 Hz  49 of 56; also off the star
    s4a392  1927.3227  100 Hz  37 of 39
    s4a385  1559.0639  200 Hz  23 of 23 within 100 kHz; also in two off-star scans
    q00567  1558.5703  100 Hz  20 of 33 within 100 kHz

The three near 1926 MHz are of three stars on three days, so the source is
at or near the telescope. s3r190, left open by D19 in the band of 1176.45
MHz, is a comb of 500 Hz (367 of 403 hits), not of 1 kHz. s3r066 and s3r028,
with 75 and 72 teeth at 1 kHz, have 125 and 92 at 100 Hz; D19 was not changed
to reach them.

A finer comb covers more of the frequency axis, so a line unrelated to it
lands on it more often: with a tolerance of 4 Hz, about 1.5 to 2.5% of all
phases for 500 Hz in these scans, 4% for 200 Hz, 8.5% for 100 Hz. Only 500 Hz
can pass the bar D19 was held to. The combs of 100 and 200 Hz are left
without a rule.

D20 (`coldcase/hitcomb.py`) is D19 without a code: among the hits within 100
kHz of the line, in the scan it was found in, at least 20 others share its
frequency modulo 500 Hz to within 4 Hz, and at least 5 times what the hits of
the window would give spread evenly; its drift is within theirs; one of them
is at least as bright. It does not measure a line in the band of any code of
D19, the band of 1176.45 MHz among them: without that, it would close s3r109,
s3r190, s3r017 and s3r066, which D19 left open by a failed test or by a count
under 100.

The chance test (`tools/d20_rule.py share`): every scan of the table cut in
windows of 200 kHz laid every 100 kHz, those centred in a code band left out.
Of 1,013,311 windows with 20 hits or more, 99,866 hold such a comb (some
phase finds the teeth), in 6,346 of 13,284 scans. The share of all phases
that find the teeth in those windows: mean 0.0158, median 0.0150, highest
0.0850; 13,668 windows are over 0.02. By band the mean runs from 0.0145 (1500
to 1700 MHz) to 0.0171 (2000 to 2400 MHz). Under the bar of 0.02 at the mean,
set in the spec before the run. Of 592,353 real hits of those windows the
whole rule is met by 74%.

Three open signals meet it:

    s3r116  2188.3925  32 lines of 32  brightest other 395.5 times  chance 0.017
    q00706  2612.0904  31 of 31        125.2 times                  chance 0.015
    s4a286  2612.1034  26 of 26        110.8 times                  chance 0.015

They had been seen by the count before the rule was written, so they are no
test of it; the test is the paragraph above. Under the 20: s4a160 (14 teeth
of 26, same scan as q00706), q00177 and q00766 (11 of 11 each).

30 December, with Luiz's ok: the three closed. The first set now has 168 open
signals of 771, the second 20 of 287, the third 101 of 399. Ledger as it was
before: `ledger_before_d20.sqlite`, kept in `cases/d19_2026-12-30/`.

## D18 follows the tooth (30 December)

Four refute hand-ins of @ivolunu-rgb (refute-41 to 44, pull requests 265 to
268) said the same thing of four D18 closures: the rule measures the off-star
scans at the place the line's drift predicts, and a comb does not have to
drift as the line was listed to. They were right. In s3r143 the comb sits 38
Hz from the predicted place in the first scan, and in s3r205 it walks 72 Hz
away in six scans, with a step of 100 Hz. There the rule compared a gap of
the comb with the gaps beside it and stored 0.6, 0.43 and 0.025 where a tooth
gives 1.

`teeth.py` now fits each scan's comb by itself: the drift, within 0.2 Hz/s of
the line's, at which the spectrum folded at the step varies most from place
to place, and the phase of its brightest fold. The line's own tooth is then
followed from the scan it was found in: the tooth nearest where the last
scan's tooth would be, if nearer than a quarter of a step. The contrast
(line beside the middle of the other teeth) is taken on that tooth. To close,
both must hold under the same limit, 1.15: at the predicted place as before,
and along the tooth. So the rule can only close less than it did. A tone of
the star that keeps its own drift while the comb moves shows at the first; a
tone that sits on the tooth shows at the second. Where the tooth cannot be
followed in every on-star scan and in two off-star scans, nothing is closed.
That includes windows where a brighter comb of the same step stands beside
the line's own (the fit takes the brighter).

The limits were not picked again. The planted tones were run again with the
same draw (`cases/d18_2026-12-30/rerun_follow.py`), each record scored with
the rule as it was and as it is:

| planted toward the star only | open windows, as it was | open windows, now | closed windows, as it was | closed windows, now |
|---|---|---|---|---|
| 4 times the middle tooth | 0 of 320 | 0 of 320 | 0 of 621 | 0 of 621 |
| 2 times | 0 of 320 | 0 of 320 | 0 of 621 | 0 of 621 |
| as bright as the tooth | 0 of 320 | 0 of 320 | 0 of 621 | 0 of 621 |
| half as bright | 0 of 320 | 0 of 320 | 7 of 621 | 6 of 621 |
| a quarter | 2 of 320 | 2 of 320 | 19 of 621 | 17 of 621 |
| nothing planted (a right closure) | 147 of 320 | 143 of 320 | 123 of 621 | 108 of 621 |

The open windows are the 25 of the first test, the five closed since among
them. The closed windows are more than in the first test (163 against 155)
because more events are closed as local now. Test signals anywhere on the
sky: 0 of 1,110 and 0 of 1,105, as before. Tones at the strength of ordinary
test signals in the open windows: 25 of 320 closed (27 before), every one
under a quarter of the tooth (18 of the 49 under a tenth, 7 of the 92 between
a tenth and a quarter, none of the 179 above). In 369 of the 2,240 records of
the open windows the comb stands and the tooth could not be followed, most of
them in three windows (q00749, s3r205, ms059). Of the events closed as local
the rule is now met by 32 of 487 (36 as it was).

The five closures hold, and their reasons were worded again
(`python -m coldcase.teeth reword`); the ledger as it was before is
`cases/d18_2026-12-30/ledger_before_reword.sqlite`:

| signal | at the predicted place | along the tooth | the comb leaves the predicted place by |
|---|---|---|---|
| s3r112 | 1.03 | 1.05 | 12 Hz |
| s3r143 | 1.03 | 0.99 | 38 Hz |
| s3r205 | 1.13 | 1.08 | 72 Hz |
| s4a364 | 1.09 | 1.12 | 6 Hz |
| s3r102 | 1.05 | 1.05 | 4 Hz |

(The numbers are the largest on-star contrast over the middle off-star one;
the limit is 1.15.) The five of the `ms` set that met the rule meet it still
and stay open.

D14 asks its question at the predicted place too, so its nine closures were
measured the same way (`cases/d14_2026-12-30/follow.py`, read only). In all
nine the line is there off the star. In q00684 and s4a243 the comb leaves the
predicted place by 44 and 83 Hz, and along the tooth the line is a tooth like
the others in all six scans (0.6 to 0.7 of the middle tooth in one, 1.6 to
1.8 in the other, on the star and off it alike). s4a274's comb stands in
three scans only, off, on and off the star, the line equal in them. In
s3r025 and s3p032 a brighter comb of the same step stands beside the line's
and the tooth could not be followed; at the predicted place the line is
within a tenth of the middle tooth on the star and off it. The four combs of
500 Hz are another kind: the line is there off the star at tens to hundreds
of noise units, but it stands 1.5 to 5.3 times over the other teeth on the
star and 0.3 to 1.9 times off it. D14 sets no limit on brightness (none
spared a planted tone when it was tested), so the rule is met. Three of the
four, s3r160, s3r251 and s3r287, are at 2200.92 MHz toward three stars on
three dates, so the transmitter does this by itself. s3r219, at 1861.58 MHz
with the same step of 499.8 Hz, is the one that rests on D14 alone. Nothing
was changed in D14 or in its closures.

Later the same day, a correction to the last lines. s3r219 does not rest on
D14 alone. The survey's own list holds lines within 30 kHz of 1861.57 MHz in
5,197 of its 6,743 S-band scans (77%), toward 3,259 different targets, and
within 30 kHz of 2200.93 MHz in 4,506 (67%), toward 2,879; 4,312 scans hold
both. Each is a crowd about 30 kHz wide of some ten listed lines a scan, on a
grid of 500 Hz (in 99% of the scans that hold six or more, at least four in
five of them share one phase). No single place reaches the 75% of the usual
suspects, which is why neither was on that list. Fourteen signals of the
second set are lines of the two crowds, seven at each, toward thirteen stars:
ten closed by D1 and the four closed by D14. So the on-star brightness of the
four is something this emitter does toward any star. It is on the usual
suspects page now, without a name, and the four pages carry a note.

## The missed set on the site (30 December)

The 92 signals of the 96 missed observations are a fourth set of the site:
`SETS["missed"]` in `coldcase/site.py`, read from the table `missed`, list at
/missed/, case pages under /m/. Luiz chose to count them with the others, so
the home page now says 1,549 signals examined, 1,237 closed (499 local, 567
bursts, 171 not found again) and 310 open. The site files a D4 closure with no
tone at the catalogued place under "not found again", which is why the set
shows 46 bursts and 13 not found again where the table above says 55 and 4.
The page gives the test signals as one count on the star (9 of 182 closed,
the 0 of 92 and 9 of 90 above) and 75 of 92 leaks caught. None of the 21 open
ones was looked for on other days, toward other stars or against satellite
orbits, and the AI readers have not read them; the page says so. The Desk's
counts (`tools/desk_check.py`) and the dataset exporter do not know the set
yet.

The same day Luiz had the five signals of the set that meet D18 closed: ms049,
ms050, ms052 and ms053 (100 Hz combs at 1921.4 to 1922.7 MHz) and ms055 (a
200 Hz comb at 1928.48 MHz). All five measured again before closing. In ms055
the place the line's drift predicts is off the comb in the first scans (the
comb is 65 Hz away), so the count "2 of the 3 off-star scans" is of that
place; followed, its tooth is 1.21 to 1.36 times the others on the star and
1.26 to 1.38 off it, in all six scans. ms059 does not meet the rule (1.78 and
1.20) and stays open. The set now has 76 closed and 16 open, the site 305
open. The commands that close by hand (`teeth`, `wander`, `gpscode` and with it
`hitcomb`) write to the table of the set a case belongs to (`wander.TABLE`);
until now they wrote to `s3_pilot` whatever the case. Ledger before:
`cases/d18_2026-12-30/ledger_before_ms.sqlite`.

## How much D18 leaves on a bright tooth (31 December)

A Desk hand-in (refute-40, pull request 274, @ivolunu-rgb) tried to break the
closure of s3r102 and found that it holds, but that the rule's tested limit
does not apply to it. D18 compares the line with the middle tooth of its comb
and allows 1.15 times more on the star than off it. s3r102 is a tooth 4.8 to
5.3 times the middle one in all six scans (cases/evidence/s3r102/teeth.json),
so the same ratio leaves room for a star-only tone of about 0.15 x 5 = three
quarters of a middle tooth. Repeated with coldcase/teeth.py on made-up combs
of 38.2 Hz, six noise draws each: on an ordinary tooth the rule closed 6 of 6
with no tone and 0 of 6 with a tone of 0.25, 0.5, 0.75, 1 and 1.5 middle
teeth; on a tooth five times the others it closed 6 of 6 with no tone, with
0.25 and with 0.5, and 0 of 6 from 0.75 up. The other nine lines D18 has
closed are 0.94 to 1.38 times the middle tooth. Nothing was reopened and the
rule was not changed: the page of s3r102 and the rules page now say what the
limit is for a bright tooth. A repair would limit the difference of the
contrasts as well as their ratio; not built.


## Scan tables of followed lines (31 December)

Three Desk hand-ins (refute-47, 48, 49, @ivolunu-rgb) read the same gap from
the pages: the scan table prints the straight track, so it shows nothing in
scans where the plot shows the line. The page already said "followed step by
step it is here" under a scan the walk of coldcase/wander.py had measured, but
three filters hid it: a scan whose own chance was 0.05 or more, a scan whose
straight track was above its controls, and every scan the walk never reached.
Changed in coldcase/site.py only; the rule and the ledger are untouched.

- A scan the walk measured is shown whatever its chance. Where the chance is
  0.05 or more the note says that an unrelated line could be met there and
  that the closure does not rest on that scan (q00688 row 6: the reason counts
  two off-star scans, the page marked one).
- A scan above its controls is shown when the straight track has under a tenth
  of the followed strength, and the note says the number holds only the edge
  of the line (s3r220 row 5: 5.1 printed, 470 followed). A third, the limit
  for scans not above their controls, was tried first and was wrong here: it
  put "the number misses it" on 100 scans where the straight track has the
  line, because a followed line reads three to four times a straight track's
  on the same line (two measures, as the hand-ins said).
- A scan the walk did not reach, and that is not above its controls, says so:
  the number is for the straight path only and the picture may show the line.
- Under a D17 reason the page now says what the printed chance is: a count
  over 120 random starts for each scan entered, never under 1 in 120 for a
  step, so the value means "that small or smaller" when it is at that floor.
  All five D17 closures are at the floor.

Count, from an export to a temporary folder set beside the published files:
35 pages change (29 closed by D1, 2 by D6, 4 by D17), with 14 new "followed"
notes (13 of them the edge kind, 1 with its chance said) and 59 "not followed"
notes. Nothing else in the data files differs. The 82 cases with a stored walk
that closes are all closed cases, so no open page shows any of this.

## D18 also limits the difference (31 December)

After refute-40 the rule asks one thing more (coldcase/teeth.py): the line may
stand out on the star by at most 0.15 of a middle tooth more than off it, at
the predicted place and along the followed tooth. 0.15 is what the ratio of
1.15 allows a tooth as bright as the middle one; it was not fitted, the
closures' numbers were already known. `decide(rec, surplus_max=None)` is the
rule as it was.

The ten closures measured again from the cutouts (same numbers as stored):
nine still meet the rule, with a surplus of +0.13 or less; s3r102 does not
(+0.27 at the predicted place and along the tooth). Nothing was reopened by
this step.

The records of the tests of 30 December scored again, ratio alone against
ratio and difference: events closed as local that the rule catches 32 and 18
of 487; bare places of local combs 108 and 101 of 621; bare places of the
combs of open signals 143 and 143 of 320; tones of half a middle tooth wrongly
closed in local windows 6 and 0 of 621, of a quarter 17 and 4; of a quarter on
open combs 2 and 0 of 320. No planted sky signal was closed by either (0 of
1,110 and 0 of 1,105).

New test, run once (`tools/d18_rule.py strong`, 265 open signals, 12 windows
that hold a comb, 144 places): the place is first made a bright tooth, a line
2, 5 or 10 times the middle tooth of each scan added in all six scans, then
tones are planted on the star only. With the difference asked: 0 of 144 closed
at every strength of tone (a quarter, a half, one, two and four middle teeth)
on each of the three kinds of tooth. The bar was no closure at half a tooth or
more: met, 0 of 1,728.

What the same run says of the rule as it was, which must be said beside it:
with the ratio alone it also closed no tone of half a tooth or more (0 of
1,728), and of a quarter only on the tenfold tooth, 7 of 144. So on the combs
of open signals the weakness refute-40 showed on made-up, perfectly even combs
did not appear at half a tooth: real teeth change from scan to scan, and a
tone of half the middle tooth of one scan is more than half in another. The
arithmetic for a comb as even as s3r102's own stands all the same (its tooth
is 4.84 to 5.31 times the middle one in all six scans). The cost of asking the
difference is in the bright teeth with nothing planted: closed 14, 16 and 16
of 144 by the ratio alone, 11, 4 and 2 with the difference. Twelve windows are
few; the earlier open test had 25, and comb signals closed since then left the
list.
One caution on that cost: the test adds its bright line with the drift the
line was listed at, not the comb's own, so where the comb drifts by itself the
added line leaves the followed tooth, and the tooth's surplus then comes from
the test's own making (up to +0.77 along the tooth among the places the ratio
closed, against +0.15 at most at the predicted place). The count on real
events, 32 against 18, has no such fault.

Luiz, the same day: keep the repair and reopen s3r102. Done with
`python -m coldcase.teeth reopen ID...` (new; it measures the named D18
closures again and opens only those that no longer meet the rule): s3r102 is
open again (surplus +0.27 at the predicted place and along the tooth), the
other nine were left closed. Ledger before:
`cases/d18_2026-12-31/ledger_before_reopen.sqlite`; the stored record as it
was, `cases/d18_2026-12-31/s3r102_teeth_before.json`. The reasons of the nine
were not reworded: each prints the tooth's brightness on the star and off it,
and the difference the rule now limits is the one between those two numbers.
Counts: second set 266 closed and 21 open; all four sets 1,241 closed and 306
open; five open signals meet the stricter written test again, s3r102 among
them. The numbers on the rules page are those of the repaired rule, scored
from the stored records of 30 December: on the combs of open signals 0 of 320
at a quarter, a half, one, two and four middle teeth, and 22 of 320 tones of
the usual test strength (25 by the ratio alone). The page of s3r102, the rules
page, the errors page and the home page say what happened. Not remade: the
Desk units, where scout-100 and scout-06 still describe s3r102 as it was.

## q00064 reopened by hand: D8's comparison is void in its scan (31 December)

A Desk hand-in (refute-53, pull request 279, @ivolunu-rgb) disputed the
closure of q00064 (HIP49973, 1637.561927 MHz), closed on 23 November by D8:
its companion at 1637.580088 MHz, q00059, rises and falls with it and is a
burst by D4. Read from the plot, the hand-in said short flashes light the
whole width of the scan, so any two places rise together. Measured in the
cutouts (`cases/d8_2026-12-31/check_corr.py`, read-only): in the seed scan
(row 5, on the star) the middle of all channels rises by 4.8, 1.9 and 12.6
noise units in samples 1, 9 and 11, and of 1,151 other places at the event's
drift every one follows the event at 0.5 or more (CORR_MIN), the middle one
at 0.96. With each sample set to its own middle and spread, 14% of places
reach 0.5, and the line stays: 3 or more in ten of the sixteen samples, 3.6
on average along the track, where 9 of the 1,151 places do as well. The same
flashes are in rows 2, 3, 4 and 6, on the star and off it.

With Luiz's ok the case is open again, by hand as q00613 was: a triage
verdict that says so, and queue status open_member of q00060, the open event
of the same scan (`runner.make_families` puts q00060, q00063 and q00064 in
one family). Ledger before: `cases/d8_2026-12-31/ledger_before_q00064.sqlite`.
D8 is not changed: `triage.decide_case("q00064")` still returns the closure,
so a recheck would close it again; do not apply that until the rule compares
the lines with the flashes taken out. That needs a spec, and
coldcase/triage.py is not edited while the blind search runs. The other two
closures by D8 measured the same way: q00767, 3.8% of other places reach 0.5
(companion at 0.61); s3r236, 4.7% (companions at 0.74 to 0.93). They stand.
Counts: 600 of the 771 closed, 169 signals open in 128 events; all four sets
1,240 closed and 307 open.

Seen through the same hand-ins: q00766 (open) and q00767 (closed by D8) sit
on one comb of 499.9 Hz that stands in all six scans and leaves the predicted
place, by 11 to 77 Hz and by 7 to 45 Hz (refute-54, pull request 280). D18
does not close q00766: in the scan it was found in it is eight times its
neighbours on the comb. And the comb of s3r102 has a step of 38.157 to
38.175 Hz in our six scans, mean 38.167 (scout-100, pull request 281), so a
10 MHz clock divided by 2^18, 38.147 Hz, is below every one of them.

## D8 compares with the flashes taken out (31 December)

After refute-53 the companion measure (coldcase/companions.py) changed in two
ways, Luiz's go the same day. Each time sample of a cutout is first set to
its own noise level (its middle taken off, its spread made one), so a flash
that lifts every channel at once no longer makes two places rise together.
And a lead counts as a companion only if it follows the event at 0.5 or more
and more closely than 95% of the other places of its own cutouts do (tracks
of the lead's drift every three channels, about 1,100 of them; SHARE_MAX
0.05, Luiz's choice over 0.01). The levelling alone was not enough: in the
scan of q00064, 14% of other places still reach 0.5. The record of a lead now
keeps the share of other places that follow as closely and how many were
tried. `triage.py` is untouched; it reads the stored outcome.

The 177 stored leads judged again from cutouts in the cache, all of them
there (`python -m coldcase.companions again`, which writes nothing without
--apply; the list is in cases/d8_2026-12-31/again.json): 27 were companions,
19 are. Those that go: all five of q00083 (13 to 24% of other places follow
as closely), one of q00419 (0.81 before, -0.38 now), one of q00625 (0.34) and
the second of q00064 (0.58, 8% of places). Two leads that did not follow now
do in the event's own scan (q00419 at 1557.666061 MHz, q00717 at
1285.828691); their other five scans were never downloaded, so they would
stand as not measured. All five cases are open, so no case would open or
close by these. The closures of q00767 (0.58 and 0.51; 1% and 3% of places)
and s3r236 (0.77 to 0.92; under 1%) stand.

What does not come out as hoped: the companion that closed q00064, q00059 at
1637.580088 MHz, is still a companion by the new measure (0.75, and 0.6% of
other places follow as closely). So the rule as mended would close q00064
again, through q00059's own closure by D4. That closure is the weak link now:
q00059's strongest sample is the flash (the middle of its window is 8.5 noise
units up in it), and with the samples levelled its track is like any other
place (282 of 1,162 as strong), while q00064's own track keeps a thin line.
Nothing was applied; q00064 stays open by hand.

D4 counted the same day, read-only (cases/d8_2026-12-31/d4_flash_count.py):
of the 673 closures by D4 in the four sets (442, 176 and 55 in the first,
third and fourth), in 431 the strongest sample of the track is one that lifts
its whole window by 1.5 noise units or more. That is what D4 says of them, a
flash and not a tone, but it means the rule read the flash and not the track.
With every sample levelled, 354 of the 431 still hold half or more of the
track's power in one sample. Of the other 77, the track is stronger than 99%
of the other places of its scan in 6: q00247 (13.2 noise units on average, no
other place of 2,413 as strong), q00123, q00125, q00126, s4a065 and s4a226;
than 95% in 16. Those six may hold a line under the flash; none was measured
further or reopened. One closure not on a flash, ms039, also keeps its
strength with the samples levelled (share 0.49, the rule's limit is 0.5).
Mending D4 means measuring the share on levelled samples, in
coldcase/investigate.py and triage.py, which are not edited while the blind
search runs.

The rule's two tests, run with the measure as it was and as it is, on the
same cached data (logs in cases/d8_2026-12-31/). Places with nothing
catalogued, 0.4 to 3.6 kHz from a lead: 0 of 400 pass as companions, before
and after. Test signals with two sidebands added at 0.6 of their strength
(`injection_test`, which now also counts the sidebands it sees; it used to
count closures only, and D8 has closed nothing by sidebands since they became
a flag): 70 of 160 sidebands seen before and 69 after at 2 kHz, 65 and 61 at
3 kHz, and 0 of 160 places with nothing there either way. The bar was to keep
nine in ten: kept 130 of 135. Two unit tests on made-up cutouts: two lines
that switch by themselves are no companions with or without flashes, and two
that switch together are.

Applied the same day, on Luiz's word ("Aplica"): `companions again --apply`
wrote the new outcomes into the 46 stored records (the records as they were
are in cases/d8_2026-12-31/companions_before_apply/). No field was lost; each
lead gained the two new numbers. No case changed status: the rules read from
the new records give the same open or closed as before for every case with a
record, q00064 aside, which they would close and which stays open by hand.
Six pages change their line on companions: q00083 (five companions to none,
and its carrier-and-sidebands flag goes), q00419 and q00625 (one to none),
q00717 and q00419 (one lead each follows in the scan it was found in and was
not read in the other five; coldcase/dossier.py now says so), q00122 and
q00167 (same companions, new figures). The rules page, the errors page and
q00064's note say what was mended and why q00064 stays open.

## The six D4 closures looked at, and what they showed about the open ones (31 December)

The six D4 closures that keep a strong track with the samples levelled
(cases/d8_2026-12-31/d4_six.py, read-only) are not steady lines under a
flash. Each is up in a few samples of one scan and at noise in the other
five scans: q00247 (2461.84 MHz, in the 2.4 GHz band of Wi-Fi) in 6 of 16
samples, q00123, q00125 and q00126 in 3 or 4, s4a065 in 3, s4a226 in 2.
"Burst" is still the right word for them; what is off is the printed reason,
which says nothing is left without the strongest sample. No closure by D4 was
found that hides a tone.

q00123, q00125 and q00126 sit in one scan of HIP105769 within 14 kHz of two
open signals, q00122 and q00124 (1635.92 to 1635.94 MHz, in the band where
satellite phones transmit). All five are up only between samples 6 and 13 of
that scan, about two minutes. The open two are up in samples 7, 9, 10 and 12
and follow each other at 0.99; the closed three are up in two to four of the
same samples. The only thing that separates open from closed is whether one
sample held more or less than half of the power (0.49 and 0.53 against 0.45
to 0.63; q00124 at 0.53 stayed open because its track still stood above its
controls without that sample). They look like one transmitter that came on
for two minutes. Nothing was closed or reopened.

That raised the wider count (open_bursts.py, same folder): for each of the
307 open signals, the track in its seed scan with the samples levelled. In
127 of them nine tenths of the power above noise is in four samples or fewer
and the middle sample is at noise: 84 of the 169 open in the first set, 30 of
101 in the third, 13 of 16 in the fourth, none of the 21 in the second (whose
signals were chosen for lasting). 94 are up in one or two samples, 82 of them
in two samples next to each other. By strength: 79 have S/N 20 or more, 33
between 10 and 20, 15 under 10. By band: 44 at 2.2 to 2.3 GHz, 35 at 2.4 to
2.5 GHz, 17 at 1.6 to 1.7 GHz, 31 elsewhere.

Why D4 did not close them: it takes out one sample, the strongest. A burst
about one sample long (18 seconds) falls across two samples nearly every
time. When the split is uneven D4 closes it; when it is close to even, the
half that is left still stands above the controls and the signal stays open.
Of the 82, 51 have 50 to 60% of their power in the stronger sample, which
is what that selection would leave.

Two checks, both read-only. A line whose drift the track missed would walk
out of the three channels followed and look like a burst: within 110 Hz of
the track, 3 of the 127 are up in eight samples or more (s4a273, s4a375,
ms067, which walk) and 116 in four or fewer (open_bursts_wide.py; that test
is blunt for weak signals). Steady tones added in memory at 616 places far
from the tracks and read the same way (open_bursts_null.py): read as a burst
in 0 of 616 at S/N 50 and 200, 1 at S/N 20, 9 at S/N 10, 19 at S/N 6; with
nothing added, 71 of the 616 places already hold such a burst, which says how
full of them these scans are. A tone on for two samples only is read as a
burst in 345 of 616 at S/N 50 and 128 at S/N 20: the reading misses weak
bursts, it does not make them up.

This is a count, not a rule. A rule would take out the strongest run of
samples, not one, and be tried on the test signals like D4 was; it would
touch coldcase/investigate.py and triage.py, or live in its own module like
D17 to D20. The list of the 127 is in
cases/d8_2026-12-31/open_few_samples_ids.json.

## D21: a burst on two samples (31 December)

The count above said D4 misses a burst that falls on two time samples: it
takes out the strongest one, and the other keeps the track above its
controls. Rule D21 is written for that case alone, in its own module
(`coldcase/bursts.py`), so that none of the files the blind search and the
slice helpers depend on is touched. It closes nothing by itself: like D17
to D20 it is applied by hand, to cases named one by one.

The rule, on the scan the line was found in:

1. the track's S/N on the whole scan is 20 or more, and above its control
   windows;
2. with every time sample set to its own noise level (as the mended D8
   does), nine tenths or more of the power above noise along the track is
   in two samples side by side, and each of the two stands at 3 or more.
   One sample alone is D4's case, not this one;
3. with the two samples taken out, the track is no higher than its control
   windows measured the same way, and the middle one of the other fourteen
   samples is at noise (1.5 or less);
4. the other five scans of the cadence were all read, and in none does the
   track stand above its controls.

Two samples only, not up to four: with two, the miss in D4 is one of
sampling (a burst shorter than a sample that straddles two); three or four
samples are a minute of signal, and that is a different claim.

Tests, all from cutouts in the cache:

- Steady tones added in memory, at 616 places far from the line in the
  scans of 154 open signals (`python -m coldcase.bursts planted`): read as
  a burst in 0 of 616 places at S/N 10, 20, 30, 50 and 200, and in 0 of 616
  with nothing added. The bar was 1% at the floor.
- Tones on for two samples side by side, same places: read as a burst in
  13 of 616 at S/N 10, 58 at 20, 146 at 30, 286 at 50 and 464 at 200. The
  rule is cautious: it misses most weak bursts and a quarter of very
  strong ones. Why it misses those was not looked into.
- The stored test signals (`signals`): 4,243, of which 4,155 could be
  measured and 2,144 are at S/N 20 or more. None meets conditions 1 to 3.
- Unit tests: a burst on two samples is closed; a steady tone, a steady
  tone with a burst on top, one sample alone, a weak burst, a line seen in
  another scan and a cadence with a scan not read are not.

Dry run on the 307 open signals (`python -m coldcase.bursts`, which writes
nothing): 90 have nine tenths of the power in two samples side by side, 47
of them meet conditions 1 to 3, and 41 meet the rule: 30 of the first set,
10 of the third, 1 of the fourth. The six others are seen in another scan
(ms011, q00375, q00753, s4a048, s4a079, s4a289). By band, 22 of the 41 are
between 2.2 and 2.5 GHz. In eleven of them the control windows stay high
with the two samples out (10 to 130), which means other emission stands in
the window in other samples; the track itself is at noise there. q00122 and
q00124 are not among the 41: their S/N is 17 and 18, under the floor.

Nothing is closed. The list is in `cases/d21_2026-12-31/open.log`, the
records in `open.json` beside it. The rule is not on the rules page yet: it
goes there with its count when cases are closed by it.

Applied the same day, on Luiz's word ("Fecha os 41"): the 41 are closed
with `python -m coldcase.bursts apply`, which measures each again before it
closes. 30 are of the first set, 10 of the third, 1 of the fourth (list in
`cases/d21_2026-12-31/closed_ids.txt`; the ledger as it was before is
beside it). The first set goes from 169 open signals in 128 events to 139
in 100; over the four sets 1,281 of 1,549 are closed and 266 open.

One error of mine on the way, mended before any export was kept. The
shared `apply` of D17 to D20 writes the verdict `rfi_probable`, which the
site counts as "shown to be local". A burst is not shown to be local: D4
closures carry `not_a_tone`. The 41 rows were corrected in the ledger, a
line in the runner log says so, and a rule module can now name its own
verdict (`VERDICT` in `coldcase/bursts.py`, read by `gpscode.apply`). The
site counts the 41 with the bursts: 392 in the first set.

The Desk's rule units were written again from the ledger: rule-01, which
asks helpers for a rule for signals that are mostly one burst, lists 72
signals where it listed 109 (37 of the 41 were on its list), rule-02 lists
29 and rule-03 lists 15. The titles of their GitHub issues still give the
old counts. The rule is on the rules page as D21 and in the home page's
list of changes.

## D18's third measure: counted first, and not written (31 December)

The spec for a third measure of D18 (compare the predicted place with the
comb's own fold where the comb has left that place) began with a count, and
said what the count had to show: more than one open signal that meets the
rule along its own tooth and fails only at the predicted place. Counted on
all 266 open signals (`cases/d18_2026-12-31/third_count.py`, private; every
record measured again with `teeth.measure`): 60 have a comb step, 10 have
the comb on the star and off it, 4 sit on a tooth of a regular comb.

- s4a340 (100 Hz): predicted place 2.33 times and +0.62 middle teeth, its
  own tooth 1.06 and +0.06; the tooth is up to 66 Hz from the predicted
  place. The one case the measure was thought of for.
- ms059 (200 Hz): fails at both, 1.78 / +1.18 and 1.20 / +0.22, tooth up to
  71 Hz away.
- s4a342 (100 Hz): fails at both by little, 1.19 / +0.18 and 1.16 / +0.15,
  tooth within 5 Hz.
- s3r102 (38 Hz): 1.05 / +0.27 at both; it fails on the difference, as on
  the day it was opened again.

One case. A measure written for one case is a fit to that case, so it is
not written; s4a340 stays open with its note. s3r199, the second example
named in the spec, is closed by D1 and was not counted.

## Desk and pages after D21 (31 December)

- The issues of rule-01, rule-02 and rule-03 carry the new counts in their
  titles (72, 29, 15).
- Of the four scout units whose signal D21 closed, three had been handed in
  and accepted before (scout-26, scout-52, scout-55). scout-29 (q00192) had
  no lease and no hand-in: withdrawn in `tools/make_units.py`, issue 45
  closed with a comment.
- scout-06 describes s3r102 as open, which it is again. scout-100 asked for
  the emitter of its comb when the line was closed by D18, was handed in and
  accepted, and keeps the text it was asked with: the page of s3r102 says
  what happened since.
- q00766 has a hand-written note: it is on the 499.9 Hz comb of q00767
  (refute-54), 16 teeth below, and D18 does not close it.
- Fourth set: the satellite check ran on its 15 open signals (element sets
  of 2016 and 2017 already on disk): nothing unusual in any, the closest
  pass 0.6 degrees from the beam at a place where 8% of other times that
  night are as close. The other two checks, another day and other stars in
  the same half hour, download through the folder and the lock the blind
  search holds, so they wait for it to end. The AI readers were not run.

## Bursts of three and four samples: a count (31 December)

D21 takes out two samples side by side. Counted, with nothing closed and no
rule written, what its conditions give when one to four samples side by
side are taken out, the narrowest run that meets them counting
(`cases/d21_2026-12-31/wide.py`, private). On the 266 open signals, at S/N
20 or more:

- two samples: 6, all seen in another scan as well, so none closes (the six
  of the D21 dry run);
- three samples: 7, none in another scan: ms012, ms067, ms081, q00184,
  q00185, q00745, s4a156;
- four samples: 10, of which 9 in no other scan: q00436, q00477, q00532,
  q00613, s4a171, s4a280, s4a345, s4a381, s4a384.

With the floor at S/N 15 instead of 20, 11 more two-sample bursts in no
other scan: ms001, ms028, ms073, q00279, q00291, q00350, q00370, q00507,
q00541, q00627, q00632. None more at three or four samples.

The same tests D21 had, on the wider measure and at the floor of 15:

- steady tones added in memory at 532 places (133 scans, four places each),
  at S/N 0 (nothing added), 10, 15, 20, 30, 50 and 200: read as a burst of
  any width in 0 places at every strength;
- the stored test signals: of 4,155 measured (2,852 at S/N 15 or more), none
  meets the conditions at two, three or four samples. One, c1487_190_b,
  meets them with one sample taken out, which is D4's case and not a wider
  rule's; it was not looked at;
- tones on for three samples are recognised in 13% of places at S/N 20, 49%
  at 50 and 77% at 200; on for four samples, 14%, 50% and 78%. Much as D21
  on two.

q00122 and q00124, which I had told Luiz missed D21 by their S/N alone
(16.9 and 17.9), miss it by more than that: 48% and 50% of their power is
in two samples side by side, where the rule asks nine tenths. Both are up
in the same five samples of one scan (7, 9, 10, 12 and 13 of 16), the scan
and the two minutes of q00123, q00125 and q00126, which D4 closed. A third
variant was counted for them: every sample that stands at 3 or more taken
out wherever it is, six at most. It reads no steady tone as a burst either
(0 of 532 at every strength) and none of the stored test signals with two
samples or more, and at a floor of 15 it takes these two. A line that is up
in five samples over two minutes is not a burst of one event, though, and
two cases are few to write a rule for.

Nothing follows from the count by itself. Widening D21 to four samples side
by side would be a change to a rule in use and needs Luiz's word, and each
closure his ok; q00613 (opened again by hand on 25 December) and s4a280
(on a channel of the GOES data collection system) are among the sixteen and
need a look of their own first.

## Lines left behind by D21's closures (31 December, evening)

The open page printed "100 events, 139 signals", and Luiz asked whether the
numbers match. The others do (16 rules, 7 not above their controls, 50 in a
satellite band, 4 with two or more signs, all four inside the 50). The 139
did not: the 100 open events hold 134 signals. The other five were lines of
three events whose strongest line D21 had closed that morning: q00131, q00132
and q00133 (event q00134), q00194 (q00192) and q00396 (q00395). Every older
rule closes the lines of an event with its strongest one; `gpscode.apply`,
which applies D19, D20 and D21, closed only the case it measured, and said
nothing of the rest. The other three sets have no such line.

I told Luiz the five were the same bursts as their events, and that was
wrong for three. Each line read on its own, in the scan it was found in
(`cases/d21_2026-12-31/open.json`; samples count from 0):

| line | event | samples up, line | samples up, event | S/N | share in the two | apart |
| :--- | :--- | :--- | :--- | ---: | ---: | ---: |
| q00194 | q00192 | 7 and 8 | 7 and 8 | 53.0 | 87% | 33 kHz |
| q00396 | q00395 | 4 and 5 | 5 and 6 | 9.2 | 98% | 3.5 kHz |
| q00131 | q00134 | 10 and 11 | 12 and 13 | 13.3 | 100% | 479 kHz |
| q00132 | q00134 | 5 and 6 | 12 and 13 | 8.6 | 100% | 470 kHz |
| q00133 | q00134 | 4 and 5 | 12 and 13 | 8.4 | 100% | 468 kHz |

q00194 rose in the very two readings of its event, and q00396 in two that
share one with its event's. Those two are closed with their events, with
the event's reason and the words "this line belongs to the event of", as
the other rules write it (ledger before:
`cases/d21_2026-12-31/ledger_before_members.sqlite`). The three lines of
q00134's event are bursts of their own, at other moments of the same scan
and half a megahertz from it, all under the rule's floor of S/N 20; q00131
and q00133 are also up in one other scan each. No written rule explains
them, so with these figures Luiz chose to keep them open as an event of
their own: q00131, the strongest of the three, stands for it, and q00132
and q00133 are its other lines, 8 and 11 kHz below it. That is what
`runner.make_families` gives for the open lines of that scan now that
q00134 is closed. It was set by hand in the queue (ledger before:
`cases/d21_2026-12-31/ledger_before_q00131_event.sqlite`). The event has
no reading by the AI readers, and the checks on another day and on other
stars in the same half hour wait for the blind search to end; the
satellite check ran and found nothing unusual (closest payload 6.3 degrees
away, as close in 54% of other times that night). It lies in the mobile
satellite downlink band, 2483.5 to 2500 MHz.

`gpscode.apply` now says which lines of an event stay open after a closure,
and `python -m coldcase.gpscode with EVENT LINE...` closes the named ones;
it takes no line along by itself. Totals: 1,283 closed, 264 open; the first
set 632 closed, 137 open signals in 101 events.

## Notes on the six D4 pages (31 December, night)

The six D4 closures of the count above (q00247, q00123, q00125, q00126,
s4a065, s4a226) now carry a hand-written note each
(`coldcase/site_templates/notes/`): in how many readings of which scan the
line is up with the readings levelled (6, 4, 3, 4, 3 and 2 of 16), that the
printed reason, D4's own measure on one reading, says less than that, and
that the closure stands. The three at 1635.93 MHz also name their two
closed and two open neighbours of the same scan. D4 and the reasons its
code prints are not changed: that waits for the blind search to end.


## Parkes 10 cm: a trial on ten event groups (31 December, night)

The survey the project works on has a second half, taken at Parkes between
2.60 and 3.45 GHz. Its hit tables were never published, only the 60 event
groups the survey itself kept (`docs/other-surveys.md`). The trial asks one
thing: do the reader and the rules work on Parkes files as they stand?
`tools/parkes_trial.py` holds the rule, written before anything was
measured: a case is an event group at its strongest hit, its six scans are
the star's target and reference scans in time order, a group is left out
when a file of its six does not answer, and ten of the rest are drawn with
seed 20261231. Of the 60 groups 57 were usable (three had a file that did
not answer). Nothing of it touches the project's records: the cases, their
evidence and a ledger of their own are in `cases/parkes_trial`, the cutouts
in `data/parkes_trial` (2.6 GB), and none of it is on the site or in any
total.

All ten were recovered and all ten closed by the rules as written, with no
change to the code:

| Case  | Star      | MHz      | S/N on the star | S/N off the star  | Closed by |
| ----- | --------- | -------- | --------------- | ----------------- | --------- |
| pks00 | HIP4569   | 2887.999 | 42, 42, 7       | 40, 33, 3         | D1        |
| pks03 | HIP47425  | 3425.667 | 67, 51, 59      | 36, 39, 27        | D1        |
| pks16 | HIP47425  | 3433.780 | 77, 55, 67      | 34, 27, 27        | D1        |
| pks17 | HIP47425  | 3434.381 | 79, 69, 68      | 46, 29, 26        | D1        |
| pks54 | HIP47425  | 3435.287 | 149, 115, 174   | 86, 61, 57        | D1        |
| pks30 | HIP61874  | 3428.916 | 105, 67, 76     | 49, 33, 48        | D1        |
| pks56 | HIP61874  | 3433.820 | 76, 47, 51      | 35, 32, 40        | D1        |
| pks58 | HIP61874  | 3434.479 | 84, 52, 58      | 34, 48, 45        | D1        |
| pks45 | LP944-020 | 3256.854 | 7, 5, 5         | 5, 4, 16          | D1 and D4 |
| pks49 | HIP47780  | 3051.536 | 8, 4, 4         | 3, 4, 5           | D4        |

Eight were found within 4 Hz of the published frequency, pks54 and pks49
within 31 Hz. The files have the resolution of the Green Bank ones (2.79 Hz,
18.25 s, 16 readings a scan), and the `_S` and `_R` names of the archive's
index gave the six scans of every case.

Eight of the ten are steady lines that are as plain off the star as on it:
S/N 26 to 86 in every reference scan but pks00's last. The survey listed
them as events all the same; why its own filter let them pass is not looked
into here. They are also fewer things than eight. Seven lie between 3425.7
and 3435.3 MHz on two stars observed four hours apart on the same day
(MJD 57854.48 and 57854.65): one crowd of lines near 3.43 GHz, seen twice.

The other two are weak (S/N 7 and 8) with fast listed drifts (-2.1 and
-3.2 Hz/s), and their plots show no line. In pks49 the whole 5 kHz window
is bright in the last reading of the scan it was found in, and bands of the
same kind come and go in the other five scans, on the star and off it; D4
closed it as a flash, which is true of the track and says nothing of the
width. In pks45 wide bright bands cross the window in five of the six
scans; D1 closed it by a margin of 3.9 in the last reference scan and D4
noted 55% of the track's power in one reading. A search that adds power
along slanted paths finds a "line" in such a band, and the steeper the path
the more of the band it crosses. No rule of the project says "wide burst".
Whether the same thing sits among the project's own open signals was
counted next; that count is not part of this entry.

What the trial does and does not show. The reader, the six-scan cadence and
the rules run on Parkes files unchanged, at about ten minutes and 250 MB a
case on this connection. Ten cases drawn from the survey's own shortlist say
nothing of what the 4.45 million unpublished hits hold: a search like the
one on Green Bank needs those tables, which were asked for on 31 December
(`docs/data-requests.md`).
