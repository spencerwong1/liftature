"""Phase 4 structural checks (DW-4.1 to DW-4.5). Reads files only; imports nothing from Streamlit.
Run: python3 -I check4.py   (cwd anywhere). Exit 1 if any check fails."""
import ast, re, sys, tomllib
from pathlib import Path

ROOT = Path("/private/tmp/claude-501/s/740732957886/scratchpad/rag-llm-ui")
CFG_PY = Path("/Users/spencerwong/Desktop/code/spp/rag-llm/.venv/lib/python3.12/site-packages/streamlit/config.py")
design = (ROOT / "DESIGN.md").read_text()
css = (ROOT / ".design-foundations/build/liftature-extra.css.draft").read_text()
cfg_text = (ROOT / ".design-foundations/build/config.toml.draft").read_text()
fails = []

def check(ok, msg):
    print(("PASS  " if ok else "FAIL  ") + msg)
    if not ok:
        fails.append(msg)

# ---- token blocks from DESIGN.md (the locked block) ----
block = design[design.index("### Locked base token block"): design.index("### Phase 3 change log")]
light_src = block[block.index(":root {"): block.index('[data-theme="dark"] {')]
dark_src = block[block.index('[data-theme="dark"] {'):]
def parse(src):
    d = {}
    for m in re.finditer(r"(--[a-z0-9-]+):\s*([^;]+);", src):
        d[m.group(1)] = m.group(2).strip().split("/*")[0].strip()
    return d
def resolve(d, k, depth=0):
    v = d[k]
    m = re.fullmatch(r"var\((--[a-z0-9-]+)\)", v)
    return resolve(d, m.group(1), depth + 1) if m and depth < 10 else v.lower()
L, D = parse(light_src), parse(dark_src)
aliases = sorted(k for k in L if not re.search(r"-\d+$", k) and k in D)
print(f"aliases found in the locked block: {len(aliases)}")

# ---- DW-4.1: every alias is a row in the mapping table, with an option or CSS-only/derived/inherited marker ----
sec = design[design.index("## Design system (Phase 4)"): design.index("## Surfaces and constraints")]
map_tbl = sec[sec.index("### Streamlit mapping table"): sec.index("Non-colour options:")]
rows = [r for r in map_tbl.splitlines() if r.startswith("| `--")]
mapped = {}
for r in rows:
    cells = [c.strip() for c in r.strip("|").split("|")]
    for name in re.findall(r"`(--[a-z0-9-]+)`", cells[0]):
        mapped[name] = cells[1]
missing = [a for a in aliases if a not in mapped]
check(not missing, f"DW-4.1 every alias is in the mapping table ({len(aliases) - len(missing)}/{len(aliases)}) missing={missing}")
# option names must exist in streamlit 1.68 config.py with light/dark categories
tree = ast.parse(CFG_PY.read_text())
opts = {}
for n in ast.walk(tree):
    if isinstance(n, ast.Expr) and isinstance(n.value, ast.Call) and getattr(n.value.func, "id", "") == "_create_theme_options":
        c = n.value
        name = c.args[0].value
        cats = [ast.unparse(e).replace("CustomThemeCategories.", "").strip("'") for e in next(k.value.elts for k in c.keywords if k.arg == "categories")]
        opts[name] = cats
bad = []
css_tags = set(re.findall(r"/\* (LF-\d+)[:b ]", css))
UNUSED_OK = {"--tooltip-bg", "--tooltip-text"}          # the only CSS-only aliases with no rule (deviation D2)
def resolution(alias, cell):
    """An alias resolves ONLY through a real theme option or a CSS-only item. 'derived' and 'inherited' never count."""
    names = re.findall(r"`([A-Za-z]+)`", cell)
    if any(nm in opts for nm in names):
        return "option"
    lf = re.findall(r"LF-\d+", cell)
    if cell.startswith("CSS-only and UNUSED") and alias in UNUSED_OK and "D2" in cell:
        return "css-only-unused"
    if cell.startswith("CSS-only, not yet realised") and "live check" in cell:
        return "css-only-pending"
    if cell.startswith("CSS-only") and lf and all(x in css_tags for x in lf):
        return "css-only"
    return None
# self-test of the resolver: the weak markers from review 2 must NOT resolve
for weak in ("derived (pressed fill)", "inherited: icon follows the row text colour", "derived (text at 70% alpha)",
             "CSS-only (LF-99)", "CSS-only"):
    if resolution("--surface-active", weak) is not None:
        bad.append(("resolver accepts a weak marker", weak))
res = {}
for alias, cell in mapped.items():
    for nm in re.findall(r"`([A-Za-z]+)`", cell):
        if re.fullmatch(r"[a-z]+[A-Z][A-Za-z]*", nm) and nm not in opts:
            bad.append((alias, nm))
    res[alias] = resolution(alias, cell)
    if res[alias] is None:
        bad.append((alias, "neither a theme option nor a CSS-only LF reference: " + cell[:40]))
from collections import Counter
print("   alias resolution:", dict(Counter(res.values())))
check(not bad, f"DW-4.1 every alias is a Streamlit theme option (exists in 1.68 config.py) or CSS-only with an existing LF rule; derived/inherited do not count: bad={bad}")
check(not re.search(r"^\| `--[a-z-]+`[^|]*\| (derived|inherited)", map_tbl, re.M), "DW-4.1 no mapping-table row resolves an alias with 'derived' or 'inherited'")
check(all(("light" in opts[n] or "LIGHT" in opts[n]) for n in opts if n not in ("base", "fontFaces", "baseFontSize", "baseFontWeight", "metricValueFontSize", "metricValueFontWeight", "showSidebarBorder")),
      "sanity: per-theme options list LIGHT/DARK categories (config.py parse)")

check(not re.search(r"not realised|not realized", map_tbl), "DW-4.1 no alias is left 'not realised'")
for a in ("--tooltip-bg", "--tooltip-text"):
    check("CSS-only and UNUSED" in mapped[a], f"DW-4.1 {a} marked CSS-only and UNUSED")
for al, lfn in (("--chevron-hover", "LF-18"), ("--surface-hover", "LF-19"), ("--surface-active", "LF-19"), ("--placeholder", "LF-20"), ("--chevron", "LF-21")):
    check(res.get(al) == "css-only" and lfn in mapped[al], f"DW-4.1 {al} is CSS-only, realised by {lfn}")
lf_refs = set(re.findall(r"LF-\d+", map_tbl))
check(lf_refs <= set(re.findall(r"/\* (LF-\d+)[:b ]", css)), f"DW-4.1 every LF id the mapping table cites exists in the CSS: {sorted(lf_refs)}")
import subprocess
g = subprocess.run([sys.executable, "-I", str(ROOT / ".design-foundations/build/phase-4-tools/gen_tokens.py"), "--verify"], capture_output=True, text=True)
check(g.returncode == 0, "DW-4.4 gen_tokens.py --verify: config and CSS copies equal the locked block " + g.stdout.strip().splitlines()[-1])
check("single source of truth" in block and "gen_tokens.py" in block and "gen_tokens.py" in sec, "DW-4.4 DESIGN.md states the locked block is the single source and names the generator")
check("gen_tokens.py" in cfg_text and "gen_tokens.py" in css, "DW-4.4 both copies say they are generated")

# ---- config.toml.draft: valid keys, valid sections, comment token matches DESIGN.md values ----
cfg = tomllib.loads(cfg_text)
per_theme_only_theme = {"fontFaces", "baseFontSize", "baseFontWeight", "metricValueFontSize", "metricValueFontWeight", "showSidebarBorder"}
ok_keys = True
for sect, keys in (("theme", cfg["theme"]), ("light", cfg["theme"]["light"]), ("dark", cfg["theme"]["dark"])):
    for k, v in keys.items():
        if isinstance(v, dict):
            continue
        if k not in opts: ok_keys = False; print("   unknown option", sect, k)
        elif sect == "theme" and "theme" not in [c.strip("'\"") for c in opts[k]]: ok_keys = False; print("   not allowed in [theme]", k)
        elif sect in ("light", "dark") and k in per_theme_only_theme: ok_keys = False; print("   [theme]-only option in a theme section", sect, k)
        elif sect in ("light", "dark") and k not in opts: ok_keys = False
check(ok_keys, "config.toml.draft: every key is a real theme option, in an allowed section")
check("base" not in cfg["theme"], "config.toml.draft: theme.base not set (each section extends its matching built-in)")
# hex lines must carry a token and match DESIGN.md
section = None; mism = []; nohex = 0
for line in cfg_text.splitlines():
    s = line.strip()
    m = re.match(r"\[(theme[a-z.]*)\]", s)
    if m: section = m.group(1); continue
    h = re.search(r'=\s*"(#[0-9a-fA-F]{6})"\s*#\s*(--[a-z0-9-]+)', line)
    if re.search(r'"#[0-9a-fA-F]{3,8}"', line) and not h:
        mism.append(("hex without token comment", line)); continue
    if h:
        val, tok = h.group(1).lower(), h.group(2)
        table = L if section.endswith("light") else D
        if tok not in table: mism.append(("unknown token", tok)); continue
        if resolve(table, tok) != val: mism.append((section, tok, val, resolve(table, tok)))
        nohex += 1
check(not mism, f"DW-4.4 config.toml.draft: all {nohex} hex values carry a token comment and equal the DESIGN.md value: {mism}")

# ---- DW-4.2: state matrix complete ----
sm = sec[sec.index("### State matrix"): sec.index("### Streamlit mapping table")]
trs = [r for r in sm.splitlines() if r.startswith("| ") and not r.startswith("| Component") and not r.startswith("|---")]
empty = [r[:40] for r in trs if len([c for c in r.strip("|").split("|") if c.strip()]) != 7]
fi = [r for r in trs if r.startswith("| Form input")][0]
check("LF-17" in fi and "live check" not in fi, "DW-4.2 form-input focus is specified by LF-17, no longer a live check")
check('"inherited, not controllable in Streamlit"' in sm, "DW-4.2 the inherited marker is defined with the literal phrase")
check(len(trs) >= 12 and not empty, f"DW-4.2 state matrix: {len(trs)} components x 6 states, no empty cell {empty}")

# ---- DW-4.3: every CSS rule carries an LF tag that is listed with a reason ----
tbl = sec[sec.index("### CSS-only items"): sec.index("### Interaction spec")]
listed = {}
for r in tbl.splitlines():
    m = re.match(r"\| (LF-\d+) \| (.+?) \| (.+?) \| (.+?) \|$", r)
    if m: listed[m.group(1)] = m.group(3)
tags = set(re.findall(r"/\* (LF-\d+)[:b ]", css))
check(tags == set(listed), f"DW-4.3 LF tags in CSS == LF rows in DESIGN.md ({len(tags)} vs {len(listed)}) css-only={sorted(tags - set(listed))} doc-only={sorted(set(listed) - tags)}")
check(all(len(v.strip()) > 20 for v in listed.values()), "DW-4.3 every LF row states a reason (the theme cannot do it)")
# every top-level rule must come after a tag
stripped_pos = 0; depth = 0; last_tag = None; untagged = 0
i = 0
while i < len(css):
    if css.startswith("/*", i):
        j = css.index("*/", i); m = re.match(r"/\* (LF-\d+)", css[i:j])
        if m: last_tag = m.group(1)
        i = j + 2; continue
    ch = css[i]
    if ch == "{":
        if depth == 0 and last_tag is None: untagged += 1
        depth += 1
    elif ch == "}": depth -= 1
    i += 1
check(untagged == 0, "DW-4.3 no CSS rule before its LF tag")

# ---- DW-4.4: no hex outside token blocks ----
hexre = re.compile(r"#[0-9a-fA-F]{3,8}\b")
sec_nohex = [m.group(0) for m in hexre.finditer(sec) if not re.match(r"#(source|[a-z]{4,})", m.group(0))]
check(not sec_nohex, f"DW-4.4 Phase 4 section of DESIGN.md has no hex values: {sec_nohex}")
tb, te = css.index("/* tokens-begin */"), css.index("/* tokens-end */")
css_rest = css[:tb] + css[te:]
# the token region is only the four light-dark pairs
check(len(re.findall(r"#[0-9a-fA-F]{6}", css[tb:te])) == 10, "DW-4.4 the token markers hold exactly the 10 hex values (5 pairs)")
css_hex = hexre.findall(css_rest)
check(not css_hex, f"DW-4.4 CSS draft: hex only inside the :root token block: {css_hex}")
# CSS token pairs equal DESIGN.md
pairs = {"--lf-accent": "--accent", "--lf-accent-hover": "--accent-hover", "--lf-on-accent": "--on-accent", "--lf-wash": "--accent-bg-subtle", "--lf-calc": "--calc"}
bad_pairs = []
for lf, tok in pairs.items():
    m = re.search(rf"{lf}:\s*light-dark\((#[0-9a-fA-F]{{6}}),\s*(#[0-9a-fA-F]{{6}})\)", css)
    if not m or m.group(1).lower() != resolve(L, tok) or m.group(2).lower() != resolve(D, tok):
        bad_pairs.append(lf)
check(not bad_pairs, f"DW-4.4 CSS light-dark pairs equal the DESIGN.md tokens: bad={bad_pairs}")

# ---- DW-4.5: no theme selector, only neutral or token colour ----
nocomment = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
sel_bad = re.findall(r"data-theme|prefers-color-scheme|\.dark\b|\.light\b|\[class\*=\"?theme", nocomment)
check(not sel_bad, f"DW-4.5 CSS has no theme selector or prefers-color-scheme: {sel_bad}")
body = re.sub(r"@supports (not )?\(color: light-dark\(red, blue\)\)", "@supports (X)", nocomment)
named = re.findall(r"(?<![\w-])(white|black|red|green|blue|gray|grey|teal|navy|orange|yellow|purple)(?![\w-])", re.sub(r'"[^"]*"', "", body))
check(not named, f"DW-4.5 no named colours in the CSS: {named}")
cm = re.findall(r"color-mix\([^;]*", nocomment)
check(all("currentColor" in x for x in cm), f"DW-4.5 every color-mix() is on currentColor ({len(cm)} uses)")
used = set(re.findall(r"var\((--lf-[a-z-]+)\)", nocomment)); defined = set(re.findall(r"(--lf-[a-z-]+):", nocomment))
check(used <= defined, f"DW-4.5 every var(--lf-*) is defined: undefined={sorted(used - defined)}")
ld = re.findall(r"light-dark\(", nocomment)
check(len(ld) == 5 + 3, f"DW-4.5 light-dark() appears only in the five token pairs (plus the three @supports tests: token gate, fallback, LF-8 gate): {len(ld)} uses")
check("@supports not (color: light-dark" in css, "DW-4.5 neutral @supports fallback present")
# ---- fallback (no light-dark()): neutral values only, and nothing that needs the missing tokens ----
fb = re.search(r"@supports not \(color: light-dark\(red, blue\)\) \{(.*?)\n\}", nocomment, re.S).group(1)
check(not re.search(r"#[0-9a-fA-F]{3,8}|Canvas|CanvasText|white|black", fb), "DW-4.5 fallback has no hex, no Canvas, no named colour")
check(all(v.strip() == "currentColor" or v.strip().startswith("color-mix(in srgb, currentColor") for v in re.findall(r"--lf-[a-z-]+:\s*([^;]+);", fb)),
      "DW-4.5 fallback values are only currentColor or color-mix() on it (inherits the text colour: readable in both themes)")
fb_def = set(re.findall(r"(--lf-[a-z-]+):", fb)) | set(re.findall(r"(--lf-[a-z-]+):", re.sub(r"@supports \(color: light-dark.*?\n\}\n", "", nocomment, flags=re.S)))
gated = re.findall(r"@supports \(color: light-dark\(red, blue\)\) \{(.*?)\n\}", nocomment, re.S)
ungated = nocomment
for g_ in gated: ungated = ungated.replace(g_, "")
need = set(re.findall(r"var\((--lf-[a-z-]+)\)", ungated))
check(need <= fb_def, f"DW-4.5 every var(--lf-*) used outside the light-dark() gate is defined in the fallback too: missing={sorted(need - fb_def)}")
check("var(--lf-on-accent)" in "".join(gated) and "var(--lf-on-accent)" not in ungated, "DW-4.5 --lf-on-accent is used only inside the light-dark() gate (LF-8)")

# ---- LF-17, LF-18, anchor ----
check(re.search(r"LF-17.*?stTextInputRootElement.*?stNumberInputContainer.*?stSelectbox.*?:has\(:focus-visible\)\s*\{\s*outline: 2px solid currentColor", nocomment + css, re.S) is not None
      and "LF-17" in css, "DW-4.2 LF-17: text, number and select focus ring is currentColor 2px via :has(:focus-visible)")
check(re.search(r'summary:is\(:hover, :focus-visible\) \[data-testid="stIconMaterial"\] \{ color: var\(--lf-accent\)', css) is not None, "DW-4.1 LF-18 chevron hover rule present, uses the accent token")
check(re.search(r"\.lf-anchor \{ display: block; height: 0", css) is not None and '<div id="source-N" class="lf-anchor">' in design, "anchor is a block-level zero-height div in both the CSS and the spec")

# ---- LF-19 to LF-22 rules ----
nc = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
check(re.search(r'\[data-testid="stExpander"\] summary:hover \{ background-color: color-mix\(in srgb, currentColor 5%, transparent\)', nc) is not None
      and re.search(r'summary:active \{ background-color: color-mix\(in srgb, currentColor 8%, transparent\)', nc) is not None
      and nc.index("summary:hover {") < nc.index("summary:active {"), "DW-4.1 LF-19 hover (5%) and pressed (8%) fills are currentColor tints, :active after :hover")
check(re.search(r"::placeholder \{ color: var\(--lf-quiet\); opacity: 1; \}", nc) is not None, "DW-4.1 LF-20 placeholder rule reads --lf-quiet at full opacity")
check(re.search(r'summary \[data-testid="stIconMaterial"\] \{ color: var\(--lf-quiet\); \}', nc) is not None, "DW-4.1 LF-21 chevron-at-rest rule reads --lf-quiet")
check(re.search(r"\.lf-sr \{[^}]*clip-path: inset\(50%\)[^}]*\}", nc) is not None, "F4 LF-22 .lf-sr visually-hidden rule present")

# ---- F4: accessible name of a citation mark ----
mark = '<sup><a href="#source-N"><span class="lf-sr">Source </span>N</a></sup>'
check(mark in sec and "Accessible name: \"Source N\"" in sec, "F4 citation mark spec: hidden 'Source ' text inside the link, accessible name 'Source N'")
check(mark in sec[sec.index("### Implementation hooks"):] or "`<sup><a href=\"#source-N\"><span class=\"lf-sr\">Source </span>N</a></sup>`" in sec[sec.index("### Implementation hooks"):], "F4 implementation hooks carry the same markup")

# ---- F3: the inert attribute is in the hook table, least stable ----
hooks = sec[sec.index("### Hook stability"): sec.index("### Deviations")]
inert_row = [r for r in hooks.splitlines() if r.startswith("|") and "`inert` attribute" in r]
check(len(inert_row) == 1 and "least stable" in inert_row[0], "F3 hook table lists the inert attribute on stExpanderDetails as least stable")
rows_h = [r for r in hooks.splitlines() if r.startswith("| ") and not r.startswith("| Hook") ]
check(rows_h.index(inert_row[0]) > max(i for i, r in enumerate(rows_h) if "moderately stable" in r), "F3 the inert row ranks below every moderately stable hook")

# ---- F5: the gates are recorded and the checker accepts installed copies ----
check("gen_tokens.py --verify" in sec and "check4.py" in sec and "before any commit" in sec and "--config .streamlit/config.toml" in sec,
      "F5 DESIGN.md records that gen_tokens --verify and check4 run before any commit and that the installed config is re-verified")
import tempfile, shutil as _sh
gt = [sys.executable, "-I", str(ROOT / ".design-foundations/build/phase-4-tools/gen_tokens.py"), "--verify"]
with tempfile.TemporaryDirectory() as td:
    cp, sp = Path(td, "config.toml"), Path(td, "x.css")
    _sh.copy(ROOT / ".design-foundations/build/config.toml.draft", cp); _sh.copy(ROOT / ".design-foundations/build/liftature-extra.css.draft", sp)
    ok = subprocess.run(gt + ["--config", str(cp), "--css", str(sp)], capture_output=True, text=True).returncode == 0
    cp.write_text(cp.read_text().replace('primaryColor = "#5CC4BA"', 'primaryColor = "#5CC4BB"'))
    drift = subprocess.run(gt + ["--config", str(cp), "--css", str(sp)], capture_output=True, text=True).returncode == 1
check(ok and drift, f"F5 gen_tokens --verify --config/--css passes an identical copy ({ok}) and fails a drifted one ({drift})")

# ---- F6 / F7 ----
body4 = sec[:sec.index("### Phase 4 change log")]
check("6.03:1 light" in body4 and "7.72:1 dark" in body4 and not re.search(r"6\.06|7\.71", body4), "F6 placeholder ratio stated as 6.03 / 7.72, no stale 6.06 / 7.71 in the Phase 4 section")
d = subprocess.run(["node", str(ROOT / ".design-foundations/build/phase-4-tools/derived.mjs")], capture_output=True, text=True)
check(d.returncode == 0 and all(x in d.stdout for x in ("LF-20 placeholder (currentColor 70%, same as fadedText70) on surface (input fill = secondaryBg): 6.03:1", "7.72:1 (target 4.5)")), "F6 derived.mjs exits 0 and reproduces the placeholder figures 6.03 / 7.72")
quoted = {"14.64", "13.75", "13.93", "12.99", "10.43", "11.30", "4.49", "6.22", "7.95", "5.94", "8.09"}
check(all(q + ":1" in d.stdout for q in quoted), f"F6 every figure the section quotes appears in derived.mjs output: {sorted(q for q in quoted if q + ':1' not in d.stdout)}")
check("not yet written" not in (ROOT / "JOURNEY.md").read_text().splitlines()[2], "F7 JOURNEY.md line 3 no longer says DESIGN.md is unwritten")
check("ink-tinted" in sec and "10.43" in sec and "11.30" in sec and "teal hue" in css, "Note: accent degradation without light-dark() is stated (spec and CSS)")

# ---- DW-4.6 / F1: citation script contract and delivery ----
html_path = ROOT / ".design-foundations/build/citation-script.html.draft"
js_path = ROOT / ".design-foundations/build/citation-script.js.draft"
SCRIPT = html_path.read_text().rstrip("\n")
js = js_path.read_text().rstrip("\n")
spec = sec[sec.index("### Interaction spec"): sec.index("### Hook stability")]
check("DOES also open its paper block" in spec and "Fallback when the script is unavailable: scroll plus wash only" in spec, "DW-4.6 interaction spec says the click opens the block, and states the fallback")
check(SCRIPT.startswith("<script>") and SCRIPT.endswith("</script>") and SCRIPT.count("<script") == 1 and SCRIPT.count("</script>") == 1,
      "F1 SCRIPT begins with <script> and ends with </script> (one element)")
check(SCRIPT == "<script>\n" + js + "\n</script>", "F1 the delivered html draft wraps exactly the plain-JS copy")
check("```html\n" + SCRIPT + "\n```" in spec, "F1/DW-4.6 the SCRIPT quoted in DESIGN.md (html block) equals citation-script.html.draft")
check("```js" not in spec and "SCRIPT" in spec and "complete `<script>...</script>` element" in spec and "unsafe_allow_javascript=True" in spec,
      "F1 spec has no bare-JS block, names SCRIPT as a complete script element, and says unsafe_allow_javascript=True")
from html.parser import HTMLParser
class P(HTMLParser):
    def __init__(self):
        super().__init__(); self.depth = 0; self.outside = []; self.inside = []; self.tags = []
    def handle_starttag(self, t, a): self.tags.append(t); self.depth += t == "script"
    def handle_endtag(self, t): self.depth -= t == "script"
    def handle_data(self, d): (self.inside if self.depth else self.outside).append(d)
pp = P(); pp.feed(SCRIPT); pp.close()
check(pp.tags == ["script"] and not "".join(pp.outside).strip(), f"F1 parsed as HTML the string is one script element with no text outside it: tags={pp.tags} outside={''.join(pp.outside)!r}")
check("__lfCite" in "".join(pp.inside) and "__lfCite" not in "".join(pp.outside), "F1 '__lfCite' appears only inside the script element, never as renderable text")
# what a browser would show as text if the script element were run as text by nothing: simulate the sanitise step (drop script) and look for the guard name
visible = re.sub(r"<script\b.*?</script>", "", SCRIPT, flags=re.S)
check("__lfCite" not in visible and visible.strip() == "", "F1 after the script element is removed (not executed) no visible text remains")
check("</" not in js and "<!--" not in js, "F1 inner JS has no '</' or '<!--' (cannot close the element early)")
check(not re.search(r"innerHTML|eval\(|new Function|document\.write|fetch\(|XMLHttpRequest|localStorage|sessionStorage|cookie|\$\{|`", js), "DW-4.6 script has no innerHTML, eval, network, storage, cookie or template literal")
check("preventDefault" not in js and "try {" in js and "catch" in js and js.count("addEventListener") == 1, "DW-4.6 script never prevents the default, is wrapped in try/catch, registers one listener")
check("window.__lfCite" in js and "^source-[0-9]+$" in js and 'a[href^="#source-"]' in js, "DW-4.6 script is guarded, only acts on #source-<digits> links")
# nothing else in the project text tells the code to render the script as page text
check(not re.search(r"markdown\([^)]*__lfCite|caption\([^)]*__lfCite|write\([^)]*__lfCite", design), "F1 no st.markdown/caption/write call is shown with the script")
journey = (ROOT / "JOURNEY.md").read_text()
check("opens it if it is closed" in journey and "Fallback when the script is unavailable: scroll plus wash only" in journey, "DW-4.6 JOURNEY.md agrees: primary opens, fallback scroll plus wash")
import shutil
if shutil.which("node"):
    inner = SCRIPT[len("<script>"):-len("</script>")]
    r = subprocess.run(["node", "-e", "new Function(process.argv[1])", inner], capture_output=True, text=True)
    check(r.returncode == 0, "F1 inner JS of SCRIPT parses (node)")
    r2 = subprocess.run(["node", "-e", "new Function(require('fs').readFileSync(process.argv[1],'utf8'))", str(js_path)], capture_output=True, text=True)
    check(r2.returncode == 0, "DW-4.6 plain-JS copy parses (node)")
else:
    check(False, "node is required for the script parse check")
print()
print("ALL CHECKS PASS" if not fails else f"{len(fails)} CHECK(S) FAILED")
sys.exit(1 if fails else 0)
