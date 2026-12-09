# Design Review: Phase 6 - Liftature final mocks (independent review)

## Rendered Evidence (Step 0)
- Screenshots: all nine `mocks/final-*-light.png` and `mocks/final-*-dark.png` pairs were read on the pixels (answer, answer-long, details, details-confirm, onboarding, onboarding-warning, nopapers, limit-session, limit-daily). Dark answer, details, onboarding and nopapers were checked against their light pair.
- No headless browser was run. Opening, focus, hover and keyboard states are therefore structure-level (CSS and markup) and are noted as a coverage gap below.
- Surface: nine self-contained HTML mocks in `mocks/`, against DESIGN.md (locked token block, Phase 4 component specs and Streamlit mapping table) and JOURNEY.md (Screens 1 to 3, state coverage) and `.design-foundations/build/liftature-copy-deck.md`.

## Assessment B - Deterministic Detector
- Command: `node ~/.claude/plugins/cache/rtd/design-for-ai/4.2.0/scripts/detect.mjs` on the nine `final-*.html` files, stdout to `.design-foundations/build/liftature-ui-phase-6-review-detect.json`
- Exit: 0 (ran)
- Findings: 0 (16 rules checked, none fired)
- Opened only after Assessment A findings were frozen: YES
- Synthesis note: the zero result does not clear the dark theme's teal (see Note N1). It is a register-justified item, not a detector hit.

## Triage
- Baseline (always-on): visual (design-dna, checklists, ai-tells) + usability.
- Dispatched: usability, interaction, ai-tells (the three doctrines named in the prompt; read from pillar-taxonomy section 5 paths).
- Dispatched by surface signal: `usability` (form, popover, Ask flow); `content-design` (error, empty and limit copy); `journey` (sequence onboarding, answer, details, limit states). Checked against JOURNEY.md, not a full journey re-audit.
- Not applicable: `data-viz` (no charts or numbers encoded); `behavioral` and `deceptive-patterns` (no persuasion or conversion surface beyond the single Ask button).
- Deferred: none.

## Cross-Pillar Findings (ONE ranked report)

| Severity | Pillar | Problem | Principle | Fix |
|----------|--------|---------|-----------|-----|
| Critical | content-design / usability | Session-limit screen (`final-limit-session`, light and dark): the next-step copy reads "(until you close or refresh the page)... Start a new session to ask more." The refresh is the workaround, and JOURNEY Screen 2 says the copy "does not describe how to get around the limit". Copy is taken verbatim from `liftature-copy-deck.md` `limit_session`, so the deck needs the same change. | JOURNEY.md Screen 2 session-limit rule (contract); Nielsen #10 help and documentation (clarity of next step) | Keep the plain definition the JOURNEY requires ("a session lasts until you close or refresh the page"). Delete "Start a new session to ask more." and give no other route round the limit. Example: "Note: you have reached the limit of 10 questions for this session (a session lasts until you close or refresh the page). The limit keeps running costs down. Asking is paused here." Needs a copy decision because the deck and JOURNEY pull against each other; the author should confirm. |
| Critical | usability / visual (anatomy) | No status widget anywhere in the nine mocks: no `st.status` progress box, no spinner, no step lines, no "Loading with live steps" state. The prompt lists status widgets in the Streamlit anatomy the mocks must follow, and the CSS has no status rule either (`stStatus` count 0 in all nine files). | Prompt edge case (anatomy); DESIGN.md component C8 progress box; JOURNEY Ask/answer "Loading with live steps" | Add one mock (light and dark) of the progress box as `st.status(expanded=True)`: current-step heading, step lines, paper title and year as captions, hairline row, spinner icon. Add the matching CSS rule from C8. Until then, the anatomy requirement is not evidenced. |
| Major | usability / content | No-papers screen (`final-nopapers`) answers a non-medical question ("What should I wear to the gym?") with the medical-branch sentence. The screen never says that no paper matched, so the reader cannot tell why they got no answer. | Nielsen #9 (help users recognise and recover from errors: say what happened); JOURNEY no-papers "(1) a plain message" | Copy decision. Split the message by branch, or add a no-match sentence such as "No open-access paper matched this question." before the medical sentence. Keep the medical line only on the medical branch. Confirm with the author because the deck deliberately uses one shared message. |
| Minor | interaction | Onboarding warning (`final-onboarding-warning`): "Heads up: add your height and age to continue." names the fields in text, but the empty Height and Age inputs show no error state (no edge change, no helper change, no association). | interaction doctrine (inline error tied to its field, `aria-describedby`); Nielsen #9 | Give empty required fields an error edge plus a short field-level message ("Required"), and associate it with the input. Keep the page-level warning. |
| Minor | visual (layout) | Onboarding two-column grid: the Diet goal helper ("Bulk means...") adds a second line, so the right column sits lower than the left in the Training goal row and the Continue button hangs under an uneven gap. | Gestalt proximity and alignment (grid rhythm); Swiss modular discipline (DESIGN.md composition) | Reserve equal helper height for the row, or move the diet helper below both columns. |
| Minor | interaction | Example pills measure about 35px tall (estimated from CSS: 15.75px font, 1.6 line-height, 8px padding, 2px border). That is under the 44px target the interaction doctrine quotes. It passes WCAG 2.5.8 AA (24px). | interaction doctrine touch-target rule (44x44); WCAG 2.5.8 | Raise the pill padding to bring the hit area to at least 44px tall, or state that AA (24px) is the target. |
| Minor | content-design | Daily-limit note (`final-limit-daily`) gives the reset as "resets each day" with no time. This is allowed by JOURNEY (the reset time waits on confirmation of the database timezone), so no defect. Recorded for the build item only. | JOURNEY Screen 2 daily-limit build item | None now; add the reset time once the timezone is confirmed. |

Requirement fulfilment and edge cases follow. Detector rows: none (0 hits).

## Requirement Fulfillment

### DW-6.1
PREMISE:  mocks render (self-contained .html, opens without errors) with a screenshot captured for onboarding, answer and details menu in light and dark
EVIDENCE: Nine `final-*.html` files. Each has zero external `src`, `href` or `@import` references, so each is self-contained (grep). Each inline script parses with `node --check` (answer, onboarding, details, nopapers, limit-session). Screenshots exist and were read for onboarding (light and dark), answer (light and dark), and details menu (light and dark). Extra pairs exist for details-confirm, onboarding-warning, answer-long, nopapers, limit-session and limit-daily. No browser run, so "opens without errors" is checked statically only.
VERDICT:  PASS (static open check; coverage gap noted)

### DW-6.2
PREMISE:  no hard-coded hex in the mocks (outside the single token block copied from DESIGN.md; check by scanning)
EVIDENCE: The token block is lines 1 to 117 in each file. Scanning for `#[0-9a-fA-F]{3,8}` after line 117 found zero hits in all nine files. The block in each mock is byte-identical to DESIGN.md lines 117 to 222 (`diff` returned 0 lines for all nine). Colour functions outside the block are `currentColor` or `color-mix(... currentColor ...)` only, which the mocks' own rules allow.
VERDICT:  PASS

### DW-6.5
PREMISE:  every component in the mock maps to a row of the Phase 4 Streamlit mapping table in DESIGN.md
EVIDENCE: Every component carries a `data-map` annotation that points at a Phase 4 component spec (C1 wordmark, C2 short answer, C3 caption, C4 citation mark, C5 inline link, C6 paper block, C7 example pill, C9 My details popover, C10 form input, C11 primary button, C12 quiet and secondary buttons), an LF rule ("LF-15 rule over for-you"), or a mapping-table alias (`M:--info -> blueTextColor` on the limit note, `M:--warning -> yellowTextColor`). The progress box (C8) is not in any mock, so it cannot be mapped (see the status-widget finding under E6).
VERDICT:  PASS (for components present). The missing C8 is an edge-case gap, not a DW-6.5 failure.

### DW-6.3-input
PREMISE:  report Critical/Major/Minor findings from the cross-pillar critique of the rendered pixels, ranked by severity
EVIDENCE: Ranked table above: 2 Critical, 1 Major, 4 Minor (plus the detector's zero). One of the Minor rows (daily-limit reset time) records no defect.
VERDICT:  PASS (report delivered)

## Edge cases (same standing as DW items)

### E1 long paper titles
PREMISE:  long paper titles
EVIDENCE: `final-answer-long-light.png`: source 3 title ("Effects of different daily protein doses ... randomised controlled trial") wraps to three lines, with the continuation aligned under the title (hanging indent past the numeral). No clipping, no truncation, year and study type stay on the last line.
VERDICT:  PASS

### E2 short answer with a long "for you" list
PREMISE:  a short answer with a long "for you" list
EVIDENCE: `final-answer-long-light.png`: six suggestions with a "Might not fit you" caption under each. The 30px serif short answer still leads and remains the largest text. Sources and footer stay in order below. Spacing between items is even.
VERDICT:  PASS

### E3 no-papers-found state
PREMISE:  the no-papers-found state
EVIDENCE: `final-nopapers-light.png` and dark: no evidence line, no "for you", no Sources, no citation marks. A plain message, three example pills, and the standing health-professional line appear in both themes. The copy weakness (medical sentence only) is a Major finding above and is not a structural omission.
VERDICT:  PASS (structure). Copy finding recorded as Major.

### E4 session-limit screen
PREMISE:  the session-limit and daily-limit screens
EVIDENCE (session): `final-limit-session-light.png`: "Note: you have reached the limit of 10 questions for this session (until you close or refresh the page). It keeps running costs down. Start a new session to ask more." Asking stops, the Ask control is faded, and the input is inactive. The next step names a workaround (new session, via refresh or close), which JOURNEY forbids.
VERDICT:  FAIL (Critical, copy contract; see the first finding)

### E5 daily-limit screen
PREMISE:  the session-limit and daily-limit screens
EVIDENCE (daily): `final-limit-daily-light.png`: "Note: Liftature has reached its limit of 100 questions for today, shared by all visitors. The limit keeps running costs down and resets each day. Please come back later." The copy is not the visitor's fault, asking stops, and no reset time is invented.
VERDICT:  PASS

### E6 Streamlit anatomy (fixed top bar, settings menu, centred column, expander, pills, popover, status widgets)
PREMISE:  the mocks must follow Streamlit's anatomy so they are buildable
EVIDENCE: Present and visible: fixed top bar with settings menu at top right (`.lf-top`, `position: fixed`, three-dot icon); centred column about 700px wide (screenshots span x 290 to 990); expander source rows with chevrons (`stExpander`, closed and open); three example pills (`stPills` analogue); My details popover (`stPopoverButton` and body, both themes); primary, secondary and tertiary buttons; number, text and select inputs with labels. Absent: any status widget (no `st.status`, no spinner, no progress box) in any mock or any CSS rule.
VERDICT:  FAIL (Critical, edge-case gap: status widget not evidenced; see the second finding)

### E7 both themes: text contrast, non-text contrast, focus visible
PREMISE:  both themes: text contrast >= 4.5:1, non-text >= 3:1, focus visible
EVIDENCE: Computed from the token block (script in scratchpad, sRGB relative luminance). Light: body ink 16.16:1; caption ink@70% 6.22:1; teal link and label 6.56:1; Ask label on teal 6.56:1; Ask on hover 8.83:1; input edge (`--control-border`) 3.81:1 on paper; popover edge 4.49:1; info, warning and error text 5.62, 5.68 and 5.96:1. Dark: body 15.44:1; caption 7.95:1; teal link and label 8.97:1; Continue label 8.97:1; input edge 4.09:1; info, warning and error text 9.47, 9.31 and 8.95:1. Focus: CSS defines a 2px `currentColor` outline with 2px offset on source rows, links, popover trigger, secondary buttons and pills (`[data-testid="stApp"] ... :focus-visible`), plus an inside ring for the primary button and a 2px ring on form inputs (LF-17). No focus state is rendered in any screenshot.
VERDICT:  PASS (contrast, measured). Focus visible: PASS on structure only; pixel evidence is a coverage gap.

### E8 the general short answer leads the page
PREMISE:  the general short answer leads the page (DW-1.4)
EVIDENCE: On every answer screenshot the first content block after the question box is the "SHORT ANSWER" label and the 30px serif answer. The evidence line, "for you" list and sources come after it.
VERDICT:  PASS

### E9 citation marks underlined and readable
PREMISE:  the citation marks are underlined and readable
EVIDENCE: Raised numerals 1, 2, 3 are underlined at rest in both themes (visible in `final-answer-light.png` and `final-answer-dark.png`). Size per CSS: `max(0.6em, 12px)` on a 30px answer, so 18px at weight 600. Contrast 6.56:1 light, 8.97:1 dark. Adjacent marks are separated by a space.
VERDICT:  PASS

## Assessment A distinctiveness check (ai-tells.md CHECKER mode)
- Aesthetic direction, named: "calm paper-and-ink editorial" (serif answer, hairline rules, footnote numerals, one teal). Not "clean and modern". PASS.
- Typography: system serif (Charter stack) for the answer, system sans for UI. Not Inter, Roboto or Open Sans. PASS.
- Palette: teal on paper, navy-black dark ground. Not a purple gradient. Dark-theme teal is near cyan; see N1 (register-justified).
- Layout: flush-left single column with a dominant 30px serif. Asymmetric by discipline, not centred or card-based. PASS.
- Memorable detail: the barbell wordmark (plates as book spines), the underlined raised footnote numerals, the teal 2px rule over "What this could mean for you". PASS.
- Would a viewer believe "AI made this"? No: the design is restrained and specific. PASS.
Result: no distinctiveness failure.

## Notes (non-blocking)
- N1 (register-justified, Minor): the dark theme uses a lifted teal (#5CC4BA on navy #0B1220). ai-tells.md lists cyan-on-dark as a High tell, but the detector returned zero hits. The teal is a user-approved pin (DESIGN.md "User-confirmed") and the dark theme is the paper-and-ink inversion, so the rationale is recorded. Severity: Minor. No fix required.
- N2 (coverage gap): no headless browser was run. Hover, active, focus-visible and disabled states are verified from CSS only. Loading and error states are not rendered. A browser pass that tabs through each screen would close this.
- N3 (Minor, detail): the confirm "Forget" button is a bordered secondary with a red label. DESIGN.md item 9 asks for the error-coloured label, and does not set the button type. Compliant on colour; the type could be tertiary to match the trigger.
- N4 (Minor, visual): the six "for you" items in the long answer share identical blocks with no grouping. Acceptable at this length; a grouping cue would help if the list grows.
- N5 (Minor, copy): the forget confirm adds "You will need to enter them again to get answers that fit you." This matches `md_confirm` in the copy deck, not the shorter JOURNEY wording. Confirm the deck is the intended source.
- N6: the top-right "My details" text button and the separate three-dot settings icon are on different rows of the same bar. This is consistent with Streamlit chrome, but the mock does not explain it. Harmless.

## Issues (if FAIL)
1. Session-limit next step names a workaround (close or refresh, then start a new session). Violates JOURNEY Screen 2. Critical. Doctrine: Nielsen #10, JOURNEY contract. Fix: remove "Start a new session to ask more." and keep only the plain session definition and one non-workaround next step. Update `limit_session` in the copy deck to match. Author must confirm the wording.
2. No status widget in any mock (the progress box, C8, and the "Loading with live steps" state). Prompt anatomy requirement is unevidenced. Critical. Doctrine: DESIGN.md C8, JOURNEY Ask/answer loading state. Fix: add a `final-progress` light and dark mock built from `st.status(expanded=True)` with the C8 rule set.
3. No-papers screen shows only the medical-branch sentence for a non-medical no-match. Major. Doctrine: Nielsen #9, JOURNEY no-papers part (1). Fix: add a no-match sentence and keep the medical line for the medical branch only. Copy decision needed.

**Verdict: DESIGN-REVIEW FAIL. Blockers: (1) session-limit copy names a workaround (JOURNEY Screen 2, edge case); (2) no status widget or loading state in any mock (prompt anatomy edge case). All other DW items and edge cases pass, with notes.**
