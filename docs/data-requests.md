# Data requests: all seven sent

Written on 31 December 2026, after `docs/other-surveys.md`: requests for data
that the searches listed there do not publish. Luiz approved each one, most
after reading its exact text, before it went.

Sent on 31 December 2026 from Luiz's Gmail, each on his instruction and with
the text below unchanged: request 1 to `bsrc@berkeley.edu` (Draft 1), request 2
to `jlm@epss.ucla.edu` (Draft 2), request 3 to `ctremblay@seti.org` (Draft 3),
request 4 to `daniel.czech@physics.ox.ac.uk` (Draft 4), request 5 to
`zdd@dzu.edu.cn` and `tjzhang@bnu.edu.cn` (Draft 5), request 6 to
`ojohnson@caltech.edu` (Draft 6) and request 7 to
the Sardinia paper's corresponding author (Draft 7). No answer yet to any.

The addresses are those printed on the papers or on the authors' own pages;
the table says where each was read. The table's "Ask" column is the plan made
before writing; the drafts hold the words that were sent.

## Who

| #   | To                                                              | Ask                                                                                                                                                                                                                                                                     | Address printed                                                                                                                                                                                                                                                             |
| --- | --------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1   | Berkeley SETI Research Center, Breakthrough Listen              | (a) the turboSETI hit files of the Parkes 10 cm part of Price et al. 2020 (4.45 million hits); (b) where the Parkes files listed under `blpd8.ssl.berkeley.edu/dl2/` went; (c) the hit files of the galaxies (Choza et al. 2024) and TESS (Traas et al. 2021) searches. | `bsrc@berkeley.edu`, on seti.berkeley.edu's "page not found" page (seen by me)                                                                                                                                                                                              |
| 2   | UCLA SETI, Jean-Luc Margot                                      | Whether dynamic spectra, or raw data for a handful of scans, can be shared for detections already in their public tables.                                                                                                                                               | `jlm@epss.ucla.edu`, on his UCLA contact page (seen by me)                                                                                                                                                                                                                  |
| 3   | SETI Institute, Chenoa Tremblay (COSMIC, Allen Telescope Array) | Hits and the saved cut-outs ("stamps") for one published data set: LTT 3780, or the 15 April 2023 COSMIC test field.                                                                                                                                                    | `ctremblay@seti.org`, on arXiv 2607.07182                                                                                                                                                                                                                                   |
| 4   | Breakthrough Listen at Oxford, Daniel Czech (MeerKAT)           | Hits with their cut-outs for one published MeerKAT field; whether cut-outs exist for the public comet hit files.                                                                                                                                                        | `daniel.czech@physics.ox.ac.uk`, on arXiv 2607.23651                                                                                                                                                                                                                        |
| 5   | FAST group, Dan-Dan Zhang and Tong-Jie Zhang                    | The candidate tables and HDF5 products the K2-18 paper offers on request.                                                                                                                                                                                               | `zdd@dzu.edu.cn` and `tjzhang@bnu.edu.cn`, marked as the corresponding authors on the K2-18 paper, arXiv 2612.05154 (seen by me; the first looks like Dan-Dan Zhang's, by the initials). `taozhenzhao@dzu.edu.cn` is printed on the group's earlier paper, arXiv 2509.06310 |
| 6   | Owen Johnson (LOFAR), now at Caltech                    | The per-hit lists (frequency, drift, S/N) and whether the filterbank files are kept.                                                                                                                                                                                    | `ojohnson@caltech.edu`, from his own contact page (seen by me); arXiv 2310.15704 prints no address, and he has since moved to Caltech                                                                                                                                                              |
| 7   | Sardinia (Manunza et al. 2025)                                  | Hit tables and spectra of the 72 TESS targets.                                                                                                                                                                                                                          | The corresponding author's personal address, printed on the first page of arXiv 2410.09288 (seen by me) and not repeated here. The paper has no data statement that I could find                                                                                                  |

Request 1 is the one that changes what the project can do next: it costs
them a few small files, and it would turn the Parkes trial into a full set
like the Green Bank one. The others ask for data that was never public, so
expect slower answers or none.

## Draft 1: Berkeley

Subject: Parkes 10 cm hit files of Price et al. 2020, and a broken archive folder

> Hello,
>
> I run Cold Case (coldcaseseti.org, code at
> github.com/luizpersechini/cold-case-seti), a hobby project that goes back
> through the hits your 2020 nearby-star survey discarded. It measures each
> one again in the public fine-resolution files and closes it only when a
> written rule explains it. It is not affiliated with Breakthrough Listen and
> makes no claim of a detection. Thank you for publishing the data that makes
> it possible.
>
> Three questions about the open data:
>
> 1. The Zenodo record of the survey (7600403) holds the turboSETI `.dat`
>    files for Green Bank L and S band. Are the `.dat` files of the Parkes
>    10 cm observations available as well? I found only the 60 event groups
>    of `pks10cm2019_events.csv`.
> 2. The open data API lists 1,049 Parkes files under
>    `http://blpd8.ssl.berkeley.edu/dl2/` (for example
>    `Parkes_58026_39148_HIP105090_R_fine.h5`). The ones I tried answer 404.
>    Have they moved?
> 3. Are the turboSETI hit files of the 97-galaxies search (Choza et al. 2024) and of the TESS targets (Traas et al. 2021) available?
>
> I can take them in any form, and will credit them as you prefer.
>
> Thank you,
> Luiz Persechini

## Draft 2: UCLA

To: `jlm@epss.ucla.edu`. Sent 31 December 2026 after Luiz approved this text.

Subject: Request: spectra for a few detections in the UCLA SETI tables

> Hello Professor Margot,
>
> I run Cold Case (coldcaseseti.org, code at
> github.com/luizpersechini/cold-case-seti), a hobby project that re-examines
> narrowband detections that radio technosignature searches discarded: it
> measures each one again in the spectra and closes it only when a written
> rule explains it. So far it has worked on Breakthrough Listen's public
> Green Bank data. It is not peer-reviewed and makes no claim of a detection.
>
> Thank you for publishing every detection of your Green Bank searches, the
> rejected ones included, in the 2016 to 2023 tables on Dryad.
>
> What the method needs beyond the tables is the spectra around a detection,
> in the scans of the source and of the other source of its pair. I
> understand from your 2021 paper that the group preserves the raw voltage
> data. Would it be possible to share dynamic spectra, or the raw data, for a
> small number of scans, for example one pair of sources from one observing
> session? A single session would be enough to test whether the rules written
> for Breakthrough Listen's data hold on yours.
>
> Anything you send would be used only for this, credited as you prefer, and
> not passed on without your agreement.
>
> Thank you,
> Luiz Persechini

## Draft 3: SETI Institute

To: `ctremblay@seti.org`, printed for the first author on arXiv 2607.07182
(seen by me). Sent 31 December 2026 after Luiz approved this text.

Subject: Request: hits and cut-outs from the LTT 3780 search

> Hello Dr. Tremblay,
>
> I run Cold Case (coldcaseseti.org, code at
> github.com/luizpersechini/cold-case-seti), a hobby project that re-examines
> narrowband detections that radio technosignature searches discarded: it
> measures each one again in the spectra and closes it only when a written
> rule explains it. So far it has worked on Breakthrough Listen's public
> Green Bank data. It is not peer-reviewed and makes no claim of a detection.
>
> Your paper on LTT 3780 with the Allen Telescope Array and the VLA
> (arXiv:2607.07182) says the voltage, filterbank or database information
> around each hit can be made available on request. Could you share, for that
> search or a part of it, the list of hits (frequency, drift rate, S/N, beam,
> time) and the filterbank data around them? The hits your interference
> filters rejected are as useful to me as the ones you kept, since the method
> is about the rejected ones. A single observing session would be enough to
> test whether rules written for single-dish on/off data hold on multi-beam
> data.
>
> Anything you send would be used only for this, credited as you prefer, and
> not passed on without your agreement.
>
> Thank you,
> Luiz Persechini

## Draft 4: Oxford, MeerKAT

To: `daniel.czech@physics.ox.ac.uk`, printed as the contact e-mail on arXiv
2607.23651 (seen by me). Sent 31 December 2026 after Luiz approved this text.

Subject: Request: MeerKAT hits and stamps for one field

> Hello,
>
> I run Cold Case (coldcaseseti.org, code at
> github.com/luizpersechini/cold-case-seti), a hobby project that re-examines
> narrowband detections that radio technosignature searches discarded: it
> measures each one again in the spectra and closes it only when a written
> rule explains it. So far it has worked on Breakthrough Listen's public
> Green Bank data. It is not peer-reviewed and makes no claim of a detection.
>
> Your paper on Breakthrough Listen's commensal survey with MeerKAT
> (arXiv:2607.23651) says the data underlying it will be shared on request.
> Could you share, for one pointing or a small number of them, the hits
> (frequency, drift rate, S/N, beam, time) together with the stamps or
> spectra recorded around them? The hits your filters rejected are as useful
> to me as the ones kept, since the method is about the rejected ones. One
> pointing would be enough to test whether rules written for single-dish
> on/off data hold on multi-beam data.
>
> A second, smaller question: the hit files of comet 3I/ATLAS at
> bldata.berkeley.edu/ATLAS/MeerKAT/ are public, which is a great help. Are
> stamps or spectra for those hits available as well?
>
> Anything you send would be used only for this, credited as you prefer, and
> not passed on without your agreement.
>
> Thank you,
> Luiz Persechini

## Draft 5: FAST

To: `zdd@dzu.edu.cn` and `tjzhang@bnu.edu.cn`, the two authors marked as
corresponding on arXiv 2612.05154 (seen by me). Sent 31 December 2026 after Luiz
approved this text.

Subject: Request: candidate tables and HDF5 products of the K2-18 search

> Dear Dan-Dan Zhang and Tong-Jie Zhang,
>
> I run Cold Case (coldcaseseti.org, code at
> github.com/luizpersechini/cold-case-seti), a hobby project that re-examines
> narrowband detections that radio technosignature searches discarded: it
> measures each one again in the spectra and closes it only when a written
> rule explains it. So far it has worked on Breakthrough Listen's public
> Green Bank data. It is not peer-reviewed and makes no claim of a detection.
>
> Your paper on the track-score filtering of the FAST observations of K2-18
> (arXiv:2612.05154) says the derived candidate tables and the HDF5 intensity
> products are available from the corresponding authors on request. Could you
> share them for one of the three observations? What I need is the table of
> initial hits of the central beam, the discarded ones included, and the
> HDF5 products of that beam and of the six reference beams. If the full
> products are too large, the parts around a few hundred hits would do.
>
> One observation would be enough to test whether rules written for
> single-dish on/off data hold on FAST's multibeam data.
>
> Anything you send would be used only for this, credited as you prefer, and
> not passed on without your agreement.
>
> Thank you,
> Luiz Persechini

## Draft 6: LOFAR

To: `ojohnson@caltech.edu`. His own contact page, owenjohnson.dev/contact,
gives it as `ojohnson "at" caltech.edu` (seen by me); his public ORCID record
links that site. He moved from Trinity College Dublin to Caltech in 2026.
Sent 31 December 2026 after Luiz approved this text. The paper does not offer its
data.

Subject: Request: turboSETI hits and filterbank data from the dual-site LOFAR search

> Dear Owen Johnson,
>
> I run Cold Case (coldcaseseti.org, code at
> github.com/luizpersechini/cold-case-seti), a hobby project that re-examines
> narrowband detections that radio technosignature searches discarded: it
> measures each one again in the spectra and closes it only when a written
> rule explains it. So far it has worked on Breakthrough Listen's public
> Green Bank data. It is not peer-reviewed and makes no claim of a detection.
>
> I am writing about your dual-site search with the Irish and Swedish LOFAR
> stations at 110 to 190 MHz (AJ 2023, arXiv:2310.15704). My rules were
> written for on/off scans with one dish; yours rejects by comparing two
> stations at the same moment, and I would like to learn whether the method
> can be carried over to that. I know the paper does not promise its data, so
> please take this as a question, not an expectation.
>
> Would it be possible to share the turboSETI hit files of both stations for
> the 44 pointings, and the fine-resolution filterbank files of both stations
> for a few of them? If the filterbank files are too large or no longer kept,
> the hit files alone would already be useful. If someone else holds the
> data, I would be grateful to know whom to ask.
>
> Anything you send would be used only for this, credited as you prefer, and
> not passed on without your agreement.
>
> Thank you,
> Luiz Persechini

## Draft 7: Sardinia

To: the personal address printed for the corresponding author on the first
page of arXiv 2410.09288 (seen by me); it is not repeated here. Sent 31 December 2026 after Luiz
approved this text. The paper does not offer its data.

Subject: Request: turboSETI hits and spectra from the Sardinia survey

> Dear Lorenzo Manunza,
>
> I run Cold Case (coldcaseseti.org, code at
> github.com/luizpersechini/cold-case-seti), a hobby project that re-examines
> narrowband detections that radio technosignature searches discarded: it
> measures each one again in the spectra and closes it only when a written
> rule explains it. So far it has worked on Breakthrough Listen's public
> Green Bank data. It is not peer-reviewed and makes no claim of a detection.
>
> I am writing about your survey with the Sardinia Radio Telescope at 6 and
> 18 GHz (Acta Astronautica 2025, arXiv:2410.09288). Its design is the one my
> method was written for: six scans, on and off the target, searched with
> turboSETI. I know the paper does not promise its data, so please take this
> as a question, not an expectation.
>
> Would it be possible to share the turboSETI hit files of the 72 TESS
> targets (the paper counts 64,436 hits), and the fine-resolution filterbank
> files of a few of those targets, all six scans of each? If the filterbank
> files are too large or no longer kept, the hit files alone would already be
> useful. If someone else holds the data, I would be grateful to know whom to
> ask.
>
> Anything you send would be used only for this, credited as you prefer, and
> not passed on without your agreement.
>
> Thank you,
> Luiz Persechini

## How they were sent

- Luiz approved each text and address. The addresses of requests 1 to 5 and 7
  were read on the pages named in the table, and request 6's on the author's
  own contact page.
- Sent from Luiz's own address, with his go-ahead for each one.
- The Berkeley draft quotes one 404 file name as an example; eight files of
  that folder were tried, all failed.
