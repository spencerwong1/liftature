# Design Review: Phase 1 - Liftature UI journey spec (JOURNEY.md)

## Rendered Evidence (Step 0)
- Screenshot: none. Spec-only phase, no rendered surface. Structure-level critique of JOURNEY.md, checked against src/app.py (read only, not run).
- Surface: /private/tmp/claude-501/s/740732957886/scratchpad/rag-llm-ui/JOURNEY.md (210 lines). Reference only: src/app.py (197 lines).

## Assessment B — Deterministic Detector
- Command: node scripts/detect.mjs (no artifact path given; no .html or mock in scope)
- Exit: 3 (N/A, no rendered artifact). Not a skipped detector.
- Findings: N/A — no rendered artifact
- Opened only after Assessment A findings were frozen: YES (detect.json was not opened; it is left untouched in .design-foundations/build)

## Triage
- Baseline (always-on): visual + usability. Visual baseline is N/A for a spec with no rendered surface; usability applied to the spec's described screens.
- Dispatched: `journey` (JOURNEY.md is a route through time with Job, Journey, IA, Flows, Page specs); `usability` (the spec describes operable forms, a question box, a menu, and error/limit states).
- Considered, applied narrowly: `ai-native`. The answer is LLM-generated, so the signal is present. The substrate is fixed (three fixed screens, fixed controls), so the framework-strain model does not apply. Only the trust-and-control checks (F.1 calibrate confidence, F.2 leave an exit) were applied to the answer.
- Not applicable: `content-design` (no real copy beyond labels and states; microcopy not in scope), `data-viz` (no charts), `behavioral` and `deceptive-patterns` (no persuasion conversion surface; the spec is an ask tool, not a funnel).
- Deferred: none.

## Cross-Pillar Findings (ONE ranked report)
| Severity | Pillar | Problem | Principle | Fix |
|----------|--------|---------|-----------|-----|
| Major | journey / usability | Contradictory requirement on returning-user load. Screen 1 "Loading storage" (line 128) and Flow B (line 96) say the onboarding form must not flash, but open question 3 (line 206) asks whether a flash is acceptable. The spec states a requirement and an open question that undoes it. | Doctrine: a page spec states one resolved state per condition (journey page spec, states); Nielsen #1 system status | Decide it. Either make the loading state a required blank or skeleton hold and close Q3, or drop the no-flash rule and say a flash is accepted. |
| Major | usability | Edit-mid-answer rule is not buildable as written. Line 181 says "opening the menu does not cancel a running question; Edit takes effect after the answer is shown." It does not say whether Edit is disabled while a question runs, or how it waits. In the current app (src/app.py lines 99-103), Edit is a button whose click reruns the script, which would interrupt an in-flight question. The spec does not name the mechanism. | Nielsen #3 user control and freedom; Nielsen #9 recovery; journey Flow C handoff | Specify the mechanism: disable Edit (with a reason shown) while loading, or queue it and say so. Remove "takes effect after the answer is shown" unless that is the chosen mechanism. |
| Major | usability / journey | Referred-to-professional is a required distinct state (DW-1.3, line 157: "not 'not found'") but open question 1 (line 204) says it shares one layout with "no papers found" because the app cannot tell them apart. The spec lists a state it cannot produce. | Journey page spec (states must be reachable); Nielsen #9 (help users with the error) | Pick one: add the model or code flag that separates the two, or define the shared layout to carry a kind handoff line for both cases. State which one in the spec. |
| Major | usability | Silent data loss has no designed message. Line 127 says storage failure is silent today, so the user is not told that details will be lost on refresh. The spec documents the failure and then designs nothing for it. | Nielsen #1 visibility of system status; Nielsen #9 | Add a visible, non-blaming notice on Onboarding when storage is blocked (for example "Details can't be saved in this browser. They'll be lost when you close the page."), and name it as a state with copy. |
| Major | usability | Forget is destructive with no confirmation and no undo. Flow D (line 102) says it "needs no confirmation" because re-entry takes about a minute. Line 182 cites Nielsen #5 (error prevention) as the reason Forget is separate from Edit, yet the spec adds no prevention step. The two claims pull against each other. | Nielsen #5 error prevention (1994); Nielsen #3 user control | Keep the separation, and add either a one-step confirm or a short undo notice ("Details forgotten. Undo"). If the owner keeps no-confirm, say why in one line against #5 instead of citing it. |
| Minor | journey | Journey map theater guard is partial. Line 5 names "the project owner" (a role, not a named person) and "revisit after first real users" (a trigger, not a cadence). The research basis is flagged as a hypothesis (good). | Journey doctrine: map needs a named owner, a cadence, and a research basis (Watermark 2023) | Name the owner and a date or cadence for the revisit. |
| Minor | usability | "First source block starts open or closed per Design" (line 155) leaves a decision to a DESIGN.md that does not exist yet. | Journey doctrine: spec must be complete per page | Decide it now, or record it as an explicit open question. |
| Minor | usability | Visit-limit state in the spec disables the box and Ask (line 158). The current app only warns and stops (src/app.py lines 136-138), with the box still active. This is a gap between spec and code, not a spec defect. | Spec-to-build gap; noted for the build phase | None for the spec. Flag for the build review. |
| Minor | ai-native (trust, narrow) | The answer state has an evidence line (line 146, counted by code, good), but no statement of how strong the answer is when papers are few or weak. Nothing tells the reader the short answer is a summary that may miss a paper. | ai-native F.1 calibrate confidence, F.2 leave an exit; exit exists (Ask again) | Consider a one-line calibration when papers are few (for example, "based on 1 paper"). The evidence line already covers part of this. |
| Note | journey | Flow C text ("any shown answer is dismissed") and the Mid-answer rule (line 181) read as consistent, but only for an answer that is already shown. The running-question case is the one under-specified (see Major above). | Journey doctrine: encode edge states in flows | Covered by the Major edit-mid-answer row. |

## Requirement Fulfillment
### DW-1.1
PREMISE:  "JOURNEY.md exists with Job, Journey, IA and Flows sections"
EVIDENCE: The file exists. Section headings present: `## Job` (line 7), `## Journey` (line 27), `## IA` (line 43), `## Flows` (line 68), plus `## Page specs` (line 107) and `## Open questions` (line 202).
VERDICT:  PASS

### DW-1.2
PREMISE:  "`## Page specs` has a complete entry (purpose, entry, content blocks, states, CTA, exit) for onboarding, ask/answer and details menu"
EVIDENCE: `## Page specs` at line 107. Screen 1 Onboarding: Purpose (113), Entry (114), Content blocks (115-122), States (123-128), CTA (129), Exit (130). Screen 2 Ask/answer: Purpose (134), Entry (135), Content blocks (136-150), States (151-162), CTA (163), Exit (164). Screen 3 My details menu: Purpose (168), Entry (169), Content blocks (170-175), States (176-181), CTA (182), Exit (183). All six elements present for all three screens.
VERDICT:  PASS

### DW-1.3
PREMISE:  "every state listed below appears in a page spec: first visit, saved details, loading with live steps, answered, no-papers-found, referred-to-professional (pain/drug), per-visit question limit reached (10), daily limit reached (all visitors), question over the 300-character cap"
EVIDENCE: First visit: line 124 (Onboarding), line 152 (Ask). Saved details: line 125, line 153, line 179. Loading with live steps: line 154. Answered: line 155. No papers found: line 156. Referred to a professional: line 157. Visit limit (10): line 158. Daily limit (100, all visitors): line 159. Over 300 characters: line 160. The coverage table at lines 185-200 maps each one. Note the referred state's distinctness problem (Major, above). The state is present, so DW-1.3 holds.
VERDICT:  PASS

### DW-1.4
PREMISE:  "each citation / evidence / 'for you' / paper-block content block is named and ordered, with the general (short) answer leading"
EVIDENCE: Lines 143-150 list answer blocks in order: 1 Short answer ("the general answer leads" is stated on line 143), 2 Citation marks, 3 Evidence line, 4 What this could mean for you, 5 Might not fit you, 6 Sources with the paper-block field order (Who was studied, What they did, What they found, Authors' conclusion, Limits, Read the paper), 7 Footer. Every block the requirement names is present and ordered.
VERDICT:  PASS

## Edge cases (from prompt)
- Returning user with saved details: handled. Flow B (line 96), Ask/answer Saved details (line 153), onboarding skipped. The flash issue is Major (above) but the case itself is specified. Handled.
- "Edit my details" mid-session: handled in spec. Flow C (line 99), My details Mid-answer (line 181), Onboarding edit mode. The running-question mechanism is under-specified (Major, above). Handled with a gap.
- Question with no relevant papers (no paper blocks, no personal section): handled. Ask/answer "No papers found" (line 156) drops evidence line, for-you, Sources, and citation marks. Flow A (line 89). Matches src/app.py, where the evidence block, for-you block and sources all depend on entries/for_you being non-empty (lines 176-197).
- Refresh during a question: handled. Flow E (lines 104-105). Question, steps and answer lost, saved details reload, visit counter resets. Matches src/app.py: asked and question state live in st.session_state (lines 43, 118-139).

## Notes (non-blocking)
- No screenshot exists. This is a spec phase, so pixel-level checks do not apply. Assessment B is N/A (detect.mjs exit 3).
- Spec-to-code gaps that are the build phase's job, not defects in the spec: the visit-limit disable (line 158), the "box is locked while working" rule (line 154), the Sources heading (line 149; src/app.py renders expanders without a "Sources" heading, lines 184-195), and the no-flash load (line 128). The "Edit" state with no cancel is consistent with src/app.py (lines 99-103, 54-98).
- rag.FIELDS (the paper-block field order, line 149) lives in src/rag.py, which was out of scope for reading. The order could not be checked against code.
- Footer notice content (lines 109, 47-51 of src/app.py) matches item for item.
- Onboarding field order and limits (lines 119, 69-76 of src/app.py; 30-250 kg, 120-230 cm, age no upper bound) match the spec.
- Journey doctrine check: JTBD school named (Moesta, line 9), IA labels named with Rosenfeld/Morville structure (line 45), and the IA card-sort and tree-test status is stated as not done (line 66). Good practice, noted for the record.
- Usability cites are mostly accurate (Fitts on Continue, line 129; Hick on the one-page IA, line 49; Nielsen #5 on Forget, line 182, which conflicts with Flow D, see Major above).

## Issues (if FAIL)
None. No Verdict Rule for FAIL is met: all four DW items have evidence, all four edge cases are handled in the spec (with noted gaps), the detector is N/A, and no Critical violation breaks the experience.

**All requirements met:** YES

**Verdict: PASS (with Notes). Five Major findings should be resolved before the build phase: the load-flash contradiction (Screen 1 / Flow B vs open question 3), the edit-mid-answer mechanism, the referred-to-professional state the app cannot produce, the silent storage-failure state with no designed message, and the Forget confirmation vs Nielsen #5 conflict.**
