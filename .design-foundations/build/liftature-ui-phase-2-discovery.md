# Discovery + Design: Phase 2 - Design identity (DNA)

## Artifacts Found / Current State
- `JOURNEY.md` (Phase 1): Job, Journey, IA, Flows, Page specs. Answer order fixed: short answer, citation marks, evidence line, "what this could mean for you", sources, footer.
- `mocks/answer-styled-draft.html` + `mocks/styled-{light,dark}-{teal,oxblood}.png`: the user-approved direction. Defines type voice (system serif stack Charter / Iowan Old Style / Palatino / Georgia for wordmark, headings, short answer; system-ui for body and UI; steps 12/13/16/22/30, wordmark 36), barbell wordmark (ink bar, accent plates), single ~720px column, hairline rules, no cards. Hex values there are hand-picked draft values.
- No `DESIGN.md`, no `assets/`.
- Plan decision log: accent = teal (light ~#0A6464, dark ~#5CC4BA); oxblood rejected.

## Gaps
1. No generated, contrast-verified token block yet (the draft's hexes are hand-picked).
2. The wordmark exists only inline in the draft; no standalone SVGs, no small-size check, no type-only fallback.
3. No written signature move, motion budget, register, archetype, grounding, or "Never" list.
4. The ai-tells catalog lists "cyan/teal on dark background" (High). The user pinned teal and wants dark mode, so this needs an explicit resolution, not silence.
5. The draft uses `#FFFFFF` as the light on-accent colour (pure white is a tell) and lists Roboto in the sans fallback stack.

## Gate Status
- JOURNEY.md present: YES (Phase 1 done).
- DESIGN.md: not yet written. This phase writes and locks it.
- User confirmation: given in advance for accent (teal), type pairing, palette direction, wordmark concept and layout (approved draft). The DESIGN.md gate's "Lock this in?" question is answered by those decisions. Status is written as confirmed, and the confirmed items are listed in the file.
- Prerequisites met: YES.

## DW Verification
| DW-ID | Done-When Item | Status | Evidence |
|-------|---------------|--------|----------|
| DW-2.1 | DESIGN.md locked (token block + user-confirmed accent and type pairing) | COVERED | DESIGN.md with `Status: confirmed`, a "User-confirmed" section, and a token block from `palette.mjs` (teal seed run exit 0, ink seed run exit 0) |
| DW-2.2 | Light/dark strategies stated; #FAF8F4 / #0F1B33 / #0B1220 / #EDE9DF in the token block | COVERED | Strategy section plus pinned `--neutral-1` and `--neutral-12` in both theme blocks; contrast check of the assembled set (check.mjs exit 0, 36/36 PASS) |
| DW-2.3 | Named signature move + motion budget | COVERED | DESIGN.md "Signature move: the footnote apparatus" plus a Motion section with a three-item budget, durations, easing and reduced-motion handling |
| DW-2.4 | ai-tells checklist run with no unresolved findings | COVERED | DESIGN.md "AI-tells check" table (every catalog item, with a verdict and resolution) plus `detect.mjs` on the approved draft and the wordmark SVG (0 findings each) |

**All items COVERED:** YES (4/4)

## Design Decisions
- **Archetype:** Sage (truth, measured, precise), with Caregiver inflecting only the tone of the personal section. Personality words: calm, credible, plain-spoken. This follows from the job ("tell me what the research says... trust it without taking it on faith") and the credibility finding (foundations section 3: appropriateness beats polish).
- **Family / composition:** Editorial Minimalism base, matching the approved draft (paper ground, ink text, one muted accent, rules instead of cards). Dealer hand recorded with all axes pinned to the approved draft: family `editorial-minimalism`, discipline `swiss-modular` (flush-left, hairline dividers, no containers, typographic dominant element; variance 3), hue 194.8, chroma balanced, signature `footnote-apparatus`. The user chose the layout, so this hand is fully pinned and the model chose none of it (design-dna, Pins).
- **Grounding:** Pelican Books' one-colour, plain-spoken "expert knowledge for everyone" paperback + Wikipedia's numbered-footnote apparatus. Neither comes from the cream/serif/terracotta cluster.
- **Signature move:** the footnote apparatus. Accent raised numerals on the serif short answer map one-to-one to accent-numbered source entries. The product's trust mechanism is also its visual fingerprint.
- **Colour:** `palette.mjs --seed "#0A6464" --chroma balanced --harmony mono` for the accent ramp and functional colours. Balanced was chosen because vivid gives a neon cyan dark solid (#00d1d1, a tell) and muted greys the light accent out of the approved deep teal. Neutral ramp: `palette.mjs --seed "#0F1B33"`. Reason for this deviation: the teal-seeded neutrals are teal-grey (#5d6565), which would put a third hue between paper and ink. The ink seed keeps the grey steps in the ink's hue. Pinned neutral end steps replace generated steps 1 and 12 in each theme. Accent role values pin the user-approved hexes. They sit on the generated ramp's hue (194.8 light, 186.9 dark, within 8 degrees). The dark value is greener than the generated #59cccc, which moves it further from the cyan tell. On-accent in light becomes paper #FAF8F4, not #FFFFFF.
- **Wordmark:** refine without changing the concept. The bar goes from 2 to 3 units (survives at 16px). Sleeve stubs extend past the outer plates so it reads as a barbell, not an I-beam. Plate gaps are 2 units (no merging at small sizes). The plates stay accent, so they still read as book spines. The type-only fallback is "Liftature" in the serif at 600.
- **Tools reused:** `palette.mjs` (tokens), `dealer.mjs` (recording the pinned hand), `detect.mjs` (tells), headless Chrome (wordmark render check). No mock is produced this phase, so the `prototype` skill is not needed.

## Recommendation
BUILD
