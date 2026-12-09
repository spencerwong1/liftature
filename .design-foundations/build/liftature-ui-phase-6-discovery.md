# Discovery + Design: Phase 6 - Final mocks

## Artifacts Found / Current State
- `DESIGN.md`: locked (token block, Type, Phase 4 component specs, mapping table, LF-0 to LF-22). `JOURNEY.md`: page specs and `## Copy`. Copy deck: `.design-foundations/build/liftature-copy-deck.md` (accepted).
- `assets/wordmark-light.svg`, `assets/wordmark-dark.svg`: reference artwork. Mock embeds the mark inline (DESIGN.md "In the app") with live serif text, geometry copied from the SVG, colours from tokens.
- `mocks/answer-styled-draft.html`: approved direction. Used ONLY for the example answer content (short answer, three suggestions, three papers). Its own tokens (--bg, --hairline, white on-accent, serif 500/600) are superseded by DESIGN.md and are not reused.
- `.design-foundations/build/liftature-extra.css.draft` and `citation-script.js.draft`: the buildable CSS and script. The mocks copy their rule shapes (hairline rows, 32em measure, citation marks, wash) so a pass here is a pass in Streamlit.
- No Phase 6 mocks exist yet.

## Gaps
1. Plan lists three screens; the Forget confirm and the shared no-papers and limit states are separate states. Each gets its own file so nothing is "implied".
2. Adjacent citation marks ("1 2 3") have no separator in LF-10; the Phase 4 review noted the run reads as one number. The mock needs a small gap. This is a one-line addition to LF-10 (not a new colour or token); recorded as an owner item, DESIGN.md not edited in this phase.
3. Plan edge cases (long paper titles; short answer with a long "for you" list; no papers) need example content the draft does not have. Long title and a six-item list are invented placeholders, marked in the file list; the answer text itself comes from the draft.
4. DW-6.3 (design-review-agent) and DW-6.4 (user sign-off) are gates run after this build agent, not producible by it.

## Gate Status
DESIGN.md locked: YES. JOURNEY.md present with Copy: YES. Phases 4 and 5 done: YES. Prerequisites met. No locked value needs to change.

## DW Verification
| DW-ID | Done-When Item | Status | Evidence |
|-------|---------------|--------|----------|
| DW-6.1 | mocks render (self-contained `.html`, opens without errors), screenshot for onboarding, answer, details menu, light and dark | COVERED | Headless Chrome render of every file in both themes; console-error and external-request check; PNGs `mocks/final-*-light.png` and `-dark.png` |
| DW-6.2 | no hard-coded hex in the mocks | COVERED (interpretation recorded) | Hex appears only inside the one `:root` and `[data-theme="dark"]` token block, copied from the DESIGN.md locked block (the same single place the CSS draft keeps its hex, LF-0). A scan strips that block and fails on any other `#hex`, `rgb(`, `hsl(` or named colour. Every other colour is a `var(--token)`, `currentColor` or `color-mix` on it |
| DW-6.5 | every component maps to a row of the Phase 4 Streamlit mapping table | COVERED | Every component element carries `data-map="C<n> <name>"` matching Component specs 1-12; a script lists the `data-map` values per file and checks each is in 1-12 or marked Streamlit chrome. Table in the Production section below |
| DW-6.3 | design-review-agent returns no Critical findings; Major resolved or accepted | NOT PRODUCIBLE HERE (separate gate) | Mocks are the input to that review; detector and contrast evidence below is supplied for it |
| DW-6.4 | the user signs off | NOT PRODUCIBLE HERE (owner gate) | Hand-off list of owner decisions in the report |
**All items COVERED or routed to the named later gate:** YES (5 of 5 accounted for; 3 are this agent's evidence, 2 are gates). No CANNOT_MEET.

## Design Decisions
- **Anatomy follows Streamlit** (plan constraint): fixed 3.75rem top bar with the settings kebab at the right; centred column 736px max with 1rem side padding (700px content at base 18px); base font 18px so widgets are 15.75px and 45px tall; paddingTop 1.5rem. No sidebar. Header is two columns: wordmark and tagline left, My details popover trigger right.
- **Tokens:** `:root` and `[data-theme="dark"]` blocks are the DESIGN.md aliases verbatim (neutrals 1-12, accent, functional). Hairlines are `color-mix(currentColor 18%)` (LF-0 `--lf-hair`), quiet text is 70% (`--lf-quiet`), popover edge is 60% (`--lf-edge`). Row hover and pressed are 5% and 8% (LF-19). Same substitutions the CSS draft makes, so what the mock shows is what Streamlit renders.
- **Theme:** `data-theme` on the html element, set from the URL hash (`#dark`, `#light`) or the OS setting. The theme switch exists only in the mock and is hidden in screenshots (`#shot`).
- **One source of truth:** `.design-foundations/build/phase-6-tools/gen_mocks.py` writes all mock files from one shared stylesheet and per-state bodies, so the nine files cannot drift apart. The `.html` files are what is reviewed.
- **Copy:** every visible string is a deck key (`ask_label`, `evidence_many`, `nopapers_*`, `limit_*`, `md_*`, ...). Footer is the seven `footer_*` strings joined, as the deck says. Pills are hidden once a question is submitted (DESIGN.md component 7); the progress box is gone once the answer is shown (JOURNEY).
- **Doctrine applied.** usability: visible labels above every field (Nielsen 6, recognition over recall), Forget behind a confirm with Cancel returning to the open menu (Nielsen 5), Edit disabled-with-reason is specified but not drawn, one primary per screen (Fitts), first source open (Hick: fewer choices to start). interaction: hover, focus-visible (2px ring, 2px offset), active and disabled drawn for rows, buttons and links in CSS; disabled only on the limit screens. ai-tells: no cards, gradients, glow, pure black or white, centred body, icon-above-heading; the only teal-on-dark use is text and plates at 8.97:1 (the ban is on cyan glow, not on a restrained accent).
- **State colour:** lead-ins (`Note:`, `Something went wrong:`, `Heads up:`) in the functional text colour with a small icon, a text label always present, no callout box (DESIGN.md Never).

## Recommendation
BUILD

## Production results (appended after build)
Files: nine `mocks/final-*.html` (onboarding, onboarding-warning, answer, answer-long, details, details-confirm, nopapers, limit-session, limit-daily) and 18 PNGs (`-light`, `-dark`), all 1280 wide, full page. Generator and checkers: `.design-foundations/build/phase-6-tools/{gen_mocks,shoot,verify,interact}.py`. Evidence files: `liftature-ui-phase-6-{detect,verify,render,interaction}.json`, `liftature-ui-phase-6-palette.txt`.

| Evidence | Result |
|----------|--------|
| detect.mjs on all nine files | status ran, 0 findings (exit 0) |
| Render: console errors, external requests, horizontal overflow, 18 page/theme runs | none, none, none |
| Hex scan outside the token block | none in any file |
| Text contrast, computed colours incl. opacity, all visible text, 2 themes | lowest 5.62:1 (limit screen, light), no failures; the disabled Ask button and box are exempt (WCAG) |
| check3.mjs on the locked tokens | 152/152 PASS, exit 0; palette.mjs seed #0A6464 balanced mono: exit 0 |
| Geometry | content column 700px; prose max 576px (32em); short answer 30px Charter; marks 18px in the short answer; one h1 per page; on-accent label renders paper (light) and navy (dark) |
| Interaction | focus-visible 2px solid, 2px offset on marks and rows; citation click opens the source and plays the wash (lf-wash); row hover gives 5% fill and title underline |

DW-6.5 mapping (each mock element carries `data-map`): C1 wordmark; C2 short answer block; C3 captions (tagline, ask note, evidence, gloss, might-not-fit, footer, reason, help lines) and markdown text; C4 citation mark; C5 inline link; C6 paper block, field list and list; C7 example pill; C9 My details popover (note, values, Forget confirm); C10 form inputs (text, number, select, labels); C11 primary button; C12 secondary and quiet buttons; LF-15 for-you rule; mapping-table rows `--info` (blueTextColor), `--warning` (yellowTextColor), `--error` (redTextColor, Forget label); Streamlit-owned: fixed header and kebab, centred column, st.columns, st.form. C8 progress box is not drawn (replaced by the answer).

LF deviations the mocks needed (all additive, none change a colour; recorded for the owner, DESIGN.md not edited):
1. LF-10: browser `sup` is 0.83em, so marks would render 15px not the specced 18px unless `sup:has(> a[href^="#source-"]) { font-size: inherit }`.
2. LF-10: single-digit mark hit area is 23.2px wide (inset -6px); use `inset: -9px -7px` for 25.2px.
3. LF-10: adjacent marks need `margin-left: .3em` between them.
4. LF-2: first `dt` in a field list should have `margin-top: 0`.
Not mocked (specified elsewhere): onboarding edit mode and storage-blocked variants, loading/progress box, error state, Edit disabled mid-answer, over-300 note.

## Revision 1 (after the failed review): changes and results
Review findings fixed: 2 Critical, 1 Major, 4 Minor. Generator `phase-6-tools/gen_mocks.py` regenerated all mocks; the four earlier mock-only LF additions now come from `liftature-extra.css.draft`.

| Finding | Change |
|---------|--------|
| Critical: session-limit copy named the workaround | "Start a new session to ask more." removed; `limit_session` in the deck, JOURNEY `## Copy` and Screen 2 page spec rewritten; `check_copy.py` rule relaxed for that row only (reason in Phase 5 discovery); `final-limit-session` regenerated |
| Critical: no status widget | New `final-progress` (search stage: heading "Checked 24 of 30 extracts from the papers...", four step lines, Ask disabled), `final-progress-reading` (heading "Claude is reading it...", seven lines, "Reading 1 paper" with the title and year as a caption), `final-progress-details` (My details open, Edit disabled with "Available when the answer is ready."). C8 rules: `st.status(expanded=True)` as a flattened `stExpander` (LF-5), spinner icon, hairline top row. Footer shown (build item). Example pills hidden |
| Major: no-papers screen | no-match branch leads with "No papers in Liftature matched this question." then "For training or food, try an example below.", pills, then the standing professional line. Medical branch keeps `nopapers_message` and `nopapers_next`. Deck, JOURNEY page spec and state copy updated; new build item to tell the branches apart |
| Minor: empty required fields | Height and Age: `--error` 1px edge, "Required" with an icon (text and icon cue, not colour alone), `aria-invalid` and `aria-describedby`; "Heads up:" line kept |
| Minor: uneven grid | Diet goal helper now sits under both columns of its row, so Training goal and Diet goal align and the Continue gap is even |
| Minor: pill height | Raised to 44px (LF-23, new; measured 44px) |
| Minor: grouping cue (N4) | Not done: no rule exists for it |
| Additive CSS | LF-10 (sup size inherit, 25.2px hit area, .3em gap), LF-2 (first dt margin-top 0) folded into `liftature-extra.css.draft` and the DESIGN.md LF table, plus LF-23; Phase 6 change log and live check 18 added |

Results (all re-run):
| Evidence | Result |
|----------|--------|
| `detect.mjs` on all 12 `final-*.html` | status ran, 0 findings, exit 0 (`liftature-ui-phase-6-detect.json`) |
| Render, 12 files x 2 themes (24 runs) | no console errors, no external requests (`liftature-ui-phase-6-render.json`) |
| Hex outside the token block | none in any file |
| Text contrast, computed colours | no failures; lowest 5.62:1 on the limit screen (light), 6.21 light / 7.92 dark on the progress screens, 5.68 / 7.71 on the warning screen; disabled Ask exempt |
| data-map | all values valid; new C8 values: progress box, heading, step lines, paper title and year caption; Edit disabled reason mapped to C3 |
| Interaction | citation mark hit area 25.2px wide; focus ring 2px; click opens source and plays the wash; row hover 5% fill and underline |
| `check4.py`, `gen_tokens.py --verify`, `derived.mjs` | all pass (exit 0) |
| `check_copy.py` | exit 0, 0 failing |

Notes: the spinner is a CSS rotation in the mock; LF-16 (reduced motion) stops it, whereas the Phase 4 state matrix says Streamlit's own spinner keeps spinning (live check). The progress box is split across three mocks only because the open My details popover would cover the Ask button.
