# Other searches Cold Case could re-examine

Checked on 31 December 2026. Question: which technosignature searches, besides
Breakthrough Listen's Green Bank L and S band nearby-star survey, publish data
that the existing method can work on?

The method needs three things from a search:

- (a) a public list of detections, the discarded ones included;
- (b) public spectra of the same scans, a few Hz and tens of seconds fine,
  readable in part over HTTP;
- (c) scans on and off the target, or another way to tell a local transmitter
  from the sky.

## Short answer

Nothing outside Breakthrough Listen's own archive can be re-examined today.
FAST, MeerKAT, the VLA's COSMIC, the Allen Telescope Array, LOFAR, Sardinia and
SETI@home publish counts in papers and keep the data ("on request", or not
stated). UCLA publishes every detection but no spectra.

Inside Breakthrough Listen's archive there is more than the project uses: the
Parkes half of the same 2020 survey, and the S, C and X band scans of the
galaxies and TESS stars. None of it comes with a full hit table, so each would
run the way the blind search of galaxies does: Cold Case makes its own hits.

## How to read the sources

- **S** = seen in this session at the survey's own page, index or repository.
- **H** = read at the primary source by a helper agent in this session, not
  checked again by me.
- **M** = from memory or not a primary source.

## Candidates

| Search                                                                   | (a) Hits public                                                                                                                                                                                                                                                     | (b) Spectra public                                                                                                                                                                                                                                                                                                | (c) On/off                                                                                                                                            | What is there                                    | Terms                                                                             | Code to change                                                                                          |
| ------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------ | --------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------- |
| **BL Parkes, 10 cm**, 2.60 to 3.45 GHz (Price et al. 2020)               | Only the 60 event groups (77 events, 20 stars), 11 kB CSV. The 4.45 million hits are not published. S                                                                                                                                                               | Yes. 6,890 fine-resolution HDF5 files, 88 TB, 188 stars; same layout as Green Bank (2.79 Hz, 18.25 s, 16 steps, one coarse channel per chunk). Range requests answer. 1,049 of the files are in a folder that answers 404. S                                                                                      | Yes: target `_S`, reference `_R`, six scans. 1,010 six-scan observations found in the index (the paper says 966); 869 have all six files reachable. S | 12 GB per scan                                   | Hit tables CC BY 4.0 (Zenodo 7600403). No licence stated for the archive files. S | Small for the reader, medium overall. See trial 1.                                                      |
| **BL Parkes, ultra-wide receiver**, 0.7 to 4 GHz, 2019 on                | None. S                                                                                                                                                                                                                                                             | Yes, sigproc filterbank per recorder node, 2.4 GB each. At least 8,892 files for HIP stars (the index stops at 10,000 rows). This is the data BLC1 came from. S                                                                                                                                                   | Yes, `_S` / `_R`. S                                                                                                                                   | Not counted                                      | Not stated                                                                        | The filterbank reader exists (used for BLC1). No hits, no paper for the stars, ten node files per scan. |
| **BL Green Bank, C and X band, nearby stars**                            | None. S                                                                                                                                                                                                                                                             | Almost none. The public index holds 21 six-scan observations with a star as target at C band and 25 at X; the rest of its C and X files are galaxies with stars as the off scans. Painter et al. 2025 analysed 1,971 and 2,309 such observations, so most are not public. S (index copy of 9 December), H (paper) | Yes                                                                                                                                                   | -                                                | -                                                                                 | Not available to work on.                                                                               |
| **BL galaxies** (Choza et al. 2024), L, S, C, X                          | None. The paper counts 6.03 million hits and 1,519 events; its journal tables are galaxy properties. S, H                                                                                                                                                           | Yes. 30,314 fine-resolution HDF5 files, about 136 TB, one 3.1 GB file per recorder node. S                                                                                                                                                                                                                        | Yes, galaxy and HIP stars in turn. About 180 observations at C band and 160 at X in the index. S                                                      | L band already searched by `tools/bl_extra.py`   | Not stated                                                                        | Very small: the band filter in `tools/bl_extra.py` and the band lists in triage. See trial 2.           |
| **BL TESS targets** (Traas et al. 2021, Franz et al. 2022), L, S, C, X   | None. Traas counts 249,532 hits, 651 candidates. H                                                                                                                                                                                                                  | Yes. 47 TIC stars, about 80 fine files per band, in `bl_tess/`. S                                                                                                                                                                                                                                                 | Yes                                                                                                                                                   | Stars, so the star rules apply                   | Not stated                                                                        | As for the galaxies.                                                                                    |
| **BL Galactic centre** (Gajjar et al. 2021), C band                      | None. H                                                                                                                                                                                                                                                             | Yes. 221 filterbank files, 17 TB, 20 fields. The Parkes part was not located. S                                                                                                                                                                                                                                   | On/off pairs. H                                                                                                                                       | 1.9 GB and up per file                           | Not stated                                                                        | Filterbank reader works; one request per time step, slow. Crowded field, poor fit for the rules.        |
| **Comet 3I/ATLAS set** (2025), four telescopes                           | MeerKAT only: four JSON files, 70 to 197 MB, just over 2 million hits in the November file, with frequency, drift, S/N and beam. S, H                                                                                                                               | Green Bank (1,296 HDF5 files), Parkes and Allen Telescope Array folders. No spectra for the MeerKAT hits. S                                                                                                                                                                                                       | Green Bank yes (`_OFF` scans). MeerKAT: by beam. S                                                                                                    | One target                                       | Not stated                                                                        | A test bed, not a survey. Already listed in `docs/desk-plan.md`.                                        |
| **UCLA SETI** (Margot et al. 2018 to 2023), Green Bank, 1.15 to 1.73 GHz | Yes, all detections with the flag of the test each failed. 8 CSV files, 9.0 GB, 82 million rows by the papers' count. 2016 to 2019 open on Zenodo (3897303, 3969036, 4023234), range requests answer. 2020 to 2023 on Dryad, download refused without a login. S, H | No. The group keeps raw voltages and does not publish spectra. H                                                                                                                                                                                                                                                  | Two scans of 150 s per star, stars in pairs A-B-A-B. H                                                                                                | 14 + 12 + 31 + 62 targets                        | CC0. S                                                                            | Cannot be re-measured. Useful as a second witness. See trial 3.                                         |
| **Enriquez et al. 2017**, Green Bank L band                              | Yes: 28.9 million hits with the pipeline's flags, about 10 GB CSV. H                                                                                                                                                                                                | The same files Cold Case already reads                                                                                                                                                                                                                                                                            | Yes                                                                                                                                                   | 692 stars                                        | CC BY 4.0. H                                                                      | Same survey, earlier pass. Already listed in `docs/desk-plan.md`.                                       |
| **LOFAR** (Johnson et al. 2023)                                          | No list of hits. Two journal tables with hit counts per pointing and per star (6 kB and 219 MB). H                                                                                                                                                                  | No. H                                                                                                                                                                                                                                                                                                             | Two stations at once instead of on/off. H                                                                                                             | 44 pointings, 23,630 hits                        | Article CC BY 4.0. H                                                              | No data to work on.                                                                                     |
| **FAST** (Zhang 2020, Tao 2022, later)                                   | No. One 2026 paper offers tables on request. H                                                                                                                                                                                                                      | No. Released data sit on FAST's own cluster, behind an account. H                                                                                                                                                                                                                                                 | 19 beams at once. H                                                                                                                                   | 7.5 Hz, 10 s                                     | -                                                                                 | No data to work on.                                                                                     |
| **MeerKAT, BLUSE**                                                       | Only the comet files above. Papers: on request. H                                                                                                                                                                                                                   | No. H                                                                                                                                                                                                                                                                                                             | Many beams at once. H                                                                                                                                 | 6.3 million hits in the galaxy-cluster paper     | -                                                                                 | No data to work on.                                                                                     |
| **COSMIC at the VLA**                                                    | No. On request to the lead author. H                                                                                                                                                                                                                                | No. H                                                                                                                                                                                                                                                                                                             | Six beams at once. H                                                                                                                                  | About 2 million hits in the latest paper         | -                                                                                 | No data to work on.                                                                                     |
| **Allen Telescope Array**                                                | No. H                                                                                                                                                                                                                                                               | Only six comet nights in Berkeley's folder, filterbank by its folder names, not opened. S                                                                                                                                                                                                                         | Beam on and beam off target. H                                                                                                                        | 25 million hits (TRAPPIST-1), 74 million (comet) | -                                                                                 | No data to work on.                                                                                     |
| **MWA**                                                                  | No. H                                                                                                                                                                                                                                                               | Raw data in the MWA archive, account needed. H                                                                                                                                                                                                                                                                    | -                                                                                                                                                     | Images at 10 kHz, not a drift search             | CC BY-NC 4.0. H                                                                   | Wrong kind of data.                                                                                     |
| **uGMRT**                                                                | Nothing found beyond a 2022 conference abstract. H                                                                                                                                                                                                                  | -                                                                                                                                                                                                                                                                                                                 | -                                                                                                                                                     | -                                                | -                                                                                 | -                                                                                                       |
| **Sardinia, Medicina** (Manunza et al. 2025)                             | No. 172,171 hits counted in the paper. H                                                                                                                                                                                                                            | No. H                                                                                                                                                                                                                                                                                                             | Yes, three on and three off. H                                                                                                                        | 72 TESS stars and the Galactic centre            | -                                                                                 | No data to work on.                                                                                     |
| **SETI@home, final analysis** (2025)                                     | No. 12.1 billion detections; the web pages for them are offline. H                                                                                                                                                                                                  | No. About 1 PB kept, no public access stated. H                                                                                                                                                                                                                                                                   | Seven beams, drift scans. H                                                                                                                           | -                                                | -                                                                                 | No data to work on.                                                                                     |

Parkes is not in `data/derived/work/hits.duckdb`: the database's 26,607 scan
files all come from Green Bank L and S band folders (opened read-only). S

## Recommendation

**1. Parkes 10 cm, the other half of the survey already in use.** It is the
only candidate with (b) and (c) in full and a piece of (a). Same paper, same
file layout, a different telescope and the southern sky, so a line that both
sites show at one frequency would be worth knowing about.

First trial: the 60 published event groups as cases. 56 of them map to a file
in the index by day and second (the other four are not HIP stars and were not
looked up); 2 of the 56 are in the folder that answers 404. The trial was
started the same day on ten of the groups with `tools/parkes_trial.py`, which
keeps its downloads, cases and ledger apart from the project's own.

- Download: about 0.3 GB per case (six scans, one coarse channel each,
  estimated from the file size, not measured), so about 3 GB for ten cases and
  17 GB for all.
- Code: a loader for `pks10cm2019_events.csv`; a lookup beside
  `remote.url_for_scan`, since the archive names these files
  `Parkes_<day>_<second>_<target>_fine.h5`; the six scans taken from the index
  instead of the hit database (the rule in `db.find_cadences` works on `_S` /
  `_R` names as it is); Parkes stars and the reference positions in
  `coldcase/positions.py`; band lists for 2.6 to 3.45 GHz in triage. The rules
  that need the hit tables cannot run, as in the blind search.
- Two header faults in the one file opened (HIP57443): the declination reads
  -39.4997 where the star is near -40.50 (catalogue value from memory), which
  is the packing fault already fixed for Green Bank, and the telescope number
  is Green Bank's.
- Time: one to two days. My estimate.

Second step, if the first works: a blind search over a sample of blocks, as
`tools/bl_extra.py` does. About 30 GB per 100 blocks. A few days, mostly to
make that tool work on something other than Green Bank galaxy folders.

**2. The blind search of galaxies, widened to S, C and X band, and to the
TESS stars.** No new reader and no new archive. By the galaxies paper's
counts, C and X band hold five to eight times fewer hits per MHz and
observation than L band (H), and the TESS stars bring back the rules written
for stars.

- Download: about 0.3 GB per block, 30 GB per 100 blocks.
- Code: the filters `center_freq < 2000` and `in_band` in `tools/bl_extra.py`,
  and the satellite-band lists. S band can use the hit tables as a record of
  busy frequencies, as L band does. C and X have no such record.
- Time: one day to the first blocks. My estimate.

**3. UCLA's tables as a second witness, not as cases.** Another team's
pipeline on the same telescope in the same band, one or two days a year from
2016 to 2023, with every rejected detection kept. It cannot be re-measured,
but it can say whether the frequency of an open L-band signal was busy on
those days.

- Download: 0.64 GB for 2016, 4.6 GB for the four open files.
- Code: one loader into DuckDB. Nothing in `coldcase/` changes.
- Time: half a day. My estimate.

Both trials that download spectra draw on the cutout budget (90 GB cap in
`coldcase/remote.py`) that the running search is using, so they need Luiz's
word and a free share of it.

Getting data from FAST, MeerKAT, COSMIC, the Allen Telescope Array or
Sardinia means writing to the authors. That is Luiz's decision; nobody was
contacted for this note. The requests he sent afterwards, on 31 December 2026,
are in `docs/data-requests.md`.

## Seen along the way

Two other people published re-examinations of Breakthrough Listen data on
Zenodo this month: a search for narrowband flashes with its results database
(record 25506374) and a re-check of 59 published signals of interest
(record 25209489). Not opened beyond the record pages. S

## Not verified

- Whether the full Parkes hit tables exist anywhere public. Not in Zenodo
  7600403 by its file names, not on the survey's release page.
- The folder that answers 404: 8 of its 1,049 files were tried, all failed.
  The files may have moved.
- The cost of a Parkes cutout and the speed of the Parkes hosts. Only headers
  were read.
- Where the Parkes reference scans point. The paper says 0.5 degrees away;
  the index's declination column holds values that cannot be right.
- Parkes multibeam files: the one opened holds a single time step. Not
  understood, left out of the table.
- Counts above the index's limit of 10,000 rows per query. The Green Bank
  counts by band come from the project's own copy of the index
  (`cases/bl_extra/catalogue.json`, 9 December), HDF5 files only.
- Table 4 of the galaxies paper was not opened; Table 5 is galaxy properties.
- UCLA: row counts are the papers', the files were not downloaded; the Dryad
  refusal was a helper's test; whether NRAO's archive holds their raw data
  was not checked.
- Everything marked H, including the arXiv numbers behind it, which are in
  the session's notes and not in this file.
- FAST's released area, I-LOFAR's own archive, the GMRT archive (connection
  failed), the Kaggle 2021 contest data, setiQuest, and the sites of NenuFAR,
  Effelsberg, PANOSETI, VERITAS and LaserSETI were not opened or not reached.
- The time estimates. They are guesses.

## Sources

- Breakthrough Listen file index: `http://seti.berkeley.edu/opendata/api/query-files`,
  `list-telescopes`, `list-targets`
- 2019 release and event tables: `http://seti.berkeley.edu/listen2019/opendata.html`
- Hit tables of Price et al. 2020: <https://zenodo.org/records/7600403>
- Price et al. 2020: <https://arxiv.org/abs/1906.07750>
- Galaxies: <https://seti.berkeley.edu/galaxies/>, <https://bldata.berkeley.edu/galaxies/>,
  <https://arxiv.org/abs/2312.03943>
- Galactic centre: <https://arxiv.org/abs/2104.14148>
- TESS targets: <https://arxiv.org/abs/2101.11137>
- Painter et al.: <https://arxiv.org/abs/2412.05786>
- Comet set: <https://bldata.berkeley.edu/ATLAS/>
- 2017 survey: <https://seti.berkeley.edu/lband2017/>
- UCLA: <https://zenodo.org/records/3897303>, <https://zenodo.org/records/3969036>,
  <https://zenodo.org/records/4023234>, <https://datadryad.org/dataset/doi:10.5061/dryad.wm37pvn0b>,
  <https://arxiv.org/abs/2308.02712>
- LOFAR: <https://arxiv.org/abs/2310.15704>
- Sardinia: <https://arxiv.org/abs/2410.09288>
- SETI@home: <https://arxiv.org/abs/2506.14737>
- MWA: <https://arxiv.org/abs/2408.10372>
- FAST data policy: <https://fast.bao.ac.cn/cms/article/129/>
