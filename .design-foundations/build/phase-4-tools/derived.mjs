// Phase 4: contrast of colours Streamlit DERIVES (read from the 1.68 frontend source) and of the
// colour-neutral CSS items, against the locked Phase 3 tokens. Exit 1 if any required pair fails.
const hex = h => [1,3,5].map(i => parseInt(h.slice(i,i+2),16));
const lin = c => { c/=255; return c<=.04045 ? c/12.92 : ((c+.055)/1.055)**2.4; };
const L = ([r,g,b]) => .2126*lin(r)+.7152*lin(g)+.0722*lin(b);
const cr = (a,b) => { const x=L(a), y=L(b); return (Math.max(x,y)+.05)/(Math.min(x,y)+.05); };
const over = (fg, bg, a) => fg.map((c,i)=>Math.round(c*a+bg[i]*(1-a)));   // fg at alpha a over opaque bg, quantised to 8 bits like a browser
const mix = (a,b,t) => a.map((c,i)=>c*(1-t)+b[i]*t);
const toHsl=([r,g,b])=>{r/=255;g/=255;b/=255;const mx=Math.max(r,g,b),mn=Math.min(r,g,b),l=(mx+mn)/2;if(mx===mn)return[0,0,l];const d=mx-mn,s=l>.5?d/(2-mx-mn):d/(mx+mn);let h=mx===r?(g-b)/d+(g<b?6:0):mx===g?(b-r)/d+2:(r-g)/d+4;return[h*60,s,l];};
const fromHsl=([h,s,l])=>{const a=s*Math.min(l,1-l),f=n=>{const k=(n+h/30)%12;return l-a*Math.max(-1,Math.min(k-3,9-k,1));};return[f(0),f(8),f(4)].map(x=>Math.round(Math.max(0,Math.min(1,x))*255));};
const lightness=(c,d)=>{const [h,s,l]=toHsl(c);return fromHsl([h,s,l-d]);};   // Streamlit L(e,t)
const T = {
  light:{bg:'#FAF8F4',sec:'#f5f2ed',text:'#0F1B33',accent:'#0A6464',onAccent:'#FAF8F4',accentHover:'#084F4F',wash:'#e0f6f5',ctl:'#757f91',txt2:'#4f5b72',err:'#974843'},
  dark: {bg:'#0B1220',sec:'#101725',text:'#EDE9DF',accent:'#5CC4BA',onAccent:'#0B1220',accentHover:'#7AD4CB',wash:'#142625',ctl:'#6e798e',txt2:'#b6becc',err:'#f49c95'},
};
let fails = 0;
const row = (theme, name, ratio, target) => { const ok = ratio >= target; if(!ok) fails++; console.log(`${ok?'PASS':'FAIL'}  [${theme}] ${name}: ${ratio.toFixed(2)}:1 (target ${target})`); };
for (const [th, t] of Object.entries(T)) {
  const bg=hex(t.bg), sec=hex(t.sec), tx=hex(t.text), ac=hex(t.accent);
  console.log(`\n== ${th}: colours Streamlit derives from textColor / backgroundColor / secondaryBackgroundColor ==`);
  // caption: element opacity 0.6 (opacities.secondary); placeholder: fadedText70 = text at alpha 0.7; muted icons: fadedText60
  // Streamlit default caption (opacity 0.6) is informational: it is replaced by LF-4 below.
  console.log(`      (info) Streamlit default caption, text at opacity 0.6: ${cr(over(tx,bg,.6),bg).toFixed(2)}:1 on background, ${cr(over(tx,sec,.6),sec).toFixed(2)}:1 on surface ${cr(over(tx,bg,.6),bg)<4.5?'-> below 4.5, so LF-4 replaces it':''}`);
  row(th,'caption after LF-4 (currentColor 70%) on background', cr(over(tx,bg,.7),bg), 4.5);
  row(th,'caption after LF-4 (currentColor 70%) on surface',    cr(over(tx,sec,.7),sec), 4.5);
  row(th,'caption after LF-4 (currentColor 70%) on landing wash', cr(over(tx,hex(t.wash),.7),hex(t.wash)), 4.5);
  row(th,'field label --lf-quiet (currentColor 70%), 12px, on background', cr(over(tx,bg,.7),bg), 4.5);
  row(th,'LF-20 placeholder (currentColor 70%, same as fadedText70) on surface (input fill = secondaryBg)', cr(over(tx,sec,.7),sec), 4.5);
  row(th,'input text (bodyText) on surface', cr(tx,sec), 4.5);
  // expander summary: open = bgMix; hover = darkenedBgMix15
  const bgMix = mix(bg,sec,.5);
  const lightBg = L(bg)>.5;
  const dm100 = lightBg ? lightness(bgMix,.3) : lightness(bgMix,-.6);
  const hover = over(dm100,bg,.15);
  row(th,'text on summary hover bg (darkenedBgMix15)', cr(tx,hover), 4.5);
  const press = over(dm100,bg,.25);
  row(th,'text on summary pressed bg (darkenedBgMix25)', cr(tx,press), 4.5);
  row(th,'accent numeral on summary hover bg', cr(ac,hover), 4.5);
  row(th,'accent numeral on summary pressed bg', cr(ac,press), 4.5);
  row(th,'gray text (text-secondary) on summary hover bg', cr(hex(t.txt2),hover), 4.5);
  row(th,'text on bgMix (summary when open)', cr(tx,bgMix), 4.5);
  row(th,'control-border (borderColor) on background (non-text)', cr(hex(t.ctl),bg), 3);
  row(th,'control-border on surface (input fill)', cr(hex(t.ctl),sec), 3);
  // Streamlit's own focus ring = primary at 50% alpha, 0.2rem: what it would give if left alone
  console.log(`      (info) Streamlit default focus ring (primary at 50% over bg) = ${cr(over(ac,bg,.5),bg).toFixed(2)}:1 ${cr(over(ac,bg,.5),bg)<3?'-> below 3:1, so LF-7 replaces it':''}`);
  row(th,'LF-7 focus ring: currentColor (text) on background (non-text)', cr(tx,bg), 3);
  row(th,'LF-7 focus ring on a link: accent on background (non-text)', cr(ac,bg), 3);
  row(th,'LF-7 focus ring on a link: accent on landing wash (non-text)', cr(ac,hex(t.wash)), 3);
  // pills active: primary text on primary at 10% over bg
  row(th,'pill selected: accent text on accent at 10% over bg', cr(ac, over(ac,bg,.1)), 4.5);
  row(th,'pill rest: text on bg', cr(tx,bg), 4.5);
  // primary button
  // LF-19 realised row fills (CSS-only --surface-hover / --surface-active): currentColor 5% / 8% over the ground
  const h5 = over(tx,bg,.05), p8 = over(tx,bg,.08);
  const tokH = hex(th==='light'?'#efece7':'#161e2d'), tokP = hex(th==='light'?'#e9e6e0':'#1d2535');
  console.log(`      (info) LF-19 fills as rendered: hover ${h5.join(',')} (token ${tokH.join(',')}), pressed ${p8.join(',')} (token ${tokP.join(',')})`);
  row(th,'LF-19 text on row hover fill (currentColor 5% over bg)', cr(tx,h5), 4.5);
  row(th,'LF-19 text on row pressed fill (currentColor 8% over bg)', cr(tx,p8), 4.5);
  row(th,'LF-19 accent numeral on hover fill', cr(ac,h5), 4.5);
  row(th,'LF-19 accent numeral on pressed fill', cr(ac,p8), 4.5);
  row(th,'LF-19 text-secondary (gray meta) on hover fill', cr(hex(t.txt2),h5), 4.5);
  row(th,'LF-19 text-secondary (gray meta) on pressed fill', cr(hex(t.txt2),p8), 4.5);
  row(th,'LF-19 focus ring (currentColor) on hover fill (non-text)', cr(tx,h5), 3);
  console.log(`      (info) locked --surface-hover would give text ${cr(tx,tokH).toFixed(2)}:1, --surface-active ${cr(tx,tokP).toFixed(2)}:1`);
  // LF-21 chevron at rest (currentColor 70%) and LF-18 chevron on hover/focus (accent), both non-text >= 3
  const chev = over(tx,bg,.7);
  row(th,'LF-21 chevron at rest (currentColor 70%) on background (non-text)', cr(chev,bg), 3);
  row(th,'LF-21 chevron at rest on the landing wash (non-text)', cr(over(tx,hex(t.wash),.7),hex(t.wash)), 3);
  console.log(`      (info) locked --chevron (text-secondary) on background ${cr(hex(t.txt2),bg).toFixed(2)}:1 vs LF-21 ${cr(chev,bg).toFixed(2)}:1`);
  row(th,'LF-18 chevron on hover: accent on LF-19 hover fill (non-text)', cr(ac,h5), 3);
  row(th,'LF-18 chevron on press: accent on LF-19 pressed fill (non-text)', cr(ac,p8), 3);
  row(th,'LF-18 chevron on focus: accent on background (non-text)', cr(ac,bg), 3);
  row(th,'LF-18 chevron on hover over the landing wash: accent on wash (non-text)', cr(ac,hex(t.wash)), 3);
  // LF-17 input focus ring (outside the field, on the page ground), colour-neutral currentColor = text
  row(th,'LF-17 input focus ring: currentColor (text) on background (non-text)', cr(tx,bg), 3);
  row(th,'LF-17 input focus ring: currentColor on the input fill (ring sits 2px off the edge, on the ground; check the fill too)', cr(tx,sec), 3);
  console.log(`      (info) Streamlit default input focus = border to primary, or ring at 50%: ${cr(over(ac,bg,.5),bg).toFixed(2)}:1 on background${cr(over(ac,bg,.5),bg)<3?' -> below 3:1, so LF-17 adds the ring':''}`);
  // LF-0b neutral fallback (no light-dark()): accent = currentColor 85%, hover = currentColor, wash = currentColor 10%
  const fbWash = over(tx,bg,.10);
  console.log(`      (info) LF-0b: without light-dark() the accent becomes ink-tinted (no teal hue) but stays legible: ${cr(over(tx,bg,.85),bg).toFixed(2)}:1 on background`);
  row(th,'LF-0b fallback accent (currentColor 85%) as text on background', cr(over(tx,bg,.85),bg), 4.5);
  row(th,'LF-0b fallback accent as wordmark plate / rule (non-text) on background', cr(over(tx,bg,.85),bg), 3);
  row(th,'LF-0b fallback text on fallback wash (currentColor 10%)', cr(tx,fbWash), 4.5);
  row(th,'LF-0b fallback accent text on fallback wash', cr(over(tx,fbWash,.85),fbWash), 4.5);
  row(th,'LF-0b fallback caption (currentColor 70%) on fallback wash', cr(over(tx,fbWash,.70),fbWash), 4.5);
  row(th,'LF-0b fallback hover link (currentColor) on background', cr(tx,bg), 4.5);
  // component-table substitutions the CSS makes for locked aliases (documented in DESIGN.md)
  console.log(`      (info) --helper-text token on surface ${cr(hex(t.txt2),sec).toFixed(2)}:1 vs LF-4 currentColor 70% ${cr(over(tx,sec,.7),sec).toFixed(2)}:1`);
  console.log(`      (info) --control-border token on background ${cr(hex(t.ctl),bg).toFixed(2)}:1 vs LF-14 popover edge currentColor 60% ${cr(over(tx,bg,.6),bg).toFixed(2)}:1`);
  console.log(`      (info) Streamlit's own derived hover fill (kept only if LF-19 ever loses on specificity): text ${cr(tx,hover).toFixed(2)}:1, locked --surface-hover would give ${cr(tx,hex(th==='light'?'#efece7':'#161e2d')).toFixed(2)}:1`);
  row(th,'primary button: on-accent text on accent', cr(hex(t.onAccent),ac), 4.5);
  row(th,'primary button: on-accent text on accent-hover (pinned)', cr(hex(t.onAccent),hex(t.accentHover)), 4.5);
  row(th,'primary button inset focus ring (on-accent on accent, non-text)', cr(hex(t.onAccent),ac), 3);
  const white=[255,255,255];
  console.log(`      (info) Streamlit default white label on accent = ${cr(white,ac).toFixed(2)}:1 ${cr(white,ac)<4.5?'-> FAILS, so the label colour must be overridden':''}`);
  // colour-neutral CSS items (currentColor = text colour on a page-ground)
  const hair = over(tx,bg,.18);
  console.log(`      (info, decorative) hairline currentColor 18% on bg = ${cr(hair,bg).toFixed(2)}:1 (locked --border-subtle: ${th==='light'?'1.42':'1.62'})`);
  row(th,'accent on landing wash (accent-3)', cr(ac,hex(t.wash)), 4.5);
  row(th,'text-secondary on landing wash', cr(hex(t.txt2),hex(t.wash)), 4.5);
  row(th,'text on landing wash', cr(tx,hex(t.wash)), 4.5);
  // popover edge: neutral border = currentColor mixed at p
  for (const p of [.45,.55,.6]) console.log(`      (info) popover edge currentColor ${p*100}% over bg = ${cr(over(tx,bg,p),bg).toFixed(2)}:1`);
  row(th,'LF-14 popover edge: currentColor 60% over bg (non-text)', cr(over(tx,bg,.6),bg), 3);
  console.log(`      (info) link-to-body ${cr(ac,tx).toFixed(2)}:1 (<3 so underline at rest is required)`);
}
console.log(`\n${fails===0?'ALL REQUIRED PAIRS PASS':fails+' FAIL(S)'}`);
process.exit(fails?1:0);
