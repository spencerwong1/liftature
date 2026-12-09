#!/usr/bin/env python3
"""Interaction evidence on final-answer.html (light): focus rings, citation click opens + targets source, hover cues, popover keyboard order."""
import pathlib, json
from playwright.sync_api import sync_playwright
M = pathlib.Path(__file__).resolve().parents[3] / "mocks"
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome"); res = {}
    for theme in ("light", "dark"):
        pg = b.new_context(viewport={"width": 1280, "height": 900}, color_scheme=theme).new_page()
        pg.goto(f"file://{M}/final-answer.html#{theme}-shot")
        r = {}
        pg.focus('a[href="#source-1"]'); pg.keyboard.press("Shift+Tab"); pg.keyboard.press("Tab")
        r["mark_focus_outline"] = pg.evaluate("(() => { const s = getComputedStyle(document.activeElement); return s.outlineStyle + ' ' + s.outlineWidth + ' ' + s.outlineOffset; })()")
        r["mark_hit_area_px"] = pg.evaluate("(() => { const a = document.querySelector('a[href=\"#source-1\"]'); const r = a.getBoundingClientRect(); const x = getComputedStyle(a, '::after'); return [+(r.width - parseFloat(x.left) - parseFloat(x.right)).toFixed(1), +(r.height - parseFloat(x.top) - parseFloat(x.bottom)).toFixed(1)]; })()")
        pg.click('a[href="#source-2"]'); pg.wait_for_timeout(100)
        r["click_mark2_opens_source2"] = pg.evaluate("document.querySelector('.st-key-source-2 details').open")
        r["wash_animation"] = pg.evaluate("getComputedStyle(document.querySelector('.st-key-source-2 summary'), '::before').animationName")
        pg.focus('.st-key-source-3 summary'); pg.keyboard.press("Shift+Tab"); pg.keyboard.press("Tab")
        r["row_focus_outline"] = pg.evaluate("(() => { const s = getComputedStyle(document.activeElement); return document.activeElement.tagName + ' ' + s.outlineStyle + ' ' + s.outlineWidth; })()")
        pg.hover('.st-key-source-3 summary')
        r["row_hover"] = pg.evaluate("(() => { const s = document.querySelector('.st-key-source-3 summary'); const c = getComputedStyle(s); return {bg: c.backgroundColor, title_decoration: getComputedStyle(s.querySelector('.lf-rowlabel')).textDecorationLine}; })()")
        pg.keyboard.press("Enter") 
        res[theme] = r; pg.context.close()
    b.close()
print(json.dumps(res, indent=1))
