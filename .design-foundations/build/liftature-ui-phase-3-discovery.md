# Discovery + Design: Phase 3 - Type and colour

## Artifacts Found / Current State
- DESIGN.md locked in Phase 2: pins (#FAF8F4, #0F1B33, #0B1220, #EDE9DF, accent #0A6464 / #5CC4BA), generated neutral steps 2-11 that were near-grey, a starting type scale (12/13/16/22/30/36).
- JOURNEY.md present. Approved mock `mocks/answer-styled-draft.html` present.
- Phase 2 checker at `.design-foundations/build/phase-2-tools/` (c.mjs, check.mjs) reused for the ratio maths.

## Gaps
- Light neutral-2 equalled paper; dark steps 2-8 were grey, not navy; steps 9-11 were non-monotonic.
- Light text-secondary #60636a was grey, not ink-hued.
- 16px body gives 91-98 characters per line in the ~704px column (measured), far over 60-75.
- Charter fallback on Windows unchecked; font-loading method unrecorded.
- No functional-colour aliases; no non-text contrast checks.

## Gate Status
DESIGN.md locked and honoured: pins, accent ramp and accent roles untouched. Only Type and neutral/semantic token sections change. JOURNEY.md present. Prerequisites met.

## DW Verification
| DW-ID | Done-When Item | Status | Evidence |
|-------|---------------|--------|----------|
| DW-3.1 | Text/background pairs pass AA in light and dark, including pins | COVERED | check3.mjs text-pair rows, report file |
| DW-3.2 | Interactive elements and borders >=3:1 non-text in both themes | COVERED | check3.mjs NON-TEXT rows (control border, accent fill/rule, focus, functional icons) |
| DW-3.3 | Type scale and semantic aliases defined for both themes | COVERED | DESIGN.md Type section and token block |
| DW-3.4 | Functional colours defined for both themes | COVERED | `--error/--success/--warning/--info` plus `-bg`, checked on bg, surface, own tint |

**All items COVERED:** YES (4 of 4, count matches the dispatch prompt)

## Design Decisions
- Font loading: named system stacks, no network fetch, no self-hosting (`[[theme.fontFaces]]` rejected). Applied by minimal CSS; Phase 4 confirms whether Streamlit's `theme.font` accepts the stack string.
- Windows fallback checked in headless Chrome: Charter, Palatino and Georgia wrap the 30px short answer identically (51 characters on the first line).
- Scale 12 / 14 / 18 / 24 / 30 / 36 (ratio about 1.25 from an 18px body). Body 18px with `max-width: 32em` (576px) gives 65-73 characters per line, average 68, also in the wide Arial fallback.
- Neutrals: light steps 2-5 tinted toward paper (hue 85), steps 6-11 ink-hued (hue 263); dark steps 2-11 navy (hue 263). Ramp monotonic in both themes.
- Citation marks 0.6em in the 30px answer, 0.7em in prose, so never under 12px effective.
- Functional colours use the step 11 values for text/icon/border; the -9 fills fail 3:1 on paper and are not used alone.
- palette.mjs was not re-run: accent and functional ramps are unchanged from the Phase 2 run (exit 0). The neutral ramps are hand-tuned in OKLCH and verified by computed ratio.

## Recommendation
BUILD (done)
