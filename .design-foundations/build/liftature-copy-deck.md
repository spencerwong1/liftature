# Liftature copy deck

Flat list of every interface string (135 strings), for the code pass. Source of truth for wording; JOURNEY.md `## Copy` shows the same strings by page-spec state. Curly braces are values the code fills in. Plain-language rules are at the end.

Lead-ins (DESIGN.md colour rule): `Something went wrong:` for errors, `Heads up:` for validation warnings, `Note:` for limits and notices. One content label sits beside them: `Might not fit you:` opens the fit caveat under a suggestion (a label, not a state, so it takes no state colour). The lead-in is part of the string. No emoji, no exclamation marks.

## Global

| key | text |
|-----|------|
| page_title | Liftature |
| tagline | Lifting, according to the literature. |
| footer_sources | Answers come from free-to-read (open-access) research, with a link to each paper. |
| footer_medical | This is general information, not medical advice. |
| footer_medical_2 | For pain, injury, a medical condition, drugs or extreme dieting, see a health professional. |
| footer_sent | Your question and details are sent to Claude, an AI model made by Anthropic, to write the answer. |
| footer_logged | Your question, the search terms we add, and the answers are logged to improve the app. |
| footer_logged_2 | Your details are not stored with logged questions. |
| footer_saved | Your details are saved in this browser, not in our database. |
| footer_saved_blocked | Your details are kept only until this page is reloaded or closed. |
| loading_hidden_label | Loading |

The footer is the seven `footer_*` strings joined with single spaces, in that order. When storage is blocked, `footer_saved_blocked` replaces `footer_saved`; the other six are unchanged.

## Onboarding

| key | text |
|-----|------|
| onb_intro | Liftature answers lifting questions from published research and links its claims to the papers behind them. |
| onb_heading_first | A few details about you |
| onb_heading_edit | Edit your details |
| onb_reason_first | Saved in this browser and sent to Claude, an AI model made by Anthropic, with each question. |
| onb_reason_first_blocked | Sent to Claude, an AI model made by Anthropic, with each question. |
| onb_reason_edit | Changes apply from your next question. They are saved in this browser, not in our database. |
| onb_reason_edit_blocked | Changes apply from your next question. |
| field_weight | Weight (kg) |
| field_height | Height (cm) |
| field_age | Age (years) |
| field_sex | Sex |
| field_activity | Activity level |
| field_experience | Lifting experience |
| field_training | Training goal |
| field_diet | Diet goal |
| help_weight | Between 30 and 250 kg. |
| help_height | Between 120 and 230 cm. |
| help_age | A whole number. |
| btn_continue | Continue |
| btn_save | Save changes |
| btn_cancel | Cancel |
| warn_missing | Heads up: add your {missing} to continue. |
| warn_missing_join | weight, height and age (drop any that are filled in; join with commas and "and") |
| storage_blocked | Note: this browser is not letting Liftature save your details. You can still continue, but you will need to enter them again next time. |

Storage blocked: the `_blocked` variants replace the "saved in this browser" strings (`onb_reason_first`, `onb_reason_edit`, `md_note`, `footer_saved`, and `md_confirm`) and `storage_blocked` is shown on the form. No string shown while storage is blocked says "saved in this browser". The detection gap that blocks these variants is in the build-item list at the end of this file.

Option labels (Male, Female, Prefer not to say, the four activity levels, the three experience levels, Hypertrophy, Strength, General fitness, Bulk, Cut, Maintain) stay exactly as in `src/reader.py`; they are stored and sent to Claude, so they are not reworded.

## Ask

| key | text |
|-----|------|
| ask_label | Your question |
| ask_placeholder | Ask anything about lifting |
| ask_btn | Ask |
| ask_note | Questions and answers are logged to improve the app. |
| ask_cut_note | Note: the part after 300 characters was not sent. The limit keeps questions short and running costs down. Shorten your question or split it, so all of it is sent. |
| pills_label | Try asking |
| example_1 | How much protein do I need? |
| example_2 | Is creatine worth taking? |
| example_3 | How long should I rest between sets? |

## Progress

| key | text |
|-----|------|
| prog_title | Initialising... |
| prog_translate | Appending research terms to your query |
| prog_reading_many | Screening {n} papers |
| prog_reading_one | Screening 1 paper |
| prog_claude_many | Synthesising findings across the papers |
| prog_claude_one | Extracting findings from the paper |
| prog_cite | Linking citations to their sources |
| prog_paper_line | {title} ({year}) |
| prog_checked | Reranked {n} of {total} passages |
| step_search | Running a semantic search of the literature |
| step_found | Retrieved {n} candidate passages |
| step_check | Reranking passages with a cross-encoder |
| step_papers | Selecting the most relevant papers |
| step_summary | Retrieving abstracts |
| step_write | Drafting the short answer |
| step_note | Extracting findings from: {title} |

The `step_*` rows and `prog_checked` are the new wording for the progress strings that `src/rag.py` produces. `prog_checked` is a counter: it updates the heading only and adds no line.

The code strings that still use the old jargon words, in `src/rag.py` and `src/app.py`, are listed in the build-item list at the end of this file.

**Heading rule (one rule):** the heading reads `prog_title` ("Initialising...") until the first step is reported; from then on it is the current step's text followed by "..." (as `src/app.py` `step()` does). So `prog_title` is only the opening state, not a step name.

## Report a problem

| key | text |
|-----|------|
| home_intro | Got a lifting question? Ask it here and get an answer pulled from published research, with links to the studies so you can check it for yourself. |
| about_button | About me |
| report_button | Report a problem |
| report_title | Report a problem |
| report_intro | Tell us what went wrong or what you expected. Reports are saved for the developer to read. Your weight, height and other details are never included. |
| report_kind_label | What kind of problem is it? |
| report_kind_placeholder | Choose one |
| report_kind_1 | Wrong or confusing answer |
| report_kind_2 | Unexpected or missing papers |
| report_kind_3 | Something broke or showed an error |
| report_kind_4 | Slow or stuck |
| report_kind_5 | Looks wrong on my screen |
| report_kind_6 | Idea or suggestion |
| report_kind_7 | Something else |
| report_message_label | What happened? |
| report_message_placeholder | What you did, what you expected and what you got. |
| report_attach | Include my last question and the answer |
| report_sent_preview | See what will be sent |
| report_question_label | Your question |
| report_answer_label | The answer |
| report_error_note | This question ended in an error, which is also sent. |
| report_contact_label | Email, only if you want a reply (optional) |
| report_contact_placeholder | you@example.com |
| report_send | Send report |
| report_sent | Sent: thank you. Your report was saved and will be read. |
| report_not_sent | Not sent: something went wrong while saving it. Try again in a moment. |
| report_note_kind | Note: choose what kind of problem it is. |
| report_note_more | Note: tell us a little more about what happened. |
| report_note_email | Note: that email address does not look right. Fix it, or clear it to send without one. |
| report_note_cap | Note: you have sent the most reports allowed in one session. Thank you. |

The button is a round icon fixed at the bottom right; its text is read aloud, not shown. The first three kinds, and Slow or stuck, attach the last question and answer by default.

## Answer

| key | text |
|-----|------|
| lbl_short | Short answer |
| cite_name | Source {n} |
| evidence_many | Based on {n} papers: {types} |
| evidence_one | Based on 1 paper: {types} |
| evidence_of_checked | Based on {n} of {total} papers checked: {types} (used when the answer uses fewer papers than were checked) |
| for_you_heading | What this could mean for you |
| may_not_fit | Might not fit you: {reason} |
| sources_heading | Sources |
| gloss_meta_analysis | A meta-analysis pools the results of several papers. |
| gloss_systematic_review | A systematic review collects and judges all the papers it can find on one question. |
| gloss_review | A review sums up what earlier papers found. |
| gloss_randomised_trial | A randomised trial puts people into groups by chance so the groups can be compared. |
| src_label | {n} {title} ({year}, {study type}) |
| src_who | Who was studied |
| src_did | What they did |
| src_found | What they found |
| src_conclusion | Authors' conclusion |
| src_limits | Limits |
| src_link | Read the paper |

`src_label` shows the number, title, year and study type on the closed row. `{types}` is the code-counted list, joined with " · " as `src/rag.py` `evidence_line` does, for example "2 meta-analyses · 1 randomised trial". Labels the code can produce: meta-analysis, systematic review, review, randomised trial, study (plural: meta-analyses, systematic reviews, reviews, randomised trials, studies). **Gloss at first use:** the evidence line is where a label first appears, so a gloss line sits directly under it: one `gloss_*` row for each technical label present in that answer (meta-analysis, systematic review, review, randomised trial), in the order the labels appear, in caption text. "Study" is plain and has no gloss. The Sources heading carries no gloss of its own, because every label shown in the Sources rows is already glossed under the evidence line. The evidence line and its gloss are shown only when at least one paper was used.

## No papers and notices

| key | text |
|-----|------|
| nopapers_message | Liftature cannot give a paper-based answer to this question. |
| nopapers_nomatch | No papers in Liftature matched this question. |
| nopapers_try | For training or food, try an example below. |
| nopapers_next | Questions about pain, injury, a medical condition, drugs or extreme dieting get no paper-based answer, however they are worded. For training or food, try an example below. |
| nopapers_pro | For pain, injury, a medical condition, drugs or extreme dieting, see a health professional, such as a doctor or physiotherapist. Liftature gives general information only. |
| limit_session | Note: you have reached the limit of {max} questions for this session. A session lasts until you close or refresh the page. The limit keeps running costs down. Asking is paused here. |
| limit_daily | Note: Liftature has reached its limit of {limit} questions for today, shared by all visitors. The limit keeps running costs down and resets each day. Please come back later. |
| error | Something went wrong: Liftature could not finish this answer. Please try again in a moment. Your question is still in the box. This attempt may have counted toward your limit. |

The no-papers screen has two branches and one shared screen spec. **No-match branch** (the search found no paper for an ordinary training or food question): `nopapers_nomatch` leads, then `nopapers_try`, then the example pills. **Medical branch** (a pain, injury, medical, drug or extreme-dieting question, which the app refuses however it is worded, even where papers may match): `nopapers_message` leads, then `nopapers_next`, then the pills. `nopapers_nomatch` is true only when nothing matched, so it never appears on the medical branch; `nopapers_message` and `nopapers_next` claim only what is true there (and `nopapers_next` is still true if shown on either branch). `nopapers_pro` is always shown on that screen, last, on both branches. Telling the branches apart is a build item. `limit_session` says only what the app enforces: the count is kept per browser session (a refresh resets it), so the copy says "session", never "per visit" or "per person". It leads with the state, then the number, reason and next step. It defines "session" in plain words where it first appears and then states that asking is paused. It gives no next step: the only way past the limit is the refresh workaround, which the copy must not describe or hint at (JOURNEY Screen 2). `limit_daily` says "resets each day" and gives no clock time until the build item on the database timezone is resolved.

`ask_cut_note` is shown at the moment the box has cut text at 300 characters (number, reason, next step). `ask_note` still states the rule before anyone types.

## My details

| key | text |
|-----|------|
| md_trigger | My details |
| md_note | Saved in this browser, not in our database. |
| md_note_blocked | Your details are kept only until this page is reloaded or closed. |
| md_row_weight | Weight: {value} kg |
| md_row_height | Height: {value} cm |
| md_row_age | Age: {value} |
| md_row_sex | Sex: {value} |
| md_row_activity | Activity level: {value} |
| md_row_experience | Lifting experience: {value} |
| md_row_training | Training goal: {value} |
| md_row_diet | Diet goal: {value} |
| md_edit | Edit |
| md_edit_disabled | Available when the answer is ready. |
| md_forget | Forget |
| md_confirm | Forget my details? This removes them from this browser. You will need to enter them again to get answers that fit you. |
| md_confirm_blocked | Forget my details? This clears them from this page. You will need to enter them again to get answers that fit you. |
| md_confirm_cancel | Cancel |
| md_confirm_forget | Forget |

## Build items the copy depends on (code pass, not copy changes)

This list is identical to the one in JOURNEY.md `## Build notes for later`; the checker compares the two.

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

## Plain-language rules (used to write and to check this deck)

1. One idea per sentence; 20 words or fewer. Front-load the point (Redish).
2. Everyday words. A technical term stays only where the reader needs it, and gets a plain gloss where it first appears (meta-analysis, randomised trial, bulk, cut, open-access).
3. Say what happened, then what to do. Never blame the reader (Yifrah).
4. Same word for the same thing: "details" (never profile), "question", "paper" for a study ("studies" only inside the label "study"), "source" only for a numbered link to a paper, "answer". Never "passages" or "citations" in what the reader sees: say "extracts from the papers" and "source numbers".
5. Buttons say what they do: Ask, Continue, Save changes, Cancel, Edit, Forget.
6. Voice is calm, credible, precise: no hype, no emoji, no exclamation marks, no "Oops", no "Sorry".
7. Limits are stated with their number and their reason; nothing is hidden or rushed.
8. Colour is never the only cue: lead-ins carry the state in words.
