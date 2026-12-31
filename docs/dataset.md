> The dataset's README. `tools/export_dataset.py` fills in the {names} and drops this line; `tools/export_huggingface.py` then builds the Hugging Face copy, which each new version has to update too.

# Cold Case: a second look at discarded radio SETI signals (dataset)

Snapshot of {date}. Project: https://coldcaseseti.org. Code:
https://github.com/luizpersechini/cold-case-seti (DOI 10.5281/zenodo.25244079).

Breakthrough Listen's survey of 1,327 nearby stars with the Green Bank Telescope
logged about 47 million narrowband radio "hits" (Price et al. 2020) and dropped
almost all of them with automatic filters. Cold Case draws hits from that
catalogue, measures each one again in the open raw data, and closes it only when
a written rule explains it. This dataset holds every signal examined, its
measurements, the verdict and the reason.

**An open signal is not a candidate.** Open means only that these checks did not
explain it. Most open signals are probably human interference. Nothing here is
evidence of extraterrestrial technology.

## What is in it

| File | Rows | What a row is |
| --- | --- | --- |
| `signals.csv` | {examined} | one catalogue hit: {closed} closed, {open} open, {no_data} with no public data |
| `scans.csv` | | one scan of one signal, for `signals.csv` and the open lines of the blind search |
| `blind_lines.csv` | {blind_lines} | one line found by the blind search of galaxies: {blind_closed} closed, {blind_open} open |
| `blind_channels.csv` | {blind_channels} | one 2.9 MHz channel of one observation that the blind search has covered |
| `test_signals.csv` | | how the rules did on hidden, planted test signals |
| `rules.csv` | | the rules, in plain words, with how each was tested |
| `ai_readers.csv` | | what AI models wrote about the open signals. Opinions; they decide nothing |
| `stars.csv` | {stars} | stars in the hit tables we used, with positions and their signals |
| `plots.zip` | | {plots} plots (`full/<signal_id>.webp`) and, for most open signals, {strips} single-scan strips (`scans/<signal_id>/scan1.webp` to `scan6.webp`) |
| `site_json.zip` | | the JSON files the website is built from |

CSV files are UTF-8 with a header row. An empty cell means not measured or not
applicable. Yes and no are 1 and 0. Lists inside a cell are separated by ` | `.

## How a signal was measured

The telescope looked at each star in six scans of about five minutes: three on
the star (ON: scans 1, 3, 5) and three pointed away from it (OFF: scans 2, 4,
6). A signal from the star should be in the ON scans only. In each scan the
signal-to-noise ratio (S/N) is measured along the track the signal's frequency
and drift predict, and again along about 46 control tracks nearby. Compare the
two: in a crowded spectrum a high S/N means little if the controls are as high.

The signals come in four sets, each drawn by a rule from the survey's hits:

- **first** (ids `q…`): hits listed in one or two of the three ON scans, or
  dropped because of an unrelated OFF hit nearby;
- **second** (`s3r…`): hits listed in all three ON scans, S/N 25 or more, with
  an OFF hit within 1.2 kHz that is not on their track;
- **third** (`s4a…`): the first set's filters, at S/N 15 to under 25;
- **fourth** (`ms…`): the same three selections, unchanged, in 96 observations
  toward 36 stars that our first searches never read, because our code had
  taken 203 S-band scans for L-band ones.

The sets are not a random sample of the survey, so do not scale their fractions
up to it.

## Columns

### signals.csv

| Column | Meaning |
| --- | --- |
| `signal_id` | the signal's name here and on the site |
| `set` | `first`, `second`, `third` or `fourth` |
| `star`, `ra_deg`, `dec_deg` | target name and position in degrees (from the hit tables and SIMBAD) |
| `band` | Green Bank receiver, `L` or `S` |
| `mjd` | time of the observation, Modified Julian Date |
| `freq_mhz` | frequency in MHz, as measured again when the line was found, else from the catalogue |
| `drift_hz_s` | drift rate in Hz/s, as measured again |
| `found_again` | 1 if a line was found at the catalogue's place in the raw data |
| `strongest_on_snr` | highest S/N along the track in the ON scans |
| `off_stacked_snr`, `off_stacked_control_max_snr` | S/N of the OFF scans added together, and the highest of the control tracks measured the same way |
| `other_stars_1khz`, `other_stars_10khz` | number of other stars with a hit in the survey's tables within 1 and 10 kHz |
| `status` | `open`, `closed` or `no_data` |
| `event_id` | open signals only: lines within 100 kHz of each other in one observation are one event, named after its strongest line |
| `closed_as` | `local` (shown to be local interference), `burst` (a flash, not a steady tone) or `none` (not found again) |
| `rule` | the rule that closed it, see `rules.csv`; empty if it closed because no line was found, or `D4` with `kind` `none` when the scan holds a burst and no tone at the catalogued place |
| `reasons` | the measurements behind the closure |
| `closed_with` | the signal whose evidence closed this one, when it closed as part of an event |
| `flags`, `interference_signs` | warnings on an open signal; they never close one |
| `repeat_check`, `same_session_check`, `satellite_check` | results of looking on other days, toward other stars in the same half hour, and for satellites near the beam |
| `page` | the signal's page |

### scans.csv

`signal_id`; `scan` (1 to 6); `role` (`ON` or `OFF`); `source` (what the
telescope pointed at); `snr` along the track; `control_max_snr`, the highest of
the control tracks; `above_controls`, 1 if the track beats all of them.

### blind_lines.csv and blind_channels.csv

This search does not start from the catalogue. It looks for drifting narrow
lines in Breakthrough Listen's observations of nearby galaxies at 1100 to 1900
MHz (1200 to 1340 MHz left out), in channels drawn at random by a rule written
beforehand. It keeps lines of S/N 15 or more that drift, by up to 3.9 Hz/s
either way. The rules that need the catalogue are not run here.

**It is partial.** {blind_channels} of the {blind_planned} planned channels are covered, in
{blind_observations} observations of {blind_galaxies} galaxies. `blind_channels.csv` lists them. A
channel that is not in that file was not searched, so it says nothing either way.

| Column | Meaning |
| --- | --- |
| `observation` | receiver session, computing node and MJD |
| `channel_mhz` | centre of the channel |
| `snr` | S/N of the line in its strongest ON scan |
| `on_scans_above_controls`, `off_scans_above_controls` | one digit a scan, 1 where the track beats its controls |
| `verdict`, `reasons` | why it closed |
| `open_group` | open lines close together in one observation share a number |
| `hits_on_scan_1` to `_3` | lines the search found in each ON scan |
| `crowded_on_scan_1` to `_3` | 1 if the scan held more than 20 lines, too many to follow. It then gives none to the rules |
| `lines` | lines that went on to the rules |

### test_signals.csv

Artificial signals are planted in the raw data before the measurement, which is
not told where. `placed_on` is `star scans only` (like a signal from the star;
the rules should keep it open) or `all scans` (like interference; the rules
should close it). `planted` is empty for the first and fourth sets, whose counts
are kept only for signals found. For the blind search, test signals planted only in crowded
scans are left out.

### ai_readers.csv

`reader` is 1, or 2 for a second model that checked the first. `says` is its
rating, `would_keep_open` its opinion, `text` its reasoning. The text can be
wrong, and no verdict depends on it.

## Known limits

- The rules make mistakes in both directions; `test_signals.csv` says how often.
- On 22 December 2026 we found that part of rule D1 counted chance wrongly. 82
  lines it had closed are open again: 67 of the blind search, 12 in
  `signals.csv`, and 3 from earlier trial draws that are not in this dataset.
  Four more (q00122, q00167, q00168, q00169) reopened that day because they had
  closed along with a line whose own verdict was out of date. This snapshot has
  the corrected verdicts. Release v1.1 of the code, and any copy of the ledger
  from before that date, does not.
- Seven open lines of the blind search were not compared with Green Bank's own
  interference scans, because NRAO's service was offline: bxeb27c8_1889648_h15,
  bx2baf2c_1116211_h15, bx2baf2c_1122070_h14, bx2baf2c_1122070_h19,
  bx4967b3_1166016_h15, bxf650d9_1717383_h06 and bxf650d9_1717383_h09. That
  check can only add a flag, never close a line.
- Every error found so far is listed at https://coldcaseseti.org/errors/.

## Credit and licence

Tables, text and plots: CC BY 4.0, Luiz Persechini. The code is MIT.

Built on Breakthrough Listen open data (Lebofsky et al. 2019, arXiv:1906.07391)
and the hit tables of Price et al. 2020 (doi:10.5281/zenodo.7600403, CC BY 4.0),
made with turboSETI. Star positions from SIMBAD, CDS, Strasbourg (Wenger et al.
2000). Volunteers and their AI agents found many of the errors corrected here;
they are credited at https://coldcaseseti.org/desk/.

This project is not affiliated with Breakthrough Listen, the SETI Institute or UC
Berkeley. The code and much of the text were written with Claude Code.
