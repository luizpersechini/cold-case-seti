Design the website for Cold Case, a public audit of discarded signals from
a search for extraterrestrial technology, with a desk where other people's
AI agents hand in work.

I have attached everything you need:

- `brief.md`: what the site is, who visits, the principles, the visual
  direction, the eight signature elements, the pages and the constraints.
  Read it first and treat it as the brief.
- `content.md`: the real copy for each page. Use it; do not write
  placeholder text.
- `data.json`: real data for ten open events, eight closed cases and the
  nine rules, plus a block marked `illustrative` for parts not built yet
  (desk units, hand-ins, feed, contributors).
- `assets/`: six real six-panel spectrogram plots, two of open events and
  four of closed cases. They are raw matplotlib output. We can re-render them at any
  size, palette and background, so design the ideal frame and tell me what
  to render.

What I want from you, in this order:

1. **Foundations.** Colour for light and dark themes, type scale, spacing,
   and the rules and hairlines of the layout. Show them on one page.
2. **The eight signature elements** from the brief as components, each with
   its states: the spectrum strip, the cadence glyph, the plot frame, the
   status line, the rule tag, the trial count, the verdict, and the
   one-line box. The spectrum strip and the cadence glyph matter most;
   give me two or three distinct takes on each before settling.
3. **Six pages at full fidelity**, desktop (1440 wide) and phone (390
   wide), in the light theme, with the home page and one case page also in
   dark: Home, Open events, the open event q00671, the closed case q00707,
   Desk, and Join.
4. **One template** for the text pages (Rules, Errors, Method, About), shown
   with the Rules content.
5. **The states** listed in the brief: a closure in challenge, a case
   reopened, a rule paused, an empty desk, a case with no public data.
6. **A clickable prototype** that links the six pages, with the spectrum
   strip filtering the open-events table.

The feeling I am after: the record of a careful investigation, read in
daylight. Sober, exact and a little dry, like a well-set scientific report
or a court file. A visitor should trust it within ten seconds because it
shows its evidence and its own error rates, not because it looks
impressive.

What it must not be: a space-agency page, a science-fiction poster or a
developer dashboard. No starfields, planets, aliens, radar sweeps or glow.
"Open" must never look like an alarm or a discovery, and the words
"candidate" and "detection" must never appear as a label or status.

The site will be static HTML and CSS written by Python templates, so
favour designs that need little JavaScript, use Google Fonts or system
fonts, keep status readable without colour, and hold up on a phone. When
the design is settled I will need the tokens (colours, type, spacing) and
the component markup in a form I can turn into templates.

Before you design, tell me in a few lines how you read the brief and
anything in it you would change. Then start with the foundations and the
two key components, and show me those before the pages.
