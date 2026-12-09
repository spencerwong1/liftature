# Plan: Liftature UI redesign

**Date:** 2026-12-09 | **Track:** Standard | **Entry stage:** Discover (neither DESIGN.md nor JOURNEY.md exists)
**Status:** in-progress | **Started:** 2026-12-09 | **Current Phase:** 1
**Research doc:** `.design-foundations/research/2026-12-09-liftature-ui.md`
**Working copy:** `/private/tmp/claude-501/s/740732957886/scratchpad/rag-llm-ui`, branch `feature/ui-revamp`

## Context

**Problem:** Redesign Liftature's interface so a research-backed answer is easy to scan and trust. Screens: onboarding, ask and answer (short answer, evidence line, "what this could mean for you", one collapsible block per paper), and the "My details" menu. Calm, credible, modern, book-inspired, in light and dark.

**Constraints:**
- Platform: stay in Streamlit 1.68, using separate light and dark theme settings plus targeted CSS. No rebuild.
- Device: desktop first; phone is a later pass.
- Palette direction from the user: light mode paper off-white (about #FAF8F4, not yellowish, avoid anything near #F5F1E6); text and dark surfaces in ink navy / navy-black (about #0F1B33 text, #0B1220 dark background); dark-mode text in a paper tone (about #EDE9DF); one restrained accent. Must still read clean and modern, not antique.
- Taste signals (dealer pins, verbatim from research): modern, clean, simple; dark mode wanted (light and dark both); book-inspired palette because the product is about literature.
- Must keep working: clickable superscript citations that scroll to the paper block, live progress steps, example-question bubbles, the "My details" menu, "might not fit you" notes.
- No paid Claude API calls during design work.

**Success criteria:** every text/background pair passes WCAG AA in both themes; light and dark render consistently; a user finds the short answer, the personal section and a paper's source within a few seconds; the user signs off the mock before any app code changes.

## Chosen Approach

Standard lifecycle (Discover then Design). The plugin produces design artifacts (JOURNEY.md, DESIGN.md, tokens, mocks). Implementing them in `src/app.py` and the Streamlit theme settings is a separate step done after sign-off, on the same branch.

DAG: 1 -> 2 -> {3 -> 4, 5} -> 6. Gates: page specs before Design page work; DESIGN.md locked before tokens, design system or styled mocks.

Skipped: ai-native was added to Phase 1 (live steps, generated answers, citations as trust cues). Skipped: data-viz (no charts), behavioral and deceptive-patterns (no conversion flow yet), phone layout (later pass).

---

### Phase 1: Journey and screens
**Stage:** Discover
**Model:** sonnet
**Doctrine:** journey, usability, ai-native
**Gate:** Standard

**Goal:** Specify how a user moves through Liftature and what each screen must contain.

**Scope:**
- IN: JTBD ("tell me what the research says, in plain English"), flow from first visit to answer, IA of the three screens, page specs with states.
- OUT: visual style, copy wording.

**Constraints:** page states must cover first visit, saved details, loading with live steps, answered, no-papers-found, referred-to-professional (pain/drug), per-visit question limit reached (10), daily limit reached (all visitors), and a question over the 300-character cap.
**Edge cases:** returning user with saved details; "Edit my details" mid-session; question with no relevant papers (no paper blocks, no personal section); refresh during a question.

**Produces:** JOURNEY.md (`## Job`, `## Journey`, `## IA`, `## Flows`, `## Page specs`). Answer order is decided: the general answer leads.
**Depends on:** research doc | **Unlocks:** Phases 2 and 5

**Done when:**
- [ ] DW-1.1: JOURNEY.md exists with Job, Journey, IA and Flows sections
- [ ] DW-1.2: `## Page specs` has a complete entry (purpose, entry, content blocks, states, CTA, exit) for onboarding, ask/answer and details menu
- [ ] DW-1.3: every state listed in Constraints appears in a page spec
- [ ] DW-1.4: each citation / evidence / "for you" / paper-block content block is named and ordered

---

### Phase 2: Design identity (DNA)
**Stage:** Design
**Model:** fable
**Doctrine:** foundations, archetypes, design-dna, ai-tells, motion
**Gate:** Full

**Goal:** Choose and lock the visual identity as DESIGN.md.

**Scope:**
- IN: register, archetype, personality, a proper wordmark for "Liftature" replacing the emoji (user decision), type voice, colour strategy for light and dark, composition, motion budget, two named references per candidate, accent colour options, user choice, and the base token block generated with `palette.mjs` once the accent is chosen (this is what makes DESIGN.md locked).
- OUT: type scale and contrast refinement (Phase 3), component specs (Phase 4).

**Constraints:** the taste signals and palette direction above are pinned. Present 2-3 accent options (for example deep teal, oxblood/book-cloth red, one more) and 2-3 type pairings (a serif for headings with a clean sans for body, plus alternatives); the user picks. Avoid AI tells (generic card grids, glassmorphism, default Inter 16px look).
**Edge cases:** accent must work on both paper and navy-black; the "book" feel must not tip into skeuomorphic or antique.

**Produces:** DESIGN.md locked (register, archetype, personality, surfaces, signature move, motion budget, base token block).
**Depends on:** Phase 1 | **Unlocks:** Phases 3 and 5

**Done when:**
- [ ] DW-2.1: DESIGN.md locked (token block present + user-confirmed accent and type pairing)
- [ ] DW-2.2: light and dark strategies stated; light background ~#FAF8F4 and text ~#0F1B33, dark background ~#0B1220 and text ~#EDE9DF present in the token block
- [ ] DW-2.3: a named signature move and a motion budget are defined
- [ ] DW-2.4: ai-tells checklist run against the DNA with no unresolved findings

---

### Phase 3: Type and colour
**Stage:** Design
**Model:** sonnet
**Doctrine:** fonts, color
**Gate:** Standard

**Goal:** Turn the DNA into a type scale and verified light and dark palettes.

**Scope:**
- IN: type scale, line length and leading for reading long answers, light and dark ramps (the pinned hex values replace the generated neutral end steps in each theme), semantic and functional colours (error, success, warning, info), contrast verified by computed ratio for every pair.
- OUT: components.

**Constraints:** fonts must be loadable in Streamlit (Streamlit's theme font settings accept Google-style web fonts or system stacks; record which is used and the fallback). Body text line length about 60-75 characters.
**Edge cases:** Streamlit's centred column is about 704px, so at ~16px body text runs 85-90 characters: choose a larger base size or a CSS max-width to reach 60-75. Fonts must use a named method (system stack, self-hosted `[[theme.fontFaces]]`, or web-font URL form) with a system fallback. Superscript citation links are small: their colour must still hit AA; muted captions ("might not fit you", evidence line) must not fall below AA.

**Produces:** DESIGN.md type scale and token block (light and dark).
**Depends on:** Phase 2 | **Unlocks:** Phase 4

**Done when:**
- [ ] DW-3.1: all text/background pairs, including the replaced pinned steps, pass WCAG AA (>=4.5:1 body, >=3:1 large) in light and dark, verified by computed contrast ratio
- [ ] DW-3.2: interactive elements and the borders that identify controls (inputs, buttons, pills, focus ring, expander chevron) pass >=3:1 non-text contrast in both themes; purely decorative hairline dividers are exempt (user decision, 2026-12-09), provided each clickable row is identified by its chevron and title at >=3:1 and has hover and focus-visible states
- [ ] DW-3.3: type scale and semantic aliases (`--background`, `--surface`, `--text`, `--accent`) defined for both themes
- [ ] DW-3.4: functional colours defined for both themes

---

### Phase 4: Design system, mapped to Streamlit
**Stage:** Design
**Model:** sonnet
**Doctrine:** design-systems, interaction
**Gate:** Standard

**Goal:** Turn the tokens into tiers and component specs that Streamlit settings and CSS can realise.

**Scope:**
- IN: token tiers; specs for answer card, evidence line, superscript citation, paper block (expander), example bubbles (pills), progress box, "My details" popover, form inputs and buttons; a mapping of tokens to Streamlit `[theme.light]` / `[theme.dark]` options and the extra CSS needed; interaction states.
- OUT: implementing the code.

**Constraints:** CSS cannot detect which theme is active, so every CSS-only item must be colour-neutral (inherit, currentColor, transparency) or use the Python fallback of reading `st.context.theme.type`. Prefer Streamlit's theme options over CSS; CSS only where the theme cannot express it, kept minimal and listed; verify nothing relies on Streamlit internal class names that change between versions (record any that do).
**Edge cases:** states default, hover, focus-visible, active, disabled, loading; the expander must stay keyboard operable; citations jump to anchors under the fixed top bar (scroll margin preserved).

**Produces:** token tiers, component specs, a theme-settings mapping table.
**Depends on:** Phase 3 | **Unlocks:** Phase 6

**Done when:**
- [ ] DW-4.1: all semantic aliases resolved to Streamlit theme options or marked CSS-only
- [ ] DW-4.2: every component above has default, hover, focus, active, disabled and loading states specified, or marked "inherited, not controllable in Streamlit"
- [ ] DW-4.3: CSS-only items listed, each with a reason the theme cannot do it
- [ ] DW-4.4: no hard-coded hex values outside the token block
- [ ] DW-4.5: every CSS-only item renders correctly in both themes without a theme selector
- [ ] DW-4.6: interaction spec states whether a citation click also opens its paper block (currently it only scrolls)

---

### Phase 5: Words
**Stage:** Design
**Model:** sonnet
**Doctrine:** content-design, deceptive-patterns
**Gate:** Standard

**Goal:** Write the interface copy that goes with the screens.

**Scope:**
- IN: headings, button and field labels, placeholder, example questions, progress step wording, empty and error states, the "might not fit you" lead-in, footer notice, plain-language rules.
- OUT: model-written answer text.

**Constraints:** plain English, no jargon; honest about logging and about sending details to Claude; not a medical service wording preserved.
**Edge cases:** no-papers-found message; referred-to-professional message; limit-reached message.

**Produces:** microcopy added to the page specs.
**Depends on:** Phases 1 and 2 | **Unlocks:** Phase 6

**Done when:**
- [ ] DW-5.1: every page-spec state in JOURNEY.md has a filled microcopy entry
- [ ] DW-5.2: footer notice states plainly what is sent to Claude and what is logged
- [ ] DW-5.3: content-design plain-language checklist run over every label with zero unresolved items

---

### Phase 6: Final mocks
**Stage:** Design
**Model:** sonnet
**Doctrine:** usability, interaction, ai-tells
**Gate:** Standard

**Goal:** Produce viewable desktop mocks of all three screens in both themes and get sign-off.

**Scope:**
- IN: onboarding, ask/answer (including the personal section, evidence line and an open paper block), details menu, in light and dark, desktop width; review by the design-review agent on the rendered pixels.
- OUT: phone layout, app code.

**Constraints:** mocks use only DESIGN.md tokens; self-contained `.html`; they must follow Streamlit's anatomy (fixed top bar and settings menu, centred ~704px column, expander, pills, popover and status widgets) so sign-off is on something buildable.
**Edge cases:** long paper titles; a short answer with a long "for you" list; no-papers-found state.

**Produces:** `mocks/*.html` for each screen and theme, plus screenshots.
**Depends on:** Phases 4 and 5 | **Unlocks:** Streamlit implementation (separate step)

**Done when:**
- [ ] DW-6.1: mocks render (self-contained `.html`, opens without errors) with a screenshot captured for onboarding, answer and details menu in light and dark
- [ ] DW-6.2: no hard-coded hex in the mocks
- [ ] DW-6.5: every component in the mock maps to a row of the Phase 4 Streamlit mapping table
- [ ] DW-6.3: design-review-agent returns no Critical findings; Major findings resolved or accepted
- [ ] DW-6.4: the user signs off the mocks

---

## Verification plan
One item per DW above, plus dirty cases: DESIGN.md missing (wireframe mode flagged); contrast below AA (token rejected); a state with no copy (Phase 5 gap); a component whose Streamlit option does not exist (marked CSS-only or dropped).

## Assumptions
1. Streamlit 1.68's light and dark theme options are enough for most of the look; the rest is small CSS.
2. Answer page order (user decided: general answer leads): short answer, evidence line, "for you", paper blocks.
3. Fonts can be loaded via Streamlit's theme font settings; a system-font fallback exists.

## Decision Log
- Stay in Streamlit (user, 2026-12-09).
- Desktop first, phone later (user).
- Dark mode included (user).
- Proper wordmark replaces the emoji (user, 2026-12-09).
- The general answer leads the page (user, 2026-12-09).
- Palette direction: paper off-white, ink navy, one restrained accent (user).
- Review fix: base token block now produced in Phase 2 so DESIGN.md is genuinely locked before Phase 3.
- Accent: teal (user, 2026-12-09). Light about #0A6464, dark about #5CC4BA. Styled draft mocks/answer-styled-draft.html approved as the direction.
- Paper-block dividers stay faint and decorative; clickable rows are identified by chevron, title and hover/focus states at >=3:1 (user, 2026-12-09). DW-3.2 amended accordingly.
