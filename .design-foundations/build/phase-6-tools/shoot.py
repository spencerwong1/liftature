#!/usr/bin/env python3
"""Render every mocks/final-*.html in light and dark (one page at a time), save PNGs, report console errors and external requests."""
import pathlib, sys, json
from playwright.sync_api import sync_playwright
ROOT = pathlib.Path(__file__).resolve().parents[3]; M = ROOT / "mocks"
names = sys.argv[1:] or sorted(p.stem for p in M.glob("final-*.html"))
report = {}
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    for n in names:
        for theme in ("light", "dark"):
            ctx = b.new_context(viewport={"width": 1280, "height": 900}, color_scheme=theme, device_scale_factor=1)
            pg = ctx.new_page(); errs = []; ext = []
            pg.on("console", lambda m: errs.append(m.text) if m.type in ("error", "warning") else None)
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.on("request", lambda r: ext.append(r.url) if not r.url.startswith(("file:", "data:")) else None)
            pg.goto(f"file://{M}/{n}.html#{theme}-shot"); pg.wait_for_timeout(250)
            pg.screenshot(path=str(M / f"{n}-{theme}.png"), full_page=True)
            report[f"{n}-{theme}"] = {"console": errs, "external": ext}
            ctx.close()
    b.close()
print(json.dumps(report, indent=1))
