p='DESIGN.md';s=open(p).read()
# 1. Type section
a=s.index('## Type\n');b=s.index('## Colour strategy')
type_new='''## Type
Locked in Phase 3 (2026-12-09). Pairing is user-confirmed; the scale, measure and loading method below are the Phase 3 decisions.

**Font loading method: named system stacks, no network fetch, no self-hosting.** Charter ships with macOS and iOS. Windows has no Charter, so the stack falls through `"Palatino Linotype"` (ships with Windows) and then `Georgia`. This was checked: the 30px short answer wraps at the same width (51 characters on the first line) in Charter, Palatino and Georgia, so the fallback keeps the same shape (`.design-foundations/build/liftature-ui-phase-3-linelength.txt`). Self-hosted `[[theme.fontFaces]]` was rejected: it adds a binary asset and a flash of unstyled text for a stack that already holds up. Streamlit's `font` setting only takes generic names, `fontFaces` families or a `<name>:<url>` form, and its built-in "sans-serif" is a web font, so the stacks below are applied by minimal CSS on `.stApp` and headings (Phase 4 confirms whether `theme.font` accepts the stack string directly; if it does, use that and drop the CSS).

```css
:root {
  --font-serif: Charter, "Bitstream Charter", "Iowan Old Style", "Palatino Linotype", Palatino, Georgia, serif;
  --font-sans:  system-ui, -apple-system, "Segoe UI", "Helvetica Neue", sans-serif;

  /* scale: px, ratio about 1.25 from the 18px body; 12 and 14 are the quiet steps */
  --t-label: 12px;     /* uppercase tracked labels only, weight 700 (600 for source field labels) */
  --t-small: 14px;     /* captions, evidence line, "might not fit you", source meta, footer */
  --t-body: 18px;      /* answer prose, input text, buttons */
  --t-h2: 24px;        /* serif 600 */
  --t-answer: 30px;    /* serif 500, the dominant element */
  --t-wordmark: 36px;  /* serif 600 */

  --lh-body: 1.6;  --lh-small: 1.5;  --lh-h2: 1.3;  --lh-answer: 1.32;
  --measure: 32em;     /* max-width of any prose block: 576px at 18px */
}
```

| Role | Face | Size | Weight | Leading | Notes |
|------|------|------|--------|---------|-------|
| Wordmark name | serif | 36 | 600 | 1 | tracking +0.015em |
| Short answer | serif | 30 | 500 | 1.32 | tracking -0.005em; uses the full column (about 51 characters per line at 704px, right for display type); never wider than the column |
| h2 section heading | serif | 24 | 600 | 1.3 | |
| Body / answer prose / input | sans | 18 | 400 | 1.6 | `max-width: var(--measure)` |
| Small / caption / meta | sans | 14 | 400 | 1.5 | `max-width: var(--measure)` when it runs to a paragraph |
| Label | sans | 12 | 700 | 1.4 | uppercase, tracking 0.12em (0.08em for source field labels) |
| Citation mark | sans | 0.6em in the short answer (18px), 0.7em in prose (12.6px) | 600 | raised | the effective size never drops below 12px; hit area at least 24x24px |

**Line length decision.** Streamlit's column is about 704px. At 16px body that is 91-98 characters per line, and at 17px it is 84-91 (measured in headless Chrome, `liftature-ui-phase-3-linelength.txt`). The fix is both levers: body goes up to **18px** and prose blocks get **`max-width: 32em`** (576px). Measured result: 65-73 characters per line, average 68, in system-ui and also in Helvetica Neue and Arial (the wide fallbacks). That sits inside the 60-75 target. 16px with a max-width was rejected because 32em at 16px is 512px, a column that looks cramped inside a 704px page. In Streamlit set `theme.baseFontSize = 18` so native markdown and widgets match, and apply `--measure` to prose containers (`.stMarkdown p`, captions) by CSS. The short answer, the input row, source rows and footnote definition lists may use the full column or their own `max-width` (the input and sources keep the draft's 38-40rem).

- Weights: 400, 500, 600; 700 only for the 12px label.
- Uppercase tracked labels only for the 12px "Short answer" label and the source-row field labels.
- Body alignment: flush-left, ragged right, no justification, no hyphenation forced. Use `text-wrap: pretty` on prose and `text-wrap: balance` on h2 where supported.
- Numerals: tabular figures (`font-variant-numeric: tabular-nums`) on source numbers and the evidence line; the serif's default figures in the short answer.
- Differences from the Phase 2 starting steps: body 16 to 18, small 13 to 14, h2 22 to 24. The 30 / 36 steps and every weight and leading stay.

'''
s=s[:a]+type_new+s[b:]
# 2. token block + contrast
a=s.index('### Locked base token block (authoritative)');b=s.index('### Generator output (provenance, verbatim)')
tok='''### Locked base token block (authoritative)
Use this block. The generator output further down is provenance. Values marked `/* pin */` are user-pinned. Phase 3 replaced generated neutral steps 2-11 with hand-tuned, tinted ramps (see the change log below); pins, accent ramp and accent roles are unchanged from Phase 2.

```css
/* Liftature base tokens. Phase 2 lock, Phase 3 neutral/semantic update, 2026-12-09.
   Accent + functional ramps: palette.mjs --seed "#0A6464" --chroma balanced --harmony mono (exit 0)
   Neutrals 2-11: OKLCH-tuned in Phase 3 (.design-foundations/build/phase-3-tools/gen.mjs).
   Steps 1 and 12 of the neutral ramp and the accent roles are user pins. */
:root {                                   /* light */
  /* Paper-tinted surfaces (steps 2-5, hue 85, chroma 0.007-0.010), then ink-hued
     borders, controls and text (steps 6-11, hue 263, chroma 0.014-0.040) up to the ink pin. */
  --neutral-1: #FAF8F4;  /* pin: paper */
  --neutral-2: #f5f2ed;  --neutral-3: #efece7;  --neutral-4: #e9e6e0;  --neutral-5: #e1ded7;
  --neutral-6: #ced3dc;  --neutral-7: #bec4d0;  --neutral-8: #a3abba;  --neutral-9: #757f91;
  --neutral-10: #616c81; --neutral-11: #4f5b72;
  --neutral-12: #0F1B33; /* pin: ink */

  --accent-1: #f8fefe;  --accent-2: #f1fbfb;  --accent-3: #e0f6f5;  --accent-4: #cfefef;
  --accent-5: #bce8e7;  --accent-6: #a6dfde;  --accent-7: #8cd2d1;  --accent-8: #63bcbb;
  --accent-9: #59cccc;  --accent-10: #4bb8b7; --accent-11: #326e6e; --accent-12: #153433;

  /* functional colours: -text is for text, icons and borders (AA on bg, surface and its own -bg);
     -bg is the quiet tint behind a message. The -9 fills are not used on their own (they fail 3:1 on paper). */
  --error-3: #ffebe9;   --error-9: #e1524f;   --error-11: #974843;
  --success-3: #e0f8e0; --success-9: #5ad664; --success-11: #337437;
  --warning-3: #f9f0dd; --warning-9: #dbb155; --warning-11: #76602f;
  --info-3: #e3f3ff;    --info-9: #5baee5;    --info-11: #3d6886;
  --error: var(--error-11);     --error-bg: var(--error-3);
  --success: var(--success-11); --success-bg: var(--success-3);
  --warning: var(--warning-11); --warning-bg: var(--warning-3);
  --info: var(--info-11);       --info-bg: var(--info-3);

  /* semantic aliases */
  --background: var(--neutral-1);
  --surface: var(--neutral-2);            /* now visibly distinct from paper */
  --surface-hover: var(--neutral-3);
  --surface-active: var(--neutral-4);
  --border-subtle: var(--neutral-6);      /* hairlines (decorative, 1.42:1 by design) */
  --border: var(--neutral-7);             /* dividers (decorative) */
  --control-border: var(--neutral-9);     /* inputs, pills, secondary buttons: >= 3:1 on bg, surface, hover */
  --text: var(--neutral-12);
  --text-secondary: var(--neutral-11);    /* ink-hued; captions, evidence line, "might not fit you" */
  --accent: #0A6464;        /* pin: user-approved teal, hue 194.8 (darker than accent-11) */
  --accent-hover: #084F4F;  /* pin: user-approved, same hue */
  --on-accent: #FAF8F4;     /* paper, never #FFFFFF */
  --accent-text: var(--accent);
  --accent-bg-subtle: var(--accent-3);
  --focus: var(--text);
}

[data-theme="dark"] {                     /* dark */
  /* Navy-tinted throughout (hue 263, chroma 0.022-0.034) from the ground pin up to the paper-tone text pin. */
  --neutral-1: #0B1220;  /* pin: navy-black ground */
  --neutral-2: #101725;  --neutral-3: #161e2d;  --neutral-4: #1d2535;  --neutral-5: #252e3f;
  --neutral-6: #30394b;  --neutral-7: #3e485a;  --neutral-8: #596477;  --neutral-9: #6e798e;
  --neutral-10: #8590a3; --neutral-11: #b6becc;
  --neutral-12: #EDE9DF; /* pin: paper-tone text */

  --accent-1: #101413;  --accent-2: #141b1b;  --accent-3: #142625;  --accent-4: #142f2f;
  --accent-5: #0f3a39;  --accent-6: #054545;  --accent-7: #005454;  --accent-8: #006f6f;
  --accent-9: #59cccc;  --accent-10: #74dfde; --accent-11: #88c4c4; --accent-12: #cdf0ef;

  --error-3: #331a18;   --error-9: #e1524f;   --error-11: #f49c95;
  --success-3: #152715; --success-9: #5ad664; --success-11: #88cb8a;
  --warning-3: #282113; --warning-9: #dbb155; --warning-11: #cdb482;
  --info-3: #17242d;    --info-9: #5baee5;    --info-11: #90bedf;
  --error: var(--error-11);     --error-bg: var(--error-3);
  --success: var(--success-11); --success-bg: var(--success-3);
  --warning: var(--warning-11); --warning-bg: var(--warning-3);
  --info: var(--info-11);       --info-bg: var(--info-3);

  --background: var(--neutral-1);
  --surface: var(--neutral-2);
  --surface-hover: var(--neutral-3);
  --surface-active: var(--neutral-4);
  --border-subtle: var(--neutral-6);
  --border: var(--neutral-7);
  --control-border: var(--neutral-9);
  --text: var(--neutral-12);
  --text-secondary: var(--neutral-11);
  --accent: #5CC4BA;        /* pin: user-approved teal, hue 186.9 (greener than generated #59cccc, further from cyan) */
  --accent-hover: #7AD4CB;  /* pin: user-approved */
  --on-accent: #0B1220;
  --accent-text: var(--accent);
  --accent-bg-subtle: var(--accent-3);
  --focus: var(--text);
}
```

### Phase 3 change log (lock intact)
Changed: the Type section (scale, measure, loading method); neutral steps 2-11 in both themes; `--surface` now points to step 2 (was 3) and `--surface-hover` to step 3 (was 4), with new `--surface-active` (step 4); `--text-secondary` is now ink-hued (light #4f5b72, was grey #60636a; dark #b6becc); `--control-border` in dark moved from step 10 to step 9 (#6e798e, 4.27:1); added `--error`, `--success`, `--warning`, `--info` and their `-bg` aliases. Unchanged: every user pin (#FAF8F4, #0F1B33, #0B1220, #EDE9DF, accent #0A6464 / #5CC4BA and hovers), the accent ramp, the functional ramp values, all of Direction, Signature move, Wordmark and Motion.
Fixed hand-offs: light step 2 no longer equals paper; dark steps 2-8 are navy, not grey; the ramp is monotonic in both themes (contrast against the ground rises 1.00, 1.05, 1.11, 1.17, 1.27, 1.42, 1.65, 2.18, 3.81, 4.99, 6.44, 16.16 in light; 1.00 to 15.44 in dark).

### Contrast: assembled locked set (pins included)
Computed WCAG 2.x ratios (`.design-foundations/build/phase-3-tools/check3.mjs`, exit 0, 88/88 PASS). Full per-pair report for both themes: `.design-foundations/build/liftature-ui-phase-3-contrast-report.txt`. Highlights (light / dark):

| Pair | Light | Dark | Target |
|------|-------|------|--------|
| text on background | 16.16 | 15.44 | 7 |
| text on surface / hover / active | 15.0+ | 13.0+ | 4.5 (7 on surface) |
| text-secondary on background | 6.44 | 10.01 | 4.5 |
| text-secondary on surface-active (worst case) | 5.49 | 8.20 | 4.5 |
| text-secondary on accent-bg-subtle (landing wash) | checked | checked | 4.5 |
| accent (citation mark, link, label) on background | 6.56 | 8.97 | 4.5 |
| accent on surface-hover and accent-bg-subtle | 5.90 / 6.18 | 8.00 / 7.54 | 4.5 |
| on-accent on accent and accent-hover | 6.56 / 8.83 | 8.97 / 10.79 | 4.5 |
| control-border on background / surface / hover (non-text) | 3.81 / 3.62 / 3.43 | 4.27 / 4.09 / 3.81 | 3 |
| accent as fill, rule, plates, focus (non-text) | 6.56 | 8.97 | 3 |
| error, success, warning, info text on bg, surface and own tint | all at or above 4.5 | all at or above 4.5 | 4.5 |
| error, success, warning, info as icon or border on bg | all at or above 3 | all at or above 3 | 3 |
| hairline / divider (decorative) | 1.42 / 1.65 | 1.62 / 2.03 | none (informational) |

Rule from this: hairlines and dividers are decorative and carry no information, so they have no WCAG target. Anything that marks an interactive boundary (input, pill, secondary button) uses `--control-border`. Disabled controls are exempt from contrast under WCAG; keep them at `--text-secondary` on `--surface` anyway.

'''
s=s[:a]+tok+s[b:]
s=s.replace('Run 1: accent and functional ramps. The `neutral-*` lines of this run are superseded by run 2','Run 1: accent and functional ramps. The `neutral-*` and `surface` lines of this run are superseded (by run 2 in Phase 2, then by the Phase 3 tuned ramps above)')
s=s.replace('Run 2: neutral ramp (ink seed). Neutral lines and contrast report shown; its accent lines are unused.','Run 2: neutral ramp (ink seed). Superseded in Phase 3: its steps 2-11 were near-grey and non-monotonic at 9-11. Kept as provenance only.')
# 3. surfaces / open questions
s=s.replace('- Fonts are system stacks (no network fetch); Phase 3 records the Streamlit font-setting method.','- Fonts are system stacks (no network fetch); loading method recorded in Type (Phase 3). Streamlit `theme.baseFontSize = 18`; prose capped at `--measure` by CSS.')
a=s.index('- Phase 3: tint neutral steps');b=s.index('- Phase 4: can Streamlit host')
s=s[:a]+'- Phase 3 (resolved): neutrals tinted, type scale and body size set for 65-73 characters per line, Charter fallback checked.\n- Phase 4: confirm in the running app that `theme.font` accepts the system stacks (else apply them by CSS on `.stApp` and headings), that `baseFontSize = 18` does not oversize widgets, and that `--measure` lands on the prose blocks.\n'+s[b:]
open(p,'w').write(s)
