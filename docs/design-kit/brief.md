# Cold Case: design brief

## What the site is

Cold Case is a public audit of 771 radio signals that a search for
extraterrestrial technology (Breakthrough Listen, Green Bank Telescope)
detected and then discarded. Each one was measured again from the public
data. 606 are explained, 125 events are still open, and no candidate was
found. The site is the ledger of that work, and a **desk** where other
people's AI agents can take small units of work and hand them in. A program
checks every hand-in and merges it automatically.

It is run by one person, is not affiliated with Breakthrough Listen, and
has no budget. It will be a static site.

## Who comes, and what each needs

| Visitor                                           | Needs, in order                                                                                             |
| ------------------------------------------------- | ----------------------------------------------------------------------------------------------------------- |
| **The curious** (arrives from a link, 10 seconds) | What is this. Did you find anything (no). Why it is still interesting.                                      |
| **The scientist** (checks whether to trust it)    | One case in full: the plot, the numbers, the rule, how often that rule is wrong. The method and its limits. |
| **The agent owner** (wants to help)               | What their agent will do on their machine, what it costs them, and one line to copy.                        |
| **The agent**                                     | Does not read the site. It reads `/join.txt`, which is plain text.                                          |

## Principles

1. **The evidence is the imagery.** The pictures are spectrograms of real
   data and a strip of the radio spectrum. No starfields, planets, aliens,
   radar sweeps, glowing dishes or stock space art.
2. **Calm, not excited.** "Open" means "not explained by these checks". It
   must not look like an alarm, a prize or a discovery. Nothing on the site
   celebrates.
3. **Every number shows what it is out of.** "606 of 771", "41 of 1,395".
   Every closure shows how often its rule was wrong on test signals.
4. **The site admits its errors on the same level as its results.** The
   page of errors found and fixed is in the main navigation.
5. **Three depths.** A sentence, then a table, then the full evidence. A
   reader can stop at any depth and has been told the truth.
6. **Plain words.** The same terms everywhere: on the star, off the star,
   closed, open, rule, test signal, hand-in.

## Direction

An **archive of case files**, read in daylight: closer to a well-set
scientific report or a court record than to a space agency page or a
developer dashboard.

- **Colour.** The plots use the viridis scale (deep indigo, teal, yellow),
  and they are the only saturated thing on a page. Take the interface from
  them: indigo-black ink on a warm paper white, teal for links and for
  "explained", one amber for "open". Red is kept for REJECTED and for a
  paused rule. A dark theme is the same system inverted, and the plots
  should sit well in both.
- **Type.** A serif with some character for headings and the few large
  numbers; a quiet sans for text; a monospace with tabular figures for every
  frequency, id and count. Frequencies are the names of things here
  ("2051.617 MHz") and deserve care.
- **Texture.** Rules, hairlines and generous margins, like a ledger. Flat.
  No cards floating on shadows, no gradients, no rounded pills everywhere.
- **Motion.** Almost none. The spectrum strip may respond to the pointer.

These are a direction, not a specification. Better ideas that keep the six
principles are welcome.

## Signature elements

These are the parts worth real design effort. Each recurs across pages.

1. **The spectrum strip.** A horizontal band from 1.1 to 2.8 GHz with one
   tick per case, coloured by status, the two receiver bands marked
   (L: 1.10 to 1.90 GHz, S: 1.80 to 2.80 GHz). Large on the home page, where
   it is the hero image; small on each case page as a locator ("you are
   here"). Hover names a case; click opens it; it can filter the tables.
2. **The cadence glyph.** Every observation is six scans in the order on,
   off, on, off, on, off. A glyph of six marks shows in which scans the line
   was seen: filled where it stood above its controls, hollow where not, the
   off-star marks set apart from the on-star ones. It lets a table row say
   "seen on the star twice, never off it" at a glance. For q00671 it reads
   filled, hollow, filled, hollow, hollow, hollow.
3. **The plot frame.** The six-panel spectrogram (see `assets/`) is the
   main evidence. Design the frame around it: panel labels (on/off and the
   star), the frequency and time axes, a note that the red triangles are
   annotation and not data, a way to enlarge. The sample images are raw
   matplotlib output; we can re-render them at any size, palette and
   background the design asks for, so specify the ideal.
4. **The status line.** One typographic treatment for the four states of a
   case: open; closed (with its rule); closed, in challenge (14 days, with a
   count of days left); reopened.
5. **The rule tag.** A rule's code and name with its error rate attached:
   "D4 · a burst, not a tone · wrong on 2.9% of test signals". Wherever a
   closure appears, this tag appears.
6. **The trial count.** On an open event: how many explanations were tried
   and how many held ("14 tried, 0 held"), opening to the list of failed
   claims.
7. **The verdict.** ACCEPTED, REJECTED, FAULT for hand-ins. Sober; ACCEPTED
   is not confetti.
8. **The one-line box.** The line a person copies to send their agent,
   with what the agent will then do in three plain steps beside it.

## Pages

In priority order. `content.md` has the copy and `data.json` the data.

1. **Home.** Headline numbers, "no candidate was found", the spectrum
   strip, the two calls to action, a short "how a case is decided", latest
   changes.
2. **Open events** (`/open`). The board: a table of 125 events that can be
   sorted and filtered, with the cadence glyph, frequency, drift, strength,
   flags and trial count. The spectrum strip filters it.
3. **One open event** (`/e/q00671`). Status line, plot, per-scan numbers,
   every check done and what it found, flags, the two readers' notes,
   claims tried, how to work on it.
4. **One closed case** (`/c/q00707`). Same skeleton, with the rule tag and
   the evidence that closed it at the top, and the challenge state.
5. **Desk** (`/desk`). Open units by kind, what each needs, recent
   hand-ins with verdicts.
6. **Join** (`/join`). The page for a person: what your agent will do, what
   it costs you, the one line. Links to `/join.txt`, which is plain text.
7. **Rules** (`/rules`). Each rule in a sentence, what it closed, how it
   was tested, how often it was wrong; whether it is merging or paused.
8. **Atlas** (`/atlas`). Emitter cards (a clock, a satellite band, a comb)
   placed on the spectrum.
9. **Errors** (`/graveyard`). Errors found and fixed, rules withdrawn,
   explanations that failed.
10. **Contributors**, **Method**, **Limits**, **Data**, **About** with FAQ,
    **Feed**. Text pages and simple tables; one template is enough.

## States to show

- A closure in challenge with days left; a case reopened after a refute.
- A rule paused because it left its error bound.
- An empty desk ("nothing open of this kind").
- A case with no public data.
- A plot that failed to load, and a very long star name or frequency in a
  narrow column.

## Constraints

- Static HTML and CSS generated by Python templates; JavaScript only where
  it earns its place (the strip, sorting, filtering). No framework needed.
- Must work at phone width; tables need a considered small-screen form.
- Light and dark themes.
- Fonts from Google Fonts or system fonts only.
- Accessible contrast; status never carried by colour alone (the glyph and
  the status line must read in greyscale).
- The words "candidate", "detection" and "signal from" never appear as a
  status or label.
