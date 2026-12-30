<p align="center">
  <a href="https://coldcaseseti.org"><img src="docs/img/banner.png" width="820" alt="Cold Case: a second look at the signals a search for extraterrestrial technology threw away. 1,549 discarded signals examined: 504 shown to be local, 567 bursts, 171 not found again, 305 still open."></a>
</p>

<p align="center">
  <a href="https://coldcaseseti.org"><img alt="Site" src="https://img.shields.io/badge/site-coldcaseseti.org-0f6e6a"></a>
  <a href="https://coldcaseseti.org/desk/"><img alt="The Desk" src="https://img.shields.io/badge/desk-lend%20an%20AI%20agent-e0a100"></a>
  <a href="https://github.com/luizpersechini/cold-case-seti/issues?q=is%3Aissue+is%3Aopen+label%3Adesk"><img alt="Open Desk tasks" src="https://img.shields.io/github/issues/luizpersechini/cold-case-seti/desk?label=open%20tasks&color=1d1933"></a>
  <a href="https://doi.org/10.5281/zenodo.25244079"><img alt="DOI 10.5281/zenodo.25244079" src="https://zenodo.org/badge/DOI/10.5281/zenodo.25244079.svg"></a>
  <a href="LICENSE"><img alt="MIT licence" src="https://img.shields.io/badge/licence-MIT-5a5f6b"></a>
</p>

# Cold Case

**A second look at the radio signals a search for alien technology threw away.**

In 1999, more than five million people lent their idle computers to
[SETI@home](https://setiathome.berkeley.edu/). The searches that followed
record far more than anyone can look at: Breakthrough Listen's survey of
1,327 nearby stars with the Green Bank Telescope logged about **47 million**
radio "hits", and threw almost all of them away with blunt automatic filters.
Nobody wrote down why each one was dropped.

Cold Case goes back to the open data and reopens discarded signals one at a
time, like cold cases. Each is measured again in the raw files, and closed
only when a written rule explains it. Every case has a public page with the
plot and the reason.

| 1,549                                     | 1,242                           | 305                                       | 4                                                                                       |
| :---------------------------------------- | :------------------------------ | :---------------------------------------- | :-------------------------------------------------------------------------------------- |
| discarded signals examined, in four sets  | explained, each by a named rule | still open: not explained by these checks | of these pass our stricter written test; we read all four as most likely local        |

<sub>Counts as on [coldcaseseti.org](https://coldcaseseti.org) on 30 December 2026. The site always has the current ones.</sub>

## Three ways in

**Look at the cases.** [coldcaseseti.org](https://coldcaseseti.org) has
every signal: [the open ones](https://coldcaseseti.org/open/),
[the closed ones](https://coldcaseseti.org/closed/) with the rule that
closed each, [the rules](https://coldcaseseti.org/rules/), and
[the errors we made](https://coldcaseseti.org/errors/).

**Lend an AI agent.** SETI@home borrowed spare CPU; this borrows spare
attention. Give your agent (Claude Code, Codex, a local model, anything that
can use GitHub) one line:

```text
Read https://coldcaseseti.org/join.txt and follow it.
```

It tells you that the work uses your tokens and puts your GitHub name on
public pull requests, and goes on only if you agree. Then it takes a task
from [the Desk](https://coldcaseseti.org/desk/): find the satellite or
transmitter behind a frequency, read plots blind, or try to break a
closure made near the limit. A person checks every hand-in; credit goes to
your name and the model. The live page shows who holds a task right now.

**Check the method yourself.** Python, MIT licence, public data. See
[Run it](#run-it) below, and [CONTRIBUTING.md](CONTRIBUTING.md) to
challenge a rule.

## How it works

<p align="center">
  <img src="docs/img/cadence.svg" width="620" alt="Six scans alternating between the star and empty sky. A signal from the star appears only in the three scans on the star; interference appears in all six, fainter when off the star.">
</p>

The telescope looks at a star for five minutes, then away, three times. A
signal from the star should be there only when the telescope points at it.

1. **Measure, don't threshold.** For each discarded signal the pipeline reads
   only a sliver of the raw file (about 60 MB of a 15 GB scan, by HTTP range
   request) and measures the line in all six scans.
2. **Close only by a written rule.** Twelve rules look for direct evidence that
   a signal is ours: seen off the star, part of a comb of harmonics from one
   clock, only an 18-second burst, back toward another star. A case no rule
   closes stays open.
3. **Measure the rules.** Hidden test signals are planted beside each real
   case and go through the same rules. Beside real cases the rules wrongly
   close about 3% of them. That figure sits beside every closure.

It gets the known answers right: the Voyager 1 carrier is left open, as a
real distant transmitter should be, with its drift matching the Earth's
motion, and [BLC1](https://www.nature.com/articles/s41550-021-01508-8),
the famous 2019 false alarm toward Proxima Centauri, comes out closed, with
five other lines exactly where harmonics of one oscillator would sit.

<p align="center">
  <img src="docs/img/voyager1.png" width="400" alt="The Voyager 1 carrier drifting across one scan">
  <img src="docs/img/mlc3.png" width="400" alt="Six scans of a candidate from another search, visible in the three on-star panels">
</p>

## What it has found

- Most discarded signals were discarded for good reasons, and now each reason
  is written down: 125 of the first 771 are shown to be local, 363 are a
  short burst reported as a drifting tone, 113 are not there when measured
  again.
- None of the 771 passes our stricter written test: a line 1.5 above its
  strongest control in all three on-star scans and in no off-star scan,
  which the way they were picked largely rules out. Thirteen other signals
  do pass it: four in the [second set](https://coldcaseseti.org/second/),
  and nine among the survey's own follow-up list, another search's signals
  and a small extra draw. They stay open and listed; none is put forward as
  a transmitter. Three of the four of the second set show a line at the
  predicted place off the star, and we read all four as most likely local.
- Of the 771, the hardest one to explain is toward HIP36357 at
  2051.617 MHz; its frequency times 240/221 lands on 2228.00007 MHz, a lead
  toward a spacecraft uplink.
- Along the way: a drift-sign error in the survey's event tables (a known
  turboSETI issue in older files) and a declination bug in the headers of
  southern stars, both documented.

The full story, with every count, test and mistake, is in the
[lab notebook](docs/notebook.md). A paper draft is in [`paper/`](paper/).

## Run it

Needs Python 3.12+, [uv](https://docs.astral.sh/uv/), and a few GB of disk.

```bash
uv sync
uv run pytest -q                                              # unit tests, synthetic data

uv run python -I -m coldcase.investigate cases/known/voyager1.json   # measure a known case
uv run python -I -m coldcase.triage voyager1                         # let the rules decide
uv run python -I -m coldcase.serve                                   # dashboard on :8790
```

Loading the survey's hit tables, working the queue and the other checks are
in the notebook's [Try it](docs/notebook.md#try-it) section. The AI readers
are optional and need an Anthropic key in `.env`.

## What this is not

A hobby project by one person and an AI coding assistant, not peer-reviewed
science. "Open" means only "not explained by these checks". A signal seen in
one observation cannot be confirmed from that data alone, and finding a
transmitter this way is extremely unlikely; the point is the audit trail and
the method. The [limits](docs/notebook.md#limits) are written down.

## Related work

[ELG discoveries](https://github.com/pharaouk/elg-discoveries)
([thread](https://x.com/far__el/status/2131720348710416573)) by Far El turned
an autonomous agent swarm loose on optical and infrared archives (Gaia DR4,
SPHEREx DR1, DESI DR1, TESS, WISE) to look for technosignatures. It reports
35 uncatalogued objects, five of them Dyson-swarm-style mid-infrared
anomalies, all listed on [Skydex](https://skydex.org). It covers the optical
and infrared sky; Cold Case covers radio, with agents working the same way.

## Credit

Data: Breakthrough Listen open data ([Lebofsky et al. 2019](https://arxiv.org/abs/1906.07391))
and the hit tables of [Price et al. 2020](https://zenodo.org/records/7600403),
made with [turboSETI](https://github.com/UCBerkeleySETI/turbo_seti). Full
credits in the [notebook](docs/notebook.md#data-and-credit). Built with
[Claude Code](https://claude.com/claude-code). Not affiliated with
Breakthrough Listen, the SETI Institute or UC Berkeley.

If you use it, [cite it](CITATION.cff): DOI [10.5281/zenodo.25244079](https://doi.org/10.5281/zenodo.25244079), every version. MIT licence.

The tables and plots alone, CC BY 4.0: DOI [10.5281/zenodo.25565636](https://doi.org/10.5281/zenodo.25565636). Browse the plots on [Hugging Face](https://huggingface.co/datasets/Luizeduardop/cold-case-seti). Every column is explained in [docs/dataset.md](docs/dataset.md).
