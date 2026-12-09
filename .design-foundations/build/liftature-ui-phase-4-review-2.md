# Phase 4 review 2 (saved by the orchestrator from the reviewer's hand-back)

Verdict: FAIL. Detector N/A (spec-only). Pixel evidence: none; structure-level review.

Previous findings: tooltip aliases resolved; input focus resolved (LF-17, 16.16 / 15.44); token duplication resolved (gen_tokens.py --verify passes, manual); chevron hover partly resolved (LF-18), at rest still "inherited".

## Blockers
- F1 Critical (interaction / security): the citation script is specified as st.html(SCRIPT, unsafe_allow_javascript=True) with SCRIPT = citation-script.js.draft, which is bare JS with no <script> tag. In Streamlit 1.68 st.html sanitises with DOMPurify then innerHTML and only re-creates <script> elements to execute them, so bare JS would print as visible text on every answer page. check4.py compares the draft to the DESIGN.md quote and cannot catch this. Fix: wrap in <script>...</script>; add a check that SCRIPT begins with <script> and that rendered text never contains "__lfCite".
- F2 Major (DW-4.1 literal wording): --surface-hover, --surface-active, --placeholder are "derived" and --chevron at rest is "inherited"; none is a theme option or marked CSS-only; rendered values differ from locked tokens. check4 accepts "derived"/"inherited" as markers, weaker than the requirement. Fix: realise them as CSS-only LF rules reading the tokens (or a documented theme option), and tighten check4 so only an option or CSS-only resolves an alias.

## Minor
- F3: hook table lacks the `inert` attribute on stExpanderDetails (the script's closed-state signal); add it, ranked least stable.
- F4: citation marks `<a href="#source-N">N</a>` have only the digit as accessible name; add visually hidden "Source N" text or aria-label.
- F5: gen_tokens.py --verify is manual and not wired into the code pass; check4 does not test script delivery; the installed .streamlit/config.toml copy is not checked.
- F6: placeholder ratio stated 6.06 / 7.71, recomputed 6.03 / 7.72.
- F7: JOURNEY.md line 3 says "DESIGN.md (not yet written)", stale.
- Note: the no-light-dark() fallback turns the accent into ink-tinted text; documented, legible (10.43 / 11.30).

## Other results
DW-4.2 PASS, DW-4.3 PASS (19 LF rows), DW-4.4 PASS, DW-4.5 PASS (structure level), DW-4.6 PASS (statement). Script security read: no XSS or data-access issue.
