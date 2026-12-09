"""Phase 4 token generator. DESIGN.md's locked token block is the single source of truth for every colour.
This script produces the two copies from it:
  1. every `key = "#hex"   # --token` line of config.toml.draft (section [theme.light] / [theme.dark] picks the theme)
  2. the four light-dark(#light, #dark) pairs of liftature-extra.css.draft, between the tokens-begin / tokens-end markers

Usage (python3 -I, any cwd):
  gen_tokens.py            rewrite the two files in place, print every change
  gen_tokens.py --verify   change nothing; exit 1 if either file differs from what the locked block produces
                           (also fails on a hex value with no `# --token` comment, or an unknown token)
  --config PATH            use PATH (e.g. the installed .streamlit/config.toml) instead of config.toml.draft
  --css PATH               use PATH (the installed stylesheet) instead of liftature-extra.css.draft
                           With --verify, a file given this way must ALSO be byte-identical to its draft, so an
                           installed copy cannot drift from the reviewed draft (the draft is updated first).
Casing follows the locked block exactly."""
import re, sys
from pathlib import Path

ROOT = Path("/private/tmp/claude-501/s/740732957886/scratchpad/rag-llm-ui")
DESIGN = ROOT / "DESIGN.md"
CFG = ROOT / ".design-foundations/build/config.toml.draft"
CSS = ROOT / ".design-foundations/build/liftature-extra.css.draft"
CSS_PAIRS = {"--lf-accent": "--accent", "--lf-accent-hover": "--accent-hover",
             "--lf-on-accent": "--on-accent", "--lf-wash": "--accent-bg-subtle", "--lf-calc": "--calc"}
args = sys.argv[1:]
verify = "--verify" in args
def opt(name):
    if name not in args:
        return None
    i = args.index(name)
    if i + 1 >= len(args) or args[i + 1].startswith("--"):
        sys.exit(f"{name} needs a path")
    return Path(args[i + 1])
DRAFT_CFG, DRAFT_CSS = CFG, CSS
CFG = opt("--config") or CFG
CSS = opt("--css") or CSS
for f in (CFG, CSS):
    if not f.is_file():
        sys.exit(f"not a file: {f}")

design = DESIGN.read_text()
block = design[design.index("### Locked base token block"): design.index("### Phase 3 change log")]
light_src = block[block.index(":root {"): block.index('[data-theme="dark"] {')]
dark_src = block[block.index('[data-theme="dark"] {'):]

def parse(src):
    d = {}
    for m in re.finditer(r"(--[a-z0-9-]+):\s*([^;]+);", src):
        d[m.group(1)] = re.sub(r"/\*.*?\*/", "", m.group(2)).strip()
    return d

def resolve(d, k):
    for _ in range(10):
        v = d[k]
        m = re.fullmatch(r"var\((--[a-z0-9-]+)\)", v)
        if not m:
            return v
        k = m.group(1)
    raise ValueError(k)

L, D = parse(light_src), parse(dark_src)
problems, changes = [], []

# ---- config.toml.draft ----
out, section = [], None
for line in CFG.read_text().splitlines(keepends=True):
    m = re.match(r"\s*\[(theme[a-z.]*)\]", line)
    if m:
        section = m.group(1)
    h = re.search(r'"(#[0-9a-fA-F]{3,8})"(\s*#\s*)(--[a-z0-9-]+)', line)
    if re.search(r'"#[0-9a-fA-F]{3,8}"', line) and not h:
        problems.append(f"config: hex without a '# --token' comment: {line.strip()[:70]}")
    elif h:
        table = {"theme.light": L, "theme.dark": D}.get(section)
        tok = h.group(3)
        if table is None or tok not in table:
            problems.append(f"config: unknown token {tok} in [{section}]")
        else:
            want = resolve(table, tok)
            if h.group(1) != want:
                changes.append(f"config [{section}] {tok}: {h.group(1)} -> {want}")
                line = line[:h.start(1)] + want + line[h.end(1):]
    out.append(line)
new_cfg = "".join(out)
n_cfg = len(re.findall(r'"#[0-9a-fA-F]{6}"\s*#\s*--', new_cfg))

# ---- liftature-extra.css.draft ----
css = CSS.read_text()
a, b = css.index("/* tokens-begin */"), css.index("/* tokens-end */")
region = css[a:b]
for lf, tok in CSS_PAIRS.items():
    pat = re.compile(rf"({re.escape(lf)}:\s*light-dark\()(#[0-9a-fA-F]{{6}})(,\s*)(#[0-9a-fA-F]{{6}})(\))")
    m = pat.search(region)
    if not m:
        problems.append(f"css: pair {lf} not found between the markers"); continue
    wl, wd = resolve(L, tok), resolve(D, tok)
    if (m.group(2), m.group(4)) != (wl, wd):
        changes.append(f"css {lf} ({tok}): ({m.group(2)}, {m.group(4)}) -> ({wl}, {wd})")
        region = region[:m.start()] + m.group(1) + wl + m.group(3) + wd + m.group(5) + region[m.end():]
new_css = css[:a] + region + css[b:]
n_css = len(re.findall(r"#[0-9a-fA-F]{6}", region))

print(f"source: DESIGN.md locked block ({len(L)} light tokens, {len(D)} dark tokens)")
print(f"{CFG.name}: {n_cfg} hex values checked; {CSS.name}: {n_css} hex values checked ({len(CSS_PAIRS)} pairs)")
for c in changes:
    print(("DRIFT  " if verify else "WRITE  ") + c)
for p in problems:
    print("PROBLEM  " + p)
if verify:
    for f, d, label in ((CFG, DRAFT_CFG, "config"), (CSS, DRAFT_CSS, "css")):
        if f.resolve() != d.resolve() and f.read_text() != d.read_text():
            problems.append(f"{label}: {f} differs from the draft {d.name} (update the draft first, then re-install)")
            print("PROBLEM  " + problems[-1])
    ok = not changes and not problems
    print("VERIFY PASS: copies match the locked block" if ok else f"VERIFY FAIL: {len(changes)} drifted, {len(problems)} problems")
    sys.exit(0 if ok else 1)
if problems:
    print("not written: fix the problems above"); sys.exit(1)
if new_cfg != CFG.read_text(): CFG.write_text(new_cfg)
if new_css != css: CSS.write_text(new_css)
print(f"generated: {len(changes)} value(s) rewritten" if changes else "generated: both copies already equal the locked block (0 values rewritten)")
