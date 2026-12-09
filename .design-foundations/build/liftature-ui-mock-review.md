# Design Review: Liftature answer screen mock (wireframe)

## Rendered Evidence
- Screenshots: mocks/answer-light.png, mocks/answer-dark.png (both read as pixels)
- Surface: mocks/answer-screen.html, greyscale wireframe, single answer screen

## Assessment B (detector)
- Command: node detect.mjs mocks/answer-screen.html > .design-foundations/build/detect.json
- Exit: 0 (ran). Findings: 1 (nested-cards, high). Opened only after Assessment A was frozen: YES

## Triage
- Baseline: visual + usability. Content-design lightly (placeholder copy is bracketed, wireframe).
- Not applicable: data-viz, journey, behavioral (no charts, no route, no conversion surface).
- Distinctiveness: waived by the stated greyscale-wireframe scope with no locked tokens; the screen carries a visible "wireframe checkpoint" banner. Not a Critical.

## Findings (ranked)
| Severity | Pillar | Problem | Principle | Fix |
|---|---|---|---|---|
| Major | visual/a11y | Input, pill, and card borders are low contrast. Light: #c4c4c4 on #fff is about 1.7:1; card border #e0e0e0 about 1.3:1. Dark: #444 on #0e0e0e about 2.1:1. The question input is the primary control and its edge is hard to see. | WCAG 1.4.11 non-text contrast (3:1); affordance (Nielsen #6 recognition) | Use --border-strong (#8a8a8a light, 3.4:1; #7a7a7a dark, 4.2:1) for input and pills at the build stage; keep subtle borders for decorative cards only |
| Minor | usability | Suggested-question pills are `<span>`s, not buttons, so they are not keyboard-focusable. Citation superscripts "1 2 3" are small hit targets. | Fitts's law; Nielsen #7 flexibility; WCAG 2.1.1 | Make pills `<button>`; give citation links a larger padded target |
| Minor | visual | Footer and "Might not fit you" captions are 12 to 12.8px muted grey. Light muted #767676 on #fff is 4.54:1, so it passes AA only barely, and it is small. | WCAG 1.4.3; legibility | Raise to text-secondary (#5c5c5c) or 13px+ when tokens are locked |
| Minor | visual | Citation markers sit after the period in a 3-item run ("day.1 2 3") with no separators, so they read as a number string. | Gestalt proximity; clarity | Add thin spacing or brackets, or merge to a single "[1-3]" |
| Minor | detector | nested-cards at line 74: the Toggle button inside the banner `.flag`. This is a false positive, since the banner is a mock-only note and not a card. Register-justified, no change. | ai-tells nested-cards | None |
| Note | visual | Empty 56px band under the banner (Streamlit top bar simulation) looks like dead space. It is intentional per the aria-label. | Intent clarity | None; label it if confusing |

## Contrast check on pixels (text on background)
- Light: text #1a1a1a/#fff about 17:1; secondary #5c5c5c about 6.9:1; muted #767676 about 4.5:1; Ask button #fff on #3d3d3d about 11:1. All pass AA.
- Dark: text #f0f0f0/#0e0e0e about 17:1; secondary #b0b0b0 about 9:1; muted #8c8c8c about 5.8:1; Ask button #0e0e0e on #d6d6d6 about 13:1. All pass AA.
- Text passes in both themes. Only non-text borders fall short (Major above).

## Requirement Fulfillment
### DW-MOCK.1
PREMISE: the mock renders a viewable surface for the answer screen.
EVIDENCE: both PNGs show a complete screen: ask form, status, short answer with citations, suggestions, collapsible sources (one open), footer. The page renders in light and dark.
VERDICT: PASS

### DW-MOCK.2
PREMISE: wireframe structure is sound (greyscale wireframe; no locked design tokens exist). Also check text/background contrast on the rendered pixels in both light and dark.
EVIDENCE: the palette is pure greyscale. The hierarchy is clear (label, 24px bold answer, h2s, sources). Text contrast passes AA in both themes (values above). Border contrast is low, but the requirement concerns text/background and wireframe structure, so it is logged as a Major finding, not a failure.
VERDICT: PASS

**All requirements met:** YES

## Verdict: PASS (with Major non-text border contrast to fix at build)
