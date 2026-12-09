# Discovery + Design: Phase 1 - Journey and screens

## Artifacts Found / Current State
- JOURNEY.md: absent (this phase creates it). DESIGN.md: absent (not needed; visual style is OUT of scope).
- Read: src/app.py, src/reader.py, src/storage.py, src/rag.py (prompt, FIELDS, study_label, evidence_line only), mocks/answer-styled-draft.html, research doc, plan.
- Real fields: weight kg (30-250), height cm (120-230), age (no limit, int > 0), sex, activity, experience, training goal, diet goal. Saved in localStorage key `liftature_profile`; invalid/tampered saves are discarded.
- Real limits: 300 chars (`max_chars`, enforced by the input itself), 10 questions per visit (session counter), 100 per day across all visitors (`rag.claim_question`, resets midnight UTC).
- Real answer parts: short answer (cites [n]), evidence line (code-counted), "What this could mean for you" (only with a profile and a non-medical question; each item has an optional "Might not fit you"), per-paper blocks with anchors `#source-n` (Who was studied, What they did, What they found, Authors' conclusion, Limits, link).

## Gaps
1. Referred-to-professional and no-papers-found are the same data shape (short answer, no papers, no for-you). The app cannot tell them apart. The spec treats them as two states with one shared layout; separate styling needs a flag from the model or code (open question).
2. Per-visit limit lives in session state, so a browser refresh resets it to 0. Page spec records the intended behavior and flags the loophole.
3. Refresh during a question: the question and in-flight steps are lost; the saved details reload; the daily count was already claimed. Spec: land on the ask screen with an empty box.
4. Current limit and error messages replace the answer area but leave the question box usable; the per-visit limit state does not say the box is disabled. Spec decides: box and Ask are disabled, with the reason shown.
5. Underweight-by-BMI rule silently removes calorie-deficit suggestions; no UI shows this. Out of scope for copy, noted as a trust gap.
6. Age has no upper limit and no placeholder default; onboarding rejects empty fields only via a warning.

## Gate Status
DESIGN.md not needed for a Discover phase. Prerequisites met (research doc and plan exist). Answer order is decided by the user: general answer leads.

## DW Verification
| DW-ID | Done-When Item | Status | Evidence |
|-------|---------------|--------|----------|
| DW-1.1 | JOURNEY.md has Job, Journey, IA, Flows | COVERED | grep of the four headings in JOURNEY.md |
| DW-1.2 | Page specs: purpose, entry, content blocks, states, CTA, exit for 3 screens | COVERED | grep that each of the three specs holds all six labels |
| DW-1.3 | Every Constraints state appears in a page spec | COVERED | state-to-spec coverage table in JOURNEY.md plus grep per state name |
| DW-1.4 | Citation / evidence / for-you / paper blocks named and ordered | COVERED | numbered content-block list under the Ask/answer spec |
**All items COVERED:** YES (4 of 4 DW-IDs in the prompt)

## Design Decisions
- JTBD school: Moesta (Switch, four forces), single school. Cites Rosenfeld/Morville for IA, NN/g for map swim lanes, Gibbons 2018 not used.
- Decision model: McKinsey loyalty loop (returning user skips onboarding), not a linear funnel.
- Usability: Hick (3 example pills, 2 menu actions), Fitts (single primary CTA per screen), Nielsen #1 visibility of status (live steps), #5 error prevention (300 cap by input, disabled box at limits), #9 recovery (every error state says what to do), layer-cake scanning (answer, evidence, for-you, sources).
- AI-native (principle-derived, no settled canon): goal contract (answers only from retrieved papers; says when none), inspectable steps (live steps list paper titles), citations as audit trail, human handoff (professional referral), calibrated confidence (evidence line counted by code, "might not fit you"), always an exit (Edit/Forget details, Read the paper link).
- Journey map has no owner or research basis beyond the brief; flagged as a hypothesis in JOURNEY.md (theater guard).

## Recommendation
BUILD
