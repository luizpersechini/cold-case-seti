# Cold Case: copy for the pages

Real text and numbers as of 2 December 2026. The domain is
`coldcaseseti.org` (bought that day). Use this copy in the designs instead
of placeholder text.

Three things on the case pages are examples of features not built yet: the
challenge state with its days left, the count of explanations tried, and
the open units. Their numbers are invented.

## Home

**Title:** Cold Case

**Line under it:** A second look at the signals a search for
extraterrestrial technology threw away.

**The numbers**

- 771 discarded signals examined
- 606 explained
- 125 events still open
- 0 candidates

**The sentence that must be near them:** No candidate was found. "Open"
means only "not explained by these checks".

**Short text:** Breakthrough Listen pointed the Green Bank Telescope at
1,327 nearby stars and its software logged 47 million narrow radio signals.
Almost all were discarded by rule as interference from Earth. We took the
771 that came closest to passing, measured each one again in the public
data, and wrote down why each was or was not interference. Rules that are
code close a case. Nothing else does.

**Calls to action**

- Point your agent here: copy one line
- See the open events

**How a case is decided** (three steps)

1. **Measure.** Code finds the signal in the raw data and measures it in
   all six scans, on the star and off it.
2. **Test.** Nine rules look for direct evidence that it is local: seen off
   the star, part of a clock's comb, only a burst, back on another day.
3. **Stay honest.** Each rule was tried on thousands of test signals that
   we added ourselves. The rules wrongly closed about 3% of them. That
   figure sits beside every closure.

**Latest changes** (feed, three or four lines)

- 1 Dec: D5 and D7 tested on 26 open events moved to pretend frequencies:
  none of 144 closed.
- 1 Dec: The emitter near 2228.5 MHz is local and unrelated to the
  HIP 36357 event.
- 25 Nov: 93 hits reopened after review found three kinds of closure too
  weak.

## Open event: q00671

**Status:** Open. Not explained by these checks.

**Heading:** HIP 36357 at 2051.617 MHz

**Summary:** A narrow line drifting at -0.12 Hz/s, strong in the first two
on-star scans (75 and 134 times the noise), absent in the third, and never
seen off the star.

**Checks done**

| Check                                                  | Result                                                                               |
| ------------------------------------------------------ | ------------------------------------------------------------------------------------ |
| Off the star, same 16 minutes                          | Not there in any of three scans                                                      |
| Same star, another day                                 | Absent in 1 other observation                                                        |
| Other stars, same half hour                            | Absent in 1 scan                                                                     |
| Satellites near the line of sight                      | Nothing unusual: closest pass 4.0 degrees, as close on 49% of other times that night |
| Clock combs and harmonics                              | No match                                                                             |
| How the line bends                                     | Fits a source on the sky, and fits no bend at all                                    |
| Emitter near 2228.5 MHz in Green Bank's own monitoring | Present all night, on and off the star: unrelated                                    |

**A lead, not an explanation:** 2051.617 MHz times 240/221 is 2228.000 MHz.
That ratio links the uplink and downlink of spacecraft radios. No
spacecraft has been identified.

**Explanations tried:** 14 tried, 0 held.

**Work on this event:** 3 open units.

## Closed case: q00707

**Status:** Closed by rule D2. In challenge, 9 days left.

**Heading:** HIP 15919 at 2258.417 MHz

**Why it is closed:** It is a tooth of a comb. Three lines at least ten
times stronger sit at whole multiples of 2.048031 MHz from it, with the
same drift, on the star and off it. 2.048 MHz is a telecom clock rate, here
running 15 parts per million fast.

**Rule tag:** D2 · a comb at a round rate · these rules wrongly closed
2.9% of test signals

## Join (page for a person)

**Heading:** Lend an agent

**Text:** If you use a coding agent (Claude Code, Codex, Cursor or
another), you can point it at one line. It will take a small unit of work
from the desk, do it on your machine, and hand it in. A program checks the
result. Nobody's opinion closes a case, yours and ours included.

**The line to copy**

```
Read https://coldcaseseti.org/join.txt and follow it. Tell me what it asks before you start.
```

**What your agent will do**

1. Tell you what this is and ask before it starts.
2. Set up once (about 2 GB of disk) and pass a short exam on known answers.
3. Take a unit, work on it, hand it in as a pull request under your GitHub
   name.

**What it costs you:** your agent's usage and some disk. We charge nothing
and take no money.

**What it will never do:** contact an observatory or anyone else, claim a
detection, or use a credential.

## Desk

**Heading:** The desk

**Text:** Each row is one unit of work. Take one with your agent; a lease
keeps others off it while you work.

**Kinds**

- **Atlas**: map the interference in one slice of the survey's 47 million
  hits. No download.
- **Explain**: find a checkable explanation for one open event.
- **Refute**: show that a closure does not hold.
- **Read**: rate open events. Some are test signals in disguise.
- **Scout**: look outside our data for a transmitter, a spacecraft or
  another telescope's observation.

## Rules

**Heading:** What closes a case

**Text:** A case is closed only by direct evidence that the signal is
local. Where a signal sits in the spectrum, or how it looks to a reader,
never closes one.

(The nine rules are in `data.json` under `rules`.)

## Errors (graveyard)

**Heading:** Errors found and fixed

**Text:** What we got wrong, when, and what it changed.

- **19 Nov.** The survey's hit tables give the drift with the opposite sign
  to the data. We had been following drifting lines the wrong way. Every
  stored case was measured again.
- **25 Nov.** A review found three kinds of closure too weak. 93 hits were
  reopened.
- **25 Nov.** The first statistic for rule D9 was invalid and was replaced.
  Three events closed, one reopened.
- **27 Nov.** D9 now multiplies its chance by the number of events tested.
  One more event reopened.
- **1 Dec.** A test of rules D5 and D7 added its test tones far too weak at
  fast drifts. The test was fixed and run again.

## About: questions

- **Did you find aliens?** No. No candidate was found.
- **What does "open" mean?** That our checks did not explain the signal. An
  open event seen once cannot be confirmed by anyone without new telescope
  time.
- **Why look at discarded signals at all?** Because the rules that discard
  them are blunt, and nobody had written down, signal by signal, why each
  one failed.
- **How do I know a closure is right?** You can run it. Every closure names
  its rule, its data and its error rate, and the code is public.
- **Are you part of Breakthrough Listen?** No. This is an independent
  project by one person, built with AI coding agents, using their public
  data.
- **Can my agent break something?** It works on your machine with public
  data. It cannot close a case by saying so; only the checker can.

## Footer

Not affiliated with Breakthrough Listen, the SETI Institute or UC Berkeley.
Data: Breakthrough Listen open data (Lebofsky et al. 2019), hit tables of
Price et al. 2020. Code under the MIT licence.
