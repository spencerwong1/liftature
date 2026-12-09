"""Click a citation in a real browser and check the source isn't hidden by the top bar.

Start the app first (streamlit run src/app.py), then:
    python tests/ui_check.py            # runs invisibly
    python tests/ui_check.py --headed   # watch it happen
Asks one real question, so it costs a fraction of a cent and counts towards the daily limit.
"""

import sys

from playwright.sync_api import expect, sync_playwright

URL = "http://localhost:8501"
headed = "--headed" in sys.argv

with sync_playwright() as p:
    browser = p.chromium.launch(headless=not headed, slow_mo=500 if headed else 0)
    page = browser.new_page(viewport={"width": 1200, "height": 300})  # short, so the jump has to scroll under the bar
    page.goto(URL)

    for label, value in (("Weight (kg)", "70"), ("Height (cm)", "175"), ("Age", "21")):
        page.get_by_label(label).fill(value)
        page.get_by_label(label).press("Tab")
    page.get_by_role("button", name="Continue").click()

    page.get_by_label("Your question").fill("How long should I rest between sets?")
    page.get_by_role("button", name="Ask").click()

    citation = page.locator('a[href^="#source-"]').first
    citation.wait_for(timeout=120_000)  # links appear once the answer has finished

    target = citation.get_attribute("href")
    pages_before = len(browser.contexts[0].pages)
    citation.click()
    page.wait_for_timeout(1500)  # let the scroll finish

    assert len(browser.contexts[0].pages) == pages_before, "the citation opened a new tab"
    expect(page.get_by_text("Evidence:")).to_be_visible()
    anchor = page.locator(target)
    entry_top = anchor.evaluate(
        "e => e.closest('[data-testid=stElementContainer]').nextElementSibling.getBoundingClientRect().top"
    )
    banner_bottom = page.locator("header").first.bounding_box()["height"]
    scrolled = page.evaluate(
        "Math.max(...[...document.querySelectorAll('*')].map(e => e.scrollTop))"
    )
    page.screenshot(path="tests/citation.png")
    assert page.locator('sup a[href^="#source-"]').count(), "citations are not superscript"
    print(f"source top: {entry_top:.0f}px, banner bottom: {banner_bottom:.0f}px, scrolled: {scrolled:.0f}px")
    assert entry_top >= banner_bottom, "the source is hidden behind the top bar"
    assert entry_top < 300, "the source is off the bottom of the screen"
    print("PASS")
    browser.close()
