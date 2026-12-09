## Design system (Phase 4): tiers, components, Streamlit mapping
Added 2026-12-09. Extends this file; changes no pin, ramp or earlier token. Values live in the token blocks above, in `.design-foundations/build/config.toml.draft` (Streamlit theme options) and in the `:root` block of `.design-foundations/build/liftature-extra.css.draft`. **This section contains no colour values on purpose**: it names tokens, so there is one place to change a colour. Evidence: `.design-foundations/build/liftature-ui-phase-4-discovery.md`, `liftature-ui-phase-4-contrast-report.txt`, `phase-4-tools/check4.mjs`.

### Token tiers (Frost atomic composition, W3C DTCG tiering)
1. **Global** (what exists): `--neutral-1..12`, `--accent-1..12`, the functional ramps, `--font-serif`, `--font-sans`, the type scale (12, 14, 18, 24, 30, 36), the spacing scale (4, 8, 12, 16, 24, 32, 48, 64), radius (6, 4, 999), durations (120, 150, 300, 900ms). Source of truth: the locked block above.
2. **Alias / semantic** (what a colour is for): the 32 aliases in the locked block (`--background` to `--info-bg`). Every alias is resolved in the mapping table below. No component refers to a global token directly.
3. **Component** (what a part uses): `--c-*` names below. Each points at one alias. They are documentation tokens: Streamlit components are styled by theme options and a few CSS rules, so a component token is realised either by an option or by an LF rule, never by a new variable. The table is the contract the code pass follows.

| Component token | Alias it uses | Realised by |
|-----------------|---------------|-------------|
| `--c-answer-text`, `--c-answer-font` | `--text`, `--font-serif` 30px Regular | LF-1 |
| `--c-label-text` | `--accent` (labelling role, not a link) | LF-2 |
| `--c-cite-text`, `--c-cite-underline` | `--accent-text` | theme `linkColor`, `linkUnderline`; LF-10, LF-11 |
| `--c-cite-hover` | `--accent-hover` | LF-11 |
| `--c-caption-text` | `--helper-text` | LF-4 |
| `--c-row-title`, `--c-row-num`, `--c-row-meta` | `--text`, `--accent-text` (bold), `--text-secondary` | markdown label with `:primary[]` and `:gray[]` |
| `--c-row-rule` | `--border-subtle` (decorative) | LF-5 |
| `--c-row-hover-fill`, `--c-row-press-fill` | `--surface-hover`, `--surface-active` | Streamlit derived (not settable) |
| `--c-row-chevron` | `--chevron` | Streamlit icon colour (inherits text) |
| `--c-landing-wash` | `--accent-bg-subtle` | LF-13 |
| `--c-focus-ring` | `--focus` | LF-7 (outside) and LF-8 (inside, primary button) |
| `--c-btn-primary-fill`, `-label`, `-hover` | `--accent`, `--on-accent`, `--accent-hover` | theme `primaryColor`; LF-8 |
| `--c-btn-secondary-edge` | `--control-border` | theme `borderColor` |
| `--c-input-fill`, `-edge`, `-text`, `-placeholder` | `--surface`, `--control-border`, `--text`, `--placeholder` | theme `secondaryBackgroundColor`, `borderColor`, `textColor`; placeholder derived |
| `--c-pill-edge`, `-selected` | `--control-border`, `--accent-text` | Streamlit pills (derived from `primaryColor` and `borderColor`) |
| `--c-popover-fill`, `-text`, `-edge` | `--popover-bg`, `--popover-text`, `--control-border` | theme `backgroundColor`, `textColor`; LF-14 |
| `--c-rule-for-you` | `--accent` | LF-15 |

### Component specs
Atoms: wordmark, label, citation mark, text link, button, input, pill. Molecules: evidence line, source row, field list, question form. Organisms: answer, sources list, progress box, My details popover. Functional patterns (shared behaviour, Kholmatova): the flat disclosure row (source row and progress box are one component), the form, the focus ring. Perceptual patterns: serif for the answer only, hairlines for structure, accent only on the budgeted places.

1. **Wordmark.** `<h1 class="lf-wordmark">` holding the inline mark (bar class `lf-bar`, plates class `lf-plate`) and the live text "Liftature", from `st.html`. Serif Bold 36px. Static. Page title and tab icon: text "Liftature" and the mark-only snippet exported as an image file for `page_icon`; never an emoji. The only `h1` on the page.
2. **Short answer block.** `st.html`: `<p class="lf-label">Short answer</p>` then `<p class="lf-short-answer">...</p>`. Serif Regular 30px, leading 1.32, ink. Full column width, no card, no fill. The model text is HTML-escaped before the citation marks are inserted. 44-48px of space above it (`st.space`). The "for you" and sources sections follow with 48px between groups.
3. **Evidence line and captions.** `st.caption`. 14px, leading 1.5, quiet colour, full opacity (LF-4), measure 32em. "Might not fit you" is also a caption. Footer notice is a caption.
4. **Citation mark.** `<sup><a href="#source-N">N</a></sup>` at the end of the sentence. Sans 600, accent, underlined at rest, size `max(0.6em, 12px)`, hit area at least 24x24px (LF-10). A number with no source is a plain `<sup>` in text colour, not a link.
5. **Inline text link** ("Read the paper", footer links). Link colour from theme `linkColor`, underlined at rest (`linkUnderline`), hover thickens the underline and moves to `--accent-hover`, opens in a new tab with a visible "(opens in a new tab)" in the link text or an accessible name.
6. **Paper block (source row).** `st.expander(label)` of default type inside `st.container(key="sources")`, one keyed container per paper (`key="source-N"`). Label: `:primary[**N**]` then the title, then `:gray[year, study type]` on the same line (Streamlit labels cannot hold two paragraph styles). Closed: a hairline above the row, the label, a chevron icon at the left (Streamlit swaps right and down icons instantly; it does not rotate). Open: no fill, content padded 8px top and 24px bottom, a `dl.lf-fields` of the five fields in the JOURNEY order, then "Read the paper". The first row starts open (`expanded=True`), the rest closed. The keyed container also holds `<span id="source-N" class="lf-anchor"></span>` as its first child (the anchor and the `:target` landing hook). Flattened by LF-5.
7. **Example pill.** `st.pills` with three options. Streamlit pill: full radius, `--control-border` edge, text colour, selected state tinted from the accent. Not restyled. Hidden once a question is submitted.
8. **Progress box.** `st.status(label, expanded=True)`. Streamlit expander with a status icon (spinner while running). Same flattening as the source row (LF-5), so it reads as a hairline-ruled block, not a box. The label is the current step as a heading; each step is a line inside; each paper title and year is a caption. Replaced by the answer when done. Error: icon in the error colour and the text "Something went wrong:" first (colour is never the only cue).
9. **My details popover.** `st.popover("My details", type="tertiary")`: a quiet text button with a chevron. Body: a caption "Saved in this browser, not in our database.", the eight saved values (caption list), **Edit** (secondary button, disabled while a question runs, with a caption saying "Available when the answer is ready."), **Forget** (tertiary button). Forget opens an inline confirm in the same body: "Forget my details? This removes them from this browser." with **Cancel** (tertiary) and a **Forget** button whose label is set in the error colour (`:red[Forget]`; the word is the cue, the colour reinforces it). Body background, text and edge: `--popover-bg`, `--popover-text`, `--control-border`. Light theme keeps Streamlit's built-in shadow (not themable) plus the LF-14 edge; dark theme gets the edge only.
10. **Form inputs.** `st.text_input` (question, `key="question"`, 18px text by LF-9), `st.number_input`, `st.selectbox`. Streamlit input: `--surface` fill, 1px `--control-border` edge, 6px radius, label above in `--widget-label`, placeholder `--placeholder`. Never rely on placeholder as the label. Onboarding fields use Streamlit's 0.875rem (15.75px) text (deviation D4).
11. **Primary button** (Ask, Continue): `type="primary"`, filled `--accent`, label `--on-accent` (LF-8), 6px radius, one per screen.
12. **Secondary and quiet buttons** (Edit, Forget, Cancel): default (secondary) button with `--control-border` edge, or `type="tertiary"` text button. No other button styles.

### State matrix (default, hover, focus-visible, active, disabled, loading)
"Inherited" means Streamlit draws it and the theme cannot change it beyond the options listed; the contrast of each inherited colour was computed (`liftature-ui-phase-4-contrast-report.txt`).

| Component | Default | Hover | Focus-visible | Active | Disabled | Loading |
|-----------|---------|-------|---------------|--------|----------|---------|
| Wordmark | static; serif Bold, plates `--accent` | none (static, not a link) | none (not focusable) | none | none | none |
| Short answer block | serif Regular, ink, full column | none (static text) | none (not focusable; its citation marks are) | none | none | inherited: Streamlit fades stale elements to 33% opacity after 0.5s while the next question reruns, then replaces them |
| Evidence line, captions | 14px quiet colour, full opacity (LF-4) | none | none | none | none | inherited: same stale fade |
| Citation mark | raised, accent, underlined, 24px hit area | underline thickens to 2px, colour `--accent-hover` | 2px ring in link colour, 2px offset (LF-7) | no extra change; scroll starts | plain text when no source exists (not a link) | inherited stale fade; after a click, the landing wash on the source row (LF-13) |
| Inline text link | link colour, underlined | thicker underline, `--accent-hover` | 2px ring, 2px offset (LF-7) | no extra change | none (never disabled) | inherited stale fade |
| Paper block (source row) | hairline above; accent bold numeral, title, quiet meta, chevron in text colour | inherited derived fill (`--surface-hover`) plus title underlined 3px offset (LF-6) | 2px ring in text colour, 2px offset, around the row (LF-7) | inherited derived pressed fill (`--surface-active`) | none (never disabled); closed content is `inert`, so it is not tabbable | inherited stale fade; landing wash (LF-13) when targeted |
| Example pill | inherited: full radius, `--control-border` edge, text colour | inherited derived fill | 2px ring in text colour (LF-7) | inherited: selected = accent text and edge on a 10% accent tint | inherited: faded text, no pointer (exempt from contrast; the pills are hidden, not disabled, while a question runs) | hidden while a question runs; otherwise inherited stale fade |
| Progress box | hairline row; spinner icon (inherited), step heading, step lines | inherited derived fill on the heading row | 2px ring on the heading row (LF-7) | inherited derived pressed fill | none | this is the loading state: spinner inherited and not stopped by reduced motion; at the end the box is replaced by the answer |
| My details popover | quiet text button with chevron | text colour moves to the accent (inherited tertiary) | 2px ring in text colour (LF-7); Escape closes; focus returns to the trigger (inherited, live check) | inherited darker accent text | never disabled; Edit inside it is disabled mid-answer with an explanation | inherited stale fade on the trigger; the popover body is not used while loading |
| Form input | inherited: `--surface` fill, 1px `--control-border`, 6px radius, label above | inherited: edge unchanged (no hover change) | inherited: edge turns to the accent with a ring (live check that it is at least 3:1 without the 50% ring) | inherited | inherited: transparent fill, faded text and edge (exempt from contrast) | inherited stale fade; invalid state shows red edge and an inline message with a text lead-in |
| Primary button | accent fill, `--on-accent` label (LF-8) | fill `--accent-hover` (LF-8) | fill `--accent-hover` plus 2px inside ring in the label colour (LF-8) | fill `--accent`, edge `--accent-hover` | inherited: transparent, `--control-border` edge, faded label; code sets `disabled` while a question runs and a caption says why | inherited: no spinner on a button; the progress box is the loading cue; the button is disabled while running so it cannot be double-submitted |
| Secondary and quiet buttons | secondary: `--control-border` edge, near-background fill; tertiary: text only | inherited derived fill (secondary); accent text (tertiary) | 2px ring in text colour (LF-7) | inherited derived pressed fill | inherited faded; Edit is disabled while a question runs, with an adjacent explanation | inherited stale fade |

### Streamlit mapping table (DW-4.1): every semantic alias
Option names verified against `streamlit/config.py` in 1.68.0. "Derived" = Streamlit computes it from options we set; it cannot be set directly. "CSS-only" = realised by an LF rule.

| Alias | Streamlit option or CSS-only | Notes |
|-------|------------------------------|-------|
| `--background` | `backgroundColor` in `[theme.light]`, `[theme.dark]` | |
| `--surface` | `secondaryBackgroundColor` | input fill, code background (`codeBackgroundColor` set to match) |
| `--surface-hover` | derived (hover fill from `backgroundColor` and `secondaryBackgroundColor`) | text on it 14.70:1 light / 12.14:1 dark |
| `--surface-active` | derived (pressed fill) | text on it computed in the contrast report |
| `--border-subtle` | CSS-only (LF-0 `--lf-hair`, LF-5) | `borderColor` is taken by `--control-border`, and Streamlit uses it for every border, so hairlines need CSS; decorative, exempt |
| `--border` | CSS-only (same as `--border-subtle`; the design uses one hairline) | decorative |
| `--control-border` | `borderColor` with `showWidgetBorder = true` | inputs, buttons, pills, popover edge in dark; 3.62 / 4.09 on the input fill |
| `--text` | `textColor` | also `codeTextColor` |
| `--text-secondary` | `grayTextColor` (for `:gray[]`) plus CSS-only for captions (LF-4) | caption dimming is `opacity 0.6`, which fails 4.5:1 by 0.03 in light |
| `--accent` | `primaryColor` | buttons, selected pill, `:primary[]`; CSS-only copy in LF-0 for non-Streamlit elements |
| `--accent-hover` | CSS-only (LF-0, LF-8, LF-11) | Streamlit darkens the primary by a fixed amount in both themes; the pin is lighter in dark |
| `--on-accent` | CSS-only (LF-0, LF-8) | Streamlit hard-codes a pure-white label (2.09:1 on the dark accent) |
| `--accent-text` | `linkColor` | links in Streamlit markdown |
| `--accent-bg-subtle` | CSS-only (LF-0, LF-13) | the landing wash; the selected-pill tint is Streamlit's own 10% |
| `--focus` | CSS-only (LF-7, LF-8) | Streamlit's ring is the primary at 50% (2.30:1 in light, 3.09:1 in dark) |
| `--chevron` | inherited: icon follows the row text colour | stronger than the token (16.16:1 / 15.44:1); deviation D1 |
| `--chevron-hover` | not realised (deviation D1) | the hover cue is the derived fill plus the title underline (LF-6), which Phase 3 requires anyway |
| `--placeholder` | derived (text at 70% alpha) | 6.06:1 light / 7.71:1 dark on the input fill |
| `--helper-text` | CSS-only (LF-4) | same cause as `--text-secondary` |
| `--widget-label` | `textColor` | labels inherit the text colour |
| `--tooltip-bg`, `--tooltip-text` | derived and not inverted (deviation D2) | Streamlit tooltips use the background (light) or surface (dark) with `textColor`; unused because no widget has `help=` |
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
| LF-0 | token block, plus neutral `@supports` fallback | CSS needs the accent, hover, on-accent and wash colours for elements Streamlit does not colour | token (only place with hex) |
| LF-1 | serif on wordmark text and short answer | `headingFont` only reaches h1 to h6; the short answer is not a heading | neutral |
| LF-2 | label roles: "Short answer" label, field-list labels | no option for a small uppercase label style | token and neutral |
| LF-3 | 32em measure on prose and captions | no max-width option for text | none |
| LF-4 | caption full opacity, 14px, quiet colour | captions are dimmed by opacity 0.6 (4.47:1 in light) and sized in rem (15.75px); neither is an option | neutral |
| LF-5 | flat hairline rows for expanders and status | Streamlit draws a full border, radius and tinted open fill; no option removes them | neutral |
| LF-6 | underline on row-title hover | hover cue must not be the faint fill alone (Phase 3 rule) | none |
| LF-7 | one 2px focus ring in the text colour | ring is `primaryColor` at 50%, fixed | neutral |
| LF-8 | primary button label, hover, pressed, inside focus ring | label is hard-coded white; hover is a fixed darken; pins differ | token and neutral |
| LF-9 | question box text at 18px | input text size follows rem steps (0.875rem); no option | none |
| LF-10 | citation marks: raised, sans 600, size rule, 24px hit area | no option for superscript links | token |
| LF-11 | link underline and hover in `st.html` blocks | Streamlit styles only markdown links | token |
| LF-12 | `scroll-margin-top` and smooth scroll | no option; must clear the 3.75rem fixed header | none |
| LF-13 | citation landing wash on the targeted source row | no option; `:target` plus `:has()` | token |
| LF-14 | popover edge in both themes | light popover border is the page colour (invisible); not an option | neutral |
| LF-15 | 2px accent rule over "What this could mean for you" | no option for a section rule | token |
| LF-16 | reduced-motion: stop CSS transitions and animations | no option; the scripted expander height animation is not covered | none |

### Interaction spec (DW-4.6 and the eight-state rules)
**A citation click scrolls to its source, opens it if it is closed, and runs the landing wash.** This resolves JOURNEY.md's "scrolls to and opens its matching source block" and the signature move. Today's app only scrolls.
- *Why a script:* an expander's open state is React state plus an `inert` attribute on the closed body, so CSS (`:target`) can paint a wash but cannot open it, and forcing it visible would leave its "Read the paper" link inert.
- *Mechanism (code pass):* one `st.html(..., unsafe_allow_javascript=True)` per page load, guarded so it registers once: a delegated `click` listener on `document` for `a[href^="#source-"]`; find the `[id="source-N"]` anchor, its keyed container, and the `details` inside; if `details` is closed, call `summary.click()` (this goes through Streamlit's own handler, so its state stays in step); then `summary.focus({preventScroll: true})` so keyboard and screen-reader users land on the row. The browser performs the scroll and sets `:target`, which starts the wash. The script contains no user or model text.
- *No-script fallback (if the user rejects running a script):* scroll plus wash, with the first source open and the others closed. A reader who clicks mark 3 then sees the wash on a closed row and presses Enter or Space (the row is a native `summary`) to open it. State this in the build notes.
- *Known limits:* clicking the same mark twice in a row does not replay the wash (the hash does not change, so `:target` does not restart); the wash is static under reduced motion until the next click.
- **Keyboard and focus order:** My details, question box, Ask, example pills, then marks in the short answer, "for you" marks, source rows, "Read the paper", footer links. Expander rows are native `summary`: Enter and Space toggle them; closed content is `inert`. Popover: Escape closes it, focus returns to the trigger (inherited; live check). Every interactive element shows the LF-7 or LF-8 ring; the browser default is never removed without that replacement.
- **Disabled controls explain themselves:** Edit while a question runs shows "Available when the answer is ready." next to it; Ask is disabled while running and the progress box is the visible reason.
- **Loading:** the progress box is the loading pattern (named steps, not a bare spinner). The previous answer fades (inherited) while the next question runs. No success toast is used; the answer arriving is the success.
- **Errors:** inline, next to the cause, with a text lead-in ("Something went wrong:", "Please fill in your weight, height and age."), in the error colour, with the typed question kept. Destructive Forget has the inline confirm.
- **Targets:** desktop first. Streamlit controls are 45px tall (2.5rem at base 18); source rows and buttons clear 44px; pills are about 34px and citation marks 24px (both meet WCAG 2.5.8 AA at 24px; the 44px guidance is a phone-pass item).

### Hook stability (what the CSS depends on)
| Hook | Used by | Stability |
|------|---------|-----------|
| our classes `.lf-*` and ids `source-N` | LF-1, 2, 10-13 | stable (ours) |
| `st-key-<key>` class on keyed containers (`sources`, `source-N`, `for-you`, `question`) | LF-5, 9, 13, 15 | stable (documented Streamlit feature) |
| HTML elements `details`, `summary`, `a`, `sup`, `dl` and `[href^="#source-"]` | LF-5, 6, 10, 13 | stable (HTML) |
| `data-testid`: `stApp`, `stMain`, `stHtml`, `stMarkdownContainer`, `stCaptionContainer`, `stExpander`, `stExpanderDetails` | LF-3 to LF-7, 11, 12, 16 | moderately stable (test ids are used by Streamlit's own tests; names have held across 1.3x to 1.68) |
| `data-testid="stPopoverBody"`, `stPopoverButton` | LF-7, LF-14 | **least stable**: the popover is rebuilt on a third-party layer library and renders in a portal |
| `data-testid="stBaseButton-primary"` / `-primaryFormSubmit` and the `stBaseButton` prefix | LF-7, LF-8 | **least stable**: the suffix is the internal button kind name; kinds were renamed in the past |
| the `opacity` Streamlit puts on the caption's inner markdown container | LF-4 | **least stable**: depends on how captions are built, not on a hook name |
| `:has()` and `:target` | LF-13 | stable CSS; needs browsers from 2023 (Streamlit's own CSS needs the same) |
No emotion-generated class names are used anywhere. If a Streamlit upgrade breaks a least-stable hook, the failure mode is cosmetic (focus ring falls back to Streamlit's own ring, popover edge or primary label colour reverts); the check is to tab through the page and open the popover after every upgrade.

### Deviations from Phase 3 and earlier text (all documented, none silent)
- **D1** Chevron: stays the row text colour (not text-secondary, not accent on hover) and swaps icon instantly instead of rotating 150ms. The icon's colour cannot be set without targeting icon internals. Hover is carried by the derived fill and the title underline.
- **D2** Tooltip is Streamlit's (not inverted). Unused: no widget has `help=`. If `help=` is ever added, re-check it.
- **D3** The expander open/close animates its height for 500ms in script (Web Animations API), ignoring `prefers-reduced-motion`. This is outside the three-use motion budget and cannot be turned off from CSS. Accept, or drop expanders for a custom `details` (not recommended).
- **D4** The eight onboarding fields keep Streamlit's 15.75px text; only the question box is 18px (LF-9). Setting every input to 18px is cheap CSS if the live check shows the form looks too small.
- **D5** Heading leading is Streamlit's 1.2 (spec was 1.3).
- **D6** "year, study type" sits on the same line as the title (grey), not on its own quiet line, because an expander label is one markdown line.
- **D7** Popover shadow in light is Streamlit's built-in; it cannot be themed. Answer to the old open question: no.
- **D8** Disabled text is Streamlit's faded text (40% alpha), not `--text-secondary`. Disabled controls are exempt from contrast, and each one is explained by adjacent text.
- **D9** Citation marks are underlined at rest, which the approved draft did not show (Link rules).
- **D10** The 12px label uppercase style for source field labels is kept through a small `dl` in `st.html` (LF-2) rather than Streamlit markdown.

### Implementation hooks the code pass must add (not done here)
`type="primary"` on Ask and Continue; `st.popover(..., type="tertiary")`; the wordmark and short answer through `st.html` with `.lf-*` classes and `html.escape` on model text; `<sup><a href="#source-N">` marks inserted after the escape; one keyed container per source (`source-N`) inside `st.container(key="sources")` with the anchor span; `st.container(key="for-you")`; the style file loaded once per run with `st.html(Path(...))`; `disabled=` on Ask and Edit while a question runs; the citation script (if approved). Page title "Liftature" and an image file for `page_icon`.

### Live checks (cannot be settled without the running app)
1. `light-dark()` resolves inside Streamlit's container in both themes and after switching theme (source says Streamlit sets `color-scheme`; the popover portal may sit outside it).
2. `st.html` keeps `class`, `id`, `href`, `<style>`, and `target` as written (DOMPurify); `:primary[]` and `:gray[]` work inside an expander label and `:primary` follows `primaryColor`.
3. The measure: characters per line in the running column (expected 65-73), and 15.75px widgets beside 18px prose.
4. The text-input focus state is at least 3:1 without Streamlit's 50% ring; the select box and number input too.
5. The popover: Escape closes, focus returns to the trigger, focus is trapped inside; `currentColor` inside the portal is the text colour (LF-7, LF-14).
6. The flattened expander: no leftover border, hover fill alignment with the -8px margin trick, `st.status` shares the `stExpander` hook, the running spinner and the done icon.
7. `.st-key-sources { gap: 0 }` really zeroes the gap between paper blocks, and `:has()` finds the targeted container.
8. The citation script: summary click toggles through Streamlit's handler, focus lands on the row, no double toggle, works after reruns.
9. The 500ms expander animation, the stale 33% fade of the previous answer, and the top padding under the 3.75rem header.
10. Heading sizes at 36px and 24px with the serif Bold, and that headings (not just body) take `headingFont`.
11. `:hover` on tertiary and pills colours the label with the accent at at least 4.5:1 (computed 6.56 / 8.97 on the ground).
12. Whether `st.warning` and `st.error` render with the functional colours and a text lead-in acceptably (the Never list bans them as content callouts; as state messages they are allowed with a text lead-in; look at the side-border tell).

### Phase 4 change log (lock intact)
Changed in earlier sections after review, before this phase: Link rules added; serif weights re-specified to 400 and 700 (short answer 400, h2 700, wordmark 700); "Short answer" label declared a labelling role; source numeral size stated; citation mark size rule made `max(0.6em, 12px)`; the Palatino claim removed; line-length paragraph updated with the source-derived column (700px). Added in this phase: this section; `config.toml.draft`; `liftature-extra.css.draft`. No pin, ramp, or locked token changed.

