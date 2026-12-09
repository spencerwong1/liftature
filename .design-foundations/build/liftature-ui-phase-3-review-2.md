# Design Review: Phase 3 - Type and Colour Tokens (spec-only, second review)

## Rendered Evidence (Step 0)
- Screenshot: none. Spec-only phase. No browser was launched (machine memory constraint). No pixel-level contrast, spacing, or line-length check was possible; all contrast figures below are computed from hex values in DESIGN.md.
- Surface: `DESIGN.md` (light `:root`, `[data-theme="dark"]`, type block, change log, Contrast section, Colour strategy, Motion, AI-tells table). Cross-checked against `.design-foundations/build/liftature-ui-phase-3-contrast-report.txt`, `.design-foundations/build/liftature-ui-phase-3-linelength.txt`, the Decision Log in `.design-foundations/plans/2026-12-09-liftature-ui.md`, and `JOURNEY.md` (control types only). The prior review (`liftature-ui-phase-3-review.md`) was read after this review's own computations, and its findings were checked one by one, not accepted.
- Fonts on this Mac checked directly: `/System/Library/Fonts/Supplemental/Charter.ttc` and `Georgia*.ttf` (name tables parsed with `python3 -I`).

## Computation Method
- Script: inline `python3 -I` heredoc (nothing written to disk). It parsed the `:root` and `[data-theme="dark"]` token blocks from DESIGN.md, resolved every `var()` chain per theme, and computed WCAG 2.x relative luminance and contrast ratios.
- Coverage: about 80 pairs per theme, covering text on background / surface / surface-hover / surface-active / accent-bg-subtle; text-secondary; accent; accent-hover; on-accent; placeholder; helper; widget label; tooltip; popover; all four functional text colours on bg, surface and own tint; control-border; chevron; chevron-hover; focus; functional icon colours; plus four unstated functional-on-surface pairs. Also the decorative dividers (reported, exempt), and the 10-step neutral ramp monotonicity.
- Result: 0 failures against the required thresholds (4.5:1 text, 3:1 non-text) in either theme.
- Lowest required values (computed): light text-secondary on surface-active 5.49; light accent on surface-active 5.58; light control-border on surface-active 3.24; light chevron on surface-active 5.49; dark text-secondary on surface-active 8.20; dark control-border on surface-active 3.50; dark error on error-bg 7.71. Unstated but passing: light info on surface-active 4.79, light warning on surface-active 4.84.
- Ramp monotonic against ground in both themes (light 1.00 to 16.16; dark 1.00 to 15.44).
- Decorative dividers (computed, exempt by the recorded user decision): light `--border` 1.57 to 1.65, `--border-subtle` 1.35 to 1.42; dark `--border` 1.95 to 2.03, `--border-subtle` 1.55 to 1.62.

## Assessment B - Deterministic Detector
- Command: not run. This is a spec-only phase with no rendered `.html` or mock in scope, and `scripts/detect.mjs` is not present in this workspace.
- Exit: N/A (no rendered artifact).
- Findings: N/A - no rendered artifact.
- Opened only after Assessment A findings were frozen: N/A. The earlier `.design-foundations/build/detect.json` was not read.

## Triage
- Baseline (always-on): visual + usability. Usability is limited to the focus, hover and link-identity cues in the token spec.
- Dispatched:
  - `fonts`: the spec defines the type stacks, scale, weights and loading method. Doctrine read: `chapter-03-typography.md` (primary) and `appendix-fonts-and-typography.md` (companion, scanned for must-pass and weight/measure rules).
  - `color`: the spec defines the palette, roles and functional colours. Doctrine read: `chapter-08-color-science.md` (primary) and `chapter-09-color-theory.md` (companion, scanned for link-colour convention and must-pass rules).
- Not applicable: data-viz (no charts), content-design (no product copy beyond the tagline), journey (JOURNEY.md is not a DW item here; read only for control types), behavioral and deceptive-patterns (no persuasion surface).
- Deferred: none.

## Cross-Pillar Findings (ONE ranked report)

Assessment A only (detector N/A). Ranked by severity.

| Severity | Pillar | Problem | Principle | Fix |
|----------|--------|---------|-----------|-----|
| Major | visual (color) + usability | Inline text links are identified by colour alone. No underline or other non-colour cue is specified at rest. Computed link-to-body-text contrast is 2.47:1 in light (`#0A6464` on `#0F1B33`) and 1.72:1 in dark (`#5CC4BA` on `#EDE9DF`), both below 3:1. The footer notice links appear on every screen (JOURNEY.md, footer). Only the source-row title is underlined, and only on hover. | ch08 must-pass: colour must not be the only cue (redundant cue); ch09 link convention; WCAG 1.4.1 (use of colour) | Specify a 1px underline at rest for inline prose links (the same treatment as the row-title hover, offset 3px). Keep citation marks and source-row titles as they are. |
| Major | fonts | The serif stack is specified at weight 500 (short answer) and 600 (wordmark, h2). Those weights do not exist in the stack's faces. Checked on this Mac: `Charter.ttc` contains Roman (400), Bold (700) and Black (900) only. `Georgia` contains Regular and Bold only. Under CSS font matching, 500 renders as 400 and 600 renders as 700. The spec's hierarchy therefore does not render as written. (Palatino was not inspected. `Palatino.ttc` is present on this Mac but its faces were not parsed.) | ch03 must-pass (typeface suited to the medium and its real structure); appendix: load the actual weights, do not assume them | Specify the serif weights the stack actually supplies (400 and 700, or 900 if the heavier look is wanted), or state the rendered weight per platform. Do not present 500 and 600 as the design intent. |
| Minor | color | The "Short answer" label and other non-link text are set in teal (`--accent`). ch09 reads teal and blue text as a link cue. The Colour strategy has no rule saying teal is reserved for links or accent roles that are clearly not links. | ch09 must-pass: accent colour should not blur the link convention | Keep the label, but state in the Colour strategy that non-link accent text is a labelling role and is never underlined or hovered. Or set the label in ink and keep the 2px rule as the accent. |
| Minor | fonts | Line-length evidence is partly proxied. `liftature-ui-phase-3-linelength.txt` has rows for Charter and Georgia only, with no Palatino row, although DESIGN.md (line 59) says the 30px answer was checked in Palatino. The "Segoe-ish proxy" row is not Segoe UI. The 60-75 character method is stated and Phase 4 re-verification is recorded, so the edge case is met, but the Palatino claim is not evidenced. | Edge case: line length by a stated method, Phase 4 re-verification | Either add the Palatino row or remove the Palatino claim. Keep the Phase 4 re-measure. |
| Minor | fonts | The citation mark at 12.6px (0.7em of 18px) is off the stated type scale (12/14/18/24/30/36). Source-row numerals, which are in accent but are not superscripts, have no stated size. | Clarity of stated effective size (edge case) | Add the source-numeral size to the type table. Optionally promote 12.6px to a named step or state that it is a derived size. |
| Note | visual | Row hover is a 1.06:1 background change (`#efece7` on `#f5f2ed`). It is paired with a 1px title underline and a chevron colour change, so it is not colour-only and the exemption holds. | DW-3.2 exemption conditions | None required. |
| Note | visual | Distinctiveness (ai-tells CHECKER mode): the direction is nameable ("Annotated Paper": paper, ink, one teal, real footnotes), and the footnote apparatus and barbell wordmark are specific choices. This is a spec-level judgment, not a pixel-level one. No Critical distinctiveness failure. | ai-tells.md CHECKER mode | None. |

## Requirement Fulfillment

### DW-3.1
PREMISE:  "all text/background pairs, including the replaced pinned steps and the placeholder / Streamlit-internal text tokens, pass WCAG AA (>=4.5:1 body, >=3:1 large) in light and dark, verified by computed contrast ratio"
EVIDENCE: Recomputed from the DESIGN.md hex values. Every text pair in the set passes in both themes, 0 failures. Light: text on background 16.16, on surface 15.35, on surface-hover 14.55, on surface-active 13.76, on accent-bg-subtle 15.24; text-secondary (placeholder, helper, chevron) on background 6.44, surface 6.12, surface-hover 5.80, surface-active 5.49; accent 6.56 / 6.23 / 5.90 / 5.58; accent-hover 8.83 / 8.39 / 7.95; on-accent 6.56 on accent, 8.83 on accent-hover; tooltip 16.16; popover 16.16 / 14.55; widget label 16.16 / 15.35; helper on popover 6.44. Functional text on bg, surface and own tint: error 5.96 / 5.66 / 5.51; success 5.36 / 5.09 / 5.05; warning 5.68 / 5.40 / 5.32; info 5.62 / 5.34 / 5.26. Unstated pairs also pass: info on surface-active 4.79, warning on surface-active 4.84 (lowest light text pairs). Dark: text 15.44 / 14.79 / 13.77 / 12.66; text-secondary 10.01 / 9.58 / 8.93 / 8.20; accent 8.97 / 8.59 / 8.00 / 7.35; accent-hover 10.79 / 10.34 / 9.63; on-accent 8.97 / 10.79; tooltip 15.44; popover 15.44 / 13.77; functional text 7.71 to 9.77 (lowest error on error-bg 7.71). The replaced neutral steps 2-11 are the surfaces tested. Pinned endpoints 1 and 12 are the background and text tested.
VERDICT:  PASS

### DW-3.2
PREMISE:  "interactive elements and the borders that identify controls (inputs, buttons, pills, focus ring, expander chevron) pass >=3:1 non-text contrast in both themes; purely decorative hairline dividers are exempt (this exemption is a recorded user decision, 2026-12-09, in the plan's Decision Log), provided each clickable row is identified by its chevron and title at >=3:1 and has hover and focus-visible states"
EVIDENCE: Decision Log entry verified in `.design-foundations/plans/2026-12-09-liftature-ui.md` line 207: "Paper-block dividers stay faint and decorative; clickable rows are identified by chevron, title and hover/focus states at >=3:1 (user, 2026-12-09). DW-3.2 amended accordingly." Computed non-text pairs, all passing in both themes: control-border (inputs, pills, secondary buttons, popover edge) light 3.81 / 3.62 / 3.43 / 3.24 (surface-active) / 3.81 (popover); dark 4.27 / 4.09 / 3.81 / 3.50 / 4.27. Focus ring (`--focus`, 2px, 2px offset): light 16.16 / 15.35 / 14.55 / 13.76 / 15.24; dark 15.44 / 14.79 / 13.77 / 12.66 / 12.99. Expander chevron (`--chevron`): light 6.44 / 6.12 / 5.80 / 5.49; dark 10.01 / 9.58 / 8.93 / 8.20. Chevron hover (`--chevron-hover`, accent): light 6.56 / 5.90; dark 8.97 / 8.00. Accent fill / rule: light 6.56, dark 8.97. Clickable row identification: title `--text` 16.16 / 14.55 / 13.76 light and 15.44 / 13.77 / 12.66 dark (rest / hover / pressed); chevron as above. Row hover: background change plus 1px title underline (offset 3px) and chevron to accent. Row focus-visible: 2px `--focus` ring, 2px offset, around the whole row (DESIGN.md lines 162-166). Decorative dividers (`--border`, `--border-subtle`) computed at 1.35 to 2.03, exempt by the decision above. Required pairs: 0 failures. Caveat: this is spec-level. The row states and the control-border mapping are for Phase 4 to implement, not yet rendered.
VERDICT:  PASS

### DW-3.3
PREMISE:  "type scale and semantic aliases (`--background`, `--surface`, `--text`, `--accent`) defined for both themes"
EVIDENCE: Type scale (`--t-label` 12, `--t-small` 14, `--t-body` 18, `--t-h2` 24, `--t-answer` 30, `--t-wordmark` 36) with line-height and measure tokens is defined in `:root`, which applies to both themes; the dark block does not override it. Aliases `--background`, `--surface`, `--text`, `--accent` are defined in the light `:root` block and again in `[data-theme="dark"]`. Resolved values: light `#FAF8F4` / `#f5f2ed` / `#0F1B33` / `#0A6464`; dark `#0B1220` / `#101725` / `#EDE9DF` / `#5CC4BA`. Both theme maps resolve with no undefined variable (script parse).
VERDICT:  PASS

### DW-3.4
PREMISE:  "functional colours (error, success, warning, info) defined for both themes, and not colour-only (a text or icon cue is specified)"
EVIDENCE: Light and dark each define `-3`, `-9` and `-11` ramps for error, success, warning and info, plus the aliases `--error`, `--error-bg`, `--success`, `--success-bg`, `--warning`, `--warning-bg`, `--info`, `--info-bg`. The cue is specified in the Colour strategy (DESIGN.md line 100): error gets a "Something went wrong:" lead-in or a cross icon (U+2715 shape); success gets a "Done" label or tick; warning gets a "Heads up:" lead-in or a triangle; info gets a "Note:" lead-in or an "i". Icons must carry an accessible name. The `-9` fills are stated as not used alone (they fail 3:1 on paper). Computed: functional text and icons pass in both themes (see DW-3.1 and DW-3.2).
VERDICT:  PASS

## Edge cases

### E1. Superscript citation links: AA colour and unambiguous effective pixel size per context
EVIDENCE: Colour `--accent` computed at 6.56 on background, 6.18 on the landing wash, 5.90 on surface-hover (light); 8.97, 7.54, 8.00 (dark). Effective sizes are stated per context (18px in the 30px short answer; 12.6px in 18px prose), floor 12px, and the hit area is at least 24x24px. Held to 4.5:1 because both sizes are small text. Gap (Minor, see table): 12.6px is off the type scale, and source-row numerals (accent, not superscript) have no stated size.
VERDICT:  PASS

### E2. Muted captions ("might not fit you", evidence line) not below AA
EVIDENCE: `--text-secondary` (the token used for captions, evidence line, and helper and placeholder text) computed at 5.49 (light, surface-active, worst case) and 8.20 (dark, worst case). All surfaces listed in the spec pass. Captions are 14px (`--t-small`).
VERDICT:  PASS

### E3. Body line length 60-75 characters by a stated method, with Phase 4 re-verification noted
EVIDENCE: Stated method: `theme.baseFontSize = 18`, prose capped at `--measure: 32em` (576px), `text-wrap: pretty`. Re-verification is recorded as a Phase 4 item (DESIGN.md lines 89, 516-517). The 65-73 character figure is the author's headless-Chrome measurement (`liftature-ui-phase-3-linelength.txt`: 32em at 18px, min 65, max 73, avg 68). I did not reproduce it (no browser). Gap (Minor): the Palatino row is missing, although the spec claims it.
VERDICT:  PASS (on the stated method, with the measured value unreproduced by me)

### E4. Fonts use a named loading method with a system fallback
EVIDENCE: DESIGN.md (Type section): "named system stacks, no network fetch, no self-hosting". `--font-serif`: Charter, "Bitstream Charter", "Iowan Old Style", "Palatino Linotype", Palatino, Georgia, serif. `--font-sans`: system-ui, -apple-system, "Segoe UI", "Helvetica Neue", sans-serif. Both end in a generic family. Gap (Major, see table): the serif weights 500 and 600 are not supplied by these faces, so the named method is met but the stated weights do not render.
VERDICT:  PASS (named method and fallback present; the weight issue is a Major note)

## Prior review (liftature-ui-phase-3-review.md): status of each finding

| Prior finding | Status now | Evidence |
|---------------|-----------|----------|
| Critical: `--border` / `--border-subtle` at 1.35 to 2.03, DW-3.2 "borders" wording | Resolved by the user-recorded amendment, not by a token change | Decision Log line 207 records the exemption. DW-3.2 text now contains it. The token values are unchanged (I still compute 1.35 to 2.03). Row identification (chevron, title), hover and focus states are now specified. I checked each condition and did not defer. |
| Major: placeholder, helper, tooltip, popover, widget-label text not assigned or computed | Resolved | `--placeholder`, `--helper-text`, `--widget-label`, `--tooltip-*`, `--popover-*` added; all computed in both themes (passing). |
| Minor: functional colours colour-only | Resolved | DESIGN.md line 100 specifies the text or icon cue for each state. |
| Minor: 60-75 measure rests on an author measurement | Still open, non-blocking | Unchanged. Phase 4 re-measurement is recorded. The Palatino gap is new (see E3). |
| Minor: citation mark sizing ambiguous | Resolved | Effective size is written per context (18px and 12.6px). |
| Note: `--accent-hover` text pairs not recomputed | Resolved | Recomputed here: 8.83 / 8.39 / 7.95 / 8.33 light; 10.79 / 10.34 / 9.63 / 9.08 dark. Matches the spec. |

## Notes (non-blocking)
- No pixel evidence. This is a spec-only phase. Pixel-level contrast, squint-test texture, letterfit, line length and the Streamlit theme mapping are Phase 4 items. The verdicts above are computed from hex values and the spec text.
- Assessment B is N/A (no rendered artifact). It is not a skipped detector.
- The Phase 4 open questions in DESIGN.md (theme.font acceptance, baseFontSize 18 not oversizing widgets, `--measure` landing on prose, citation landing hook, popover shadow theming) remain open and are not blockers here.
- Interactive controls in JOURNEY.md are the question box, Ask button, example pills, citation marks, "Read the paper" link, My details popover and its Edit control (disabled while loading), and source-row expanders. All are covered by the tokens. Streamlit's native checkbox, radio, toggle, slider and select are not used in the journey.
- Disabled controls are exempt from WCAG contrast. DESIGN.md keeps them at `--text-secondary` on `--surface` anyway (computed 6.12 light, 9.58 dark).
- Verdict was computed from the stated rules. The two Major findings (inline-link cue, serif weights) and the three Minor findings are not blockers under those rules, because none is Critical and none breaks a listed requirement or edge case. They are recommended fixes before Phase 4.

## Issues (if FAIL)
None blocking. Recommended, non-blocking:
1. Major / visual (color) + usability / WCAG 1.4.1, ch08 redundant cue / Fix: underline inline prose links at rest (2.47:1 light and 1.72:1 dark link-to-text contrast, colour-only).
2. Major / fonts / ch03 must-pass, appendix (actual weights) / Fix: specify the serif weights the stack supplies (400 and 700, or 900), or state the rendered weight per platform. 500 and 600 render as 400 and 700 on Charter and Georgia.
3. Minor / color / ch09 link convention / Fix: state that non-link accent text is a labelling role, or set the "Short answer" label in ink.
4. Minor / fonts / edge case E3 evidence / Fix: add the Palatino row or remove the Palatino claim.
5. Minor / fonts / stated size / Fix: add the source-numeral size; name or derive the 12.6px citation mark size.

**Verdict: PASS (no blockers). DW-3.1, DW-3.2, DW-3.3, DW-3.4 and all four edge cases are met on the stated rules. Majors and Minors are Notes; the Majors are recommended before Phase 4.**

DESIGN-REVIEW PASS. Report written to /private/tmp/claude-501/s/740732957886/scratchpad/rag-llm-ui/.design-foundations/build/liftature-ui-phase-3-review-2.md
