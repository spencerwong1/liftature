# Design Review: Phase 2 - Liftature UI DESIGN.md lock

## Rendered Evidence (Step 0)
- Screenshots read: mocks/styled-light-teal.png, mocks/styled-dark-teal.png, .design-foundations/build/liftature-ui-phase-2-wordmark-check.png
- Surface: DESIGN.md (token block, strategies, signature, motion, ai-tells table), the draft mock in both themes, wordmark SVGs (source read: light).

## Assessment B - Deterministic Detector
- Command: node detect.mjs mocks/answer-styled-draft.html assets/wordmark-light.svg assets/wordmark-dark.svg > .design-foundations/build/detect.json
- Exit: 0 (ran)
- Findings: 0 (16 rules)
- Opened only after Assessment A findings were frozen: YES

## Triage
- Baseline: visual + usability
- Dispatched: foundations, archetypes, design-dna, ai-tells, motion (per prompt; design-token/brand surface with a motion budget)
- Not applicable: data-viz, behavioral/deceptive (no charts or conversion mechanics); content-design deferred to Phase 5 (copy owned there)
- Deferred: none

## Cross-Pillar Findings
| Severity | Pillar | Problem | Principle | Fix |
|----------|--------|---------|-----------|-----|
| Minor | visual / tokens | Dark neutral steps 2-8 (e.g. surface #212224, hover #292a2d) are achromatic grey on a navy #0B1220 ground; light neutral-2 #f8f9fa is cooler than paper. The doc itself flags this as a Phase 3 hand-off. | Neutral-strategy consistency (design-dna: neutrals share the ground's hue); stated in DESIGN.md "Neutral strategy" but not yet true of the block | Tint to hue ~263 in Phase 3; re-run the 36-pair check |
| Minor | tokens | Neutral ramp is non-monotonic: light 9 #666c77, 10 #565b65, 11 #60636a; dark 9 #666c77 is dimmer than 10 #787d88 but identical to light 9. Aliases still pass contrast, but step numbers do not mean "darker/lighter". | Systematic token scale (foundations) | Reorder or rename when retuning in Phase 3 |
| Minor | tokens | Light --text-secondary #60636a is near-neutral, not ink-hued, against the claim that greys come from the ink hue. | Internal consistency | Tint with the Phase 3 retune |
| Minor | mock vs spec | Draft mock still has Roboto in --sans and #FFFFFF --on-accent. DESIGN.md fixes both (Roboto dropped, on-accent #FAF8F4) and is authoritative; the mock is labelled "exploratory draft". | Single source of truth | Implementation must follow DESIGN.md, not the mock |
| Note | ai-tells | Teal on navy-black is a catalogued tell. Resolved by user pin plus guardrails (hue 186.9, balanced chroma, no glow, light-first, accent under 5%). Dark render confirms no glow or gradient. Register-justified. | ai-tells: pinned named cue | None |

No Critical or Major findings. Distinctiveness (ai-tells CHECKER): direction nameable in 3 words ("annotated paper, footnoted"); choices a generic system would not make exist (footnote-apparatus citations in the accent, barbell-as-book-spines mark, 30px serif short answer as the sole dominant mass). Pass.

## Edge cases (independently computed WCAG 2.x, Python)
| Pair | Ratio |
|------|-------|
| Light accent #0A6464 on paper #FAF8F4 | 6.56 (text 4.5, non-text 3) |
| Light accent on subtle wash #e0f6f5 | 6.18 |
| Light accent on surface #eff0f3 | 6.10 |
| Light paper on accent (button) / on hover #084F4F | 6.56 / 8.83 |
| Light text #0F1B33 on paper | 16.16 |
| Dark accent #5CC4BA on navy #0B1220 | 8.97 |
| Dark accent on subtle #142625 | 7.54 |
| Dark navy on accent (button) | 8.97 |
| Dark text #EDE9DF on navy | 15.44 |
| Dark text-secondary #b4b7be on navy | 9.32 |
| Dark control border #787d88 on navy | 4.54 (target 3) |

All match the author's table. Accent works on both grounds.
"Book feel not antique": DESIGN.md bans texture, grain, drop caps, ornament, sepia, faux-letterpress, yellow-cream ground; paper is cool-leaning #FAF8F4. Both renders show flat hairline rows, no ornament, no skeuomorphism; the book reference is confined to palette, serif and footnote numerals. Handled.

## Requirement Fulfillment
### DW-2.1
PREMISE:  DESIGN.md locked (token block present + user-confirmed accent and type pairing)
EVIDENCE: Header "Status: confirmed (locked)"; "Locked base token block (authoritative)" CSS present (light and dark); "User-confirmed" table records teal (#0A6464 / #5CC4BA) and Charter serif + system sans pairing with sources. I cannot verify the user's confirmation independently beyond the document's record; the render of the approved draft matches the stated pairing and accent.
VERDICT:  PASS

### DW-2.2
PREMISE:  light and dark strategies stated; light background ~#FAF8F4 and text ~#0F1B33, dark background ~#0B1220 and text ~#EDE9DF present in the token block
EVIDENCE: "Colour strategy" states both. Token block: light --neutral-1 #FAF8F4, --neutral-12 #0F1B33 (aliased to --background/--text); dark --neutral-1 #0B1220, --neutral-12 #EDE9DF. Contrast recomputed: 16.16 and 15.44. Renders show these grounds.
VERDICT:  PASS

### DW-2.3
PREMISE:  a named signature move and a motion budget are defined
EVIDENCE: "Signature move: the footnote apparatus" with concrete rules (raised accent numerals, 1:1 source numerals, landing). "Motion" section: three-use budget table with property, duration, easing, reduced-motion fallback, and a Never list.
VERDICT:  PASS

### DW-2.4
PREMISE:  ai-tells checklist run against the DNA with no unresolved findings
EVIDENCE: 30-row AI-tells table with a verdict per item; "Unresolved findings: none". My independent detector run: 0 findings across the mock and both SVGs. My own pass found only Minor token-hygiene items, none an ai-tell.
VERDICT:  PASS

**All requirements met:** YES

## Notes (non-blocking)
- Wordmark check render reads clearly at 24px lockup and 16px mark in both themes; at 16px the inner plates are close but distinct.
- Draft mock top bar is an empty 56px sticky strip (mock artifact), not a design requirement.
- Charter fallback on Windows is already listed as an open question.

**Verdict: PASS**
