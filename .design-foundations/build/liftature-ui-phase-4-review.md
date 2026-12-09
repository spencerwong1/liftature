# Design Review: Phase 4 - Design system (tokens, Streamlit mapping, CSS-only items)

## Rendered Evidence (Step 0)
- Screenshot: none. This is a spec-only phase (config and CSS drafts plus DESIGN.md). The brief forbids launching the app or a browser, so no pixels were captured. All checks are structure-level, with the pixel gap noted.
- Surface reviewed: `DESIGN.md` section "Design system (Phase 4)" and the Phase 4 change log; `.design-foundations/build/config.toml.draft`; `.design-foundations/build/liftature-extra.css.draft`; `src/app.py` (widget inventory, read only); JOURNEY.md (`/private/tmp/claude-501/s/740732957886/scratchpad/rag-llm-ui/JOURNEY.md`).
- Cross-checked, not relied on: `liftature-ui-phase-4-contrast-report.txt` and `liftature-ui-phase-4-structure-check.txt` (author's evidence). I recomputed a sample of contrast figures and re-ran the key/hex/selector checks myself.
- Streamlit source: read-only, `/Users/spencerwong/Desktop/code/spp/rag-llm/.venv/lib/python3.12/site-packages/streamlit` (installed version 1.68.0).

## Assessment B — Deterministic Detector
- Command: not run. The brief classes this phase as spec-only with no rendered `.html`, so the detector is N/A.
- Exit: 3 (N/A, no rendered artifact), by the no-artifact carve-out.
- Findings: N/A — no rendered artifact.
- Opened only after Assessment A findings were frozen: YES (N/A). The `detect.json` in the build folder is from an earlier phase (timestamp 18:04, before the Phase 4 drafts) and was not used.

## Triage
- Baseline (always-on): visual (design-systems and interaction doctrine applied as the Phase 4 scope) and usability (interaction states, keyboard, focus).
- Dispatched: `design-systems` (token tiers, alias resolution, governance of the token source) and `interaction` (eight-state rules, focus, keyboard, disabled and loading explanation). Both were read from `~/.claude/plugins/cache/rtd/design-for-ai/4.2.0/references/` per pillar-taxonomy §5.
- Not applicable: content-design, data-viz (no charts), deceptive-patterns (no persuasion surface).
- Deferred: none.

## Cross-Pillar Findings (ONE ranked report)
Severity: Critical = breaks a DW requirement · Major = clearly hurts a requirement or the experience · Minor = traceability or polish.

| Severity | Pillar | Problem | Principle | Fix |
|----------|--------|---------|-----------|-----|
| Critical | design-systems | `--chevron-hover` is "not realised (deviation D1)"; `--tooltip-bg` and `--tooltip-text` are "derived and not inverted (deviation D2)". Neither is resolved to a theme option or marked CSS-only, so DW-4.1 ("all semantic aliases resolved") is not met. D1's stated reason (icon colour needs "icon internals") conflicts with the design's own accepted policy: LF-5 and LF-6 already target `data-testid="stExpander"`. | DW-4.1; design-systems rule "alias tier isolates consumers, no component refers to a raw value" | Add an LF rule that sets the chevron on `summary:hover` to `var(--lf-accent)` on the same `stExpander` hook (or record it as CSS-only with a true reason). For the tooltip, Streamlit has no tooltip colour option, so mark both tooltip aliases CSS-only and "unused, no widget has help=". |
| Major | interaction | Text inputs (form input row) rely on Streamlit's default focus ring. The author's own report gives that ring 2.30:1 on light paper (below 3:1). The spec's fallback is "edge turns to accent" (accent 6.56:1 as non-text), which is not computed anywhere. Live check 4 flags it. No CSS covers input focus. | Interaction doctrine: visible focus at 3:1 and 2px+ (WCAG 2.4.7 / 1.4.11); DW-4.2 focus state | Compute the focus border colour contrast in both themes, or add an LF-7 rule for `input:focus-visible` (`outline: 2px solid currentColor`). Close live check 4 before the code pass. |
| Major | interaction / usability | Citation click opening its paper block depends on user decision (2), which is not yet approved. The no-script fallback only scrolls and washes, so the click does not open the block. JOURNEY.md line 145 says the citation "scrolls to and opens its matching source block". | Nielsen #1 (visibility of system status) and #4 (consistency with the spec); interaction "a click must produce the expected change" | Get decision (2). If the script is refused, record the JOURNEY.md deviation in JOURNEY.md, not only in DESIGN.md. |
| Major | design-systems | Token source is duplicated. The 8 distinct CSS hex values and the 28 distinct config hex values are all present in the DESIGN.md locked block (72 distinct hex). Three hand-maintained copies now exist (DESIGN block, `config.toml.draft`, CSS LF-0). The Phase 4 section says "one place to change a colour", which is untrue. | DW-4.4; design-systems "changing global tokens means re-running palette.mjs, not editing hex by hand" | Generate `config.toml` and the LF-0 block from the locked block with a script, or name one file as the source and say so. |
| Minor | design-systems | Component table maps the popover edge to `--control-border` (3.81 light / 4.27 dark), but LF-14 uses `currentColor` at 60% (recomputed 4.49 light / 6.09 dark). Captions map to `--helper-text` (#4f5b72, 6.12 on surface), but LF-4 uses `currentColor` at 70% (recomputed 6.03 on surface). Both pass 3:1 or 4.5:1. The substitutions are documented in the LF rows but not in the component table. | Token traceability (W3C DTCG tiering: component tokens reference an alias) | Update the component table to name the substitutions, or change the CSS to use the alias values. |
| Minor | design-systems | `--surface-hover`, `--surface-active` and `--placeholder` render Streamlit-derived fills, not the locked values. The mapping gives 14.70:1 for text on hover, while the locked contrast table says 13.76. The locked block no longer describes what renders. | Single source of truth | Add a sentence to the locked block that these three are derived at render time. |
| Minor | interaction | The chevron icon colour stays at text colour and swaps icon instantly (D1). The stated reason is weak (see the Critical row). | Interaction: affordance should be visible in the state | Fixed by the Critical fix above. |
| Minor | design-systems | `@supports` fallback: `--lf-on-accent: Canvas` resolves to pure white in light mode, which the Never list forbids (#FFF). `--lf-accent: currentColor` turns the wordmark plates into the text colour (paper in dark). Only affects browsers without `light-dark()`. | Never list (no #FFF); palette integrity | Use explicit tokens in a neutral fallback, or document the fallback as ink-only. |
| Minor | interaction | LF-12 puts `scroll-margin-top` on `.lf-anchor` and `[id^="source-"]`, but the anchor is an empty inline `span`. I could not confirm from source that scroll-margin applies to an empty inline box. | Edge case: scroll margin preserved | Make the anchor `display:block; height:0`, or keep it as a live check (flagged). |

## Requirement Fulfillment

### DW-4.1
PREMISE:  "all semantic aliases resolved to Streamlit theme options or marked CSS-only"
EVIDENCE: Locked block has 32 aliases. Mapping table (DESIGN.md Phase 4) resolves 30 of them to a theme option (verified: every `config.toml.draft` key and the mapped options exist as literal option names in streamlit 1.68 `config.py`), or to a marked CSS-only LF rule, or to Streamlit derivation. Unresolved: `--chevron-hover` ("not realised, deviation D1") and `--tooltip-bg`/`--tooltip-text` ("derived and not inverted, deviation D2"). Neither is a theme option or a marked CSS-only item. Deviations are documented, so this is not silent, but the requirement says "all".
VERDICT:  FAIL (blocker)

### DW-4.2
PREMISE:  "every component has default, hover, focus, active, disabled and loading states specified, or marked 'inherited, not controllable in Streamlit'"
EVIDENCE: State matrix has 12 component rows (wordmark, short answer, captions, citation mark, inline link, paper block, example pill, progress box, popover, form input, primary button, secondary/quiet buttons) by 6 state columns. All 72 cells are populated (checked). The "inherited" marker is used with a definition above the table; it is not the literal phrase "inherited, not controllable in Streamlit", which is a wording gap. Open item: the form-input focus cell is "inherited ... live check", and the author's default-ring figure (2.30:1 light) is below 3:1.
VERDICT:  PARTIAL (not counted as a blocker; see the Major focus finding)

### DW-4.3
PREMISE:  "CSS-only items listed, each with a reason the theme cannot do it"
EVIDENCE: 17 LF rows (LF-0 to LF-16) in DESIGN.md. CSS tags match the rows (LF-0b is the `@supports` sub-block of LF-0). Each row gives a reason. Two reasons are weak: LF-6 is a design rule rather than a theme limit, and D1 (chevron) can use the same hook already relied on. The second is covered by the Critical finding.
VERDICT:  PASS (structure-level; reasons noted)

### DW-4.4
PREMISE:  "no hard-coded hex values outside the token block"
EVIDENCE: DESIGN.md Phase 4 section contains 0 hex values (checked). `liftature-extra.css.draft` contains 8 distinct hex values, all inside the `:root` LF-0 token block (checked). `config.toml.draft` contains 58 hex lines (28 distinct) outside both the CSS token block and the DESIGN locked block. The config header calls itself "the token block for Streamlit", so the requirement's "the token block" is ambiguous. Every value matches the locked block (subset check, 0 mismatches).
VERDICT:  PARTIAL (ambiguous block definition; duplication is a Major finding)

### DW-4.5
PREMISE:  "every CSS-only item renders correctly in both themes without a theme selector"
EVIDENCE: Structure: `liftature-extra.css.draft` has no `data-theme`, no `prefers-color-scheme`, no `.dark` selector (grep checked); no named colours; `color-mix()` appears only on `currentColor` (4 uses); `light-dark()` appears only in the four token pairs and the `@supports` test. Streamlit 1.68 static bundle sets `colorScheme` to light or dark on several containers (checked), so `light-dark()` resolves per container, which is consistent with the spec's claim. Not verified: that this covers `stApp`/`stMain` and the popover portal, and any actual render in either theme. No browser was allowed.
VERDICT:  PASS (structure-level; pixel gap noted as Note, live checks 1 and 5)

### DW-4.6
PREMISE:  "interaction spec states whether a citation click also opens its paper block"
EVIDENCE: Interaction spec states explicitly: "A citation click scrolls to its source, opens it if it is closed, and runs the landing wash." Mechanism is one delegated listener calling `summary.click()`. The no-script fallback is stated as scroll and wash only. The script is user decision (2), not yet approved.
VERDICT:  PASS (statement is clear; the default path needs decision (2), and see the Major JOURNEY finding)

## Edge cases

### E1 — the expander must stay keyboard operable
EVIDENCE: Confirmed in the Streamlit 1.68 bundle: expander root is `details`, header is `summary` with `onClick`, body `stExpanderDetails` gets `inert` when closed. The LF-7 rule adds a visible focus ring on `stExpander summary:focus-visible`. Enter and Space toggle a native summary. The citation script uses `summary.click()` so Streamlit's handler stays in step. Double-toggle risk is live check 8.
VERDICT:  PASS

### E2 — citations jump to anchors under the fixed top bar (scroll margin preserved)
EVIDENCE: LF-12 sets `scroll-margin-top: 5rem` on the anchor and `[id^="source-"]`. At `baseFontSize = 18` that is 90px, above the 3.75rem header (67.5px at 18px). The margin is therefore 22.5px clear. Caveat: anchor is an empty inline span (see the Minor finding). Live check.
VERDICT:  PASS (structure-level)

### E3 — no reliance on unstable Streamlit internal class names, with any that remain recorded and ranked by stability
EVIDENCE: No emotion class names in the CSS. The hook table records every remaining hook and ranks it (ours, documented `st-key-`, HTML, `data-testid`, least stable: popover testids, `stBaseButton-<kind>`, caption opacity). Checked in the 1.68 bundle: `stExpander`, `stExpanderDetails`, `stCaptionContainer`, `stHtml`, `stPopoverBody`, `stPopoverButton` appear; `stBaseButton-${kind}` is generated and the kinds `primary` and `primaryFormSubmit` exist. Not individually checked: `stApp`, `stMain`, `stMarkdownContainer`.
VERDICT:  PASS

### E4 — the 60-75 character measure and baseFontSize = 18 re-verification
SETTLED FROM SOURCE: `baseFontSize` is an `int` option in 1.68 `config.py` (checked). Measure is `32em`, so it is 576px at 18px, which fits the 700px column. Because the measure is in em, the Phase 3 characters-per-line figure (65-73) holds at 18px regardless of column width. Short answer runs at about 51 characters per line: a stated display-type exemption, not a violation.
NOT SETTLED (flagged live): characters per line as rendered in the running app, the 15.75px widgets beside 18px prose, and the claim that Streamlit scales every rem with `baseFontSize` (from the author's source reading; I did not re-verify it).
VERDICT:  PASS (settled part recorded; live part flagged, as the brief asks)

**All requirements met:** NO (DW-4.1 FAIL; DW-4.2 and DW-4.4 PARTIAL)

## Notes (non-blocking)
- Pixel gap: no screenshot, no browser. Every visual claim (focus contrast in use, `light-dark()` in both themes, popover, measure, the 500ms expander animation, the stale 33% fade) is unverified. The design lists 12 live checks; these are the ones that matter most for the code pass: 1 (`light-dark()` in Streamlit), 4 (input focus), 5 (popover in portal), 8 (citation script), 10 (heading sizes).
- Verified from source, which supports the design: the `details`/`summary` keyboard model, `inert` on closed bodies, the `stBaseButton-<kind>` generation, the option names and types, and `colorScheme` on containers.
- Not re-verified: the `font` string pass-through and lowercasing claim, and the rem scaling claim. Both are the author's source reading.
- Per the author's own report, every required pair passes; I reproduced the sample (caption, edge, focus ring, white label on dark accent 2.09:1) to within 0.01.
- The Streamlit default white label on the dark accent is 2.09:1 (recomputed). The spec overrides it through LF-8, which is correct.
- Fine as specified: the Never list, the motion budget, and the reduced-motion handling (LF-16) are consistent with the rules.
- Scope limits: this review did not run the app, did not call any API, and did not run git.

## Issues (if FAIL)
1. DW-4.1 — Critical / design-systems / alias resolution (W3C DTCG tiering; DW-4.1) — resolve `--chevron-hover` with an LF rule on the `stExpander` hook or record it as CSS-only with a true reason; mark `--tooltip-bg`/`--tooltip-text` CSS-only and unused, with the reason.
2. DW-4.2 focus on text inputs — Major / interaction (WCAG 2.4.7, 3:1 focus) — compute the focus-edge contrast or add an input focus ring rule; close live check 4.
3. DW-4.4 token source — Major / design-systems (single source of truth) — generate `config.toml` and LF-0 from the locked block, or name the source file.
4. Citation click opens block — Major / interaction and usability (Nielsen #1, #4) — get decision (2); if refused, record the JOURNEY.md deviation.
5. Traceability and polish — Minor — component-table substitutions, derived-token note, `@supports` fallback white, empty inline anchor, and the chevron reason.

**Verdict: FAIL — blocker: DW-4.1 (two aliases unresolved and not marked CSS-only). DW-4.2 and DW-4.4 are PARTIAL and should close before PASS.**
