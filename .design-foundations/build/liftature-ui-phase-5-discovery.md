# Discovery + Design: Phase 5 - Words

## Artifacts Found / Current State
- JOURNEY.md: 213 lines, three screens, states listed; states say "copy wording out of scope here" (header line). No copy section yet.
- DESIGN.md: locked. Voice: Sage with Caregiver inflecting only the personal section; calm, checkable, never salesy. State lead-ins fixed in the colour strategy: "Something went wrong:", "Heads up:", "Note:". Component specs name strings already: "Saved in this browser, not in our database.", "Available when the answer is ready.", the Forget confirm, "Short answer", "Source N" accessible name, "(opens in a new tab)".
- Current copy read from src/app.py, src/reader.py (read only) and the step strings in src/rag.py (grep only): all existing strings are plain; facts that must survive are listed below.
- The copy deck was drafted during this discovery (design step) and then checked by script, before the JOURNEY.md copy section was produced.

## Gaps
- No heading, label or message wording exists for: edit mode, validation per field, storage-blocked, loading storage, visit-limit (today a warning only), details summary, Sources heading, no-papers screen, plural/singular evidence and progress wording.
- Today's evidence line says "Evidence: ..." with no paper count; the spec requires "Based on N papers".
- Jargon found in today's UI or implied by it: Bulk / Cut (diet goal), meta-analysis / randomised trial (evidence line), "open-access" (footer), "UTC" (daily reset), "passages" (rag step text).
- Footer today says "pain, injury or drugs"; the no-papers line says "pain, injury or a medical condition". Both facts kept in the new footer.

## Gate Status
DESIGN.md locked: yes, honored (lead-ins, voice, no emoji, no exclamation marks, existing fixed strings reused verbatim). JOURNEY.md present: yes. Prerequisites met. No locked value needs changing.
Doctrine loaded: content-design, deceptive-patterns (both read in full before work).

## Facts that must stay exact (checked against the deck)
| Fact | Where it lives in the deck |
|------|----------------------------|
| Question and details are sent to Claude | footer_sent; onb_reason_first |
| The question, the search terms the app adds, and the answers are logged to improve the app (verified: `src/rag.py` logs the search query and the prompt; `src/app.py` logs the question and short answer) | footer_logged; ask_note (shorter form) |
| Details are saved in the browser, not in the database (only when storage works; otherwise the `_blocked` variants say they are kept until the page closes) | footer_saved / footer_saved_blocked; md_note / md_note_blocked; onb_reason_first / onb_reason_edit and their `_blocked` variants |
| General information, not medical advice; pain, injury, a medical condition, drugs and extreme dieting are refused however worded (`SUMMARY_RULES`) | footer_medical, footer_medical_2, nopapers_next, nopapers_pro |
| Limits: 300 characters, 10 per session, 100 per day (reset time stated only once the DB timezone is confirmed) | ask_note, limit_session, limit_daily |

## DW Verification
| DW-ID | Done-When Item | Status | Evidence |
|-------|---------------|--------|----------|
| DW-5.1 | every page-spec state has a filled microcopy entry | COVERED | JOURNEY.md `## Copy`: one entry per state (Onboarding 5, Ask/answer 9, My details 6 = 20 states; "Details missing" is filled with an explicit not-reachable entry). Coverage table at the end of the Copy section maps each state to its deck keys. |
| DW-5.2 | footer states plainly what is sent to Claude and what is logged | COVERED | Deck keys footer_sent and footer_logged, each its own sentence; also repeated at the points of use (onboarding reason, logging note under the question box). |
| DW-5.3 | plain-language checklist run, zero unresolved | COVERED | Checklist below (rules 1-8 against all 103 strings); script output in phase-5-tools/check_copy_output.txt (0 failing). |
**All items COVERED:** YES (3 of 3, matches the prompt count).

## Design Decisions
1. **Honest at the point of use, not only in the footer** (Yifrah: put the help where the question arises). The onboarding reason line says details go to Claude; the logging note sits under the question box.
2. **Jargon kept only with a gloss** (Redish, plain language). Meta-analysis and randomised trial stay because the audience compares evidence by study type and the labels are exact; a short gloss sits directly under the evidence line, where the label first appears (revision 3). Bulk and Cut get a help line rather than a rename, because option values are stored and sent to Claude and live in src/reader.py (out of scope).
3. **Error formula** (Yifrah: what happened, how to fix, what is safe): states the failure, the retry, that the question is kept, and that a slot may have been used (no hidden cost).
4. **Limits copy** states the number and the reason, never blames, and gives the next step. The session message leads with the state and says "session", because the app counts per browser session and a refresh resets it; it claims no stricter cap, defines "session" in plain words, and gives one plain next step without describing how to get around the limit (revision 3).
5. **Edit mode button reads "Save changes"** (specific button label, Yifrah/Nielsen #2) instead of "Continue"; JOURNEY said CTA Continue for the first-visit mode, which is unchanged.
6. **Over-300 state** has a note at the cut moment (number, reason, next step) as well as the always-visible caption. The build needs a trigger to show it.
7. **Shared no-papers screen** uses one wording true in both cases it serves: "Liftature cannot give a paper-based answer to this question." (not "No papers matched", which is false for a pain/injury/drug question where papers may match), then the standing health-professional line.
8. **Unbiased tool rule:** no copy targets or mentions any age group or group; age is just "Age (years)", with a whole-number help line and no limit.
9. Tools: scripted check (phase-5-tools/check_copy.py) for sentence length, banned words, exclamation marks, emoji. No palette or render evidence applies this phase (copy only).

## Plain-language checklist (content-design) over every label
| # | Check (source) | Result |
|---|----------------|--------|
| 1 | Sentences 20 words or fewer (Redish) | PASS, script: 0 of 103 strings over |
| 2 | Front-loaded point: state or action first (Redish) | PASS, reviewed by hand: errors and notices open with the lead-in then the fact |
| 3 | No jargon without a gloss (Redish) | RESOLVED: bulk/cut (help_diet), every study label rag.py can produce (meta-analysis, systematic review, review, randomised trial) has its own gloss_* row under the evidence line, checked by script; Claude glossed in footer_sent and onb_reason_first; each label glossed by its own sentence ; "passages" and "citations" removed from every string (script-banned); open-access (glossed in footer_sources), UTC (removed from limit_daily; build item) |
| 4 | Error = what happened + fix + what is safe; never blame (Yifrah, Nielsen #9) | PASS: error, warn_missing, limit_daily, storage_blocked |
| 5 | Buttons specific, verbs (Yifrah, Nielsen #2) | PASS: Ask, Continue, Save changes, Cancel, Edit, Forget |
| 6 | Visible persistent labels; placeholder is not the label (Redish, WCAG 1.3.1) | PASS: every field has a label; placeholder is an example only |
| 7 | Helper text only where the label needs it (Yifrah) | PASS: four help lines (weight, height, age, diet goal) |
| 8 | Destructive confirm names what is lost and the consequence (Yifrah, Nielsen #5) | PASS: "Forget my details? This removes them from this browser. You will need to enter them again to get answers that fit you." names the object, where and the consequence; confirm button repeats the verb "Forget" (not "Yes") |
| 9 | Consistent terms (Podmajersky) | PASS: details, question, answer, paper, source (rules 4) |
| 10 | Voice: calm, no hype/emoji/exclamation/Oops (DESIGN.md, Yifrah) | PASS, script: 0 exclamation marks, 0 emoji, 0 banned words |
| 11 | Singular and plural correct | PASS: paper/papers in evidence line and progress |
| 12 | Colour not the only cue | PASS: lead-ins (Something went wrong:, Heads up:, Note:) |
Unresolved items: **0**. Readability: the script's Flesch-Kincaid figure is about grade 3.5 but is skewed by many one- and two-word labels; the longest strings (footer, onboarding reason) were checked by hand at under 20 words per sentence.

## Deceptive-patterns audit (Brignull's nine categories)
| Category | Instance checked | Finding |
|----------|------------------|---------|
| 1 Urgency / false scarcity | Limit messages; progress heading | None. The limits are real counts (10, 100), stated as facts with no timer, no "only N left" nudge, no countdown. |
| 2 Misdirection / confirmshaming | Forget confirm; Cancel vs Forget; "Continue" | None. Cancel and Forget are plain verbs, no guilt wording ("No, keep my…"), the safe option is not shamed. |
| 3 Hidden information / hidden costs | Logging; sending to Claude; question slot use | None. Logging and sending are stated in the footer and at the point of use. Error copy admits a failed attempt may count toward the limit. Nothing is paid for by the visitor. |
| 4 Friction asymmetry | Forget vs saving details | None. Saving is one step; forgetting is one step plus one confirm, justified by irreversibility, and Cancel is as easy as Forget. |
| 5 Social manipulation | Any counts or testimonials | None. No social proof, no "N people asked this". |
| 6 Default exploitation | Pre-selected options | The first option is pre-selected in selectboxes (Male, Bulk, Muscle size). These defaults shape personalised advice without the reader choosing them, so the recommendation is to start unset or on "Prefer not to say" (owner decision 2). No copy change. |
| 7 Language manipulation | Limit, error, footer | None. Daily limit wording does not blame the visitor; it says the limit resets each day and gives no clock time it cannot back. Footer facts are in plain words, one per sentence. |
| 8 Addiction traps | Example pills, "ask again" loop | None. No streaks, no nudges to keep going; limits stop asking cleanly. |
| 9 Pricing opacity | Cost of asking | None. The session-limit line says the limit keeps running costs down, which is the true reason. |
Honest limits messaging: number, reason, next step, no blame, no unlock offer. Result: **no findings; 0 unresolved**. One watch item: the session limit resets on refresh. The copy says "session" and claims no per-visit or per-person cap, so it is true as written; see owner decision 1.

## Revision 1 changes (after failed review)
- DW-5.3: sources_gloss now covers systematic review, review, meta-analysis, randomised trial (every label `study_label` can return; "study" is plain). limit_daily gained a reason ("keeps running costs down"). `prog_checked` ("Checked {n} of {total} passages", heading only) added to Progress table and the rag.py step list. Heading rule decided: "Working on it..." until the first step, then step text plus "...".
- No-papers: `nopapers_message` is now "Liftature cannot give a paper-based answer to this question." in the deck and JOURNEY.md (the only quote; script confirms one form). `nopapers_pro` kept.
- Over-300: new `ask_cut_note` in the deck, Ask/answer state table and coverage table; `ask_note` kept.
- Forget confirm gained the consequence; Cancel and Forget unchanged.
- Coverage table: explicit N/A rows for Details missing and Flow E (refresh during a question).
- Evidence-line example uses " · " (matches `evidence_line` in rag.py).
- `onb_reason_first` is now one sentence: "Saved in this browser and sent to Claude, an AI model made by Anthropic, with each question."
- Footer: seven sentences. Added `footer_logged_2` "Your details are not stored with logged questions." Verified in code: `src/rag.py` builds the Claude message with the profile but logs `input=prompt` only; `src/tracing.py` states "never the reader's details". `footer_sent` glosses Claude ("an AI model made by Anthropic").
- `limit_visit` rewritten to state the reason first and claim only that Liftature asks for no more than {max} per visit.
- check_copy.py extended: study-label gloss check, rag.py progress steps present in deck, limit messages have number, reason word and next step, no-papers string in one form. Output: phase-5-tools/check_copy_output.txt (88 strings, 0 failing, 0 coverage failures).

## Build gaps and owner decisions
Copy ahead of the code (build gaps):
- Read-the-paper opens a new tab; Forget confirm; Cancel in edit mode; Edit disabled mid-answer; storage-blocked notice; "Based on N papers" prefix; Sources and Short answer labels; zero-paper branch.
- Footer on the error, visit-limit and daily-limit screens: they `st.stop()` before `footer()`.
- Over-300 cut moment has no trigger; the build must detect the cut and show `ask_cut_note`.
- Daily reset time: `claim_question` uses `current_date` (database timezone). Confirm DB is UTC or use `(now() AT TIME ZONE 'UTC')::date`, then restore "midnight UTC" in `limit_daily` (copy says "resets each day" until then). Full list of 23 build items: deck and JOURNEY.md.
- Age input has no bounds; `storage.parse()` silently drops age <= 0. Add bounds or a copy line.

Owner decisions:
1. Session limit resets on page refresh; copy says "session" and claims no strictness. Keep, or make it sturdier?
2. Selectboxes pre-select the first option (Male, Bulk, Muscle size). These defaults shape personalised advice without the reader choosing them, so recommend starting unset or on "Prefer not to say".
3. The underweight rule silently hides "What this could mean for you". Add one neutral line when hidden?
4. Corpus: `src/collect.py` EXCLUDE drops "older", "elderly", "patients"; a "who it's for" topic group exists. Review against the unbiased-tool rule.

## Revision 2 changes (after second failed review)
- DW-5.3 jargon: "passages" removed from `prog_checked` and the three rag.py step strings (new `step_*` rows in the deck; code change is an explicit BUILD ITEM in the deck and JOURNEY build notes). "citations" in `prog_cite` is now "Adding source numbers and links to the papers"; rule 4 forbids both words. check_copy.py flags "passage(s)" and "citation(s)" in the deck outside BUILD ITEM lines, and tests each study label's gloss separately (a label is glossed only by its own "A {label} ..." sentence, so "review" no longer passes inside "systematic review").
- Limit wording: `limit_visit` became `limit_session`: "Note: you have reached the limit of {max} questions for this session. It keeps running costs down. Start a new session to ask more." States only what is enforced. JOURNEY flow, page spec, state-coverage and copy tables updated ("Session limit reached"). The earlier statement that the visit message "makes no claim about how the count is kept" is replaced: the message now claims exactly the session scope.
- Shared no-papers screen: `nopapers_pro` names drugs like the footer. `nopapers_next` is now conditional ("If your question is about training or food, rephrase it in everyday words or start with an example."), so it does not mislead on the medical branch. Wording was shortened from "try rephrasing it" to stay within 20 words.
- Storage blocked: `onb_reason_first_blocked`, `onb_reason_edit_blocked`, `md_note_blocked`, `md_confirm_blocked`, `footer_saved_blocked` added; no string shown while blocked says "saved in this browser". BUILD ITEM: storage.py cannot tell blocked from empty.
- `ask_cut_note` rewritten (the cut text is gone). Added "Might not fit you:" to the deck's lead-in rule; Sources gloss spec says "short gloss".
- BUILD ITEMS recorded: "Reading 1 papers", "Claude is reading it" missing, footer skipped on error and limit screens, logging conditional on LANGFUSE_PUBLIC_KEY.

## Revision 3 changes (final pass; owner accepted Phase 5 without a fourth review)
- Blocker 1: `nopapers_next` now says first that pain, injury, medical-condition, drug and extreme-dieting questions get no paper-based answer however worded (matches `SUMMARY_RULES`), then points to an example for training or food. "Extreme dieting" added to `nopapers_pro`; `footer_medical_2` and the JOURNEY footer paragraph kept consistent.
- Blocker 2: `limit_daily` no longer claims "midnight UTC" (`claim_question` uses the database session timezone, unverified). Copy: "resets each day. Please come back later." Reason and next step kept. Restoring "midnight UTC" is a build item.
- Blocker 3: `src/app.py:163` "Adding citations and links" listed as a build item mapping to `prog_cite`. `check_copy.py` now tokenises `src/app.py`, and every string literal with passage(s) or citation(s) must appear in a `- BUILD ITEM` line (negative test confirmed it fails when unlisted).
- Blocker 4: gloss moved to where the term first appears: four `gloss_*` rows (one per technical label, "papers" not "studies") shown directly under the evidence line, only for labels present in that answer. `sources_gloss` removed because every label in the Sources rows is already glossed under the evidence line. Checker requires a `gloss_<label>` row for each label `study_label` can return.
- Blocker 5: coverage table row "Onboarding: Loading storage" is an explicit N/A (no visible message; hidden label `loading_hidden_label`).
- `limit_session` decision: the spec sentence "does not coach a workaround" is relaxed to "gives one plain next step and does not describe how to get around the limit", because "Start a new session to ask more." is itself a next step. "Session" is defined where it first appears: "(until you close or refresh the page)", 18 words in the sentence. Flagged as an owner decision, since it tells the reader that a refresh resets the count.
- Blocked-storage wording: "until you close this page" became "until this page is reloaded or closed" in `footer_saved_blocked` and `md_note_blocked`. The blocked onboarding lines (`onb_reason_first_blocked`, `onb_reason_edit_blocked`) never carried that phrase, so they are unchanged.
- Build items: JOURNEY and deck lists are now one identical list of 23 `- BUILD ITEM:` lines (checker compares them). New items: Forget confirm, Cancel in edit mode, Edit disabled mid-answer, new-tab link, "Based on N papers", Sources and Short answer labels, zero-paper branch, over-300 trigger, age bounds, "Source N" accessible name, session limit stops asking, evidence gloss line, `study_label` tightening, daily reset timezone, logging condition (extended to `ask_note`, `footer_logged_2`).
- `footer_logged` is now "Your question, the search terms we add, and the answers are logged to improve the app." (16 words). `footer_logged_2` re-checked and holds: the summarise trace logs `prompt` (papers and question, no reader details), the reader details are only in the message sent to Claude, and `for_you` is dropped from the logged output.
- `step_search` and `step_found` gained "from the papers". `ask_cut_note` ends "so all of it is sent." Flow E coverage row says "session count" (and the Error state says the question may count toward the session and daily limits).
- Deck header states its string count (103); the checker verifies it.
- `study_label` matches "randomi" and so also "non-randomised": build item, tighten in the code pass.

Owner decisions still open: (1) keep the per-session limit that a refresh resets, or make it sturdier, and approve defining "session" as "until you close or refresh the page"; (2) selectbox defaults (Male, Bulk, Muscle size) versus unset or "Prefer not to say"; (3) one neutral line when the underweight rule hides "What this could mean for you"; (4) an upper age bound; (5) corpus exclusions in `src/collect.py` against the unbiased-tool rule; (6) restore "midnight UTC" once the database timezone is confirmed.

## Recommendation
BUILD (done). Nothing needs UPDATE_PLAN.

## Phase 6 revision 1 changes to the copy (after the failed final-mock review)
- `limit_session` no longer ends with "Start a new session to ask more." (it pointed at the refresh workaround, which JOURNEY Screen 2 forbids). New text: "Note: you have reached the limit of {max} questions for this session. A session lasts until you close or refresh the page. The limit keeps running costs down. Asking is paused here." The parenthesis was split into its own sentence so no sentence passes 20 words (the checker's rule 1).
- `check_copy.py`: the "no next step" rule is relaxed for `limit_session` only (`limit_daily` and `ask_cut_note` still need one). Why: the only way past a session limit is the refresh workaround, so a next-step phrase would either name that workaround or be filler. The number and reason-word rules still apply to it.
- New rows `nopapers_nomatch` ("No papers in Liftature matched this question.") and `nopapers_try` ("For training or food, try an example below."). The no-papers screen now has a no-match branch (these two lead) and a medical branch (`nopapers_message`, `nopapers_next`); `nopapers_pro` and the pills are shared. Deck now 105 strings, 24 BUILD ITEMs (new: tell the two branches apart in code).
- Checker result: `check_copy.py` exit 0, 0 coverage failures.
