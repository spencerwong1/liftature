#!/usr/bin/env python3
"""Phase 6 evidence: hex scan, data-map coverage, pixel-level text contrast (computed colours), geometry, overflow."""
import re, sys, json, pathlib
from playwright.sync_api import sync_playwright
ROOT = pathlib.Path(__file__).resolve().parents[3]; M = ROOT / "mocks"
files = sorted(M.glob("final-*.html"))
KNOWN_C = {str(i) for i in range(1, 13)}
out = {"hex": {}, "map": {}, "contrast": {}, "geometry": {}}
# 1. hex scan: strip the token block (everything between the two token comment markers) and comments, look for colour literals
for f in files:
    s = f.read_text()
    s2 = re.sub(r"/\* ===== DESIGN\.md locked token block.*?/\* ===== aliases", "/* ===== aliases", s, flags=re.S)
    s2 = re.sub(r"/\*.*?\*/|<!--.*?-->", "", s2, flags=re.S)
    s2 = re.sub(r'href="#[^"]*"|href\^="#[^"]*"|id="[^"]*"', "", s2)
    hits = re.findall(r"#[0-9a-fA-F]{3,8}\b|\brgba?\(|\bhsla?\(|\boklch\(|\boklab\(", s2)
    named = re.findall(r":\s*(?:white|black|red|blue|green|gray|grey|teal|navy|orange|yellow)\b", s2)
    out["hex"][f.name] = {"outside_token_block": hits + named, "hex_in_token_block": len(re.findall(r"#[0-9a-fA-F]{6}\b", s)) - 0}
    maps = re.findall(r'data-map="([^"]+)"', s)
    bad = [m for m in set(maps) if not (re.match(r"C(\d+)\b", m) and re.match(r"C(\d+)", m).group(1) in KNOWN_C) and not m.startswith(("M:", "LF-", "Streamlit"))]
    out["map"][f.name] = {"values": sorted(set(maps)), "unmapped": bad}

JS = """
() => {
  const parse = c => { let m = c.match(/rgba?\\(([^)]+)\\)/); if (m) { const p = m[1].split(/[ ,\\/]+/).filter(Boolean).map(Number); return [p[0], p[1], p[2], p.length > 3 ? p[3] : 1]; }
    m = c.match(/color\\(srgb ([^)]+)\\)/); if (m) { const p = m[1].split(/[ \\/]+/).filter(Boolean).map(Number); return [p[0]*255, p[1]*255, p[2]*255, p.length > 3 ? p[3] : 1]; } return null; };
  const blend = (f, b) => [0,1,2].map(i => f[i]*f[3] + b[i]*(1-f[3])).concat([1]);
  const lum = c => { const t = c.slice(0,3).map(v => { v/=255; return v <= .03928 ? v/12.92 : Math.pow((v+.055)/1.055, 2.4); }); return .2126*t[0] + .7152*t[1] + .0722*t[2]; };
  const bgOf = el => { const stack = []; for (let e = el; e; e = e.parentElement) { const c = parse(getComputedStyle(e).backgroundColor); if (c && c[3] > 0) { stack.push(c); if (c[3] >= 1) break; } }
    let b = [255,255,255,1]; stack.reverse().forEach(c => b = blend(c, b)); return b; };
  const res = []; const seen = new Set();
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (w.nextNode()) { const n = w.currentNode; if (!n.textContent.trim()) continue; const el = n.parentElement; if (seen.has(el)) continue; seen.add(el);
    const cs = getComputedStyle(el); if (cs.display === 'none' || cs.visibility === 'hidden') continue; if (el.closest('.mock-toggle,.lf-sr,.lf-top')) continue;
    let op = 1; for (let e = el; e; e = e.parentElement) op *= parseFloat(getComputedStyle(e).opacity);
    const disabled = !!el.closest('[disabled],.lf-disabled'); let fg = parse(cs.color); if (!fg) continue; fg = [fg[0], fg[1], fg[2], fg[3]*op];
    const bg = bgOf(el), f = blend(fg, bg); const r = (lum(f) + .05) > (lum(bg) + .05) ? (lum(f)+.05)/(lum(bg)+.05) : (lum(bg)+.05)/(lum(f)+.05);
    const size = parseFloat(cs.fontSize), bold = parseInt(cs.fontWeight) >= 700; const large = size >= 24 || (size >= 18.66 && bold);
    res.push({text: n.textContent.trim().slice(0, 40), ratio: +r.toFixed(2), need: large ? 3 : 4.5, size: +size.toFixed(1), disabled});
  }
  const q = s => document.querySelector(s);
  const marks = [...document.querySelectorAll('a[href^="#source-"]')].map(a => { const r = a.getBoundingClientRect(); return {size: getComputedStyle(a).fontSize, w: +r.width.toFixed(1), h: +r.height.toFixed(1)}; });
  const col = q('.lf-col'), cr = col.getBoundingClientRect(), cs2 = getComputedStyle(col);
  const prose = [...document.querySelectorAll('.lf-prose p, [data-testid="stCaptionContainer"] p, .lf-foryou-item p')].map(p => p.getBoundingClientRect().width);
  const sa = q('.lf-short-answer'); 
  return {contrast: res, marks, content_width: +(cr.width - parseFloat(cs2.paddingLeft) - parseFloat(cs2.paddingRight)).toFixed(1), max_prose_px: Math.max(0, ...prose),
    short_answer_font: sa ? getComputedStyle(sa).fontSize + ' ' + getComputedStyle(sa).fontFamily.split(',')[0] : null,
    primary_label_color: (q('[data-testid^="stBaseButton-primary"]') ? getComputedStyle(q('[data-testid^="stBaseButton-primary"]')).color : null),
    overflow_x: document.documentElement.scrollWidth > document.documentElement.clientWidth, h1_count: document.querySelectorAll('h1').length};
}
"""
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    for f in files:
        for theme in ("light", "dark"):
            ctx = b.new_context(viewport={"width": 1280, "height": 900}, color_scheme=theme); pg = ctx.new_page()
            pg.goto(f"file://{f}#{theme}-shot"); pg.wait_for_timeout(200)
            r = pg.evaluate(JS)
            fails = [c for c in r["contrast"] if c["ratio"] < c["need"] and not c["disabled"]]
            dis = [c for c in r["contrast"] if c["disabled"]]
            out["contrast"][f"{f.stem}-{theme}"] = {"texts": len(r["contrast"]), "min": min(c["ratio"] / (1 if c["need"] == 4.5 else 1) for c in r["contrast"] if not c["disabled"]), "fails": fails, "disabled_exempt": len(dis)}
            out["geometry"][f"{f.stem}-{theme}"] = {k: r[k] for k in ("marks", "content_width", "max_prose_px", "short_answer_font", "primary_label_color", "overflow_x", "h1_count")}
            ctx.close()
    b.close()
print(json.dumps(out, indent=1))
