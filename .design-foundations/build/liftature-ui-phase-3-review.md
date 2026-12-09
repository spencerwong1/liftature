# Design Review: Phase 3 - Type and Colour Tokens (spec-only)

## Rendered Evidence (Step 0)
- Screenshot: none. Spec-only phase; no rendered surface was reviewed. Browser not launched (per instructions).
- Surface: `DESIGN.md` token block (light and dark), type scale, change log. Cross-checked against the author's reports only after my own computation.
- Recomputation: WCAG 2.x relative luminance and contrast ratio, computed from the hex values in the `:root` and `[data-theme="dark"]` blocks of DESIGN.md with a python3 script (run with -I, nothing written into the project). 80+ pairs across both themes, including every text pair on background/surface/hover/active/accent-bg-subtle, accent and on-accent, all functional text and tint pairs, control borders, accent and focus as non-text, and divider/border tokens.

## Assessment B - Deterministic Detector
- Command: not run. No `scripts/detect.mjs` exists in this workspace, and no `.html` artifact for this phase exists (the only HTML files are `mocks/answer-screen.html`, `mocks/answer-styled-draft.html` from earlier phases, and `.design-foundations/build/phase-3-tools/measure.html`, a measuring tool).
- Exit: N/A (no rendered artifact for this phase).
- Findings: N/A - no rendered artifact.
- Opened only after Assessment A findings were frozen: N/A (the author's `detect` result in DESIGN.md §AI-tells is provenance only and was not used).

## Triage
- Baseline (always-on): visual + usability. Usability has nothing operable to review in a token spec, so the usability baseline is noted only where it touches focus/control visibility.
- Dispatched: `fonts` (primary `chapter-03-typography.md`, companion `appendix-fonts-and-typography.md`) because the spec defines a type stack, scale and loading method. `color` (primary `chapter-08-color-science.md`, companion `chapter-09-color-theory.md`) because the spec defines the palette, roles and functional colours.
- Not applicable: data-viz (no charts), content-design (no copy), journey (JOURNEY.md not in scope of these DW items), behavioral/deceptive-patterns (no persuasion surface).
- Deferred: none.

## Cross-Pillar Findings (ONE ranked report)
| Severity | Pillar | Problem | Principle | Fix |
|----------|--------|---------|-----------|-----|
| Critical | visual (color) | `--border-subtle` (#ced3dc light, #30394b dark) and `--border` (#bec4d0 light, #3e485a dark) measure 1.42 / 1.65 on bg and 1.35 / 1.57 on surface (light), and 1.62 / 2.03 on bg and 1.55 / 1.95 on surface (dark). DW-3.2 says "borders" pass >=3:1; the DESIGN exempts dividers as "decorative, no WCAG target", but the source rows are interactive (disclosure chevron, hover row, Motion row 1) and hairline-separated, so the rule that separates them is not clearly decorative. | WCAG 1.4.11 (non-text contrast) for visual information needed to identify a component; the spec's own Motion row 1 names source rows as interactive | Either (a) use `--control-border` (>=3:1) for the boundary of interactive rows and keep 1px decorative hairlines only for non-interactive section rules, stating which is which; or (b) get the user to amend DW-3.2 to "interactive borders" with the exemption written into the requirement. Option (a) is the only fix that meets the listed wording as written. |
| Major | visual (color) | "All text/background pairs" is not closed: the token set does not assign a colour to input placeholder text, Streamlit helper/tooltip/popover text, or the widget label colour. None of these are computed. | Literal DW-3.1 scope; ch08 "must pass" (evidence for the pair before it is used) | Add `--placeholder` (or state that it equals `--text-secondary`) and a computed row for it in both themes; list the Streamlit-internal text roles that Phase 4 must map and verify. |
| Minor | visual (color) | Functional states (error, success, warning, info) are colour-only in the spec. Nothing says each state also carries an icon, a word or a position cue. | ch08 "Must pass": colour must not be the sole differentiator for critical state | Add a sentence to the Colour strategy: every functional state is paired with a text label or icon. Not a listed requirement, so not a FAIL. |
| Minor | fonts | The 30px serif short answer and 18px sans body are specified, but the 60-75 character measure rests on an author measurement in headless Chrome (`liftature-ui-phase-3-linelength.txt`), not reproduced here. Streamlit's `baseFontSize = 18` is unconfirmed (deferred to Phase 4 in the DESIGN open questions). | Edge case: line length by a stated method | Keep as stated; Phase 4 must re-measure in the running app. |
| Minor | fonts | Citation mark sizing reads "0.6em in the 30px short answer" and then "(18px)" in the table; the em base is the parent, so the stated px values are correct, but the sentence is ambiguous. | Clarity of the stated effective size | Write the effective size once per context: "18px in the short answer, 12.6px in prose". |
| Note | visual (color) | `--accent-hover` as link text (light 8.83, dark 10.79 per author) was not recomputed by me; the core set was. | Evidence coverage | Recompute with the same script in Phase 4. |

## Requirement Fulfillment

### DW-3.1
PREMISE:  "all text/background pairs, including the replaced pinned steps, pass WCAG AA (>=4.5:1 body, >=3:1 large) in light and dark, verified by computed contrast ratio"
EVIDENCE: Recomputed (python3, sRGB luminance, WCAG 2.x). Light: text #0f1b33 on background #faf8f4 16.16, on surface #f5f2ed 15.35, surface-hover #efece7 14.55, surface-active #e9e6e0 13.76, accent-bg-subtle #e0f6f5 15.24. text-secondary #4f5b72 on background 6.44, surface 6.12, hover 5.80, active 5.49, accent-bg-subtle 6.08. accent #0a6464 on background 6.56, surface 6.23, accent-bg-subtle 6.18. Dark: text #ede9df on background #0b1220 15.44, surface 14.79, hover 13.77, active 12.66, accent-bg-subtle 12.99. text-secondary #b6becc on background 10.01, surface 9.58, hover 8.93, active 8.20, accent-bg-subtle 8.42. accent #5cc4ba on background 8.97, surface 8.59, hover 8.00, accent-bg-subtle 7.54. Pinned steps 1 and 12 are the endpoints used above, and the replaced steps 2-11 are the surfaces they were tested on. Functional text pairs (error, success, warning, info) also pass in both themes (min 5.05 light, 7.71 dark). Not verified: any text pair not in the token set (see Major finding: placeholder and Streamlit-internal text).
VERDICT:  PASS (for the enumerated token pairs). Open gap logged as Major; it does not change this verdict because the DW text is bounded by the pairs the spec names.

### DW-3.2
PREMISE:  "interactive elements and borders pass >=3:1 non-text contrast in both themes"
EVIDENCE: Interactive elements pass. `--control-border` #757f91 on background 3.81, surface 3.62, surface-hover 3.43, surface-active 3.24 (light); #6e798e on background 4.27, surface 4.09, surface-hover 3.81, surface-active 3.50 (dark). Accent as fill, rule and focus: 6.56 / 8.97. Focus `--text`: 16.16 / 15.44. Borders do not pass: `--border` and `--border-subtle` are 1.42 to 2.03 in both themes (listed in the Critical finding). The DESIGN exempts them as "decorative, no WCAG target", a reading the DW text does not contain; source rows are interactive and hairline-separated.
VERDICT:  FAIL. Blocker: the literal "borders" requirement is visibly unmet by the defined border tokens, and the exemption is the author's reinterpretation. Resolve by Critical fix (a) or a user-approved amendment of DW-3.2.

### DW-3.3
PREMISE:  "type scale and semantic aliases (`--background`, `--surface`, `--text`, `--accent`) defined for both themes"
EVIDENCE: Type scale `--t-label` 12, `--t-small` 14, `--t-body` 18, `--t-h2` 24, `--t-answer` 30, `--t-wordmark` 36, with leading and measure tokens, defined in `:root` (theme-independent, so it applies to both themes). Aliases `--background`, `--surface`, `--text`, `--accent` are defined in the light `:root` block and in `[data-theme="dark"]` with resolved values (light #faf8f4 / #f5f2ed / #0f1b33 / #0a6464; dark #0b1220 / #101725 / #ede9df / #5cc4ba). Both blocks resolve without an undefined var (script parse).
VERDICT:  PASS

### DW-3.4
PREMISE:  "functional colours (error, success, warning, info) defined for both themes"
EVIDENCE: Light and dark each define `--error-3/9/11`, `--success-3/9/11`, `--warning-3/9/11`, `--info-3/9/11`, and the aliases `--error`, `--error-bg`, `--success`, `--success-bg`, `--warning`, `--warning-bg`, `--info`, `--info-bg`. Their text values pass 4.5:1 on background, surface and their own tint in both themes (light 5.05 to 5.96; dark 7.71 to 9.77). Note: the `-9` fills are identical in both themes and the spec says they are not used alone (they fail 3:1 on paper); this is consistent with the stated rule.
VERDICT:  PASS

## Edge cases

### E1. Superscript citation links: AA colour and stated effective size
EVIDENCE: Colour is `--accent` (#0a6464 light, #5cc4ba dark), 6.56 / 8.97 on background, 6.18 / 7.54 on the landing wash. Effective size is stated: 0.6em of the 30px short answer = 18px; 0.7em of 18px prose = 12.6px; floor 12px; hit area 24x24px. Both meet AA for colour.
VERDICT:  PASS

### E2. Muted captions ("might not fit you", evidence line) not below AA
EVIDENCE: `--text-secondary` #4f5b72 light, #b6becc dark. Minimum over every surface in the spec: 5.49 light (surface-active), 8.20 dark (surface-active). 14px caption size is set by `--t-small`.
VERDICT:  PASS

### E3. Body line length 60-75 by a stated method given the ~704px column
EVIDENCE: Stated method: base 18px (`theme.baseFontSize = 18`) and prose capped at `--measure: 32em` (576px). Author measured 65-73 characters (avg 68) in headless Chrome for system-ui, Helvetica Neue and Arial. Not re-measured by me (no browser). Application to the Streamlit column is a Phase 4 item.
VERDICT:  PASS (on the stated method; the measured value is the author's and is not independently reproduced)

### E4. Fonts use a named loading method with a system fallback
EVIDENCE: Named method: system stacks, no network fetch, no self-hosting. `--font-serif`: Charter, "Bitstream Charter", "Iowan Old Style", "Palatino Linotype", Palatino, Georgia, serif. `--font-sans`: system-ui, -apple-system, "Segoe UI", "Helvetica Neue", sans-serif. Both end in a generic family.
VERDICT:  PASS

## Doctrine notes (fonts, color)
- fonts: a screen-appropriate serif (Charter / Palatino / Georgia) for display and a system sans for body, both with a fallback sharing structure, matches the ch03 must-pass (no print-only humanist at body size). No red-flag hit.
- color: the palette is one hue family with paper/ink and no pure black or white, so no ch08 red-flag hit. The open ch08 item is the redundant-cue rule for functional states (Minor, above).

**All requirements met:** NO (DW-3.2 FAIL; DW-3.1 PASS for the enumerated set with a Major gap logged)

## Notes (non-blocking)
- No pixels: spec-only phase. Pixel-level contrast, line length and Streamlit theme mapping are deferred to Phase 4, as the DESIGN open questions already state.
- I did not run `scripts/detect.mjs` (not present in this workspace); no HTML artifact exists for this phase, so detector N/A applies.
- The author's contrast report (88/88 PASS) is consistent with my recomputation for every pair I checked; I did not find a numeric disagreement.
- Only `--accent-hover` text pairs were left unrecomputed.

## Issues (if FAIL)
1. `--border` and `--border-subtle` (both themes, 1.35 to 2.03:1) do not meet DW-3.2's ">=3:1 borders" wording; source rows are interactive and rely on these hairlines. Critical / visual (color) / WCAG 1.4.11 / Fix: give interactive row boundaries `--control-border` (>=3:1 in both themes), or amend DW-3.2 with the decorative exemption written into the requirement and approved by the user.

**Verdict: FAIL — blocker: DW-3.2 (borders below 3:1 in both themes, decorative exemption not in the requirement). Majors/Minors above are non-blocking.**

DESIGN-REVIEW FAIL. Report written to /private/tmp/claude-501/s/740732957886/scratchpad/rag-llm-ui/.design-foundations/build/liftature-ui-phase-3-review.md
