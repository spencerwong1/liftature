# Design: Annotated Paper
**Date:** 2026-12-09 · **Status:** confirmed (locked; see "User-confirmed" below)
**Archetype:** Sage, with Caregiver inflecting the personal section's tone only · **Register:** calm product structure · expressive at: the short answer, the citation landing, the wordmark
**Grounding:** Pelican Books' one-colour, plain-spoken "expert knowledge for everyone" paperback + Wikipedia's numbered-footnote apparatus, where every claim is one click from its source
**DNA:** Editorial Minimalism + type voice (sans for body and UI) and motion borrowed from Swiss / International · **Dominant axis:** type voice (the serif short answer is the single dominant mass)
**Composition:** `swiss-modular` (Editorial Minimalism family, Swiss Modular discipline, variance 3: flush-left, hairline dividers, no containers, typographic dominant element). Hand from `scripts/dealer.mjs --project liftature --date 2026-12-09`, seed `liftature|2026-12-09|0|pin:chroma=balanced,discipline=swiss-modular,family=editorial-minimalism,hue=194.8,signature=footnote-apparatus`
**Pins:** every axis is pinned by the user through the approved draft (`mocks/answer-styled-draft.html`): family, discipline (layout), hue teal 194.8, chroma balanced, signature footnote-apparatus, and fonts (serif + system sans). Palette pins: #FAF8F4, #0F1B33, #0B1220, #EDE9DF. Pinned values are user law.

Companion: `JOURNEY.md` (screens, states, content order). Implementation re-reads this file before every pass. Change this file first, then the code.

## User-confirmed
These were decided by the user on 2026-12-09 and are not open for re-choice:

| Item | Decision | Source |
|------|----------|--------|
| Accent | Teal. Light ~#0A6464, dark ~#5CC4BA. Oxblood rejected | Plan decision log; draft toggle |
| Typeface | System serif (Charter stack) for everything, for a bookish feel (D19, replaces the serif and sans pairing) | Owner request |
| Palette direction | Paper off-white #FAF8F4 (not yellowish, nothing near #F5F1E6), ink navy text #0F1B33, navy-black dark ground #0B1220, paper-tone dark text #EDE9DF, one restrained accent | Research taste signals, plan constraints |
| Wordmark concept | Barbell: ink bar, accent plates that also read as book spines; replaces the emoji | Approved draft |
| Layout | Single reading column, hairline rules, no cards, answer order from JOURNEY.md | Approved draft, JOURNEY.md |
| Themes | Light and dark both; desktop first | Plan |

What this phase added on top (within the approved direction): generated ramps, the wordmark refinement, the signature move, the motion budget, and the "Never" list.

## Direction
A research answer set like a well-made nonfiction paperback. The page uses paper and ink, one teal, and real footnotes. It is for gym beginners and science-minded lifters who are tired of loud, contradictory advice. The page should feel calm and checkable, never salesy and never antique. Pelican's plain, expert-for-everyone voice sets the tone. The footnote apparatus makes trust visible: the verdict comes first, and the proof is one click below it. Modern, not antique, because there is no texture, ornament, drop cap, parchment or faux-letterpress. The book reference lives in the palette, the serif and the footnotes, and nowhere else.

## Signature move: the footnote apparatus
The citation system is styled as a book's footnotes, and it is the only place the accent is used as text inside the answer.
- Citation marks are raised numerals set in the sans, weight 600, in `--accent`, **underlined at rest** (see Link rules). Size rule (Phase 4): `max(0.6em, 12px)`, which lands exactly on two existing scale steps and needs no off-scale value: **short answer (30px serif): 0.6em = 18px (the body step); 18px prose: 12px (the label step)**. The 12px floor means a mark is never used in text smaller than 20px (0.6em would drop below 12px); marks do not appear in 14px captions. Both are small text (18px at weight 600 is below the 18.66px-bold large-text line), so both are held to 4.5:1 and pass (see the contrast table). They sit after the sentence they support on the serif short answer. Each is a link with a hit area of at least 24x24px (a pseudo-element grows the target without changing the line height).
- Each source entry begins with the same numeral in `--accent`, tabular figures, bold (700), before the title. **Size: the same as the row label** (Streamlit renders the expander label at 0.875rem = 15.75px at `baseFontSize` 18; the numeral inherits it). The numerals match one-to-one: mark 2 is always entry 2.
- Clicking a mark scrolls to its entry, **opens it**, and runs the citation landing (see Motion and "Interaction spec" in the Phase 4 section). Opening needs a small script because CSS cannot open an expander; the no-script fallback is scroll plus landing wash only.
- Sources are a footnote list, not cards: hairline-ruled rows, number, title, then "year, study type" on a quiet line.
- Consistency rule: a raised accent numeral means "this links to a numbered source", always. Nothing else in the UI uses raised numerals or accent numerals.

## Expressive moments
Everything else holds the calm structure register: system sans, quiet greys, hairlines, no decoration.
1. **The short answer** (journey phase 5, the make-or-break moment). The type dial goes up: serif, **Regular 400** (Phase 4: the serif stack has no 500; it rendered as 400 anyway), 30px, line-height 1.32, ink. It is the largest text on the screen apart from the wordmark. The "Short answer" label above it is a plain 12px uppercase tracked label in `--accent`, not a chip. **The label is a labelling role, not a link:** it is never underlined, never clickable and never has a hover state. Teal text without an underline is therefore never interactive, except the raised numerals and the numerals inside a source row, which sit inside or beside a clearly interactive row. (Alternative if this ever confuses a reader: set the label in `--text`; that costs one accent use and no contrast.)
2. **The citation landing** (phase 6, verify). A single brief highlight on the cited source. This is the signature move in motion.
3. **The wordmark** (phase 1, arrive). The barbell plus serif name is the one piece of brand drawing. It is small (about 36px name) and it never animates.

## Wordmark
Files: `assets/wordmark-light.svg`, `assets/wordmark-dark.svg`. Self-contained inline-colour SVG, no external resources, viewBox 240x48, with `<title>Liftature</title>`.

- **Mark** (24-unit tall grid, 48 wide): an ink bar 48x3 (rx 1.5) running the full width so sleeve stubs show past the plates. Outer plates 5x22 and inner plates 3.5x14 (rx 1), in the accent, drawn over the bar with 2-unit gaps. The plates are tall narrow blocks in the accent, so they read as weight plates and as book spines on a shelf at the same time.
- **Refinements on the draft** (concept unchanged): the bar went from 2 to 3 units so it survives at 16px. Sleeve stubs were added so the shape reads as a barbell, not an I-beam. Plate gaps were widened to 2 units so plates do not merge at small sizes. The mark is vertically centred on the name's cap height.
- **Lockup:** mark, then a gap of 12 units, then "Liftature" in the serif stack at **Bold 700** (Phase 4 re-spec: Charter and Georgia have Regular and Bold only, so the earlier 600 already rendered as Bold; the SVG files still carry `font-weight="600"`, which renders identically on those faces; set the attribute to 700 the next time the files are touched), tracking +0.015em. Light: ink #0F1B33 bar and name, #0A6464 plates. Dark: paper #EDE9DF bar and name, #5CC4BA plates.
- **Checked at:** lockup 48/32/24px tall, mark alone 16px and 24px, both themes (headless Chrome render). All read clearly. Render: `.design-foundations/build/liftature-ui-phase-2-wordmark-check.png`.
- **Minimum sizes:** lockup 24px tall; mark alone 16px tall. Below 16px, use the type-only lockup.
- **Mark-only snippet** (for favicon and app icon; swap colours per theme):
  `<svg viewBox="0 0 48 24"><rect x="0" y="10.5" width="48" height="3" rx="1.5" fill="#0F1B33"/><rect x="2" y="1" width="5" height="22" rx="1" fill="#0A6464"/><rect x="9" y="5" width="3.5" height="14" rx="1" fill="#0A6464"/><rect x="35.5" y="5" width="3.5" height="14" rx="1" fill="#0A6464"/><rect x="41" y="1" width="5" height="22" rx="1" fill="#0A6464"/></svg>`
- **Type-only fallback lockup:** "Liftature" in the serif stack, Bold 700, tracking +0.015em, `--text` colour, no mark. Use it where SVG cannot render (Streamlit `page_title`, plain-text contexts, below 16px). Never substitute an emoji.
- **In the app:** render the lockup as inline SVG mark plus live HTML text (so the name uses the page font and inherits theme colours), not as an `<img>` of the SVG file. The SVG files are the reference artwork and the export.
- **Never:** recolour the plates outside the accent, add a gradient or shadow, animate it, rotate it, or put it in a box.

## Type
Locked in Phase 3 (2026-12-09). Pairing is user-confirmed; the scale, measure and loading method below are the Phase 3 decisions.

**Font loading method: named system stacks, no network fetch, no self-hosting.** Charter ships with macOS and iOS. Windows has no Charter, so the stack falls through `"Palatino Linotype"` (ships with Windows) and then `Georgia`. This was checked for Charter and Georgia only: the 30px short answer wraps at the same width (51 characters on the first line) in both (`.design-foundations/build/liftature-ui-phase-3-linelength.txt`). Palatino Linotype (the Windows fallback) was not measured; no claim is made for it. Self-hosted `[[theme.fontFaces]]` was rejected: it adds a binary asset and a flash of unstyled text for a stack that already holds up. **Resolved in Phase 4 from the Streamlit 1.68 frontend source:** `theme.font` and `theme.headingFont` accept the full comma-separated stack string. Streamlit lowercases the value and only treats the exact words `sans-serif`, `serif` and `monospace` as its built-in web fonts; any other string is passed through as written and `"Source Sans", sans-serif` is appended as a last fallback. So the stacks go in `config.toml` directly and no CSS is needed for body or heading fonts. CSS only sets the serif on two non-heading elements (the wordmark text and the short answer). **Serif weights actually available:** Charter has Roman 400, Bold 700 and Black 900; Georgia has Regular and Bold. The design therefore uses **400 and 700 only** in the serif; the earlier 500 and 600 never rendered (CSS font matching gave 400 and 700).

```css
:root {
  --font-serif: Charter, "Bitstream Charter", "Iowan Old Style", "Palatino Linotype", Palatino, Georgia, serif;
  --font-sans:  system-ui, -apple-system, "Segoe UI", "Helvetica Neue", sans-serif;

  /* scale: px, ratio about 1.25 from the 18px body; 12 and 14 are the quiet steps */
  --t-label: 12px;     /* uppercase tracked labels only, weight 700 (600 for source field labels) */
  --t-small: 14px;     /* captions, evidence line, "might not fit you", source meta, footer */
  --t-body: 18px;      /* answer prose, question box, buttons */
  --t-h2: 24px;        /* serif Bold 700 */
  --t-answer: 30px;    /* serif Regular 400, the dominant element */
  --t-wordmark: 36px;  /* serif Bold 700 */

  --lh-body: 1.6;  --lh-small: 1.5;  --lh-h2: 1.3;  --lh-answer: 1.32;
  --measure: 32em;     /* max-width of any prose block: 576px at 18px */
}
```

| Role | Face | Size | Weight | Leading | Notes |
|------|------|------|--------|---------|-------|
| Wordmark name | serif | 36 | 700 | 1 | tracking +0.015em |
| Short answer | serif | 30 | 400 | 1.32 | tracking -0.005em; uses the full column (about 51 characters per line at 700px, right for display type); never wider than the column |
| h2 section heading | serif | 24 | 700 | 1.2 | leading 1.2 is Streamlit's fixed heading leading (was 1.3; one-line headings, so no visible change) |
| Body / answer prose / question box | sans | 18 | 400 | 1.6 | `max-width: var(--measure)`; the eight onboarding fields keep Streamlit's 0.875rem (15.75px) text, see Phase 4 deviations |
| Small / caption / meta | sans | 14 | 400 | 1.5 | `max-width: var(--measure)` when it runs to a paragraph (448px at 14px, the same 64 characters) |
| Label | sans | 12 | 700 | 1.4 | uppercase, tracking 0.12em (0.08em for source field labels) |
| Citation mark | sans | `max(0.6em, 12px)`: short answer 18px; prose 12px | 600 | raised | both sizes are existing scale steps; hit area at least 24x24px |
| Source-row label and numeral | sans | 15.75 (0.875rem at base 18, inherited) | 400; numeral 700 | 1.6 | Streamlit sets the expander label size; numeral accent, tabular figures |

**Line length decision.** Streamlit's column is about 704px. At 16px body that is 91-98 characters per line, and at 17px it is 84-91 (measured in headless Chrome, `liftature-ui-phase-3-linelength.txt`). The fix is both levers: body goes up to **18px** and prose blocks get **`max-width: 32em`** (576px). Measured result: 65-73 characters per line, average 68, in system-ui and also in Helvetica Neue and Arial (the wide fallbacks). That sits inside the 60-75 target. 16px with a max-width was rejected because 32em at 16px is 512px, a column that looks cramped inside a 704px page. **Phase 4 re-verification (from the Streamlit 1.68 source; no browser used).** What the source settles: Streamlit writes `html { font-size: <baseFontSize>px }`, so every rem value scales (body 1rem = 18px; widget text and captions 0.875rem = 15.75px; widget height 2.5rem = 45px). The content column is `max-width: 736px` (a px value, not scaled) with `1rem` side padding under `box-sizing: border-box`, so the column is **736 - 2 x 18 = 700px** (Phase 3 measured on 704px at 16px). `--measure` is in em, so it is 576px on an 18px paragraph whatever the column, and 576px fits in 700px. That keeps the 65-73 characters per line figure valid on paper. What only a live check can settle: the characters per line as actually rendered in the running app (font hinting, Streamlit's `p` margins), and how the 15.75px widgets look beside 18px prose. In Streamlit set `theme.baseFontSize = 18` so native markdown and widgets match, and apply `--measure` to prose containers by CSS. The short answer, the input row, source rows and footnote definition lists may use the full column or their own `max-width` (the input and sources keep the draft's 38-40rem).

- Weights (Phase 4 re-spec): **serif 400 and 700 only** (what Charter and Georgia supply); **sans 400, 600 and 700** (system-ui supplies them on macOS and Windows; 600 for citation marks and Streamlit's own bold, 700 for the 12px label and source numerals). Rendered weight per platform: macOS Charter 400 / 700, Windows Palatino Linotype or Georgia 400 / 700.
- Uppercase tracked labels only for the 12px "Short answer" label and the source-row field labels.
- Body alignment: flush-left, ragged right, no justification, no hyphenation forced. Use `text-wrap: pretty` on prose and `text-wrap: balance` on h2 where supported.
- Numerals: tabular figures (`font-variant-numeric: tabular-nums`) on source numbers and the evidence line; the serif's default figures in the short answer.
- Differences from the Phase 2 starting steps: body 16 to 18, small 13 to 14, h2 22 to 24. The 30 / 36 steps and every weight and leading stay.

## Colour strategy
- **Light (designed first, the default):** paper ground #FAF8F4, ink text #0F1B33, cool ink-greys for secondary text and hairlines, one deep teal #0A6464. The teal fills the primary button (paper text on it) and colours the footnote numerals, links, labels and the rule over the personal section.
- **Dark (equal citizen, follows the OS / Streamlit setting):** navy-black ground #0B1220, paper-tone text #EDE9DF, lifted teal #5CC4BA. This is the same paper/ink relationship inverted: ink becomes the ground and paper becomes the type. There is no glow, no neon, and no gradient. The teal on the button gets navy-black text.
- **Harmony:** mono. One accent hue, no secondary hue. Functional colours (error, success, warning, info) exist only for states and never decorate. **Colour is never the only cue for a state.** Every functional state also carries a text label or an icon, set in the state colour: error = a "Something went wrong:" lead-in or a cross icon (U+2715 shape, not emoji); success = a "Done" label or a tick icon; warning = a "Heads up:" lead-in or a triangle icon; info = a "Note:" lead-in or an "i" icon. Icons carry an accessible name (`aria-label` or visually hidden text) and are never used alone without that name.
- **Accent budget:** the accent appears only on the wordmark plates, the Ask button, footnote numerals (citation marks and source numbers), text links, the "Short answer" label, the 2px rule over "What this could mean for you", the done tick in the progress area, and input focus. Estimated well under 5% of any screen's area. Surfaces never get an accent fill except the subtle `--accent-bg-subtle` for the citation landing and the citation hover.
- **Neutral strategy:** both themes are paper + ink. Grey steps come from the ink hue so no third hue appears between paper and ink.

## Link rules
Added in Phase 4 after review (WCAG 1.4.1, use of colour). The link colour against body text is only **2.47:1 in light and 1.72:1 in dark**, far below the 3:1 that lets colour alone mark a link, so every link carries a second cue.
- **Every inline text link is underlined at rest**: the citation marks, "Read the paper", and links in the footer. Underline 1px, offset 0.15em, in the link colour. Streamlit setting `linkUnderline = true` does it for links in Streamlit markdown; links inside `st.html` blocks get the same rule from CSS (item LF-11), because Streamlit does not style them.
- Hover: underline thickens to 2px and the colour moves to `--accent-hover` (both themes, contrast 8.83 / 10.79 on the ground). Focus-visible: the 2px `--focus` ring (see Interaction spec). Active: no extra change.
- Never remove the underline to "clean up" the short answer. If the underlined raised numerals look heavy, make them lighter with weight or size, not by dropping the underline. (User decision recorded in Phase 4 open items: the approved draft showed the marks without underlines.)
- Non-link teal text (the "Short answer" label) is never underlined; non-underlined teal means "not a link".

## Color tokens
### Locked base token block (authoritative)
Use this block. **This block is the single source of truth for every colour in the project.** The Streamlit theme file (`config.toml.draft`) and the `:root` pairs of the extra CSS (`liftature-extra.css.draft`) are generated copies, produced and checked by `.design-foundations/build/phase-4-tools/gen_tokens.py` (plain run rewrites them, `--verify` fails on any drift). Change a colour here, re-run the script, never edit the copies. The generator output further down is provenance. Values marked `/* pin */` are user-pinned. Phase 3 replaced generated neutral steps 2-11 with hand-tuned, tinted ramps (see the change log below); pins, accent ramp and accent roles are unchanged from Phase 2.

```css
/* Liftature base tokens. Phase 2 lock, Phase 3 neutral/semantic update, 2026-12-09.
   Accent + functional ramps: palette.mjs --seed "#0A6464" --chroma balanced --harmony mono (exit 0)
   Neutrals 2-11: OKLCH-tuned in Phase 3 (.design-foundations/build/phase-3-tools/gen.mjs).
   Steps 1 and 12 of the neutral ramp and the accent roles are user pins. */
:root {                                   /* light */
  /* Paper-tinted surfaces (steps 2-5, hue 85, chroma 0.007-0.010), then ink-hued
     borders, controls and text (steps 6-11, hue 263, chroma 0.014-0.040) up to the ink pin. */
  --neutral-1: #FAF8F4;  /* pin: paper */
  --neutral-2: #f5f2ed;  --neutral-3: #efece7;  --neutral-4: #e9e6e0;  --neutral-5: #e1ded7;
  --neutral-6: #ced3dc;  --neutral-7: #bec4d0;  --neutral-8: #a3abba;  --neutral-9: #757f91;
  --neutral-10: #616c81; --neutral-11: #4f5b72;
  --neutral-12: #0F1B33; /* pin: ink */

  --accent-1: #f8fefe;  --accent-2: #f1fbfb;  --accent-3: #e0f6f5;  --accent-4: #cfefef;
  --accent-5: #bce8e7;  --accent-6: #a6dfde;  --accent-7: #8cd2d1;  --accent-8: #63bcbb;
  --accent-9: #59cccc;  --accent-10: #4bb8b7; --accent-11: #326e6e; --accent-12: #153433;

  /* functional colours: -text is for text, icons and borders (AA on bg, surface and its own -bg);
     -bg is the quiet tint behind a message. The -9 fills are not used on their own (they fail 3:1 on paper). */
  --error-3: #ffebe9;   --error-9: #e1524f;   --error-11: #974843;
  --success-3: #e0f8e0; --success-9: #5ad664; --success-11: #337437;
  --warning-3: #f9f0dd; --warning-9: #dbb155; --warning-11: #76602f;
  --info-3: #e3f3ff;    --info-9: #5baee5;    --info-11: #3d6886;
  --error: var(--error-11);     --error-bg: var(--error-3);
  --success: var(--success-11); --success-bg: var(--success-3);
  --warning: var(--warning-11); --warning-bg: var(--warning-3);
  --info: var(--info-11);       --info-bg: var(--info-3);

  /* semantic aliases */
  --background: var(--neutral-1);
  --surface: var(--neutral-2);            /* now visibly distinct from paper */
  --surface-hover: var(--neutral-3);
  --surface-active: var(--neutral-4);
  --border-subtle: var(--neutral-6);      /* hairlines: DECORATIVE ONLY, exempt from 3:1 by user decision (1.42:1 by design) */
  --border: var(--neutral-7);             /* dividers: DECORATIVE ONLY, same exemption */
  --control-border: var(--neutral-9);     /* inputs, pills, secondary buttons: >= 3:1 on bg, surface, hover */
  --text: var(--neutral-12);
  --text-secondary: var(--neutral-11);    /* ink-hued; captions, evidence line, "might not fit you" */
  --accent: #0A6464;        /* pin: user-approved teal, hue 194.8 (darker than accent-11) */
  --accent-hover: #084F4F;  /* pin: user-approved, same hue */
  --calc: #8C1F2F;          /* pin: owner request, oxblood; the numbers worked out for the reader (bold as well as coloured) */
  --on-accent: #FAF8F4;     /* paper, never #FFFFFF */
  --accent-text: var(--accent);
  --accent-bg-subtle: var(--accent-3);
  --focus: var(--text);                   /* focus-visible ring: 2px solid, 2px offset, on every interactive element */
  --chevron: var(--text-secondary);       /* expander chevron on source rows and the progress area (non-text, >= 3:1) */
  --chevron-hover: var(--accent);         /* chevron on row hover / focus */
  --placeholder: var(--text-secondary);   /* input placeholder text */
  --helper-text: var(--text-secondary);   /* Streamlit helper / caption / help text */
  --widget-label: var(--text);            /* Streamlit widget labels */
  --tooltip-bg: var(--neutral-12);        /* inverted tooltip */
  --tooltip-text: var(--neutral-1);
  --popover-bg: var(--background);        /* My details popover and menus */
  --popover-text: var(--text);
  /* Source-row states (the row is a clickable control; hairlines around it stay decorative):
     rest: title --text + chevron --chevron.
     hover: row background --surface-hover, title underlined 1px (offset 3px), chevron --chevron-hover.
     focus-visible: 2px --focus ring, 2px offset, around the whole row.
     Hover and focus never rely on the faint background tint alone. */
}

[data-theme="dark"] {                     /* dark */
  /* Navy-tinted throughout (hue 263, chroma 0.022-0.034) from the ground pin up to the paper-tone text pin. */
  --neutral-1: #0B1220;  /* pin: navy-black ground */
  --neutral-2: #101725;  --neutral-3: #161e2d;  --neutral-4: #1d2535;  --neutral-5: #252e3f;
  --neutral-6: #30394b;  --neutral-7: #3e485a;  --neutral-8: #596477;  --neutral-9: #6e798e;
  --neutral-10: #8590a3; --neutral-11: #b6becc;
  --neutral-12: #EDE9DF; /* pin: paper-tone text */

  --accent-1: #101413;  --accent-2: #141b1b;  --accent-3: #142625;  --accent-4: #142f2f;
  --accent-5: #0f3a39;  --accent-6: #054545;  --accent-7: #005454;  --accent-8: #006f6f;
  --accent-9: #59cccc;  --accent-10: #74dfde; --accent-11: #88c4c4; --accent-12: #cdf0ef;

  --error-3: #331a18;   --error-9: #e1524f;   --error-11: #f49c95;
  --success-3: #152715; --success-9: #5ad664; --success-11: #88cb8a;
  --warning-3: #282113; --warning-9: #dbb155; --warning-11: #cdb482;
  --info-3: #17242d;    --info-9: #5baee5;    --info-11: #90bedf;
  --error: var(--error-11);     --error-bg: var(--error-3);
  --success: var(--success-11); --success-bg: var(--success-3);
  --warning: var(--warning-11); --warning-bg: var(--warning-3);
  --info: var(--info-11);       --info-bg: var(--info-3);

  --background: var(--neutral-1);
  --surface: var(--neutral-2);
  --surface-hover: var(--neutral-3);
  --surface-active: var(--neutral-4);
  --border-subtle: var(--neutral-6);
  --border: var(--neutral-7);
  --control-border: var(--neutral-9);
  --text: var(--neutral-12);
  --text-secondary: var(--neutral-11);
  --accent: #5CC4BA;        /* pin: user-approved teal, hue 186.9 (greener than generated #59cccc, further from cyan) */
  --accent-hover: #7AD4CB;  /* pin: user-approved */
  --calc: #E8929C;          /* pin: owner request, oxblood tint for dark */
  --on-accent: #0B1220;
  --accent-text: var(--accent);
  --accent-bg-subtle: var(--accent-3);
  --focus: var(--text);
  --chevron: var(--text-secondary);
  --chevron-hover: var(--accent);
  --placeholder: var(--text-secondary);
  --helper-text: var(--text-secondary);
  --widget-label: var(--text);
  --tooltip-bg: var(--neutral-12);
  --tooltip-text: var(--neutral-1);
  --popover-bg: var(--background);
  --popover-text: var(--text);
}
```

Four aliases above have no Streamlit theme option: `--surface-hover`, `--surface-active`, `--placeholder` and `--chevron` (at rest). Phase 4 realises each as a CSS-only rule that reads the text colour (LF-19, LF-20, LF-21 in the Phase 4 section), so what renders is a text-colour tint close to the locked value, not the locked hex itself. The values above remain the design intent; the contrast of what renders is recorded in the Phase 4 contrast report (text on the rendered hover fill is 14.64:1 light and 13.93:1 dark, against 14.55 and 13.77 for the locked values; all clear 4.5:1). `--tooltip-bg` and `--tooltip-text` are CSS-only and unused (no widget has a `help=` tooltip), so no value of theirs renders.

### Phase 3 change log (lock intact)
Changed: the Type section (scale, measure, loading method); neutral steps 2-11 in both themes; `--surface` now points to step 2 (was 3) and `--surface-hover` to step 3 (was 4), with new `--surface-active` (step 4); `--text-secondary` is now ink-hued (light #4f5b72, was grey #60636a; dark #b6becc); `--control-border` in dark moved from step 10 to step 9 (#6e798e, 4.27:1); added `--error`, `--success`, `--warning`, `--info` and their `-bg` aliases. Unchanged: every user pin (#FAF8F4, #0F1B33, #0B1220, #EDE9DF, accent #0A6464 / #5CC4BA and hovers), the accent ramp, the functional ramp values, all of Direction, Signature move, Wordmark and Motion.
Fixed hand-offs: light step 2 no longer equals paper; dark steps 2-8 are navy, not grey; the ramp is monotonic in both themes (contrast against the ground rises 1.00, 1.05, 1.11, 1.17, 1.27, 1.42, 1.65, 2.18, 3.81, 4.99, 6.44, 16.16 in light; 1.00 to 15.44 in dark).

**Phase 3 revision (after failed review, 2026-12-09), lock intact.** Added only: (1) DW-3.2 decision: `--border` and `--border-subtle` stay faint; they are purely decorative dividers and are exempt from 3:1 by user decision. Clickable source rows are identified instead by their chevron (`--chevron`) and title (`--text`), both >= 3:1, plus a visible hover and a visible focus-visible state; new tokens `--chevron`, `--chevron-hover`. (2) Placeholder and Streamlit-internal text tokens: `--placeholder`, `--helper-text`, `--widget-label`, `--tooltip-bg/-text`, `--popover-bg/-text`, all >= 4.5:1 in both themes. (3) Functional states carry a text label or icon, never colour alone. (4) Citation mark effective sizes stated per context (18px in the short answer, 12.6px in 18px prose), both held to 4.5:1. (5) `--accent-hover` text pairs recomputed and recorded. (6) Recorded that the measure and `baseFontSize = 18` are re-verified in Phase 4 against Streamlit. No colour value, pin, ramp or earlier token changed; only aliases were added.

### Contrast: assembled locked set (pins included)
Computed WCAG 2.x ratios (`.design-foundations/build/phase-3-tools/check3.mjs`, exit 0, 152/152 PASS). Full per-pair report for both themes: `.design-foundations/build/liftature-ui-phase-3-contrast-report.txt`. Highlights (light / dark):

| Pair | Light | Dark | Target |
|------|-------|------|--------|
| text on background | 16.16 | 15.44 | 7 |
| text on surface / hover / active | 13.76 or higher | 12.66 or higher | 4.5 (7 on surface) |
| text-secondary on background | 6.44 | 10.01 | 4.5 |
| text-secondary on surface-active (worst case) | 5.49 | 8.20 | 4.5 |
| text-secondary on accent-bg-subtle (landing wash) | 6.08 | 8.42 | 4.5 |
| accent (citation mark, link, label) on background | 6.56 | 8.97 | 4.5 |
| accent on surface-hover and accent-bg-subtle | 5.90 / 6.18 | 8.00 / 7.54 | 4.5 |
| on-accent on accent and accent-hover | 6.56 / 8.83 | 8.97 / 10.79 | 4.5 |
| control-border on background / surface / hover (non-text) | 3.81 / 3.62 / 3.43 | 4.27 / 4.09 / 3.81 | 3 |
| accent as fill, rule, plates, focus (non-text) | 6.56 | 8.97 | 3 |
| error, success, warning, info text on bg, surface and own tint | 5.05 to 5.96 | 7.71 to 9.77 | 4.5 |
| error, success, warning, info as icon or border on bg | 5.36 to 5.96 | 8.95 to 9.77 | 3 |
| expander chevron `--chevron` on background / surface / row hover / row pressed (non-text) | 6.44 / 6.12 / 5.80 / 5.49 | 10.01 / 9.58 / 8.93 / 8.20 | 3 |
| chevron hover colour (`--accent`) on row hover bg / background (non-text) | 5.90 / 6.56 | 8.00 / 8.97 | 3 |
| row title `--text` on row hover bg (and on background / pressed) | 14.55 (16.16 / 13.76) | 13.77 (15.44 / 12.66) | 3 required, 4.5 held |
| focus-visible ring `--focus` on background / surface / row hover / pressed / landing wash (non-text) | 16.16 / 15.35 / 14.55 / 13.76 / 15.24 | 15.44 / 14.79 / 13.77 / 12.66 / 12.99 | 3 |
| `--placeholder` on background / surface / hover | 6.44 / 6.12 / 5.80 | 10.01 / 9.58 / 8.93 | 4.5 |
| `--helper-text` on background / surface / popover | 6.44 / 6.12 / 6.44 | 10.01 / 9.58 / 10.01 | 4.5 |
| `--widget-label` on background / surface | 16.16 / 15.35 | 15.44 / 14.79 | 4.5 |
| `--tooltip-text` on `--tooltip-bg` | 16.16 | 15.44 | 4.5 |
| `--popover-text` on `--popover-bg` / on item hover | 16.16 / 14.55 | 15.44 / 13.77 | 4.5 |
| popover border `--control-border` on `--popover-bg` (non-text) | 3.81 | 4.27 | 3 |
| `--accent-hover` (link hover) on background / surface / row hover / landing wash | 8.83 / 8.39 / 7.95 / 8.33 | 10.79 / 10.34 / 9.63 / 9.08 | 4.5 |
| citation mark `--accent`, 18px in the short answer (on background) | 6.56 | 8.97 | 4.5 (small text) |
| citation mark `--accent`, 12.6px in 18px prose (on background / landing wash) | 6.56 / 6.18 | 8.97 / 7.54 | 4.5 (small text) |
| hairline / divider (decorative, exempt by user decision) | 1.42 / 1.65 | 1.62 / 2.03 | none (informational) |

Rule from this (DW-3.2, as amended by user decision): interactive elements and the borders that identify controls (inputs, buttons, pills, focus ring, expander chevron) pass >= 3:1 non-text contrast in both themes. Purely decorative hairline dividers (`--border`, `--border-subtle`) are exempt and stay faint; this exemption holds only because each clickable source row is identified by its chevron (`--chevron`, >= 3:1) and its title (`--text`, >= 3:1), and has a visible hover state (background `--surface-hover`, 1px title underline, chevron to `--accent`) and a visible focus-visible state (2px `--focus` ring, 2px offset). A hairline is never the only thing that marks something as clickable. Anything that marks an interactive boundary (input, pill, secondary button) uses `--control-border`.

**Streamlit-internal text (Phase 4 maps these; all pass 4.5:1 above):** helper / caption / help text uses `--helper-text`; widget labels use `--widget-label`; input placeholder uses `--placeholder`; tooltips use `--tooltip-text` on `--tooltip-bg` (inverted ground); popover and menu text uses `--popover-text` on `--popover-bg` with a `--control-border` edge. No Streamlit-internal text may fall back to a default colour that is not in this list. Disabled controls are exempt from contrast under WCAG; keep them at `--text-secondary` on `--surface` anyway.

### Generator output (provenance, verbatim)
Run 1: accent and functional ramps. The `neutral-*` and `surface` lines of this run are superseded (by run 2 in Phase 2, then by the Phase 3 tuned ramps above) (they are teal-grey and would add a third hue between paper and ink).

```
/* Generated by design-for-ai palette.mjs */
/* seed: derived from #0A6464 (oklch 0.46 0.075 194.8) · chroma: balanced · harmony: mono */

:root {
  --neutral-1: #fcfdfd;
  --neutral-2: #f7f9f9;
  --neutral-3: #eef1f1;
  --neutral-4: #e4e9e9;
  --neutral-5: #d8e0df;
  --neutral-6: #cbd4d4;
  --neutral-7: #bbc6c6;
  --neutral-8: #a1aeae;
  --neutral-9: #abbbbb;
  --neutral-10: #99a8a8;
  --neutral-11: #5d6565;
  --neutral-12: #2a2f2f;
  --accent-1: #f8fefe;
  --accent-2: #f1fbfb;
  --accent-3: #e0f6f5;
  --accent-4: #cfefef;
  --accent-5: #bce8e7;
  --accent-6: #a6dfde;
  --accent-7: #8cd2d1;
  --accent-8: #63bcbb;
  --accent-9: #59cccc;
  --accent-10: #4bb8b7;
  --accent-11: #326e6e;
  --accent-12: #153433;
  --accent-on-solid: #031010;
  --error-3: #ffebe9;
  --error-9: #e1524f;
  --error-11: #974843;
  --success-3: #e0f8e0;
  --success-9: #5ad664;
  --success-11: #337437;
  --warning-3: #f9f0dd;
  --warning-9: #dbb155;
  --warning-11: #76602f;
  --info-3: #e3f3ff;
  --info-9: #5baee5;
  --info-11: #3d6886;
  --background: var(--neutral-1);
  --surface: var(--neutral-2);
  --surface-hover: var(--neutral-3);
  --surface-active: var(--neutral-4);
  --border-subtle: var(--neutral-6);
  --border: var(--neutral-7);
  --border-strong: var(--neutral-8);
  --text-secondary: var(--neutral-11);
  --text: var(--neutral-12);
  --accent-bg-subtle: var(--accent-3);
  --accent-solid: var(--accent-9);
  --accent-solid-hover: var(--accent-10);
  --accent-text: var(--accent-11);
}

[data-theme="dark"] {
  --neutral-1: #121313;
  --neutral-2: #181a1a;
  --neutral-3: #202323;
  --neutral-4: #272b2b;
  --neutral-5: #2e3433;
  --neutral-6: #363e3d;
  --neutral-7: #424b4b;
  --neutral-8: #576363;
  --neutral-9: #abbbbb;
  --neutral-10: #becece;
  --neutral-11: #b0bab9;
  --neutral-12: #e3e9e9;
  --accent-1: #101413;
  --accent-2: #141b1b;
  --accent-3: #142625;
  --accent-4: #142f2f;
  --accent-5: #0f3a39;
  --accent-6: #054545;
  --accent-7: #005454;
  --accent-8: #006f6f;
  --accent-9: #59cccc;
  --accent-10: #74dfde;
  --accent-11: #88c4c4;
  --accent-12: #cdf0ef;
  --accent-on-solid: #031010;
  --error-3: #331a18;
  --error-9: #e1524f;
  --error-11: #f49c95;
  --success-3: #152715;
  --success-9: #5ad664;
  --success-11: #88cb8a;
  --warning-3: #282113;
  --warning-9: #dbb155;
  --warning-11: #cdb482;
  --info-3: #17242d;
  --info-9: #5baee5;
  --info-11: #90bedf;
  --background: var(--neutral-1);
  --surface: var(--neutral-2);
  --surface-hover: var(--neutral-3);
  --surface-active: var(--neutral-4);
  --border-subtle: var(--neutral-6);
  --border: var(--neutral-7);
  --border-strong: var(--neutral-8);
  --text-secondary: var(--neutral-11);
  --text: var(--neutral-12);
  --accent-bg-subtle: var(--accent-3);
  --accent-solid: var(--accent-9);
  --accent-solid-hover: var(--accent-10);
  --accent-text: var(--accent-11);
}

/* Contrast report (WCAG 2.x)
   PASS  [light] neutral-11 on neutral-2: 5.65:1 (target 4.5:1)
   PASS  [light] neutral-12 on neutral-2: 12.88:1 (target 7:1)
   PASS  [light] neutral-12 on neutral-3: 11.98:1 (target 4.5:1)
   PASS  [light] accent-11 on neutral-2: 5.51:1 (target 4.5:1)
   PASS  [light] accent-11 on accent-2: 5.53:1 (target 4.5:1)
   PASS  [light] accent-on-solid on accent-9: 10.08:1 (target 4.5:1)
   PASS  [dark] neutral-11 on neutral-2: 8.79:1 (target 4.5:1)
   PASS  [dark] neutral-12 on neutral-2: 14.28:1 (target 7:1)
   PASS  [dark] neutral-12 on neutral-3: 12.96:1 (target 4.5:1)
   PASS  [dark] accent-11 on neutral-2: 8.97:1 (target 4.5:1)
   PASS  [dark] accent-11 on accent-2: 8.95:1 (target 4.5:1)
   PASS  [dark] accent-on-solid on accent-9: 10.08:1 (target 4.5:1)
*/
```

Run 2: neutral ramp (ink seed). Superseded in Phase 3: its steps 2-11 were near-grey and non-monotonic at 9-11. Kept as provenance only.

```
/* seed: derived from #0F1B33 (oklch 0.23 0.050 262.9) · chroma: balanced · harmony: mono */
:root {
  --neutral-1: #fcfdfd;
  --neutral-2: #f8f9fa;
  --neutral-3: #eff0f3;
  --neutral-4: #e6e8ec;
  --neutral-5: #dbdee3;
  --neutral-6: #cfd2d9;
  --neutral-7: #bfc4cc;
  --neutral-8: #a6abb4;
  --neutral-9: #666c77;
  --neutral-10: #565b65;
  --neutral-11: #60636a;
  --neutral-12: #2c2e31;
}
[data-theme="dark"] {
  --neutral-1: #121313;
  --neutral-2: #19191a;
  --neutral-3: #212224;
  --neutral-4: #292a2d;
  --neutral-5: #303236;
  --neutral-6: #393c41;
  --neutral-7: #454950;
  --neutral-8: #5c6169;
  --neutral-9: #666c77;
  --neutral-10: #787d88;
  --neutral-11: #b4b7be;
  --neutral-12: #e6e8ec;
}
/* Contrast report (WCAG 2.x)
   PASS  [light] neutral-11 on neutral-2: 5.68:1 (target 4.5:1)
   PASS  [light] neutral-12 on neutral-2: 12.91:1 (target 7:1)
   PASS  [light] neutral-12 on neutral-3: 12:1 (target 4.5:1)
   PASS  [light] accent-11 on neutral-2: 5.75:1 (target 4.5:1)
   PASS  [light] accent-11 on accent-2: 5.75:1 (target 4.5:1)
   PASS  [light] accent-on-solid on accent-9: 5.23:1 (target 4.5:1)
   PASS  [dark] neutral-11 on neutral-2: 8.75:1 (target 4.5:1)
   PASS  [dark] neutral-12 on neutral-2: 14.25:1 (target 7:1)
   PASS  [dark] neutral-12 on neutral-3: 12.94:1 (target 4.5:1)
   PASS  [dark] accent-11 on neutral-2: 8.7:1 (target 4.5:1)
   PASS  [dark] accent-11 on accent-2: 8.71:1 (target 4.5:1)
   PASS  [dark] accent-on-solid on accent-9: 5.23:1 (target 4.5:1)
*/
```

Why balanced chroma: vivid gives a dark solid of #00d1d1 (neon cyan, a catalogued tell). Muted gives a light accent of #486b6a, too grey to match the approved deep teal.

## Space, shape, depth
- Column: Streamlit's centred column (~704px; the draft used 720px). Content flush-left inside it. No sidebars.
- Spacing scale (px): 4, 8, 12, 16, 24, 32, 48, 64. Tight inside a group (4-12), generous between groups (32-48). For example, 44-48px above the short answer and 48px above each h2. Phase 4 assigns them per component.
- Radius: 6px on inputs and buttons, 999px on example pills only, 4px on the citation hit area. No other radii.
- Structure comes from hairlines (`--border-subtle`, 1px) above and below rows. There is one 2px `--accent` rule over the personal list. No cards, no boxed sections, no nested containers.
- Shadows: none of our own. **Phase 4 result:** the popover shadow cannot be themed (no option). Light keeps Streamlit's built-in shadow plus a 1px neutral edge (LF-14); dark gets the edge only, as this rule wanted.

## Motion
**Owner review (feature/ui-fixes) widens this budget and overrides the rows and rules below where they differ:** every button grows 3% on hover and focus and dips when pressed (LF-32, LF-33), the question box grows 1.5% while focused (LF-34), a new live step eases open over 450ms and each step stays up at least 0.45s, and a new answer appears one word at a time (0.02s apart, 300ms fade), once. Reduced motion still turns the animations off.

Original budget: three uses, nothing else moves (apart from Streamlit's built-in status spinner, which is inherited).

| # | What moves | Why (what changed?) | Property | Duration | Easing |
|---|-----------|---------------------|----------|----------|--------|
| 1 | Hover and focus feedback on interactive elements only (buttons, pills, citation marks, source rows, links) | "This is clickable / focused" | color, background-color, border-color (small paint-only areas) | 120ms | `cubic-bezier(0.16, 1, 0.3, 1)` |
| 2 | Disclosure chevron on source rows and the progress area | "This opened / closed" | transform: rotate | 150ms | `cubic-bezier(0.65, 0, 0.35, 1)` |
| 3 | Citation landing (signature): smooth scroll to the cited source, then an `--accent-bg-subtle` wash behind its number and title that fades out once | "This is the source you clicked" | scroll-behavior smooth; a pseudo-element overlay animating opacity 1 to 0 | scroll native; wash holds 300ms, fades 900ms | `cubic-bezier(0.16, 1, 0.3, 1)` |

- Answer blocks appear without entrance animation. Streamlit swaps the progress area for the answer, and the content is the event.
- Only transform and opacity are animated, except the tiny hover colour changes in row 1.
- **prefers-reduced-motion: reduce.** All transitions and animations are set to none and scroll-behavior to auto. The citation landing shows the wash statically (no fade) until the next click, so the "you are here" cue survives without motion.
- **Phase 4 result:** Streamlit can host the landing: an id'd anchor span inside a keyed container plus `:target` and `:has()` (item LF-13). Opening the block on click needs a small script (Interaction spec). Row 2 is realised as Streamlit's instant chevron icon swap, not a rotation (D1). Streamlit's own 500ms scripted expander height animation sits outside this budget and cannot be stopped (D3).
- **Never:** bounce or elastic easing, fade-in-from-below on load, staggered reveals, skeleton shimmer, parallax, hover effects on non-interactive elements, an animated wordmark, a typing effect on the answer.

## AI-tells check (DW-2.4)
Run against `references/visual/ai-tells.md` (catalog reviewed 2026-07). Detector: `scripts/detect.mjs` on `mocks/answer-styled-draft.html` gave 0 findings / 16 rules; on `assets/wordmark-light.svg` it gave 0 findings.

| Catalog item | Verdict | Resolution |
|--------------|---------|-----------|
| Cyan/teal on dark background (High) | Present by user pin, resolved | Teal is the user's named choice for a literature product (pins are named cues, design-dna). Guardrails make it not the "AI dashboard" look. (1) Light is the designed-first theme; dark is not the default. (2) Dark teal pinned at hue 186.9, toward green and away from cyan (200-230). (3) Balanced chroma, not vivid (vivid produced neon #00d1d1, rejected). (4) No glow, gradient or neon edges. (5) Accent budget under 5% of area; all body and heading text is paper-tone, not teal. (6) The composition is a reading column of prose and footnotes, not a dashboard of panels and metrics. |
| Dark mode by default with glowing accents | Absent | Dark follows the user/OS setting; no glow anywhere. |
| Neon accents on dark | Absent | See row 1. |
| Inter / Roboto / Open Sans / system-ui as primary font | system-ui is the body face, resolved | The primary voice is the serif (wordmark, short answer, headings, the dominant element). system-ui serves body and UI because Streamlit's controls render in it and it is the user-approved pairing. Roboto, Inter and Arial are removed from the named stack. The "default Inter 16px look" cannot happen because the 30px serif answer dominates every answered screen. |
| Monospace as "technical" shorthand | Absent | No mono. |
| Large rounded icon above every heading | Absent | No icons above headings. |
| All text centred | Absent | Flush-left column; nothing centred except Streamlit's column itself. |
| Purple-blue gradients, purple triplet | Absent | Mono teal; no gradients. |
| Gray text on coloured backgrounds | Absent | Text on the accent is paper (light) or navy-black (dark), not grey. |
| Pure #000 / #FFF throughout | Absent (fixed) | The draft's `#FFFFFF` on-accent is replaced by paper #FAF8F4. No #000 anywhere. |
| Gradient text | Absent | None. |
| Everything in cards / nested cards (Fable 5's top default) | Absent | Hairline rows; the Never list bans cards. Streamlit expanders must be restyled flat (Phase 4). |
| Identical card grid / metric-dashboard hero | Absent | Single column; the evidence line is plain text, not a stat block. |
| Same spacing everywhere | Absent by spec | Tight within groups, generous between (Space section). |
| Glassmorphism, glow borders | Absent | None. |
| Rounded rectangle with thick coloured side border | Absent | The 2px accent rule is a top rule on a flat list, not a side border on a box. Never use `st.info` / `st.warning` callouts, which have this look. |
| Sparklines as decoration | Absent | None. |
| Identical drop shadows / uniform 0.1-opacity shadow | Absent | No shadows of our own; at most one popover shadow. |
| Unmodified Tailwind/shadcn defaults | N/A | Streamlit, not shadcn. The analogous risk, an unthemed default Streamlit app, is addressed by the theme mapping in Phase 4. |
| Cream + serif + terracotta cluster | Near, resolved | Paper is #FAF8F4 (cool-leaning, not the #F4F1EA cream the user ruled out), and the accent is teal, not terracotta. Two of the three ingredients are absent or shifted, so the cluster does not co-occur. |
| Dark + acid green / vermilion | Absent | The ground is tinted navy, not #0a0a0a-#1a1a1a, and the accent is muted teal. |
| Space Grotesk | Absent | Not used. |
| Bounce easing, fade-in-from-below, hover on everything | Absent | Motion section bans all three. |
| Eyebrow chip above a hero heading | Near, resolved | "Short answer" is a functional label from the IA labelling system (JOURNEY.md). It is plain text with no chip background, not a marketing eyebrow. |
| Numbered markers as decoration | Absent | Source numbers are functional (they match the citation marks). |
| Em-dash overuse, buzzwords, aphoristic cadence, theatre phrasing, generic hero+CTA template | Absent in the UI copy so far (tagline "Lifting, according to the literature.") | Phase 5 owns copy; plain English rules apply. |
| Stated aesthetic direction (must pass) | Pass | "Annotated Paper": paper, ink, one teal, real footnotes. Specific enough to disagree with. |
| Memorable element (should pass) | Pass | Barbell-as-book-spines wordmark; footnote apparatus. |
| "Would someone believe AI made this?" | Pass, with reasoning | The choices trace to this product: footnotes because the product is citations, paper and ink because the product is literature, teal by the user's pick. |

Unresolved findings: none.

## Never (this project's tells at risk)
- No cards, boxed sections or nested containers. No Streamlit `st.info` / `st.success` / `st.warning` callout boxes for content.
- No second accent hue. Functional colours are for states only.
- No teal glow, neon edge, gradient or teal body text in dark mode.
- No #000, no #FFF.
- No texture, paper grain, drop caps, ornaments, deckled edges, faux-letterpress, or sepia: book-inspired means palette, serif and footnotes only (anti-antique guard).
- No yellow-cream ground (nothing near #F5F1E6 or #F4F1EA).
- No emoji in place of the wordmark.
- No centred body text, no icon-above-heading rows, no metric tiles.
- No entrance animations, bounce, stagger or shimmer.
- No sans anywhere: the whole app is set in the one serif (D19).

## Design system (Phase 4): tiers, components, Streamlit mapping
Added 2026-12-09. Extends this file; changes no pin, ramp or earlier token. Values live in the token blocks above, in `.design-foundations/build/config.toml.draft` (Streamlit theme options) and in the `:root` block of `.design-foundations/build/liftature-extra.css.draft`. **This section contains no colour values on purpose**: it names tokens. **The locked token block above is the single source of truth for every colour; `config.toml.draft` and the four `light-dark()` pairs in the CSS are generated from it by `phase-4-tools/gen_tokens.py` (`--verify` fails on drift).** The only other colour spellings in the CSS are `currentColor`, `color-mix()` on it and `transparent`, which carry no hex. **Before any commit in the code pass, run `phase-4-tools/gen_tokens.py --verify` and `phase-4-tools/check4.py`; after the files are installed, re-verify the installed copies against the drafts with `gen_tokens.py --verify --config .streamlit/config.toml --css <installed css path>` (it also fails if an installed copy differs from its draft).** Evidence: `.design-foundations/build/liftature-ui-phase-4-discovery.md`, `liftature-ui-phase-4-contrast-report.txt`, `liftature-ui-phase-4-structure-check.txt`, `phase-4-tools/check4.py`.

### Token tiers (Frost atomic composition, W3C DTCG tiering)
1. **Global** (what exists): `--neutral-1..12`, `--accent-1..12`, the functional ramps, `--font-serif`, `--font-sans`, the type scale (12, 14, 18, 24, 30, 36), the spacing scale (4, 8, 12, 16, 24, 32, 48, 64), radius (6, 4, 999), durations (120, 150, 300, 900ms). Source of truth: the locked block above.
2. **Alias / semantic** (what a colour is for): the 32 aliases in the locked block (`--background` to `--info-bg`). Every alias is resolved in the mapping table below. No component refers to a global token directly.
3. **Component** (what a part uses): `--c-*` names below. Each points at one alias. They are documentation tokens: Streamlit components are styled by theme options and a few CSS rules, so a component token is realised either by an option or by an LF rule, never by a new variable. The table is the contract the code pass follows.

| Component token | Alias it uses | Realised by |
|-----------------|---------------|-------------|
| `--c-answer-text`, `--c-answer-font` | `--text`, `--font-serif` 30px Regular | LF-1 |
| `--c-label-text` | `--accent` (labelling role, not a link) | LF-2 |
| `--c-cite-text`, `--c-cite-underline` | `--accent-text` | theme `linkColor`, `linkUnderline`; LF-10, LF-11 |
| `--c-cite-name` | (no colour) accessible name "Source N" | hidden text `lf-sr` (LF-22) inside the link |
| `--c-cite-hover` | `--accent-hover` | LF-11 |
| `--c-caption-text` | `--helper-text` | LF-4, **substituted**: `currentColor` at 70% (6.03:1 on surface, light) instead of the token (6.12:1); it needs no theme knowledge and both pass 4.5:1 |
| `--c-row-title`, `--c-row-num`, `--c-row-meta` | `--text`, `--accent-text` (bold), `--text-secondary` | markdown label with `:primary[]` and `:gray[]` |
| `--c-row-rule` | `--border-subtle` (decorative) | LF-5 |
| `--c-row-hover-fill`, `--c-row-press-fill` | `--surface-hover`, `--surface-active` | LF-19, **substituted**: the text colour at 5% (hover) and 8% (pressed) over the ground, within a few units of the locked neutral-3 and neutral-4 steps; text on it is 14.64 / 13.75:1 light and 13.93 / 12.99:1 dark |
| `--c-row-chevron` | `--chevron` | LF-21, **substituted**: at rest the quiet colour (text at 70%, 6.22:1 light, 7.95:1 dark on the ground, non-text) instead of the token (6.44 / 10.01); deviation D1 |
| `--c-row-chevron-hover` | `--chevron-hover` | LF-18 (chevron to the accent on row hover and focus, 5.94:1 light, 8.09:1 dark on the LF-19 hover fill) |
| `--c-landing-wash` | `--accent-bg-subtle` | LF-13 |
| `--c-focus-ring` | `--focus` | LF-7 (outside) and LF-8 (inside, primary button) |
| `--c-btn-primary-fill`, `-label`, `-hover` | `--accent`, `--on-accent`, `--accent-hover` | theme `primaryColor`; LF-8 |
| `--c-btn-secondary-edge` | `--control-border` | theme `borderColor` |
| `--c-input-fill`, `-edge`, `-text`, `-placeholder` | `--surface`, `--control-border`, `--text`, `--placeholder` | theme `secondaryBackgroundColor`, `borderColor`, `textColor`; placeholder is LF-20 (the quiet colour, 6.03:1 light, 7.72:1 dark on the input fill) |
| `--c-input-focus` | `--focus` | LF-17 (accent edge with a soft 3px accent halo) |
| `--c-pill-edge`, `-selected` | `--control-border`, `--accent-text` | Streamlit pills (derived from `primaryColor` and `borderColor`) |
| `--c-popover-fill`, `-text`, `-edge` | `--popover-bg`, `--popover-text`, `--control-border` | theme `backgroundColor`, `textColor`; the edge is LF-14, **substituted**: `currentColor` at 60% (4.49:1 light, 6.09:1 dark) instead of the token (3.81 / 4.27); both pass 3:1 and the substitute needs no theme knowledge |
| `--c-rule-for-you` | `--accent` | LF-15 |

### Component specs
Atoms: wordmark, label, citation mark, text link, button, input, pill. Molecules: evidence line, source row, field list, question form. Organisms: answer, sources list, progress box, My details popover. Functional patterns (shared behaviour, Kholmatova): the flat disclosure row (source row and progress box are one component), the form, the focus ring. Perceptual patterns: serif for the answer only, hairlines for structure, accent only on the budgeted places.

1. **Wordmark.** `<h1 class="lf-wordmark">` holding the inline mark (bar class `lf-bar`, plates class `lf-plate`) and the live text "Liftature", from `st.html`. Serif Bold 36px. Static. Page title and tab icon: text "Liftature" and the mark-only snippet exported as an image file for `page_icon`; never an emoji. The only `h1` on the page.
2. **Short answer block.** `st.html`: `<p class="lf-label">Short answer</p>` then `<p class="lf-short-answer">...</p>`. Serif Regular 30px, leading 1.32, ink. Full column width, no card, no fill. The model text is HTML-escaped before the citation marks are inserted. 44-48px of space above it (`st.space`). The "for you" and sources sections follow with 48px between groups.
3. **Evidence line and captions.** `st.caption`. 14px, leading 1.5, quiet colour, full opacity (LF-4), measure 32em. "Might not fit you" is also a caption. Footer notice is a caption.
4. **Citation mark.** `<sup><a href="#source-N"><span class="lf-sr">Source </span>N</a></sup>` at the end of the sentence (N is an integer the code writes, never model text). Sans 600, accent, underlined at rest, size `max(0.6em, 12px)`, hit area at least 24x24px (LF-10). **Accessible name: "Source N"**: the visible digit stays as it is and the word "Source " is visually hidden text (`lf-sr`, LF-22) that stays in the accessibility tree, so a screen reader announces "Source 3, link" instead of a bare "3" (the visible label is contained in the name, WCAG 2.5.3). A number with no source is a plain `<sup>` in text colour, not a link, and has no hidden text.
5. **Inline text link** ("Read the paper", footer links). Link colour from theme `linkColor`, underlined at rest (`linkUnderline`), hover thickens the underline and moves to `--accent-hover`, opens in a new tab with a visible "(opens in a new tab)" in the link text or an accessible name.
6. **Paper block (source row).** `st.expander(label)` of default type inside `st.container(key="sources")`, one keyed container per paper (`key="source-N"`). Label: `:primary[**N**]` then the title, then `:gray[year, study type]` on the same line (Streamlit labels cannot hold two paragraph styles). Closed: a hairline above the row, the label, a chevron icon at the left (Streamlit swaps right and down icons instantly; it does not rotate). Open: no fill, content padded 8px top and 24px bottom, a `dl.lf-fields` of the five fields in the JOURNEY order, then "Read the paper". The first row starts open (`expanded=True`), the rest closed. The keyed container also holds `<div id="source-N" class="lf-anchor"></div>` as its first child (the citation target and the `:target` landing hook). It is a block-level, zero-height div, not an inline span, so it is a real box that `scroll-margin-top` applies to (LF-12); the keyed container's own gap is zeroed so the anchor adds no space (LF-5). Flattened by LF-5.
7. **Example pill.** `st.pills` with three options. LF-23: 34px tall (44px on touch screens), 15px text, full radius, quiet grey text (`--helper-text` stand-in), soft edge, no shadow; on hover the text goes to full strength and the pill grows by 3% (owner review). Hidden once a question is submitted.
8. **Progress box.** `st.status(label, expanded=True)`. Streamlit expander with a status icon (spinner while running). Same flattening as the source row (LF-5), so it reads as a hairline-ruled block, not a box. The label is the current step as a heading; each step is a line inside; each paper title and year is a caption. Replaced by the answer when done. Error: icon in the error colour and the text "Something went wrong:" first (colour is never the only cue).
9. **My details popover.** `st.popover("My details", type="tertiary")`: a quiet text button with a chevron. Body: a caption "Saved in this browser, not in our database.", the eight saved values (caption list), **Edit** (secondary button, disabled while a question runs, with a caption saying "Available when the answer is ready."), **Forget** (tertiary button). Forget opens an inline confirm in the same body: "Forget my details? This removes them from this browser." with **Cancel** (tertiary) and a **Forget** button whose label is set in the error colour (`:red[Forget]`; the word is the cue, the colour reinforces it). Body background, text and edge: `--popover-bg`, `--popover-text`, `--control-border`. Light theme keeps Streamlit's built-in shadow (not themable) plus the LF-14 edge; dark theme gets the edge only.
10. **Form inputs.** `st.text_input` (question, `key="question"`, 18px text by LF-9), `st.number_input`, `st.selectbox`. Streamlit input: `--surface` fill, 1px `--control-border` edge, 6px radius, label above in `--widget-label`, placeholder `--placeholder` (LF-20). Focus: the edge turns accent with a soft 3px accent halo (LF-17). Never rely on placeholder as the label. Onboarding fields use Streamlit's 0.875rem (15.75px) text (deviation D4).
11. **Primary button** (Ask, Continue): `type="primary"`, filled `--accent`, label `--on-accent` (LF-8), 6px radius, one per screen.
12. **Secondary and quiet buttons** (Edit, Forget, Cancel): default (secondary) button with `--control-border` edge, or `type="tertiary"` text button. No other button styles.

### State matrix (default, hover, focus-visible, active, disabled, loading)
"Inherited" in a cell means "inherited, not controllable in Streamlit": Streamlit draws it and neither the theme options nor a safe CSS rule can change it beyond what the cell states; the contrast of each inherited colour was computed (`liftature-ui-phase-4-contrast-report.txt`).

| Component | Default | Hover | Focus-visible | Active | Disabled | Loading |
|-----------|---------|-------|---------------|--------|----------|---------|
| Wordmark | static; serif Bold, plates `--accent` | none (static, not a link) | none (not focusable) | none | none | none |
| Short answer block | serif Regular, ink, full column | none (static text) | none (not focusable; its citation marks are) | none | none | inherited: Streamlit fades stale elements to 33% opacity after 0.5s while the next question reruns, then replaces them |
| Evidence line, captions | 14px quiet colour, full opacity (LF-4) | none | none | none | none | inherited: same stale fade |
| Citation mark | raised, accent, underlined, 24px hit area; accessible name "Source N" (hidden text, LF-22) | underline thickens to 2px, colour `--accent-hover` | 2px ring in link colour, 2px offset (LF-7) | no extra change; scroll starts, the source opens and takes focus (script), or only scrolls (no-script fallback) | plain text when no source exists (not a link) | inherited stale fade; after a click, the landing wash on the source row (LF-13) |
| Inline text link | link colour, underlined | thicker underline, `--accent-hover` | 2px ring, 2px offset (LF-7) | no extra change | none (never disabled) | inherited stale fade |
| Paper block (source row) | hairline above; accent bold numeral, title, quiet meta, chevron in the quiet colour (LF-21) | fill `--surface-hover` (LF-19) plus title underlined 3px offset (LF-6); chevron turns accent (LF-18) | 2px ring in text colour, 2px offset, around the row (LF-7); chevron turns accent (LF-18) | fill `--surface-active` (LF-19) | none (never disabled); closed content is `inert`, so it is not tabbable | inherited stale fade; landing wash (LF-13) when targeted |
| Example pill | full radius, soft edge, quiet grey text, no shadow (LF-23) | text to full strength, pill scales to 1.03 (owner review) | the hover change plus a 2px ring in the text colour (LF-7) | no extra change | inherited: faded text, no pointer (exempt from contrast; the pills are hidden, not disabled, while a question runs) | hidden while a question runs; otherwise inherited stale fade |
| Progress box | hairline row; spinner icon (inherited), step heading, step lines | fill `--surface-hover` on the heading row (LF-19) | 2px ring on the heading row (LF-7) | fill `--surface-active` (LF-19) | none | this is the loading state: spinner inherited and not stopped by reduced motion; at the end the box is replaced by the answer |
| My details popover | quiet text button with chevron | text colour moves to the accent (inherited tertiary) | 2px ring in text colour (LF-7); Escape closes; focus returns to the trigger (inherited, live check) | inherited darker accent text | never disabled; Edit inside it is disabled mid-answer with an explanation | inherited stale fade on the trigger; the popover body is not used while loading |
| Form input | inherited: `--surface` fill, 1px `--control-border`, 6px radius, label above; placeholder in the quiet colour (LF-20) | edge tinted accent (LF-17) | edge turns accent plus a soft 3px accent halo (LF-17; owner review) | inherited | inherited: transparent fill, faded text and edge (exempt from contrast) | inherited stale fade; invalid state shows red edge and an inline message with a text lead-in |
| Primary button | accent fill, `--on-accent` label (LF-8) | fill `--accent-hover` (LF-8) | fill `--accent-hover` plus 2px inside ring in the label colour (LF-8) | fill `--accent`, edge `--accent-hover` | inherited: transparent, `--control-border` edge, faded label; code sets `disabled` while a question runs and a caption says why | inherited: no spinner on a button; the progress box is the loading cue; the button is disabled while running so it cannot be double-submitted |
| Secondary and quiet buttons | secondary: `--control-border` edge, near-background fill; tertiary: text only | inherited derived fill (secondary); accent text (tertiary) | 2px ring in text colour (LF-7) | inherited derived pressed fill | inherited faded; Edit is disabled while a question runs, with an adjacent explanation | inherited stale fade |

### Streamlit mapping table (DW-4.1): every semantic alias
Option names verified against `streamlit/config.py` in 1.68.0. An alias resolves in exactly one of two ways: a Streamlit theme option (named in backticks), or "CSS-only" with the LF rule that realises it. The words "derived" and "inherited" do not resolve an alias (`check4.py` rejects them). The two tooltip aliases are the only CSS-only aliases with no rule, because they are unused (D2).

| Alias | Streamlit option or CSS-only | Notes |
|-------|------------------------------|-------|
| `--background` | `backgroundColor` in `[theme.light]`, `[theme.dark]` | |
| `--surface` | `secondaryBackgroundColor` | input fill, code background (`codeBackgroundColor` set to match) |
| `--surface-hover` | CSS-only (LF-19) | no theme option; the rule sets the row hover fill to the text colour at 5% (238,237,234 light; 22,29,42 dark; the token is 239,236,231 / 22,30,45); text on it 14.64:1 light / 13.93:1 dark. Used by the source rows and the progress box (the only consumers of the alias); pills and secondary buttons keep Streamlit's own hover fill, which is not claimed as this alias |
| `--surface-active` | CSS-only (LF-19) | pressed row fill: the text colour at 8% (231,230,229 light; 29,35,47 dark; the token is 233,230,224 / 29,37,53); text on it 13.75:1 light / 12.99:1 dark |
| `--border-subtle` | CSS-only (LF-0 `--lf-hair`, LF-5) | `borderColor` is taken by `--control-border`, and Streamlit uses it for every border, so hairlines need CSS; decorative, exempt |
| `--border` | CSS-only (LF-0 `--lf-hair`, LF-5; the same hairline as `--border-subtle`, the design uses one) | decorative |
| `--control-border` | `borderColor` with `showWidgetBorder = true` | inputs, buttons, pills, popover edge in dark; 3.62 / 4.09 on the input fill |
| `--text` | `textColor` | also `codeTextColor` |
| `--text-secondary` | `grayTextColor` (for `:gray[]`) plus CSS-only for captions (LF-4) | caption dimming is `opacity 0.6`, which fails 4.5:1 by 0.01 in light (4.49:1) |
| `--accent` | `primaryColor` | buttons, selected pill, `:primary[]`; CSS-only copy in LF-0 for non-Streamlit elements |
| `--accent-hover` | CSS-only (LF-0, LF-8, LF-11) | Streamlit darkens the primary by a fixed amount in both themes; the pin is lighter in dark |
| `--on-accent` | CSS-only (LF-0, LF-8) | Streamlit hard-codes a pure-white label (2.09:1 on the dark accent) |
| `--calc` | CSS-only (LF-0, LF-24) | no theme option colours a span inside model text; oxblood 8.42:1 light on paper (7.92 on surface), 8.04:1 dark on ground (7.38 on surface) |
| `--accent-text` | `linkColor` | links in Streamlit markdown |
| `--accent-bg-subtle` | CSS-only (LF-0, LF-13) | the landing wash; the selected-pill tint is Streamlit's own 10% |
| `--focus` | CSS-only (LF-7, LF-8, LF-17) | Streamlit's ring is the primary at 50% (2.30:1 in light, 3.09:1 in dark); LF-17 gives the form inputs an accent edge and halo |
| `--chevron` | CSS-only (LF-21) | no theme option for icon colour; at rest the chevron is the quiet colour (text at 70%: 6.22:1 light, 7.95:1 dark on the ground, non-text >= 3:1; the token would give 6.44 / 10.01); deviation D1 |
| `--chevron-hover` | CSS-only (LF-18) | Streamlit has no icon-colour option; the icon is its own element on the same expander hook the design already uses, so one rule sets it to the accent on row hover and focus |
| `--placeholder` | CSS-only (LF-20) | no theme option; the `::placeholder` colour is the quiet colour (text at 70%, full opacity): 6.03:1 light / 7.72:1 dark on the input fill (measured on 8-bit blended colours) |
| `--helper-text` | CSS-only (LF-4) | same cause as `--text-secondary` |
| `--widget-label` | `textColor` | labels inherit the text colour |
| `--tooltip-bg`, `--tooltip-text` | CSS-only and UNUSED (deviation D2) | Streamlit has no tooltip colour option and the inverted tooltip needs a rule on the third-party tooltip layer, which the design does not use because no widget has `help=`; no rule is written. If `help=` is ever added, write an LF rule then (Streamlit's own tooltip is not inverted) |
| `--popover-bg`, `--popover-text` | `backgroundColor`, `textColor` | |
| `--error`, `--error-bg` | `redColor`, `redTextColor`, `redBackgroundColor` | |
| `--success`, `--success-bg` | `greenColor`, `greenTextColor`, `greenBackgroundColor` | |
| `--warning`, `--warning-bg` | `yellowColor`, `yellowTextColor`, `yellowBackgroundColor` | `orange*` mapped to the same so no stray hue exists |
| `--info`, `--info-bg` | `blueColor`, `blueTextColor`, `blueBackgroundColor` | `violet*` mapped to `--text-secondary` and `--surface` for the same reason; `gray*` likewise |

Non-colour options: `font` = `--font-sans`; `headingFont` = `--font-serif`; `baseFontSize` = 18; `baseFontWeight` = 400; `headingFontSizes` = 36, 24, 24, 18, 18, 18; `headingFontWeights` = 700; `baseRadius` and `buttonRadius` = 6px; `linkUnderline` = true; `showWidgetBorder` = true; `paddingTop` = 1.5rem; `paddingBottom` = 4rem. Not used: `fontFaces` (system stacks), `codeFont` and code sizes (no code), `dataframe*`, `chart*`, `metricValue*`, `showSidebarBorder`, all `*.sidebar` sections (no sidebar).

### CSS-only items (DW-4.3)
Each is a rule in `liftature-extra.css.draft`. "Neutral" = only `currentColor`, `color-mix` on it, `transparent`, `inherit`. "Token" = uses a `--lf-*` colour from the LF-0 block, resolved by `light-dark()` (Streamlit sets `color-scheme` per theme).

| ID | What | Why the theme cannot do it | Colour kind |
|----|------|----------------------------|-------------|
| LF-0 | token block (generated from this file by `gen_tokens.py`), plus neutral `@supports not` fallback (LF-0b: `currentColor` and tints of it only, no hex, no `Canvas`; the fallback leaves the primary button to Streamlit because LF-8 sits inside the `light-dark()` gate). **Degradation without `light-dark()`: the accent becomes ink-tinted (no teal hue) but stays legible, 10.43:1 light and 11.30:1 dark on the page** | CSS needs the accent, hover, on-accent and wash colours for elements Streamlit does not colour | token (only place with hex) |
| LF-1 | serif on wordmark text and short answer | `headingFont` only reaches h1 to h6; the short answer is not a heading | neutral |
| LF-2 | label roles: "Short answer" label, field-list labels. Phase 6 addition: the first `dt` of a field list has `margin-top: 0` | no option for a small uppercase label style. The addition: the 16px `dt` margin put a second gap above the first field, on top of the row padding. Owner review change: field labels are 14px bold (were 12px), with a hairline and 20px of space above each field after the first, because 12px labels beside 18px text read as one dense block | token and neutral |
| LF-3 | 32em measure on prose and captions | no max-width option for text | none |
| LF-4 | caption full opacity, 14px, quiet colour (16px for the "Might not fit you" caveat, owner review) | captions are dimmed by opacity 0.6 (4.49:1 in light) and sized in rem (15.75px); neither is an option | neutral |
| LF-5 | flat hairline rows for expanders and status. Owner review: an opened source body gets 18px of space above and a 2px quiet rule down its left edge, so the title reads apart from its contents | Streamlit draws a full border, radius and tinted open fill; no option removes them, and none separates an open body from its title | neutral |
| LF-6 | underline on row-title hover | Streamlit's only hover cue on a row is the derived fill (a faint tint), and the Phase 3 rule is that hover never relies on a faint tint alone; the theme has no option for a title style on hover | none |
| LF-7 | one 2px focus ring in the text colour | ring is `primaryColor` at 50%, fixed | neutral |
| LF-8 | primary button label, hover, pressed, inside focus ring | label is hard-coded white; hover is a fixed darken; pins differ | token and neutral |
| LF-9 | question box text at 18px | input text size follows rem steps (0.875rem); no option | none |
| LF-10 | citation marks: raised, sans 600, size rule, 24px hit area. Phase 6 additions (all additive, no colour): `sup` font-size `inherit` and `line-height: 0`; hit-area inset `-9px -7px`; `.3em` left margin between adjacent marks | no option for superscript links. Additions: the browser sets `sup` to 0.83em, which shrinks the `max(0.6em, 12px)` rule below the specced 18px on the short answer; at `-6px` a one-digit mark had a 23.2px hit area, under 24px, and `-7px` gives 25.2px; without a gap, "1 2 3" read as one number (Phase 4 review) | token. Owner review: in the 30px short answer the mark is raised once (the `sup` is set to baseline there), and the short answer line height is 1.45 (was 1.32) | token |
| LF-11 | link underline and hover in `st.html` blocks | Streamlit styles only markdown links | token |
| LF-12 | block-level zero-height anchor, `scroll-margin-top` and smooth scroll | no option; must clear the 3.75rem fixed header | none |
| LF-13 | citation landing wash on the targeted source row | no option; `:target` plus `:has()` | token |
| LF-14 | popover edge in both themes | light popover border is the page colour (invisible); not an option | neutral |
| LF-15 | 2px accent rule over "What this could mean for you", and a 1px hairline under it, before Sources (owner request) | no option for a section rule | token |
| LF-16 | reduced-motion: stop CSS transitions and animations | no option; the scripted expander height animation is not covered | none |
| LF-17 | form-field hover tint, and focus as an accent edge with a soft halo (text, number, text area, select) | Streamlit's focus is only an edge colour change to the primary (2.30:1 on light paper); no option adds a ring | neutral |
| LF-18 | chevron colour on row hover and focus (`--chevron-hover`) | no theme option for icon colour; the rule sits on the same expander hook as LF-5 to LF-7 | token |
| LF-19 | row hover and pressed fills (`--surface-hover`, `--surface-active`) | Streamlit derives both from its own options and exposes no option for either; the rule states them as the text colour at 5% and 8% | neutral |
| LF-20 | placeholder colour (`--placeholder`) | no theme option for placeholder text; Streamlit's own is a 70% alpha it computes, which the design cannot name or pin | neutral |
| LF-21 | chevron colour at rest (`--chevron`) | no theme option for icon colour; the icon inherits the full text colour | neutral |
| LF-23 | example pills: 34px (44px on touch screens), grey text, grow on hover | Streamlit's pill is about 35px tall at the 18px base; the interaction doctrine asks for 44px, and the theme has no pill size option | none |
| LF-32 | every enabled button grows 3% on hover and keyboard focus (owner request) | no theme option for hover size | none |
| LF-33 | press feedback: buttons and pills dip to 97%, links dim (owner request) | no theme option for a pressed size | none |
| LF-34 | the question box grows 1.5% while focused (owner request) | no theme option for a focused size | none |
| LF-24 | numbers worked out for the reader, such as "1.6-2.2 g/kg x 82 kg = 131-180 g": the result after the equals sign is shown in oxblood (`--calc`) and semi-bold (`.lf-calc`). Owner request. Not colour alone: the weight changes too | no theme option colours a span inside model text, and the accent teal is reserved for links and marks | token |
| LF-22 | visually hidden "Source " text inside a citation mark (accessible name "Source N") | no theme option or Streamlit element gives a link an accessible name beyond its visible text; hidden text needs a rule | none |

### Interaction spec (DW-4.6 and the eight-state rules)
**A citation click DOES also open its paper block (DW-4.6).** Primary behaviour: it scrolls to the source, opens it if it is closed, runs the landing wash, and moves keyboard focus to the source row. This is user decision 2 (final: the one small script is approved) and it agrees with JOURNEY.md. **Fallback when the script is unavailable: scroll plus wash only; the reader opens the block themselves** (the row is a native `summary`: Enter or Space).
- *Why a script:* an expander's open state is React state plus an `inert` attribute on the closed body, so CSS (`:target`) can paint a wash but cannot open it, and forcing it visible would leave its "Read the paper" link inert.
- *Delivery:* one `st.html(SCRIPT, unsafe_allow_javascript=True)` call per page load, where `SCRIPT` is a constant string in the code that **is a complete `<script>...</script>` element** (delivered file: `.design-foundations/build/citation-script.html.draft`; plain-JS copy of its inner text: `citation-script.js.draft`; `phase-4-tools/check4.py` compares both with the block below). Never an f-string or formatted with anything. **Why the tags are required (read from the installed Streamlit 1.68 source, `static/static/js/Html.*.js`):** with the flag set, `st.html` runs the string through DOMPurify (with `script` and `style` added to the allowed tags), assigns it with `innerHTML`, then finds each `script` element and re-creates it with `document.createElement('script')` and copies the text across, which is the only step that makes the browser execute it. Bare JavaScript is not a `script` element, so it would be printed on the page as visible text. Without the flag the HTML is sanitised with the plain profile, which strips scripts. The string is plain content (Streamlit's file-path detection applies only to file names), and a script-only body is not "style only", so it is placed in the page as an empty `stHtml` element (zero height, but Streamlit's element gap may add a few pixels: live check 15).
- *Contract (all must hold; check4 tests the checkable ones):*
  1. **No user or model text.** The script is a fixed constant: no interpolation, no question, answer, title or paper text, no `innerHTML`, `eval`, `Function`, `document.write`.
  2. **No data access.** No network call, no storage, no cookie.
  3. **Only one behaviour:** a single delegated `click` listener on `document`, registered once per page load (guard `window.__lfCite`, which also makes a rerun that re-mounts the element harmless), that acts only when the click lands on a link whose `href` starts with `#source-` and equals `#source-` followed by digits.
  4. **It never takes over the click.** No `preventDefault`; ignores modified or non-primary clicks. The browser still does the scroll, sets the hash and `:target`, so the wash (LF-13) and back-button behaviour are the browser's own.
  5. **What it does:** finds the anchor by id, its keyed container (`st-key-source-N`), the row `summary` and the body `stExpanderDetails`; if the body has the `inert` attribute (closed), calls `summary.click()` so Streamlit's own handler flips its state; then focuses the `summary` with `preventScroll`.
  6. **It cannot break the page.** The handler is in `try/catch`; any failure leaves the plain scroll plus wash.
  7. **It is a script element and nothing else.** `SCRIPT` starts with `<script>` and ends with `</script>`, has no text outside the element, and its inner text has no `</` or `<!--`; the string `__lfCite` never appears as page text (check4 parses the string as HTML and asserts it).
```html
<script>
(function () {
  if (window.__lfCite) return;
  window.__lfCite = true;
  document.addEventListener('click', function (e) {
    try {
      if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      var a = e.target.closest && e.target.closest('a[href^="#source-"]');
      if (!a) return;
      var id = a.getAttribute('href').slice(1);
      if (!/^source-[0-9]+$/.test(id)) return;
      var anchor = document.getElementById(id);
      var box = anchor && anchor.closest('[class*="st-key-source-"]');
      var summary = box && box.querySelector('summary');
      var body = box && box.querySelector('[data-testid="stExpanderDetails"]');
      if (!summary || !body) return;
      if (body.hasAttribute('inert')) summary.click();
      window.requestAnimationFrame(function () { summary.focus({ preventScroll: true }); });
    } catch (err) { /* never block the browser's own scroll */ }
  });
})();
</script>
```
- *No-script fallback (script blocked, `unsafe_allow_javascript` unavailable, or a failure above):* the marks are ordinary `#source-N` links, so the browser scrolls (LF-12 clears the header) and the wash runs (LF-13). The first source starts open and the rest closed, so a reader who clicks mark 3 sees the wash on a closed row and opens it with Enter or Space. This needs no code; state it in the build notes.
- *Known limits:* clicking the same mark twice in a row does not replay the wash (the hash does not change, so `:target` does not restart); the wash is static under reduced motion until the next click.
- **Keyboard and focus order:** My details, question box, Ask, example pills, then marks in the short answer, "for you" marks, source rows, "Read the paper", footer links. Expander rows are native `summary`: Enter and Space toggle them; closed content is `inert`. Popover: Escape closes it, focus returns to the trigger (inherited; live check). Every interactive element shows the LF-7 or LF-8 ring; the browser default is never removed without that replacement.
- **Disabled controls explain themselves:** Edit while a question runs shows "Available when the answer is ready." next to it; Ask is disabled while running and the progress box is the visible reason.
- **Loading:** the progress box is the loading pattern (named steps, not a bare spinner). The previous answer fades (inherited) while the next question runs. No success toast is used; the answer arriving is the success.
- **Errors:** inline, next to the cause, with a text lead-in ("Something went wrong:", "Please fill in your weight, height and age."), in the error colour, with the typed question kept. Destructive Forget has the inline confirm.
- **Targets:** desktop first. Streamlit controls are 45px tall (2.5rem at base 18); source rows and buttons clear 44px; pills are about 34px and citation marks 24px (both meet WCAG 2.5.8 AA at 24px; the 44px guidance is a phone-pass item).

### Hook stability (what the CSS depends on)
| Hook | Used by | Stability |
|------|---------|-----------|
| our classes `.lf-*` (including `.lf-sr`) and ids `source-N` | LF-1, 2, 10-13, 22, and the citation script | stable (ours) |
| `st-key-<key>` class on keyed containers (`sources`, `source-N`, `for-you`, `question`) | LF-5, 9, 13, 15, and the citation script | stable (documented Streamlit feature) |
| HTML elements `details`, `summary`, `a`, `sup`, `dl` and `[href^="#source-"]` | LF-5, 6, 10, 13, 19 | stable (HTML) |
| `data-testid`: `stApp`, `stMain`, `stHtml`, `stMarkdownContainer`, `stCaptionContainer`, `stExpander`, `stExpanderDetails` | LF-3 to LF-7, 11, 12, 16, and the citation script | moderately stable (test ids are used by Streamlit's own tests; names have held across 1.3x to 1.68) |
| `data-testid`: `stIconMaterial` (the chevron), `stTextInputRootElement`, `stNumberInputContainer`, `stSelectbox` with its `data-focus-within` element | LF-17, LF-18 | moderately stable to least stable: read from the 1.68 bundle (the chevron and input wrappers carry these test ids; the select box wrapper is found by the attribute `data-focus-within`, the least stable of them) |
| `::placeholder` on `input` and `textarea`; the `stIconMaterial` chevron inside `summary` | LF-20, LF-21 (and LF-18) | stable CSS pseudo-element; the icon test id is moderately stable (see the row above for LF-17 and LF-18) |
| `data-testid="stButtonGroup"` (the `st.pills` container; its option buttons) | LF-23 | moderately stable (a documented widget name in the installed 1.68 bundle); failure mode is cosmetic (pills fall back to about 35px) |
| `data-testid="stPopoverBody"`, `stPopoverButton` | LF-7, LF-14 | **least stable**: the popover is rebuilt on a third-party layer library and renders in a portal |
| `data-testid="stBaseButton-primary"` / `-primaryFormSubmit` and the `stBaseButton` prefix | LF-7, LF-8 | **least stable**: the suffix is the internal button kind name; kinds were renamed in the past |
| the `opacity` Streamlit puts on the caption's inner markdown container | LF-4 | **least stable**: depends on how captions are built, not on a hook name |
| `:has()` and `:target` | LF-13, LF-17 | stable CSS; needs browsers from 2023 (Streamlit's own CSS needs the same) |
| the `inert` attribute on `stExpanderDetails` when the row is closed (the script's closed-state signal) | the citation script (step 5) | **least stable** (ranked last): it is an implementation detail of how Streamlit hides a closed body (React state plus `inert`), not a documented hook. If it disappears the script sees every row as open and never calls `summary.click()`, so a click falls back to scroll plus wash (the reader opens the row); if the attribute stays on after opening, the script would click an open row closed. Live check 8 verifies it, and the check is repeated after every Streamlit upgrade |
No emotion-generated class names are used anywhere. If a Streamlit upgrade breaks a least-stable hook, the failure mode is cosmetic (focus ring falls back to Streamlit's own ring, popover edge or primary label colour reverts); the check is to tab through the page and open the popover after every upgrade.

### Deviations from Phase 3 and earlier text (all documented, none silent)
- **D1** Chevron: at rest it is the quiet colour (text at 70%, LF-21; the token is text-secondary, 6.22:1 against 6.44:1 light and 7.95:1 against 10.01:1 dark, both non-text and above 3:1) and it swaps icon instantly instead of rotating 150ms (the rotation would need script and icon internals). On row hover and focus it turns to the accent (LF-18). User-visible consequence: the closed chevron no longer matches the title's darkness, and does not animate.
- **D2** Tooltip colours (`--tooltip-bg`, `--tooltip-text`) are CSS-only and unused: there is no theme option and no rule, because no widget has `help=`. Streamlit's own tooltip is not inverted. If `help=` is ever added, write an LF rule and re-check.
- **D3** The expander open/close animates its height for 500ms in script (Web Animations API), ignoring `prefers-reduced-motion`. This is outside the three-use motion budget and cannot be turned off from CSS. Accept, or drop expanders for a custom `details` (not recommended).
- **D4** The eight onboarding fields keep Streamlit's 15.75px text; only the question box is 18px (LF-9). Setting every input to 18px is cheap CSS if the live check shows the form looks too small.
- **D5** Heading leading is Streamlit's 1.2 (spec was 1.3).
- **D6** "year, study type" sits on the same line as the title (grey), not on its own quiet line, because an expander label is one markdown line.
- **D7** Popover shadow in light is Streamlit's built-in; it cannot be themed. Answer to the old open question: no.
- **D8** Disabled text is Streamlit's faded text (40% alpha), not `--text-secondary`. Disabled controls are exempt from contrast, and each one is explained by adjacent text.
- **D9** Citation marks are underlined at rest, which the approved draft did not show (Link rules).
- **D10** The uppercase label style (now 14px, bold, with a hairline above each field after the first) for source field labels is kept through a small `dl` in `st.html` (LF-2) rather than Streamlit markdown.
- **D11** Row hover, pressed, placeholder and chevron-at-rest colours are text-colour tints (LF-19, LF-20, LF-21), not the locked neutral hexes: close to them (a few 8-bit units for the fills) and verified for contrast, but not identical. Reason: no Streamlit option exists, and a tint of `currentColor` needs no theme selector.
- **D12** Without `light-dark()` support the accent becomes ink-tinted (LF-0b), legible but without the teal hue (10.43:1 light, 11.30:1 dark).
- **D13** (owner review, built) The live-steps box is no longer a Streamlit `st.status` expander (C8). It is a plain `st.html` block: the current step on top with a CSS spinner, finished steps below, newest first, nothing to open or close. A newly listed line eases open and the new step text fades up over 450ms; a counter update does not. LF-16 stops the animations under reduced motion, so the spinner is then a still ring. The status widget at the top right (`stStatusWidget`) is hidden, which also hides Stop.
- **D14** (owner request, built) The report button (LF-27) is a 48px round button fixed bottom right, opaque in both themes (`Canvas`), with a teal icon and no visible text (the name "Report a problem" is read aloud). The form opens in Streamlit's popover, up to 380px wide and never wider than the screen minus 32px. It is the only floating element on the page.
- **D15** (owner request, built) The first-page intro line (LF-28) is set in the serif of the wordmark (Charter), regular weight, 21px, instead of the body sans, so the first thing a visitor reads matches the name above it.
- **D16** (owner request, built) The first page has three clear sections: the welcome (wordmark, tagline, intro), the details form, and the footer, with a hairline and extra space between them and 8px more space above the button. The footer disclaimer (LF-29) runs the full width of the page, so it takes five lines on a desktop instead of seven; other captions keep the 32em line.
- **D17** (owner request, built) The tagline under the wordmark (LF-30) is set in the same serif as the wordmark and the intro, 16px, in the quiet colour, on every page.
- **D18** (owner request, built) Popover panels (LF-31): My details and Report a problem share one format and never scroll. Streamlit's positioning code writes a height cap and offset inline, so the stylesheet overrides the cap and, on a phone, pins the panel 48px from the top so all of it is on screen (checked at 360x640, the smallest phone; the longest form is 579px). My details uses label-and-value rows. The report form is replaced by a confirmation view after sending.
- **D19** (owner request, built) The whole app, including controls, captions and citation marks, is set in the wordmark's serif, for a bookish feel. My details reads like a contents page: italic labels, dotted leaders, upright values. This overrides the sans mentioned for body and UI in earlier sections.

### Implementation hooks the code pass must add (not done here)
`type="primary"` on Ask and Continue; `st.popover(..., type="tertiary")`; the wordmark and short answer through `st.html` with `.lf-*` classes and `html.escape` on model text; `<sup><a href="#source-N">` marks inserted after the escape; one keyed container per source (`source-N`) inside `st.container(key="sources")` with the anchor `div`; `st.container(key="for-you")`; the style file loaded once per run with `st.html(Path(...))`; `disabled=` on Ask and Edit while a question runs; the citation script (approved, user decision 2; `st.html(SCRIPT, unsafe_allow_javascript=True)` once per page load, `SCRIPT` a constant string that is a complete `<script>...</script>` element, copied from `citation-script.html.draft`; never bare JavaScript); citation marks written as `<sup><a href="#source-N"><span class="lf-sr">Source </span>N</a></sup>`; run `phase-4-tools/gen_tokens.py` to produce `.streamlit/config.toml` and the CSS token pairs from this file. **Gate in the code pass, before any commit:** `gen_tokens.py --verify` and `check4.py` must both pass, and the installed `.streamlit/config.toml` (and the installed CSS) must be re-verified against the drafts with `gen_tokens.py --verify --config .streamlit/config.toml --css <installed css path>` (exit 1 if a hex drifted from this file or the installed copy differs from its draft). Page title "Liftature" and an image file for `page_icon`.

### Live checks (cannot be settled without the running app)
1. `light-dark()` resolves inside Streamlit's container in both themes and after switching theme (source says Streamlit sets `color-scheme`; the popover portal may sit outside it).
2. `st.html` keeps `class`, `id`, `href`, `<style>`, and `target` as written (DOMPurify); `:primary[]` and `:gray[]` work inside an expander label and `:primary` follows `primaryColor`.
3. The measure: characters per line in the running column (expected 65-73), and 15.75px widgets beside 18px prose.
4. LF-17 draws its accent edge and halo on the text input, number input, text area and select box (the select box's `data-focus-within` element must exist), including inside popovers.
5. The popover: Escape closes, focus returns to the trigger, focus is trapped inside; `currentColor` inside the portal is the text colour (LF-7, LF-14).
6. The flattened expander: no leftover border, hover fill alignment with the -8px margin trick, `st.status` shares the `stExpander` hook, the running spinner and the done icon.
7. `.st-key-sources { gap: 0 }` really zeroes the gap between paper blocks, and `:has()` finds the targeted container.
8. The citation script runs (a real `script` element after DOMPurify; `window.__lfCite` is true in the console; nothing prints as text): the closed state really shows as `inert` on `stExpanderDetails` and the attribute leaves when the row opens, `summary.click()` toggles through Streamlit's handler, focus lands on the row, no double toggle, works after reruns and for a mark whose row is already open, and the no-script fallback (script removed) still scrolls and washes.
9. The 500ms expander animation, the stale 33% fade of the previous answer, and the top padding under the 3.75rem header.
10. Heading sizes at 36px and 24px with the serif Bold, and that headings (not just body) take `headingFont`.
11. `:hover` on tertiary and pills colours the label with the accent at at least 4.5:1 (computed 6.56 / 8.97 on the ground).
12. Whether `st.warning` and `st.error` render with the functional colours and a text lead-in acceptably (the Never list bans them as content callouts; as state messages they are allowed with a text lead-in; look at the side-border tell).
13. LF-18: the chevron is a `stIconMaterial` span inside the `summary`, the rule turns it to the accent on hover and focus, and the status icons (spinner, tick, error) are unaffected.
14. LF-12: the zero-height block `lf-anchor` is a valid scroll target (the row lands 1.25rem below the header, not under it) and `[class*="st-key-source-"] { gap: 0 }` leaves no gap above the row.
15. The script-only `st.html` element: renders no visible text, adds no visible gap (if it adds one, put it in a zero-gap spot such as the end of the page or a container whose gap is zeroed), and is harmless when a rerun re-mounts it (the guard).
16. LF-19, LF-20, LF-21 win over Streamlit's own rules (specificity): hovering a source row shows the 5% fill, pressing shows the 8% fill, the placeholder reads at 70% and not at 70% of 70%, the closed chevron is the quiet colour and the spinner, tick and error icons are untouched; `currentColor` inside `::placeholder` is the field's text colour in a browser. If a rule loses, the visible fallback is Streamlit's own colour and the contrast report records those values too.
17. LF-22: a screen reader announces a citation mark as "Source 3, link" (or the platform's equivalent) and the hidden text is not visible, does not shift the line, and does not change the underline.
18. LF-23: the example pills are 44px tall in the running app, and `stButtonGroup` is not also used by another widget on the page.

### Phase 6 revision 1 (after the failed final-mock review), lock intact; no pin, ramp, token value or alias changed
All additive CSS, none changes a colour. Reasons are in the LF table rows.
1. LF-10: `sup` size `inherit` (browser 0.83em shrank the marks), hit-area inset `-9px -7px` (25.2px, was 23.2px), `.3em` gap between adjacent marks.
2. LF-2: first `dt` `margin-top: 0`.
3. LF-23 (new): example pills 44px tall (reviewer finding; the doctrine target), hook `stButtonGroup button`; component 7 and the hook stability table updated. Live check 18: confirm in the running app that the pills are 44px tall and that no other `stButtonGroup` (for example a segmented control) exists on the page.
4. Mock-only layout notes (no CSS-draft change): an empty required field shows a 1px `--error` edge (mapping row `--error` to `redTextColor`), a "Required" message with an icon directly under it, and the page-level "Heads up:" line stays; the Diet goal helper sits under both columns of its row so the two columns keep the same height.

### Phase 4 change log (lock intact)
Changed in earlier sections after review, before this phase: Link rules added; serif weights re-specified to 400 and 700 (short answer 400, h2 700, wordmark 700); "Short answer" label declared a labelling role; source numeral size stated; citation mark size rule made `max(0.6em, 12px)`; the Palatino claim removed; line-length paragraph updated with the source-derived column (700px). Added in this phase: this section; `config.toml.draft`; `liftature-extra.css.draft`. No pin, ramp, or locked token changed.

**Phase 4 revision (after the failed review), lock intact; no pin, ramp, token value or alias was changed.** Every change below is to the Phase 4 section or its drafts, plus two prose notes next to the locked block and two JOURNEY.md sentences.
1. DW-4.1 (blocker): `--chevron-hover` is now CSS-only and realised (new LF-18, accent on the expander hook, 5.96:1 / 7.05:1 on the hover fill); `--tooltip-bg` and `--tooltip-text` are marked CSS-only and unused (no widget has `help=`), deviation D2 reworded; deviation D1 reduced to what is still true.
2. DW-4.2: form-input focus is no longer "inherited, live check": new LF-17 gives text, number and select inputs a 2px `currentColor` ring outside the field, 16.16:1 light and 15.44:1 dark (Streamlit's own focus measured 2.30:1 light). State matrix cells for chevron hover, citation active and form focus updated; the "inherited" marker now reads "inherited, not controllable in Streamlit".
3. DW-4.4: `phase-4-tools/gen_tokens.py` generates the hex values of `config.toml.draft` and the CSS token pairs from the locked block; `--verify` fails on drift. The locked block is declared the single source of truth (locked block prose, Phase 4 intro, config and CSS headers).
4. DW-4.6 and JOURNEY.md: decision 2 applied. The script contract is specified exactly (constant string, one delegated click listener, no user or model text, no `preventDefault`, `try/catch`), saved as `citation-script.js.draft` and checked against this file; the fallback is scroll plus wash. JOURNEY.md lines on citation marks, the answered state and the sources anchor now say primary = scroll, open, wash, focus; fallback = scroll plus wash.
5. `@supports` fallback: no more `Canvas`; fallback colours are `currentColor` and tints of it only, and `--lf-on-accent` is undefined there because LF-8 moved inside the `light-dark()` gate (the fallback keeps Streamlit's own primary button). Contrast of the fallback computed and recorded.
6. Anchor: `.lf-anchor` is now a block-level zero-height `div` (was an empty inline span), its container gap is zeroed, and live check 14 covers it.
7. Component table: the caption (LF-4) and popover edge (LF-14) substitutions, the derived hover and press fills, and the new chevron-hover and input-focus tokens are stated; a prose note under the locked block says `--surface-hover`, `--surface-active` and `--placeholder` are derived at render time.
8. LF-6's reason rewritten (it was a design rule); hook stability table gains the chevron and input hooks; link rules cross-reference corrected (LF-11, not LF-13); live checks 4, 8 reworded and 13, 14 added; decisions 1 and 2 recorded as decided.

**Phase 4 revision 2 (after the second failed review), lock intact; no pin, ramp, token value or alias was changed.**
1. F1 (critical): the citation script is now specified, stored and checked as a complete `<script>...</script>` element (`citation-script.html.draft`; `citation-script.js.draft` kept as the plain-JS copy of its inner text). Reason verified in the installed Streamlit source: `st.html` re-creates only `script` elements to run them; bare JavaScript would print as text. Contract gains item 7; check4 asserts the delivered string starts and ends with the tags, has no text outside the element, parses in node, and that `__lfCite` never renders as text. The quoted copy in the Interaction spec is now the delivered string. Guard `window.__lfCite` kept (it also makes a re-mounted element harmless).
2. F2 (DW-4.1): `--surface-hover`, `--surface-active`, `--placeholder` and `--chevron` (at rest) are now CSS-only rules that read the text colour: LF-19 (row fills, text at 5% and 8%), LF-20 (`::placeholder`), LF-21 (chevron at rest, text at 70%); no theme selector, no hex. New LF rows 19 to 22 with reasons (LF-22 is the hidden text of F4). Contrast recomputed in both themes (contrast report). Deviation D1 reworded; D11 and D12 added. Locked-block prose note rewritten. check4 now resolves an alias only through a theme option name or a CSS-only LF rule that exists (the two unused tooltip aliases are the single named exception, D2); "derived" and "inherited" no longer count.
3. F3: hook table gains the `inert` attribute on `stExpanderDetails`, ranked least stable, with its failure mode.
4. F4: citation marks carry the accessible name "Source N" through visually hidden text (`lf-sr`, LF-22); the component spec, the state matrix, the component token table and the implementation hooks say so; live check 17.
5. F5: the code pass must run `gen_tokens.py --verify` and `check4.py` before any commit and re-verify the installed config and CSS against the drafts; `gen_tokens.py --verify` now accepts `--config PATH` and `--css PATH` for that, and fails if an installed copy differs from its draft.
6. F6: figures recomputed on 8-bit blended colours (what a browser paints): placeholder and caption on the input fill 6.03 light, 7.72 dark (were 6.06 and 7.71); default caption 4.49 light (was 4.47); popover edge 4.49 light (was 4.47); Streamlit's own dark hover fill 12.16 (was 12.14). Every figure quoted in this section was updated.
7. F7: JOURNEY.md line 3 no longer says DESIGN.md is unwritten.
8. Note: the no-`light-dark()` accent degradation is stated in LF-0, the CSS header, D12 and Surfaces and constraints (ink-tinted, legible, 10.43:1 light, 11.30:1 dark).
9. Live checks 15 to 17 added (script element renders nothing and takes no space; LF-19 to LF-21 win on specificity; screen-reader name of a mark); check 8 reworded.


## Surfaces and constraints
- Streamlit 1.68, desktop first. Separate `[theme.light]` and `[theme.dark]` settings plus minimal CSS. CSS has no theme selector, so CSS-only items are colour-neutral (`currentColor`, `color-mix`, `transparent`, `inherit`) or use four `light-dark()` tokens (Phase 4; Streamlit sets `color-scheme` per theme). `st.context.theme.type` is not used: it is documented as wrong on first load and during a theme change.
- Fonts are system stacks (no network fetch); loading method recorded in Type (Phase 3); `theme.font` and `theme.headingFont` take the stacks directly (Phase 4). Streamlit `theme.baseFontSize = 18`; prose capped at `--measure` by CSS. Column 700px.
- Without `light-dark()` support the accent colour falls back to the ink-tinted `currentColor` (LF-0b): the accent loses its teal hue but stays legible (10.43:1 light, 11.30:1 dark on the page); the primary button stays Streamlit's own.
- Phone layout is a later pass.

## Open questions
- Phase 3 (resolved): neutrals tinted, type scale and body size set for 65-73 characters per line, Charter fallback checked.
- Phase 4 (resolved from source): `theme.font` accepts the system stacks; `baseFontSize = 18` scales every rem (widgets 15.75px, 45px tall) and the column is 700px; the landing can be hosted (anchor, `:target`, `:has()`); the popover shadow cannot be themed; the theme can be detected in CSS through `light-dark()`.
- Phase 4 (needs the running app): the seventeen live checks in the Phase 4 section, above all `light-dark()` inside Streamlit, the measure as rendered, the input focus state, and the popover.
- Phase 4 (user decisions): (1) DECIDED: citation marks are underlined at rest; (2) DECIDED: one small script is approved so a citation click also opens its source, with the scroll-plus-wash fallback; (3) accept `light-dark()` colours mirrored in the CSS token block (four pairs to keep in sync with this file); (4) onboarding fields at 15.75px or all inputs at 18px; (5) accept Streamlit's 500ms expander animation.
- Derived colours re-checked against the colours Streamlit actually renders: `liftature-ui-phase-4-contrast-report.txt` (the caption pair failed by 0.01 in light, 4.49:1, and is fixed by LF-4).
