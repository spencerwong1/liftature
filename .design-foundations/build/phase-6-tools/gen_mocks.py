#!/usr/bin/env python3
"""Phase 6 mock generator. Writes mocks/final-*.html from one shared stylesheet.

Sources of truth (read at run time, nothing retyped):
  - DESIGN.md locked token block  -> the only place hex appears in a mock
  - liftature-extra.css.draft     -> the LF rules, verbatim, minus its own LF-0 hex block (aliased to the tokens)
Everything the mocks add beyond that is the "Streamlit stand-in" (what Streamlit draws by itself) plus content.
Run:  python3 gen_mocks.py   (from anywhere; paths are relative to the project root two levels up)
"""
import html, re, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[3]
DESIGN = (ROOT / "DESIGN.md").read_text()
LF = (ROOT / ".design-foundations/build/liftature-extra.css.draft").read_text()
OUT = ROOT / "mocks"

# ---- tokens: the locked block, verbatim ------------------------------------------------------------------
m = re.search(r"### Locked base token block.*?```css\n(.*?)```", DESIGN, re.S)
TOKENS = m.group(1).strip()

# ---- LF rules: drop LF-0 (hex pairs) and LF-0b (fallback); alias the --lf-* colours to the DESIGN.md tokens --
LF = re.sub(r"/\* tokens-begin \*/.*?/\* tokens-end \*/", "", LF, flags=re.S)
LF = re.sub(r"/\* LF-0b:.*?\n\}\n", "\n", LF, flags=re.S)
ALIAS = """:root { --lf-accent: var(--accent); --lf-accent-hover: var(--accent-hover); --lf-on-accent: var(--on-accent);
  --lf-wash: var(--accent-bg-subtle); }"""
assert not re.search(r"#[0-9a-fA-F]{3,8}\b", re.sub(r"/\*.*?\*/", "", LF, flags=re.S)), "hex left in LF"

# ---- Streamlit stand-in: what Streamlit itself draws (theme options + its own defaults) -----------------------
STAND_IN = """
/* ===== Streamlit stand-in (not ours): theme options and Streamlit's default widget styling ===== */
html { font-size: 18px; color-scheme: light; }                 /* theme.baseFontSize = 18 */
html[data-theme="dark"] { color-scheme: dark; }
* { box-sizing: border-box; }
body { margin: 0; background: var(--background); color: var(--text); font: 400 1rem/1.6 var(--lf-font-sans);
  -webkit-font-smoothing: antialiased; }
h1, h2, h3 { font-family: var(--lf-font-serif); font-weight: 700; margin: 0; }          /* theme.headingFont, headingFontWeights */
h2 { font-size: 24px; line-height: 1.2; text-wrap: balance; }
a { color: var(--accent); text-decoration: underline; text-underline-offset: .15em; }   /* linkColor, linkUnderline */
p { margin: 0; }
.lf-top { position: fixed; inset: 0 0 auto 0; height: 3.75rem; background: var(--background); z-index: 20;
  display: flex; align-items: center; justify-content: flex-end; padding: 0 1rem; color: var(--lf-quiet); }
.lf-top svg { width: 24px; height: 24px; fill: currentColor; }                         /* settings menu: Streamlit chrome */
[data-testid="stMain"] { display: block; }
.lf-col { max-width: 736px; margin: 0 auto; padding: calc(3.75rem + 1.5rem) 1rem 4rem; }  /* paddingTop 1.5rem + header */
.lf-head { display: flex; justify-content: space-between; align-items: flex-start; gap: 1rem; }
.lf-gap-s { height: 8px; } .lf-gap-m { height: 16px; } .lf-gap-l { height: 24px; } .lf-gap-xl { height: 32px; } .lf-gap-xxl { height: 48px; }
[data-testid="stCaptionContainer"] [data-testid="stMarkdownContainer"] { opacity: .6; }   /* Streamlit dims captions; LF-4 undoes it */
[data-testid="stCaptionContainer"] { font-size: .875rem; }
[data-testid="stMarkdownContainer"] p { margin: 0 0 .5rem; }

/* buttons: theme primaryColor, buttonRadius, showWidgetBorder */
.lf-btn { font: inherit; font-size: 1rem; line-height: 1.6; min-height: 2.5rem; padding: .25rem .75rem; border-radius: 6px;
  border: 1px solid transparent; background: transparent; color: var(--text); cursor: pointer; white-space: nowrap; }
.lf-btn[data-testid="stBaseButton-primary"], .lf-btn[data-testid="stBaseButton-primaryFormSubmit"] { background: var(--accent); border-color: var(--accent); }   /* label colour: LF-8 */
.lf-btn[data-testid="stBaseButton-secondary"] { border-color: var(--control-border); background: var(--background); }
.lf-btn[data-testid="stBaseButton-secondary"]:hover { border-color: var(--accent); color: var(--accent); }
.lf-btn[data-testid="stBaseButton-tertiary"]:hover, .lf-btn[data-testid="stPopoverButton"]:hover { color: var(--accent); }
.lf-btn:disabled { color: var(--text-secondary); border-color: var(--control-border); background: transparent; opacity: .5; cursor: not-allowed; }
.lf-btn[data-testid="stPopoverButton"] { display: inline-flex; align-items: center; gap: .25rem; padding: .25rem .5rem .25rem .75rem; }
.lf-btn svg, .lf-select svg { width: 20px; height: 20px; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }

/* inputs: secondaryBackgroundColor fill, borderColor edge, baseRadius, 0.875rem text, 2.5rem tall */
.lf-wlabel { display: block; font-size: .875rem; line-height: 1.6; color: var(--widget-label); margin: 0 0 4px; }
.lf-field { display: flex; align-items: center; height: 2.5rem; background: var(--surface); border: 1px solid var(--control-border);
  border-radius: 6px; color: var(--text); font-size: .875rem; }
.lf-field:focus-within { border-color: var(--accent); }
.lf-field.lf-invalid { border-color: var(--error); }                       /* redTextColor via the mapping table (M:--error) */
.lf-fieldmsg { display: flex; align-items: center; gap: 4px; margin: 4px 0 0; font-size: .875rem; line-height: 1.5; color: var(--error); font-weight: 600; }
.lf-fieldmsg svg { width: 16px; height: 16px; flex: none; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }
.lf-field input { flex: 1; min-width: 0; height: 100%; border: 0; background: transparent; color: inherit; font: inherit; padding: 0 .75rem; outline: 0; }
.lf-field.lf-disabled { background: transparent; color: var(--text-secondary); opacity: .5; }
.lf-step { display: flex; height: 100%; color: var(--lf-quiet); }
.lf-step button { width: 2rem; border: 0; border-left: 1px solid var(--lf-hair); background: transparent; color: inherit; font: inherit; font-size: 1rem; cursor: pointer; }
.lf-select { justify-content: space-between; padding: 0 .5rem 0 .75rem; }
.lf-select span.lf-val { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.lf-ask { display: flex; gap: .75rem; align-items: flex-end; }
.lf-ask .lf-qwrap { flex: 1; min-width: 0; }
.lf-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 1rem 1.5rem; align-items: start; }
.lf-grid .lf-cap { margin-top: 4px; }
.lf-grid .lf-span { grid-column: 1 / -1; margin-top: -8px; }                 /* helper for the last row sits under both columns */

/* pills: Streamlit st.pills, not restyled */
.lf-pills { display: flex; flex-wrap: wrap; gap: .5rem; }
.lf-pill { font: inherit; font-size: .875rem; line-height: 1.6; padding: .25rem .75rem; border-radius: 999px; border: 1px solid var(--control-border);
  background: transparent; color: var(--text); cursor: pointer; }
.lf-pill:hover { border-color: var(--accent); color: var(--accent); }
.lf-pill:focus-visible { outline: 2px solid currentColor; outline-offset: 2px; }

/* expander: details base (LF-5 flattens it) */
[data-testid="stExpander"] details { border: 1px solid var(--lf-hair); border-radius: 6px; }
[data-testid="stExpander"] summary { display: flex; align-items: flex-start; gap: .5rem; padding: .75rem 1rem; cursor: pointer; list-style: none;
  font-size: .875rem; line-height: 1.6; position: relative; }
[data-testid="stExpander"] summary::-webkit-details-marker { display: none; }
[data-testid="stExpander"] [data-testid="stIconMaterial"] { display: inline-flex; flex: none; height: 1.6em; align-items: center; }
[data-testid="stIconMaterial"] svg { width: 20px; height: 20px; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }
[data-testid="stExpander"] details:not([open]) .lf-i-down, [data-testid="stExpander"] details[open] .lf-i-right { display: none; }  /* icons swap, no rotation */
.lf-rowlabel { min-width: 0; overflow-wrap: anywhere; }
.lf-rowlabel .lf-num { color: var(--accent); font-weight: 700; margin-right: .35em; }
.lf-rowlabel .lf-meta { color: var(--text-secondary); }

/* popover: theme backgroundColor, textColor; Streamlit's own light shadow */
.lf-popwrap { position: relative; flex: none; }
[data-testid="stPopoverBody"] { position: absolute; right: 0; top: calc(100% + 4px); width: 24rem; max-width: calc(100vw - 2rem); z-index: 15;
  background: var(--popover-bg); color: var(--popover-text); border: 1px solid var(--control-border); border-radius: 6px; padding: 1rem; }
html[data-theme="light"] [data-testid="stPopoverBody"] { box-shadow: 0 4px 16px color-mix(in srgb, currentColor 14%, transparent); }
.lf-popbtns { display: flex; gap: .5rem; margin-top: 1rem; align-items: center; }
.lf-red { color: var(--error); }
.lf-confirm { margin-top: 1rem; padding-top: 1rem; border-top: 1px solid var(--lf-hair); }
.lf-rows { margin: .5rem 0 0; padding: 0; list-style: none; font-size: .875rem; line-height: 1.5; color: var(--lf-quiet); }

/* progress box: st.status(expanded=True) is a stExpander (LF-5 flattens it) with a status icon in place of the chevron */
.lf-status summary { align-items: center; font-weight: 600; font-size: 1rem; }
.lf-status [data-testid="stStatusIcon"] { display: inline-flex; flex: none; width: 20px; height: 20px; align-items: center; justify-content: center; }
.lf-spinner { width: 18px; height: 18px; border-radius: 50%; border: 2px solid color-mix(in srgb, currentColor 22%, transparent); border-top-color: var(--accent); animation: lf-spin 900ms linear infinite; }
@keyframes lf-spin { to { transform: rotate(360deg); } }
.lf-steps { list-style: none; margin: 0; padding: 0; }
.lf-steps li { font-size: 1rem; line-height: 1.6; margin: 0 0 .5rem; max-width: var(--lf-measure); }
.lf-steps li > [data-testid="stCaptionContainer"] { margin-top: 0; }

/* status colours: redTextColor, blueTextColor, yellowTextColor for the lead-in word only */
.lf-lead { font-weight: 700; }
.lf-lead.lf-info { color: var(--info); } .lf-lead.lf-err { color: var(--error); } .lf-lead.lf-warn { color: var(--warning); }

"""
ADDITIONS = """
/* ===== Mock-only additions to LF (proposed amendments, see discovery file) ===== */
/* (the four Phase 6 LF-2 / LF-10 fixes now live in liftature-extra.css.draft and arrive through the LF block) */
.lf-notice { max-width: var(--lf-measure); }
.lf-lbl-widget { margin: 0 0 8px; }
.lf-sourcelist { margin: 0; }
.lf-foryou-item { max-width: var(--lf-measure); }
.lf-foryou-item + .lf-foryou-item { margin-top: 24px; }
.lf-foryou-item .lf-fit { margin-top: 4px; }
.lf-fit b { font-weight: 600; color: var(--text-secondary); }
.lf-footer { margin-top: 48px; padding-top: 16px; border-top: 1px solid var(--lf-hair); }
.lf-readlink { margin-top: 16px; font-size: 1rem; }
.lf-prose { max-width: var(--lf-measure); text-wrap: pretty; }
.lf-nopapers-pro { margin-top: 32px; padding-top: 16px; border-top: 1px solid var(--lf-hair); }
.mock-toggle { position: fixed; left: 8px; bottom: 8px; z-index: 30; font: inherit; font-size: 14px; padding: 2px 10px; border-radius: 999px;
  border: 1px solid var(--control-border); background: var(--background); color: var(--text); cursor: pointer; }
html[data-shot] .mock-toggle { display: none; }
"""

SCRIPT = """<script>
(function () {
  var d = document.documentElement, h = location.hash;
  d.dataset.theme = /dark/.test(h) ? 'dark' : /light/.test(h) ? 'light' : (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
  if (/shot/.test(h)) d.dataset.shot = '';
  document.querySelector('.mock-toggle').addEventListener('click', function () { d.dataset.theme = d.dataset.theme === 'dark' ? 'light' : 'dark'; });
  document.addEventListener('click', function (e) {          /* the approved citation script, simplified: open the cited source */
    var a = e.target.closest && e.target.closest('a[href^="#source-"]'); if (!a) return;
    var box = document.getElementById(a.getAttribute('href').slice(1)); box = box && box.closest('[class*="st-key-source-"]');
    var det = box && box.querySelector('details'); if (det) det.open = true;
  });
})();
</script>"""

# ---- small helpers ---------------------------------------------------------------------------------------------
E = html.escape
def cap(text, extra="", mapid="C3 caption"):
    return f'<div data-testid="stCaptionContainer" class="{extra}" data-map="{mapid}"><div data-testid="stMarkdownContainer"><p>{text}</p></div></div>'
def md(text, extra=""):
    return f'<div data-testid="stMarkdownContainer" class="{extra}"><p>{text}</p></div>'
def icon(name):
    p = {"right": '<path d="M9 6l6 6-6 6"/>', "down": '<path d="M6 9l6 6 6-6"/>'}[name]
    return f'<svg viewBox="0 0 24 24" aria-hidden="true">{p}</svg>'

WORDMARK = ('<h1 class="lf-wordmark" data-map="C1 wordmark"><svg viewBox="0 0 48 24" width="48" height="24" role="img" aria-label="" aria-hidden="true">'
  '<rect class="lf-bar" x="0" y="10.5" width="48" height="3" rx="1.5"/>'
  '<rect class="lf-plate" x="2" y="1" width="5" height="22" rx="1"/><rect class="lf-plate" x="9" y="5" width="3.5" height="14" rx="1"/>'
  '<rect class="lf-plate" x="35.5" y="5" width="3.5" height="14" rx="1"/><rect class="lf-plate" x="41" y="1" width="5" height="22" rx="1"/></svg>'
  '<span>Liftature</span></h1>')
TAGLINE = "Lifting, according to the literature."
FOOTER = " ".join([
 "Answers come from free-to-read (open-access) research, with a link to each paper.",
 "This is general information, not medical advice.",
 "For pain, injury, a medical condition, drugs or extreme dieting, see a health professional.",
 "Your question and details are sent to Claude, an AI model made by Anthropic, to write the answer.",
 "Your question, the search terms we add, and the answers are logged to improve the app.",
 "Your details are not stored with logged questions.",
 "Your details are saved in this browser, not in our database."])

DETAILS = [("Weight", "82 kg"), ("Height", "178 cm"), ("Age", "29"), ("Sex", "Male"), ("Activity level", "Moderately active"),
           ("Lifting experience", "1 year or more"), ("Training goal", "Muscle size"), ("Diet goal", "Maintain")]

def popover(state, edit_disabled=False):
    """state: None (closed), 'open', 'confirm'. Trigger is the tertiary popover button; body follows Phase 4 component 9."""
    expanded = "true" if state else "false"
    trig = (f'<button type="button" class="lf-btn" data-testid="stPopoverButton" aria-expanded="{expanded}" data-map="C9 My details popover">'
            f'My details {icon("down")}</button>')
    if not state:
        return f'<div class="lf-popwrap">{trig}</div>'
    rows = "".join(f"<li>{E(k)}: {E(v)}</li>" for k, v in DETAILS)
    body = cap("Saved in this browser, not in our database.", mapid="C9 My details popover (note)") + f'<ul class="lf-rows" data-map="C9 My details popover (saved values)">{rows}</ul>'
    if state == "open":
        dis = " disabled" if edit_disabled else ""
        why = cap("Available when the answer is ready.", mapid="C3 caption (Edit disabled reason)") if edit_disabled else ""
        body += (f'<div class="lf-popbtns"><button type="button" class="lf-btn" data-testid="stBaseButton-secondary"{dis} data-map="C12 secondary button">Edit</button>'
                 '<button type="button" class="lf-btn" data-testid="stBaseButton-tertiary" data-map="C12 quiet button">Forget</button></div>' + why)
    else:
        body += ('<div class="lf-confirm" role="group" aria-label="Forget my details" data-map="C9 My details popover (Forget confirm)">'
                 + md("Forget my details? This removes them from this browser. You will need to enter them again to get answers that fit you.")
                 + '<div class="lf-popbtns"><button type="button" class="lf-btn" data-testid="stBaseButton-tertiary" data-map="C12 quiet button">Cancel</button>'
                   '<button type="button" class="lf-btn" data-testid="stBaseButton-secondary" data-map="C12 secondary button (label in --error)"><span class="lf-red">Forget</span></button></div></div>')
    return f'<div class="lf-popwrap">{trig}<div data-testid="stPopoverBody" role="dialog" aria-label="My details">{body}</div></div>'

def header(pop=None, show_details=True, edit_disabled=False):
    right = popover(pop, edit_disabled) if show_details else ""
    return f'<div class="lf-head" data-map="Streamlit st.columns (header row)"><div>{WORDMARK}<div class="lf-gap-s"></div>{cap(TAGLINE, mapid="C3 caption (tagline)")}</div>{right}</div>'

def question(value="", disabled=False, cut=False, ask_only=False):
    ph = "" if value else ' placeholder="Ask anything about lifting"'
    dis = " disabled" if disabled else ""
    bdis = " disabled" if (disabled or ask_only) else ""
    return ('<div class="lf-ask st-key-question-row" data-map="Streamlit st.form with st.columns">'
            '<div class="lf-qwrap st-key-question"><label class="lf-wlabel" for="q" data-map="C10 form input (label)">Your question</label>'
            f'<div class="lf-field {"lf-disabled" if disabled else ""}" data-testid="stTextInputRootElement" data-map="C10 form input"><input id="q" type="text" maxlength="300" value="{E(value)}"{ph}{dis}></div></div>'
            f'<button type="button" class="lf-btn" data-testid="stBaseButton-primaryFormSubmit"{bdis} data-map="C11 primary button">Ask</button></div>'
            + '<div class="lf-gap-s"></div>'
            + cap("Up to 300 characters. Longer text is cut. Questions and answers are logged to improve the app.", mapid="C3 caption (ask note)"))

def pills(label_first=True):
    items = ["How much protein should I eat?", "How long should I rest between sets?", "How much creatine should I take?"]
    return ('<div class="lf-gap-xl"></div><div role="group" aria-labelledby="pl" data-map="C7 example pill">'
            f'<label id="pl" class="lf-wlabel lf-lbl-widget">Not sure what to ask? Try one.</label><div class="lf-pills" data-testid="stButtonGroup">'
            + "".join(f'<button type="button" class="lf-pill">{E(t)}</button>' for t in items) + '</div></div>')

def footer():
    return f'<div class="lf-footer">{cap(E(FOOTER), mapid="C3 caption (footer notice)")}</div>'

def mark(n):
    return f'<sup data-map="C4 citation mark"><a href="#source-{n}"><span class="lf-sr">Source </span>{n}</a></sup>'

def source(n, title, year, kind, body=None, open_=False):
    chev = f'<span data-testid="stIconMaterial" aria-hidden="true"><span class="lf-i-right">{icon("right")}</span><span class="lf-i-down">{icon("down")}</span></span>'
    summ = (f'<summary>{chev}<span class="lf-rowlabel" data-testid="stMarkdownContainer"><span class="lf-num">{n}</span>{E(title)} '
            f'<span class="lf-meta">({E(year)}, {E(kind)})</span></span></summary>')
    inner = f'<div data-testid="stExpanderDetails">{body}</div>' if body else '<div data-testid="stExpanderDetails"></div>'
    return (f'<div class="st-key-source-{n}"><div id="source-{n}" class="lf-anchor"></div>'
            f'<div data-testid="stExpander" data-map="C6 paper block (source row)"><details{" open" if open_ else ""}>{summ}{inner}</details></div></div>')

def fields(who, did, found, concl, limits, link=True):
    dl = ('<dl class="lf-fields" data-map="C6 paper block (field list)">'
          f'<dt>Who was studied</dt><dd>{E(who)}</dd><dt>What they did</dt><dd>{E(did)}</dd><dt>What they found</dt><dd>{E(found)}</dd>'
          f"<dt>Authors' conclusion</dt><dd>{E(concl)}</dd><dt>Limits</dt><dd>{E(limits)}</dd></dl>")
    return dl + '<p class="lf-readlink" data-map="C5 inline text link"><a href="#" target="_blank" rel="noopener">Read the paper (opens in a new tab)</a></p>'

SRC1 = fields("Healthy adults taking part in resistance training programmes.", "Pooled 49 trials that compared different protein intakes.",
              "Muscle gains levelled off at around 1.6 g/kg/day.", "Higher intakes add little for most people.", "Mostly short trials, with few older adults.")

def answer_block(short_answer, evidence, glosses, foryou, sources):
    foryou_html = ""
    if foryou:
        items = "".join(f'<div class="lf-foryou-item">{md(E(t))}<div class="lf-fit">{cap("<b>Might not fit you:</b> " + E(fit), mapid="C3 caption (might not fit you)")}</div></div>' for t, fit in foryou)
        foryou_html = (f'<div class="lf-gap-xxl"></div><section class="st-key-for-you" aria-labelledby="fy" data-map="LF-15 rule over for-you"><h2 id="fy" data-map="C2-adjacent heading (theme headingFont)">What this could mean for you</h2>'
                       f'<div class="lf-gap-m"></div>{items}</section>')
    gl = "".join(cap(E(g), mapid="C3 caption (gloss)") for g in glosses)
    srcs = "".join(sources)
    return ('<div class="lf-gap-xxl"></div><section aria-labelledby="sa" data-testid="stHtml" data-map="C2 short answer block">'
            f'<p class="lf-label" id="sa">Short answer</p><div class="lf-gap-s"></div><p class="lf-short-answer">{short_answer}</p></section>'
            f'<div class="lf-gap-m"></div>{cap(E(evidence), mapid="C3 evidence line")}{gl}'
            f'{foryou_html}<div class="lf-gap-xxl"></div><section aria-labelledby="src"><h2 id="src">Sources</h2><div class="lf-gap-m"></div>'
            f'<div class="st-key-sources" data-map="C6 paper block list">{srcs}</div></section>')

SHORT = ("Most research in people who train points to about 1.6 to 2.2 g of protein per kg of body weight per day." + mark(1) + mark(2) + mark(3))
EVIDENCE = "Based on 3 papers: 2 meta-analyses · 1 randomised trial"
GLOSS = ["A meta-analysis pools the results of several papers.", "A randomised trial puts people into groups by chance so the groups can be compared."]
FORYOU = [("Aim for a daily protein target inside this range, then see how your training and recovery feel.", "kidney conditions. Ask your doctor first."),
          ("Spread protein across your meals rather than saving it for one big serving.", "a work schedule or appetite that makes regular meals hard."),
          ("Track your intake for a few weeks, then adjust from there.", "tracking food does not suit everyone.")]
FORYOU_LONG = FORYOU + [
          ("Choose protein foods you already enjoy, so the target is easy to keep.", "a food allergy or a vegan diet, which changes the best sources."),
          ("Check the protein in any shake or bar before counting it toward your total.", "a tight budget, since supplements cost more than whole foods."),
          ("Review the target again if your body weight changes by several kilograms.", "a weight that moves for medical reasons. Ask your doctor first.")]

def answered_sources(long_title=False):
    t3 = ("Effects of different daily protein doses on strength and lean-mass gains in untrained adults starting a supervised "
          "twelve-week full-body resistance training programme: a randomised controlled trial") if long_title else "Daily protein and strength in novices"
    return [source(1, "Protein supplementation and resistance training gains", "2018", "meta-analysis", SRC1, True),
            source(2, "Protein intake and lean mass in trained people", "2020", "meta-analysis"),
            source(3, t3, "2016", "randomised trial")]

# ---- screens ---------------------------------------------------------------------------------------------------
def onboarding(warning=False):
    def sel(lbl, val, fid):
        return (f'<div><label class="lf-wlabel" for="{fid}" data-map="C10 form input (label)">{lbl}</label><div class="lf-field lf-select" data-testid="stSelectbox" data-map="C10 form input (select)">'
                f'<span class="lf-val" id="{fid}" tabindex="0" role="combobox" aria-expanded="false">{E(val)}</span>{icon("down")}</div></div>')
    def num(lbl, fid, helptext, val="", invalid=False):
        v = f' value="{val}"' if val else ""
        inv = ' aria-invalid="true"' if invalid else ""
        desc = f' aria-describedby="{fid}-msg {fid}-help"' if invalid else f' aria-describedby="{fid}-help"'
        msg = (f'<p class="lf-fieldmsg" id="{fid}-msg" data-map="M:--error -> redTextColor"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 7v6M12 16.5v.5"/></svg>Required</p>') if invalid else ""
        return (f'<div><label class="lf-wlabel" for="{fid}" data-map="C10 form input (label)">{lbl}</label><div class="lf-field{" lf-invalid" if invalid else ""}" data-testid="stNumberInputContainer" data-map="C10 form input (number)">'
                f'<input id="{fid}" type="text" inputmode="decimal"{v}{inv}{desc}><div class="lf-step"><button type="button" aria-label="Decrease">&minus;</button><button type="button" aria-label="Increase">+</button></div></div>'
                f'{msg}<div id="{fid}-help">{cap(helptext, "lf-help", "C3 caption (help line)")}</div></div>')
    form = ('<form class="lf-grid" onsubmit="return false" data-map="Streamlit st.form (st.columns x2)">'
            + num("Weight (kg)", "f-w", "Between 30 and 250 kg.", "82" if warning else "")
            + num("Height (cm)", "f-h", "Between 120 and 230 cm.", invalid=warning)
            + num("Age (years)", "f-a", "A whole number.", invalid=warning)
            + sel("Sex", "Male", "f-sex") + sel("Activity level", "Mostly sitting", "f-act") + sel("Lifting experience", "Never lifted", "f-exp")
            + sel("Training goal", "Muscle size", "f-tr")
            + '<div><label class="lf-wlabel" for="f-diet" data-map="C10 form input (label)">Diet goal</label><div class="lf-field lf-select" data-testid="stSelectbox" data-map="C10 form input (select)">'
              '<span class="lf-val" id="f-diet" tabindex="0" role="combobox" aria-expanded="false" aria-describedby="f-diet-help">Maintain</span>' + icon("down") + '</div></div>'
            + '<div class="lf-span" id="f-diet-help">' + cap("Bulk means eating to gain weight. Cut means eating to lose weight. Maintain means staying the same.", "lf-help", "C3 caption (help line)") + '</div>'
            + '</form>')
    warn = ""
    if warning:
        warn = ('<div class="lf-gap-l"></div><p class="lf-notice" role="alert" data-map="M:--warning -> yellowTextColor"><span class="lf-lead lf-warn">Heads up:</span> add your height and age to continue.</p>')
    return (header(show_details=False) + '<div class="lf-gap-xl"></div>'
            + md("Liftature answers lifting questions from published research and links its claims to the papers behind them.", "lf-prose")
            + '<div class="lf-gap-xl"></div><h2>A few details about you</h2><div class="lf-gap-s"></div>'
            + cap("Saved in this browser and sent to Claude, an AI model made by Anthropic, with each question.", mapid="C3 caption (reason)")
            + '<div class="lf-gap-l"></div>' + form + warn + '<div class="lf-gap-xl"></div>'
            + '<button type="button" class="lf-btn" data-testid="stBaseButton-primary" data-map="C11 primary button">Continue</button>' + footer())

def answer(pop=None, long=False):
    sa = SHORT
    if long:
        sa = "About 1.6 to 2.2 g of protein per kg of body weight per day suits most people who train." + mark(1) + mark(2) + mark(3)
    return (header(pop) + '<div class="lf-gap-xl"></div>' + question("How much protein should I eat?")
            + answer_block(sa, EVIDENCE, GLOSS, FORYOU_LONG if long else FORYOU, answered_sources(long)) + footer())

def nopapers():
    """No-match branch (an ordinary question with no matching paper). The medical branch swaps the lead and next-step lines for
    nopapers_message and nopapers_next; the pills and the standing professional line are the same on both."""
    return (header() + '<div class="lf-gap-xl"></div>' + question("What should I wear to the gym?")
            + '<div class="lf-gap-xxl"></div><section aria-label="No paper-based answer" data-map="C3 markdown (no-papers message)">'
            + md("<strong>No papers in Liftature matched this question.</strong>", "lf-prose")      # nopapers_nomatch (no-match branch)
            + md("For training or food, try an example below.", "lf-prose")                         # nopapers_try
            + '</section>' + pills()
            + '<section class="lf-nopapers-pro" data-map="C3 markdown (standing professional line)">'
            + md("For pain, injury, a medical condition, drugs or extreme dieting, see a health professional, such as a doctor or physiotherapist. Liftature gives general information only.", "lf-prose")
            + '</section>' + footer())

def spinner_icon():
    return '<span data-testid="stStatusIcon" aria-hidden="true"><span class="lf-spinner"></span></span>'

def progress(stage="search", pop=None):
    """C8 progress box: st.status(label, expanded=True). Heading rule: current step's text plus '...'; prog_checked updates the heading only."""
    lines = ["Translating gym words into research terms", "Searching the research for the closest extracts from the papers",
             "Found 30 extracts from the papers that might help", "Checking which extracts best answer your question"]
    if stage == "search":
        heading = "Checked 24 of 30 extracts from the papers..."
        items = [f"<li>{E(t)}</li>" for t in lines]
    else:
        heading = "Claude is reading it..."
        items = [f"<li>{E(t)}</li>" for t in lines + ["Choosing the most relevant papers", "Getting each paper's summary of findings", "Reading 1 paper"]]
        items[-1] = ('<li>Reading 1 paper' + cap("Protein supplementation and resistance training gains (2018)", mapid="C8 progress box (paper title and year caption)") + '</li>')
    box = ('<div class="st-key-progress"><div data-testid="stExpander" class="lf-status" data-map="C8 progress box"><details open>'
           f'<summary role="status" aria-live="polite">{spinner_icon()}<span class="lf-rowlabel" data-testid="stMarkdownContainer" data-map="C8 progress box (heading)">{E(heading)}</span></summary>'
           f'<div data-testid="stExpanderDetails"><ul class="lf-steps" data-map="C8 progress box (step lines)">{"".join(items)}</ul></div></details></div></div>')
    return (header(pop, edit_disabled=True) + '<div class="lf-gap-xl"></div>' + question("How much protein should I eat?", ask_only=True)
            + '<div class="lf-gap-xxl"></div>' + box + footer())

def limit(kind):
    msg = {"session": "you have reached the limit of 10 questions for this session. A session lasts until you close or refresh the page. The limit keeps running costs down. Asking is paused here.",
           "daily": "Liftature has reached its limit of 100 questions for today, shared by all visitors. The limit keeps running costs down and resets each day. Please come back later."}[kind]
    return (header() + '<div class="lf-gap-xl"></div>' + question("How much creatine should I take?", disabled=True)
            + '<div class="lf-gap-xl"></div><p class="lf-notice" role="status" data-map="M:--info -> blueTextColor"><span class="lf-lead lf-info">Note:</span> ' + E(msg) + '</p>' + footer())

SCREENS = {
  "final-onboarding": ("Onboarding, first visit", lambda: onboarding()),
  "final-onboarding-warning": ("Onboarding, validation", lambda: onboarding(True)),
  "final-answer": ("Answer", lambda: answer()),
  "final-answer-long": ("Answer, long title and long for-you list", lambda: answer(long=True)),
  "final-details": ("My details menu, open", lambda: answer("open")),
  "final-details-confirm": ("My details menu, Forget confirm", lambda: answer("confirm")),
  "final-progress": ("Loading, searching (progress box)", lambda: progress("search")),
  "final-progress-reading": ("Loading, Claude reading (progress box)", lambda: progress("reading")),
  "final-progress-details": ("Loading, My details open with Edit disabled", lambda: progress("search", "open")),
  "final-nopapers": ("No papers found", lambda: nopapers()),
  "final-limit-session": ("Session limit reached", lambda: limit("session")),
  "final-limit-daily": ("Daily limit reached", lambda: limit("daily")),
}

KEBAB = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="5" r="2"/><circle cx="12" cy="12" r="2"/><circle cx="12" cy="19" r="2"/></svg>'

def page(name, title, body):
    return f"""<!DOCTYPE html>
<html lang="en" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Liftature - {E(title)} (final mock)</title>
<!-- Generated by .design-foundations/build/phase-6-tools/gen_mocks.py. Colour hex lives only in the token block
     (DESIGN.md locked block, verbatim). Add #dark, #light or #shot to the URL to pick the theme or hide the mock switch. -->
<style>
/* ===== DESIGN.md locked token block (single source of truth for colour) ===== */
{TOKENS}
/* ===== aliases for the LF rules ===== */
{ALIAS}
{STAND_IN}
{LF}
{ADDITIONS}
</style>
</head>
<body>
<div data-testid="stApp">
<div class="lf-top" role="presentation" data-map="Streamlit chrome: fixed header and settings menu (not designed here)">{KEBAB}</div>
<main class="lf-col" data-testid="stMain" data-map="Streamlit centred column (736px max, 1rem padding)">
{body}
</main>
</div>
<button type="button" class="mock-toggle" aria-label="Mock only: switch theme">Mock: light / dark</button>
{SCRIPT}
</body>
</html>
"""

if __name__ == "__main__":
    for name, (title, fn) in SCREENS.items():
        (OUT / f"{name}.html").write_text(page(name, title, fn()))
        print("wrote", name)
