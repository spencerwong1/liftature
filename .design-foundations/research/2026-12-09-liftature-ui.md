# Liftature UI redesign: design brief

**Summary:** A modern, clean, simple redesign of Liftature, a lifting Q&A tool that answers from open-access research, built to read as calm and credible.

**Date:** 2026-12-09 | **Status:** draft (palette direction added)

## Open questions
- Visual identity / design DNA: accent colour, typeface, logo (none exists beyond the name and a 🏋️ emoji)
- Exact accent colour (candidates: deep teal, oxblood/book-cloth red), kept restrained
- Phone layout: later pass, but how soon?

## Product
Users ask a gym question and get: a short answer from the papers, a "what this could mean for you" section built from their onboarding stats, an evidence line, and one collapsible block per paper (who was studied, what they did, what they found, authors' conclusion, limits, link to the paper). Example-question bubbles help people who don't know what to ask. Live progress steps show while it works. Onboarding collects weight, height, age, sex, activity, experience and goals, saved in the browser.

## Audience and job
Gym beginners and science-minded lifters. Job: get a trustworthy, plain-English answer to "what does the research actually say?" without reading the papers.

## Feel
Calm and credible: closer to a friendly journal or science magazine than a loud gym brand. Modern, clean, simple but effective. One restrained accent colour carries the gym side; the book-page and ink-navy palette carries the literature side. Trust cues (citations, caveats, evidence line) are the point of the product and must stay visible and easy to scan.

## Device and constraints
- Primary: desktop. Phone: a later pass.
- Stay in Streamlit (theme file plus targeted CSS). No rebuild for now; a new front end waits until accounts or a phone app.
- Must keep working: clickable superscript citations that scroll to the paper block, the live progress box, the example bubbles, the details menu.

## References
None named. Closest in spirit (suggested, not confirmed by the user): Examine, Our World in Data, Stripe docs.

## Decisions
- General answer leads; "for you" follows.
- Proper wordmark wanted instead of the emoji.

## Taste signals
- Modern, clean, simple.
- Dark mode wanted (light and dark themes both).
- Book-inspired palette because the product is about literature: light mode uses paper off-white, not yellowish or cream-heavy (about #FAF8F4, avoid anything close to #F5F1E6); text and dark surfaces in ink navy / navy-black (about #0F1B33 text, #0B1220 dark background); dark-mode text in a paper tone (about #EDE9DF). Must still read clean and modern, not antique.
