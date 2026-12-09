# Discovery + Design: Phase 4 - Design system, mapped to Streamlit

Written before the Phase 4 production pass. The three pre-fixes to DESIGN.md (link underline, serif weights, minor items) were applied first, as the dispatch asked; they are logged in the change log in DESIGN.md.

## Artifacts Found / Current State
- DESIGN.md: locked, 519 lines, Phase 3 token block (neutrals 1-12, accent ramp, functional ramps, 32 semantic aliases per theme). JOURNEY.md present (3 screens). `src/app.py` read only: widgets in use are `st.title`, `st.subheader`, `st.form` with `text_input`, `number_input`, `selectbox`, `form_submit_button`, `st.popover` with two `st.button`, `st.pills`, `st.status` (progress), `st.expander` (sources), `st.caption`, `st.markdown(unsafe_allow_html=True)` for citations, `st.warning`, `st.error`.
- `.streamlit/` holds only `secrets.toml` (not read). No `config.toml` exists, so the draft is greenfield.
- Installed Streamlit is 1.68.0. Sources read: `streamlit/config.py` (theme option names, sections, descriptions), `config_util.py` (theme inheritance), `runtime/context.py` (`st.context.theme`), `elements/html.py`, `elements/layouts.py` (expander and status types), and the minified frontend bundle `streamlit/static/static/js/*.js` (theme derivation, button/expander/popover/caption/link styles, test ids). Nothing was imported or run.

## Gate Status
DESIGN.md locked: yes. JOURNEY.md present: yes. Prerequisites met: yes. No locked value had to change to meet Phase 4. Two aliases cannot be realised exactly as Phase 3 wrote them (the inverted tooltip, and the chevron colour on hover); both are recorded as documented deviations, not silent changes.

## What the source established (facts that shape the design)
1. **Theme options exist and are valid** in `[theme]`, `[theme.light]`, `[theme.dark]` for: primaryColor, backgroundColor, secondaryBackgroundColor, textColor, linkColor, linkUnderline, borderColor, showWidgetBorder, font, headingFont, headingFontSizes, headingFontWeights, baseRadius, buttonRadius, codeTextColor, codeBackgroundColor, the seven `*Color`, `*BackgroundColor`, `*TextColor` groups, paddingTop, paddingBottom. These live only in `[theme]` (not per-theme): `fontFaces`, `baseFontSize`, `baseFontWeight`, `metricValue*`, `showSidebarBorder`. `theme.base` is unnecessary when both light and dark sections are given.
2. **`theme.font` takes the full system stack string.** `q(font)` passes any string that is not exactly `sans-serif`, `serif` or `monospace` straight through (appending `, "Source Sans", sans-serif`). The Phase 3 hedge ("apply by CSS if it does not") is resolved: no CSS for body or heading fonts.
3. **`baseFontSize` writes `html { font-size: Npx }`.** Every rem in Streamlit scales: widget text and captions are 0.875rem = 15.75px at 18; widgets are 2.5rem = 45px tall; spacing steps grow 12.5%. The content column is `max-width: 736px` (px) minus 2 x 1rem padding = **700px**, not 704.
4. **CSS can detect the theme after all, without a selector.** Streamlit sets `color-scheme: light|dark` on its root app container from the background luminance, so the CSS `light-dark()` function resolves correctly in both themes, including after the user switches theme. `st.context.theme.type` is documented as wrong on first load and during a theme change, so the Python fallback is the worse option. Colour-neutral CSS (`currentColor`, `color-mix`, `transparent`, `inherit`) is still preferred wherever it is enough; `light-dark()` is used for exactly four colours that cannot be neutral (accent, accent hover, on-accent, landing wash), with a neutral `@supports` fallback.
5. **Streamlit hard-codes things the design needs to override:** primary button label is `#FFFFFF` (2.09:1 on the dark accent: a defect); primary hover is `darken(primary, 15%)` in both themes (the pins want a lighter dark hover); the focus ring is `primary at 50%` (2.30:1 on paper in light: below 3:1); captions are the text colour at `opacity: 0.6` (4.47:1 in light: just below 4.5:1); the open expander summary gets a tinted `bgMix` fill; expanders have a full border in `borderColor` and a 500ms JS height animation (not CSS, so not removable); the popover has a theme-independent shadow in light and a `borderColor` border in dark (not themable; matches the design's own rule by luck); tooltips use `backgroundColor`/`secondaryBackgroundColor`, not an inverted ground.
6. **Stable hooks exist.** `data-testid` values (`stExpander`, `stExpanderDetails`, `stPopoverBody`, `stCaptionContainer`, `stMarkdownContainer`, `stHtml`, `stMain`, `stBaseButton-<kind>`), plus the documented `st-key-<key>` class on keyed containers, plus plain HTML (`details`, `summary`, `a`, `sup`). No emotion class names (`.e1u8u9eb10` style) are needed. The expander is a native `details`/`summary`, so it stays keyboard operable and closed content is `inert`.
7. **An expander cannot be opened by CSS.** Its open state is React state plus an `inert` attribute on the closed body. A citation click that also opens the block needs a small delegated click handler (`st.html(..., unsafe_allow_javascript=True)`), or the design keeps scroll-only. That is the DW-4.6 decision.

## DW Verification
| DW-ID | Done-When Item | Status | Evidence |
|-------|---------------|--------|----------|
| DW-4.1 | all semantic aliases resolved to Streamlit theme options or marked CSS-only | COVERED | Mapping table in DESIGN.md lists every alias in both `:root` blocks; `phase-4-tools/check4.py` parses the alias names out of DESIGN.md and fails if any is missing from the table |
| DW-4.2 | every component has default, hover, focus, active, disabled, loading specified or marked inherited | COVERED | State matrix in DESIGN.md, 12 components x 6 states, no empty cell; `check4.py` fails on an empty cell |
| DW-4.3 | CSS-only items listed, each with a reason the theme cannot do it | COVERED | CSS-only table LF-0 to LF-22 in DESIGN.md; `check4.py` fails if a rule in the CSS draft has no LF tag, or an LF tag has no row in the table |
| DW-4.4 | no hard-coded hex outside the token block | COVERED | `check4.py` scans the Phase 4 section of DESIGN.md (outside its token tables), the CSS draft (outside `:root`) and the config draft (every hex line must carry a `# --token` comment) |
| DW-4.5 | every CSS-only item renders correctly in both themes without a theme selector | COVERED, with one live check | `check4.py` rejects theme selectors, `prefers-color-scheme` and any colour not in the allowed set; `derived.mjs` computes the contrast of every neutral item and every `light-dark()` pair in both themes. Live check: that `light-dark()` resolves inside Streamlit (source says yes) |
| DW-4.6 | interaction spec states whether a citation click also opens its paper block | COVERED | Decision stated in DESIGN.md "Interaction spec": yes, scroll plus open plus landing; mechanism and no-script fallback given; user to confirm the script |

**All items COVERED:** YES (DW count 6 = prompt count 6).

## Design Decisions
- **Three token tiers** (Frost atomic composition for components; DTCG-style tiering): global (existing ramps and scales), semantic aliases (existing 30, plus none removed), component tokens (new, `--c-*`), each pointing at an alias. Component tokens are documented in tables, not new CSS, because Streamlit components are styled by theme options.
- **Prefer theme options; CSS only where the theme cannot express it.** 23 CSS items (LF-0 to LF-22), each tagged and justified.
- **Colour-neutral first.** Most CSS items use only `currentColor`, `color-mix`, `transparent`, `inherit`. Four colours use `light-dark()` tokens (accent for numerals and label, accent hover, on-accent label, landing wash). Fallback if `light-dark()` is unsupported: neutral values.
- **Do not use `st.context.theme.type`.** Documented as unreliable on load and on theme change.
- **Source blocks and progress box are one component** (a flattened Streamlit expander / status), hairline rows, no box.
- **Pills, buttons, inputs, popover, links** stay Streamlit components themed by options; CSS only for focus ring, primary label, and caption contrast.
- Principles cited: Frost atomic design (2013), Kholmatova functional vs perceptual patterns (2017), W3C DTCG tiering (2025), WCAG 1.4.1, 1.4.11, 2.4.7, 2.5.8, and the interaction reference's eight-state audit.

## Recommendation
BUILD.
