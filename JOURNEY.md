# Liftature: JOURNEY.md

Companion to DESIGN.md (written and locked; its Phase 4 section maps the design to Streamlit). Covers how a visitor moves through Liftature and what each screen must contain. Visual style is out of scope here; wording lives in the Copy section below (flat list: `.design-foundations/build/liftature-copy-deck.md`). Source of truth for real states and limits: `src/app.py`, `src/reader.py`, `src/storage.py`. Answer order is decided by the user: the general answer leads.

Status of this document: a hypothesis built from the brief and the code, not from interviews. Owner: the project owner. Revisit after the first real users have tried the redesign. (Journey-map theater guard: Watermark 2023.)

## Job

JTBD school used: Moesta (Switch interview, four forces). One school only.

**Job story.** When I have a lifting question and the internet gives me loud, contradictory advice, I want to be told what the research actually says in plain English, so I can act on it with confidence without reading the papers myself.

| Dimension | What it means here |
|-----------|-------------------|
| Functional | Get a short, correct answer with its evidence and a way to check it |
| Emotional | Feel calm and not talked down to; trust the answer without having to take it on faith |
| Social | Be able to say "the research says" and show where it comes from |

**Four forces (hypotheses to validate):**
- Push: forum and influencer advice conflicts; papers are long and technical.
- Pull: a plain answer, with every claim tied to a paper I can open.
- Anxiety: "Is this made up? Is it right for someone like me? Will it give me medical advice?"
- Habit: searching Google or Reddit, or asking a general chatbot.

**Audience:** gym beginners and science-minded lifters. Primary device: desktop. Phone is a later pass.

## Journey

Model: McKinsey loyalty loop (2009), not a linear funnel. First visit goes through onboarding once; returning visits skip straight to asking, and the loop is ask, read, check a source, ask again.

| Phase | User action | Mindset | Touchpoint | Opportunity |
|-------|-------------|---------|-----------|-------------|
| 1. Arrive | Lands on the app, sees the name and tagline | Curious, skeptical | Onboarding screen (first visit) or Ask screen (returning) | Say what this is and why to trust it in one glance |
| 2. Tell us about you | Fills in eight details once | Mild friction: "why do you need this?" | Onboarding | State that details stay in this browser, and what they are used for |
| 3. Ask | Types a question or taps an example | Hopeful, unsure what to ask | Ask screen: question box, example pills | Make the first question effortless |
| 4. Wait | Watches progress | Impatient; wants to know it is not stuck | Live steps | Show real steps so the wait builds trust |
| 5. Read | Scans short answer, evidence line, "for you" | Evaluating: "can I rely on this?" | Answer | Surface the verdict first, the proof second |
| 6. Verify | Clicks a citation, opens a paper block, maybe the paper | Checking | Source blocks, paper link | One click from claim to source |
| 7. Return | Asks another question, edits details, or leaves | Satisfied or still curious | Ask screen, details menu | Keep the box ready; make edits cheap |

Emotion curve: skeptical (1), mild friction (2), hopeful (3), impatient dip (4), relief or doubt (5, the make-or-break moment), reassured (6), repeat (7). The plan's success test targets phase 5: find the short answer, the personal section and a source within a few seconds.

## IA

Organization scheme: task-based (ambiguous scheme, Rosenfeld/Morville), structure: single-page hub with one in-page menu. No site navigation, no search system beyond the question box. Four IA systems:

- **Organization:** three screens, one URL: Onboarding, Ask/answer, My details (a menu on Ask/answer, which can lead back into Onboarding in edit mode).
- **Labeling:** short names that match the user's words: "My details", "Edit", "Forget", "Short answer", "What this could mean for you", "Sources".
- **Navigation:** global = brand mark and the "My details" control (present on Ask/answer; absent on Onboarding because there is nothing to leave to). Contextual = citation marks inside the answer, which jump to the matching source. No breadcrumbs (Hick: fewer choices).
- **Search:** the question box is the only search.

```
Liftature (one page, one URL)
 +- Onboarding            (first visit, no saved details, or "Edit")
 |   '- Continue  ->  Ask/answer
 '- Ask/answer            (home once details exist)
     +- Header: brand mark + tagline, "My details" menu
     |     +- Edit   ->  Onboarding (edit mode; Cancel returns here)
     |     '- Forget ->  confirm ->  Onboarding (first-visit mode)
     +- Question box + Ask + example pills
     +- Progress (while working)
     +- Answer (see content blocks)
     '- Footer: scope and privacy notice
```

Tree-test / card-sort status: not done. With three screens the risk is low, but the label "My details" should be checked with real users.

## Flows

Notation: circle = entry/exit, diamond = decision, rectangle = action.

### Flow A: first visit to first answer (task flow)

```
(Open app)
  -> [Browser storage read: neutral blank while it loads] --found valid details--> Flow B
  -> no details --> [Onboarding: fill 8 fields]
        -> <All of weight, height, age filled?>
              no  --> [Inline warning, stay on form]
              yes --> [Continue: details saved in browser]
                    -> [Ask screen, empty box, 3 example pills]
                    -> [Type question OR tap a pill]
                    -> <Question blank?> yes --> nothing happens
                    -> <Per-session limit (10) reached?> yes --> State: session limit (message, asking stops)
                    -> <Daily limit (100) reached?> yes --> State: daily limit (message, asking stops)
                    -> [Loading with live steps]
                    -> <Search or model failed?> yes --> State: error
                    -> <Any papers used?>
                          no  --> State: no papers found (shared screen, includes the professional handoff line)
                          yes --> State: answered
                    -> [Read, optionally click a citation, open a paper]
                    -> (Ask again | Leave)
```

### Flow B: returning visitor
(Open app) -> details load from the browser -> Ask screen directly. The storage read can take a moment; until it resolves, the screen shows a neutral blank (brand mark and tagline, or a plain skeleton of the Ask screen) and never the onboarding form, so a returning user sees no flash. If details are unreadable or tampered with, treat as a first visit.

### Flow C: edit details mid-session
Ask screen -> "My details" -> Edit -> Onboarding (edit mode, fields pre-filled, any shown answer is dismissed) -> Continue -> Ask screen with the new details. The next answer uses the new details. Edit is available only when no question is running: the Edit control is disabled while a question is working and enabled again when the answer finishes (no queueing). Cancel in edit mode returns to the Ask screen with details unchanged (the current app has no Cancel; the spec adds it).

### Flow D: forget details
"My details" -> Forget -> confirm step ("Forget my details? This removes them from this browser." with Cancel and Forget) -> on Forget: browser copy deleted, details cleared from the session -> Onboarding in first-visit mode (the empty form makes the result visible). Cancel closes the confirm and changes nothing. Forget is destructive and cannot be undone, so the confirm step is the error prevention (Nielsen #5).

### Flow E: refresh during a question
The question, steps and any shown answer are lost (a refresh starts a new session). Saved details reload. The user lands on an empty Ask screen. The session counter also resets (see Page specs, session limit). The question is not recoverable; the daily slot it used is already spent.

## Page specs

Three screens. The brand mark, tagline and footer notice appear on every screen. Footer notice content (named, ordered): (1) what answers come from (open-access research, with links); (2) not medical advice, see a professional about pain, injury, a medical condition, drugs or extreme dieting; (3) question and details are sent to Claude, glossed as an AI model made by Anthropic; (4) the question, the search terms the app adds, and the answers are logged; (5) details are not stored with logged questions; (6) details saved in this browser, not in the database (when storage is blocked: kept only until the page is reloaded or closed).

### Screen 1: Onboarding

- **Purpose:** collect the eight details once, so answers can say what they could mean for this person.
- **Entry:** first visit; no valid saved details; after Forget; "Edit" from My details.
- **Content blocks (in order):**
  1. Brand mark and tagline
  2. Heading: first-visit mode or edit mode
  3. One-line reason for asking and where it is stored
  4. Form, two columns, in this order: Weight (kg, 30-250), Height (cm, 120-230), Age (whole number, no limit set, must be filled), Sex, Activity level, Lifting experience, Training goal, Diet goal
  5. Inline warning area (weight, height or age missing)
  6. Continue
  7. Footer notice
- **States:**
  - *First visit:* all fields empty or on their first option; weight, height and age empty.
  - *Saved details (edit mode):* all fields pre-filled from saved details; heading says edit; a Cancel control returns to Ask/answer without saving.
  - *Validation:* missing weight, height or age shows a warning and keeps the other entries.
  - *Storage blocked:* the app works but cannot remember. A small visible notice on the form says plainly that details can't be saved in this browser, so they will need to be entered again next time. The notice does not block Continue and does not blame the user. While blocked, no string says "saved in this browser": the reason line, the My details note and the footer use their blocked variants.
  - *Loading storage:* while saved details are read, a neutral blank is shown (not the onboarding form), so returning users never see a flash of onboarding. Once the read resolves, the screen becomes Ask/answer (details found) or Onboarding first visit (none or unreadable).
- **CTA:** Continue (one primary action, Fitts).
- **Exit:** Continue goes to Ask/answer. Edit mode Cancel goes to Ask/answer unchanged.

### Screen 2: Ask / answer

- **Purpose:** turn a question into a short, checkable answer from open-access research, personalised where possible.
- **Entry:** Continue from Onboarding; returning visitor with saved details; example pill; Ask; citation link (scrolls within the screen).
- **Content blocks, page order (top to bottom):**
  1. Header: brand mark, tagline, "My details" menu
  2. Question box (max 300 characters) with the Ask button, plus a short logging note. Ask on an empty box does nothing.
  3. Example-question pills (three; shown only before a question is submitted)
  4. Progress area (only while working, then replaced by the answer)
  5. Answer (blocks in section below)
  6. Footer notice
- **Answer content blocks, in order (the general answer leads; DW-1.4):**
  1. **Short answer.** Two or three sentences, 60 words at most, plain English. Largest text on screen. Citation marks sit at the end of the sentence they support, never inside it, never naming a paper by number in the prose.
  2. **Citation marks.** Raised numbers that are links (each one's accessible name is "Source N", not the bare digit); each scrolls to its matching source block, opens it if it is closed, runs the landing wash and moves keyboard focus to the block's row (primary behaviour, needs one small approved script; see DESIGN.md Interaction spec). Fallback when the script is unavailable: scroll plus wash only, and the reader opens the block themselves with Enter or Space on the row. A number with no matching block is plain, not a link.
  3. **Evidence line.** Counted by code, and it always states how many papers the answer is based on, for example "Based on 3 papers: 2 meta-analyses · 1 randomised trial". When only one paper was used it says so plainly ("Based on 1 paper: ..."), so the reader can weigh a thin base. Directly under it, a gloss line explains each technical study label present in that answer (meta-analysis, systematic review, review, randomised trial), in the same order; "study" is plain and has none. This is where the term first appears, so the gloss sits here and the Sources heading carries none. Only when at least one paper was used.
  4. **What this could mean for you.** A list of suggestions fitted to the saved details. Only when details exist, the question is not medical, and the papers support a suggestion. Hidden entirely, with no heading, otherwise.
  5. **Might not fit you.** Under a suggestion, only when the people studied differ from this reader. Omitted when they match.
  6. **Sources.** Heading plus one collapsible block per paper used, numbered to match the citation marks. A collapsed block shows number, title, year and study type. An opened block shows, in order: Who was studied, What they did, What they found, Authors' conclusion, Limits, then the "Read the paper" link (opens the original). The first source block starts open and the rest start collapsed. Blocks keep an anchor so a citation can scroll to them; the script (or, in the fallback, the reader) opens them.
  7. Footer notice (always last).
- **States:**
  - *First visit (after onboarding):* empty box, three example pills, no answer.
  - *Saved details (returning):* same as above; the "My details" menu is available; no onboarding shown.
  - *Loading with live steps:* one question runs at a time; the Edit control in My details is disabled until the answer finishes; a progress area names the current step as a heading and lists each step as it happens: translating gym words into research terms; reading N papers (each paper title and year is listed); the model reading and comparing them; adding source numbers and links. When done, the progress area disappears and the answer replaces it. Example pills are hidden.
  - *Answered:* short answer, evidence line, "for you" (if applicable), sources; box ready for the next question. The first source block starts open, the rest collapsed; a clicked citation opens its block (with the script; in the no-script fallback it scrolls to the block and the reader opens it).
  - *No papers found (shared screen; also covers "referred to a professional"):* the question was fine but no paper matched it, or the question is about pain, injury, a health condition, steroids, SARMs, other drugs or extreme dieting. Both cases use ONE screen with three parts: (1) a plain lead sentence that depends on the branch (no match: "No papers in Liftature matched this question."; medical: that Liftature cannot give a paper-based answer), (2) the branch's next-step line and the example pills, and (3) a standing line, always shown on this screen, that for pain, injury, a medical condition, drugs or extreme dieting the reader should see a health professional (doctor or physiotherapist). No evidence line, no "for you", no Sources, no citation marks. On the medical branch the app refuses these questions however they are worded, so its next-step line says so first ("Questions about pain, injury, ... get no paper-based answer, however they are worded.") and only then points to an example for training or food; the example pills follow. Creatine, caffeine and protein questions are not treated as medical. The plan's "referred to a professional" state maps to this screen. The code cannot yet tell the two branches apart (build item), and until it can it shows the medical-branch wording, which is true in both.
  - *Session limit reached (10 questions per browser session):* a message leads with the state (the limit of 10 for this session is reached), gives the reason, and says asking is paused; asking stops (nothing further is submitted). The count is kept per browser session and a refresh resets it today, so the copy says "session", defines it in plain words (a session lasts until you close or refresh the page) and claims nothing stricter. The copy gives no next step and does not describe how to get around the limit.
  - *Daily limit reached (all visitors, 100 per day, resets each day):* a message says today's limit is reached and to come back later, and asking stops. The reset time is stated only once the database timezone is confirmed (build item). Not the visitor's fault, so the wording must not blame them.
  - *Over 300 characters:* the box takes at most 300 characters, so an over-cap question can never be sent. Longer typed or pasted text is cut at 300 (today's behaviour); the cut part is gone and the note says so.
  - *Error:* the search or model failed; a plain message says to try again, the typed question stays in the box, nothing technical is shown. The question may have counted toward the session and daily limits (today it does).
- **CTA:** Ask (single primary). Secondary: example pills (starter questions), citation links, "Read the paper".
- **Exit:** to My details menu; to the external paper (new context); leaving the site. Edit leads to Onboarding.

### Screen 3: My details menu

- **Purpose:** let the visitor see where their details live and change or delete them.
- **Entry:** the "My details" control in the Ask/answer header (not shown on Onboarding).
- **Content blocks (in order):**
  1. Trigger: "My details" (always visible on Ask/answer)
  2. Menu opens in place over the page, with: a one-line note that details are saved in this browser, not in the database
  3. A summary of what is currently saved (all eight values; new, the current app shows none, which makes Edit blind)
  4. Edit
  5. Forget
- **States:**
  - *Closed:* trigger only.
  - *Open:* note, summary, Edit, Forget.
  - *Saved details:* summary shows all eight values.
  - *Details missing:* not reachable; with no details the user is on Onboarding, not Ask/answer.
  - *Mid-answer:* the menu can be opened, but Edit is disabled while a question is running and enabled when the answer finishes; nothing is queued, and the running question is never interrupted.
  - *Forget confirm:* Forget opens a confirm ("Forget my details? This removes them from this browser.") with Cancel and Forget. Cancel returns to the open menu.
- **CTA:** none primary. Edit is the main action; Forget is quieter, separate from Edit, and needs a confirm (error prevention, Nielsen #5).
- **Exit:** Edit goes to Onboarding in edit mode. Confirmed Forget deletes the browser copy and goes to Onboarding in first-visit mode. Dismiss (click away or press Escape) closes the menu with no change.

### State coverage (DW-1.3)

| State from the plan | Where specified |
|---------------------|----------------|
| First visit | Onboarding: First visit; Ask/answer: First visit |
| Saved details | Onboarding: Saved details (edit mode); Ask/answer: Saved details; My details: Saved details |
| Loading with live steps | Ask/answer: Loading with live steps |
| Answered | Ask/answer: Answered |
| No papers found | Ask/answer: No papers found (shared screen) |
| Referred to professional (pain, drug) | Ask/answer: same shared screen, via its standing professional line |
| Per-session question limit reached (10) | Ask/answer: Session limit reached (message, asking stops) |
| Daily limit reached (all visitors) | Ask/answer: Daily limit reached |
| Question over the 300-character cap | Ask/answer: Over 300 characters |
| Edge: edit details mid-session | Flow C; My details: Mid-answer (Edit disabled while running); Onboarding: Saved details (Cancel) |
| Edge: no relevant papers (no paper blocks, no personal section) | Ask/answer: No papers found |
| Edge: refresh during a question | Flow E |

## Copy

Phase 5 microcopy, keyed to the state names above. Keys match the flat deck `.design-foundations/build/liftature-copy-deck.md` (that file is the one the code pass copies from). `{x}` is a value the code fills in. Lead-ins carry the state in words: "Something went wrong:" (error), "Heads up:" (validation), "Note:" (notices and limits). `Might not fit you:` is a fourth, content lead-in (a label, not a state). Voice: calm, plain, precise; no emoji, no exclamation marks. Model-written answer text is out of scope.

**On every screen.** Tagline `tagline`: "Lifting, according to the literature." Footer notice, seven sentences in this order (`footer_*`): "Answers come from free-to-read (open-access) research, with a link to each paper. This is general information, not medical advice. For pain, injury, a medical condition, drugs or extreme dieting, see a health professional. Your question and details are sent to Claude, an AI model made by Anthropic, to write the answer. Your question, the search terms we add, and the answers are logged to improve the app. Your details are not stored with logged questions. Your details are saved in this browser, not in our database." When storage is blocked, the last sentence is replaced by `footer_saved_blocked`: "Your details are kept only until this page is reloaded or closed."

### Screen 1: Onboarding

| State | Copy |
|-------|------|
| First visit | `onb_intro`: "Lifting advice is full of baseless claims. Ask a question here and get an answer pulled from published research, with links to the studies so you can fact-check it yourself." `onb_heading_first`: "First, a few details about you". `onb_reason_first`: "Saved in this browser and sent to Claude, an AI model made by Anthropic, with each question." (when storage is blocked: `onb_reason_first_blocked`, "Sent to Claude, an AI model made by Anthropic, with each question.") Labels: Weight (kg), Height (cm), Age (years), Sex, Activity level, Lifting experience, Training goal, Diet goal. Help lines: weight "Between 30 and 250 kg."; height "Between 120 and 230 cm."; age "A whole number.". Button: "Continue". |
| Saved details (edit mode) | `onb_heading_edit`: "Edit your details". `onb_reason_edit`: "Changes apply from your next question. They are saved in this browser, not in our database." (blocked: `onb_reason_edit_blocked`, "Changes apply from your next question.") Fields pre-filled, same labels. Buttons: "Save changes" (primary), "Cancel" (quiet). |
| Validation | `warn_missing`: "Heads up: add your {missing} to continue." {missing} lists only what is empty, for example "weight and age". Other entries stay. |
| Storage blocked | `storage_blocked`: "Note: this browser is not letting Liftature save your details. You can still continue, but you will need to enter them again next time." Shown on the form in place of every "saved in this browser" sentence (see the blocked variants in the deck); Continue still works. |
| Loading storage | No visible text beyond brand mark and tagline. Hidden label for screen readers: "Loading". |

### Screen 2: Ask / answer

| State | Copy |
|-------|------|
| First visit (after onboarding) | Label `ask_label`: "Your question". Placeholder: "Ask anything about lifting". Button: "Ask". Note under the box (`ask_note`): "Questions and answers are logged to improve the app." Pills lead-in: "Try asking". Pills (light, rounded, slightly raised, wrapping): "How much protein do I need?", "Is creatine worth taking?", "How long should I rest between sets?". |
| Saved details (returning) | Same strings as First visit. No welcome-back line (nothing to say that helps). |
| Loading with live steps | Heading starts "Initialising..." then names the current step. Heading rule: "Initialising..." until the first step, then the current step's text plus "...". Lines: "Appending research terms to your query"; the search steps (`step_search` "Running a semantic search of the literature", `step_found` "Retrieved {n} candidate passages", `step_check` "Reranking passages with a cross-encoder", then the four plain steps; the code strings change in the code pass, see build notes); the counter "Reranked {n} of {total} passages" (`prog_checked`, heading only, no line); "Screening {n} papers" or "Screening 1 paper", then each "{title} ({year})"; "Synthesising findings across the papers" or "Extracting findings from the paper" (one paper); "Linking citations to their sources". Edit in My details shows "Available when the answer is ready." |
| Answered | "Short answer" label. Citation marks: accessible name "Source {n}". Evidence line: "Based on {n} papers: {types}" or "Based on 1 paper: {types}", or "Based on {n} of {total} papers checked: {types}" when the answer uses fewer papers than were checked, for example "Based on 3 papers: 2 meta-analyses · 1 randomised trial". Directly under it, the gloss line, one `gloss_*` sentence per technical label present, in the same order: "A meta-analysis pools the results of several papers." (`gloss_meta_analysis`); "A systematic review collects and judges all the papers it can find on one question." (`gloss_systematic_review`); "A review sums up what earlier papers found." (`gloss_review`); "A randomised trial puts people into groups by chance so the groups can be compared." (`gloss_randomised_trial`). "Study" is plain and has no gloss. Heading: "What this could mean for you". Lead-in under a suggestion: "Might not fit you: {reason}". Heading: "Sources" (no gloss under it; the labels are glossed under the evidence line). Closed row: "{n} {title} ({year}, {study type})". Opened row labels in order: "Who was studied", "What they did", "What they found", "Authors' conclusion", "Limits", then the link "Read the paper". |
| No papers found (shared screen) | No-match branch: `nopapers_nomatch`: "No papers in Liftature matched this question." then `nopapers_try`: "For training or food, try an example below." Medical branch: `nopapers_message`: "Liftature cannot give a paper-based answer to this question." then `nopapers_next`: "Questions about pain, injury, a medical condition, drugs or extreme dieting get no paper-based answer, however they are worded. For training or food, try an example below." Then the example pills. Standing line `nopapers_pro`, always shown: "For pain, injury, a medical condition, drugs or extreme dieting, see a health professional, such as a doctor or physiotherapist. Liftature gives general information only." |
| Session limit reached | `limit_session`: "Note: you have reached the limit of 10 questions for this session. A session lasts until you close or refresh the page. The limit keeps running costs down. Asking is paused here." Asking stops. The count is per browser session, so the wording says "session", defines it, and claims nothing the app does not enforce. It gives no next step and does not describe how to get around the limit. |
| Daily limit reached | `limit_daily`: "Note: Liftature has reached its limit of 100 questions for today, shared by all visitors. The limit keeps running costs down and resets each day. Please come back later." Asking stops. The clock time is left out until the database timezone is confirmed (build item). |
| Over 300 characters | `ask_cut_note`, shown when the box has cut the text: "Note: the part after 300 characters was not sent. The limit keeps questions short and running costs down. Shorten your question or split it, so all of it is sent." The always-visible `ask_note` still states the rule before anyone types. |
| Error | `error`: "Something went wrong: Liftature could not finish this answer. Please try again in a moment. Your question is still in the box. This attempt may have counted toward your limit." Nothing technical is shown. |

### Screen 3: My details menu

| State | Copy |
|-------|------|
| Closed | Trigger: "My details". |
| Open | Note: "Saved in this browser, not in our database." (storage blocked: `md_note_blocked`, "Your details are kept only until this page is reloaded or closed.") Summary rows (below). Buttons: "Edit", "Forget". |
| Saved details | Summary, one row per value: "Weight: {value} kg", "Height: {value} cm", "Age: {value}", "Sex: {value}", "Activity level: {value}", "Lifting experience: {value}", "Training goal: {value}", "Diet goal: {value}". |
| Details missing | N/A: not reachable, so no copy. (With no details the visitor is on Onboarding.) |
| Mid-answer | Edit is disabled, with the line "Available when the answer is ready." under it. Forget stays enabled. |
| Forget confirm | "Forget my details? This removes them from this browser. You will need to enter them again to get answers that fit you." (storage blocked: `md_confirm_blocked`, "Forget my details? This clears them from this page. You will need to enter them again to get answers that fit you.") Buttons: "Cancel" (returns to the open menu), "Forget". |

### Copy coverage (DW-5.1)

| Page-spec state | Entry above |
|-----------------|-------------|
| Onboarding: First visit | Screen 1, row 1 |
| Onboarding: Saved details (edit mode) | Screen 1, row 2 |
| Onboarding: Validation | Screen 1, row 3 |
| Onboarding: Storage blocked | Screen 1, row 4 |
| Onboarding: Loading storage | N/A: no visible message (brand mark and tagline only); hidden label `loading_hidden_label` ("Loading") for screen readers, Screen 1, row 5 |
| Ask/answer: First visit | Screen 2, row 1 |
| Ask/answer: Saved details | Screen 2, row 2 |
| Ask/answer: Loading with live steps | Screen 2, row 3 |
| Ask/answer: Answered | Screen 2, row 4 |
| Ask/answer: No papers found | Screen 2, row 5 |
| Ask/answer: Session limit reached | Screen 2, row 6 |
| Ask/answer: Daily limit reached | Screen 2, row 7 |
| Ask/answer: Over 300 characters | Screen 2, row 8 (`ask_cut_note`) |
| Ask/answer: Error | Screen 2, row 9 |
| My details: Closed, Open, Saved details, Mid-answer, Forget confirm | Screen 3, rows 1, 2, 3, 5, 6 |
| My details: Details missing | Screen 3, row 4: N/A, not reachable (the visitor is on Onboarding), so no copy |
| Flow E: refresh during a question | N/A: no new string. The page reloads to an empty ask screen; saved details reload and the session count starts again. No message is shown |
| Footer notice (every screen) | "On every screen" paragraph |

### Plain-language rules

Sentences of 20 words or fewer, the point first; everyday words, and a plain gloss beside any term the reader may not know; say what happened, then what to do, and never blame the reader; one word per thing (details, question, answer, paper, and "source" only for a numbered link to a paper; never "passages" or "citations"); buttons say what they do; state limits with their number and their reason; no hype, emoji, exclamation marks or "Oops".

## Open questions

1. The per-session limit resets on refresh. Keep (simple) or tie to something sturdier? Affects spend, not design.
2. Age has no upper limit. Add one?
3. Should the underweight-by-BMI rule (no weight-loss suggestions) be explained to the user when it hides advice?

Closed: referred-to-professional and no-papers-found share one screen; Edit has a Cancel; no onboarding flash while storage loads (neutral blank).

## Build notes for later

Build items from the Phase 5 copy. These are code changes, not copy changes. The list is identical to the one in `.design-foundations/build/liftature-copy-deck.md` (the checker compares them); the discovery file `.design-foundations/build/liftature-ui-phase-5-discovery.md` has the decisions behind it.

- BUILD ITEM: storage-blocked detection. `src/storage.py` returns "" both for a blocked browser and an empty store, so the app cannot tell them apart. The browser component must return a distinct flag (for example "blocked"). Then show `storage_blocked` and the `_blocked` variants (`onb_reason_first_blocked`, `onb_reason_edit_blocked`, `md_note_blocked`, `md_confirm_blocked`, `footer_saved_blocked`) in place of every "saved in this browser" sentence.
- BUILD ITEM: `src/app.py` says "Reading 1 papers" for one paper; use the singular `prog_reading_one` ("Screening 1 paper").
- BUILD ITEM: "Extracting findings from the paper" (`prog_claude_one`) is not implemented; add the one-paper branch.
- BUILD ITEM: show the footer on the loading, error, session-limit and daily-limit screens; today the error and limit screens call `st.stop()` before `footer()`.
- BUILD ITEM: logging is conditional on `LANGFUSE_PUBLIC_KEY` being set in the live app (`src/tracing.py` logs nothing without it). Verify in deployment; if it is not set, `footer_logged`, `footer_logged_2` and `ask_note` ("logged to improve the app") are false. Re-check that `footer_logged_2` still holds: `src/rag.py` logs the prompt without the reader's details and drops `for_you` from the logged output.
- BUILD ITEM: Forget confirm step (`md_confirm`, `md_confirm_cancel`, `md_confirm_forget`); Cancel returns to the open menu.
- BUILD ITEM: Cancel in edit mode (`btn_cancel`) returns to the Ask screen with details unchanged; the current app has no Cancel. Edit mode also needs "Save changes" (`btn_save`).
- BUILD ITEM: Edit is disabled while a question is running, with `md_edit_disabled` under it; enabled again when the answer finishes.
- BUILD ITEM: "Read the paper" must open the original in a new tab (`src_link`, "Read the paper").
- BUILD ITEM: evidence line wording "Based on N papers: ..." (`evidence_many`, `evidence_one`) replaces today's "Evidence: ..." prefix.
- BUILD ITEM: add the "Sources" heading (`sources_heading`) and the "Short answer" label (`lbl_short`); the code renders neither today.
- BUILD ITEM: zero-paper branch: when no papers are used, show the shared no-papers screen (`nopapers_message`, `nopapers_next`, `nopapers_pro`) with no evidence line, "for you" or Sources.
- BUILD ITEM: over-300 trigger. The box cuts silently today; detect that text was cut (for example the typed or pasted length reached 300) and show `ask_cut_note`.
- BUILD ITEM: age bounds. The age input has no bounds and `storage.parse()` silently drops age <= 0; add bounds or a copy line.
- BUILD ITEM: citation marks need the accessible name "Source N" (`cite_name`), not the bare digit.
- BUILD ITEM: the session limit must show `limit_session` and stop asking; today it only warns and the box stays active.
- BUILD ITEM: add the details summary in My details (`md_row_*`), the neutral blank while storage loads (hidden label `loading_hidden_label`), and the first source block open.
- BUILD ITEM: copy replacements: "Not sure what to ask? Try one:" loses its colon (`pills_label`); add the help lines (`help_*`) and the edit-mode heading (`onb_heading_edit`).
- BUILD ITEM: evidence gloss. Under the evidence line, show one gloss line (`gloss_*`) for each technical study label present in that answer, in the same order; "study" has no gloss.
- BUILD ITEM: `src/rag.py` `study_label` matches "randomi", so "non-randomised" titles are also labelled "randomised trial", which the gloss would explain wrongly. Tighten the match in the code pass (exclude "non-randomi" and "nonrandomi", or match a full phrase).
- BUILD ITEM: no-papers branches. Today the app cannot tell a zero-match search from a model refusal of a medical question. Return a flag so the screen can show `nopapers_nomatch` and `nopapers_try` (no match) or `nopapers_message` and `nopapers_next` (medical); until then show the medical-branch wording, which is true in both cases.
- BUILD ITEM: daily reset time. `claim_question` uses `current_date`, which follows the database session timezone. Confirm the DB timezone is UTC, or compare against `(now() AT TIME ZONE 'UTC')::date`, then restore "midnight UTC" in `limit_daily` (copy now says "resets each day").

Owner decisions (open):

- The session limit resets on refresh, so the copy says "session" and claims no strictness. Keep it, or make it sturdier? The copy also defines "session" as "until you close or refresh the page"; confirm you are happy to state that.
- Selectboxes pre-select the first option (Male, Bulk, Hypertrophy). These defaults shape personalised advice without the reader choosing them, so the recommendation is to start unset or on "Prefer not to say".
- The underweight rule silently hides "What this could mean for you". Add one neutral line when hidden?
- Age has no upper limit. Add one (see the age-bounds build item)?
- Corpus (`src/collect.py` EXCLUDE drops "older", "elderly", "patients"; a "who it's for" topic group exists): review against the unbiased-tool rule.
- `limit_daily` says "resets each day" until the database timezone is confirmed. Once it is, restore "midnight UTC"?

## Report a problem (owner request, built)

A round bug button is fixed at the bottom right of every page once the visitor has details. It opens a form: kind of problem (a dropdown of seven), what happened, an optional email for a reply, and, when a question has been asked, a tick box to include the last question and answer. The box is ticked by default for answer, paper, error and slowness problems and shows the question and answer read-only, so the visitor sees exactly what is sent. Weight, height and other details are never included. Reports are saved in the `feedback` table in Neon and read with `python src/feedback.py`. A visitor can send five reports per session. Copy: the `report_*` rows of the copy deck.

Owner review of the popovers: My details and Report a problem share one format (serif title, one-line quiet note, then content). My details lists each value as a label-and-value row with hairlines. Neither panel scrolls. After Send report the form is replaced by a confirmation (a tick, "Report sent", a one-line note and a "Send another report" button), so the result is always in view; a problem with the form shows above the Send button.
