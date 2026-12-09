import {cr} from '../phase-2-tools/c.mjs';
import {ramps} from './gen.mjs';
const base={
light:{n1:'#FAF8F4',n12:'#0F1B33',accent:'#0A6464',accentHover:'#084F4F',onAccent:'#FAF8F4',accentSubtle:'#e0f6f5',
 err:'#974843',errBg:'#ffebe9',ok:'#337437',okBg:'#e0f8e0',warn:'#76602f',warnBg:'#f9f0dd',info:'#3d6886',infoBg:'#e3f3ff'},
dark:{n1:'#0B1220',n12:'#EDE9DF',accent:'#5CC4BA',accentHover:'#7AD4CB',onAccent:'#0B1220',accentSubtle:'#142625',
 err:'#f49c95',errBg:'#331a18',ok:'#88cb8a',okBg:'#152715',warn:'#cdb482',warnBg:'#282113',info:'#90bedf',infoBg:'#17242d'}};
const T={};
for(const m of ['light','dark']){const n={1:base[m].n1,12:base[m].n12};ramps[m].forEach((h,i)=>n[i+2]=h);
 T[m]={...base[m],bg:n[1],surface:n[2],surfaceHover:n[3],surfaceActive:n[4],hair:m==='light'?n[6]:n[6],border:n[7],ctrl:n[9],text:n[12],text2:n[11],n,
  chevron:n[11],chevronHover:base[m].accent,placeholder:n[11],helper:n[11],label:n[12],tooltipBg:n[12],tooltipText:n[1],popoverBg:n[1],popoverText:n[12],focus:n[12]};}
// [fg,bg,target,note]
const pairs=[
['text','bg',7,'body text'],['text','surface',7,'body on surface'],['text','surfaceHover',4.5],['text','surfaceActive',4.5],['text','accentSubtle',4.5,'text in citation landing wash'],
['text2','bg',4.5,'muted caption, evidence line, might-not-fit'],['text2','surface',4.5],['text2','surfaceHover',4.5],['text2','surfaceActive',4.5],['text2','accentSubtle',4.5,'muted text in landing wash'],
['accent','bg',4.5,'citation superscript, links, labels, numerals'],['accent','surface',4.5],['accent','surfaceHover',4.5,'citation hover'],['accent','surfaceActive',4.5],['accent','accentSubtle',4.5,'citation numeral in landing wash'],
['accentHover','bg',4.5,'link hover'],
['onAccent','accent',4.5,'Ask button label'],['onAccent','accentHover',4.5,'Ask button hover label'],
['ctrl','bg',3,'NON-TEXT input/pill/button border'],['ctrl','surface',3,'NON-TEXT control border on surface'],['ctrl','surfaceHover',3,'NON-TEXT control border hover'],
['accent','bg',3,'NON-TEXT button fill, plates, 2px rule, focus'],['accent','surface',3,'NON-TEXT accent on surface'],['accent','accentSubtle',3,'NON-TEXT accent rule in wash'],
['text','bg',3,'NON-TEXT focus ring (uses --text)'],
['accentHover','surface',4.5,'link hover on surface'],['accentHover','surfaceHover',4.5,'link hover on row hover'],['accentHover','accentSubtle',4.5,'link hover in landing wash'],
// Review fix (DW-3.2 amended): clickable source rows identified by chevron + title + hover + focus-visible
['chevron','bg',3,'NON-TEXT expander chevron (--chevron = text-secondary) on bg'],['chevron','surface',3,'NON-TEXT chevron on surface'],['chevron','surfaceHover',3,'NON-TEXT chevron on row hover bg'],['chevron','surfaceActive',3,'NON-TEXT chevron on row pressed bg'],
['chevronHover','surfaceHover',3,'NON-TEXT chevron hover colour (accent) on row hover bg'],['chevronHover','bg',3,'NON-TEXT chevron hover colour on bg'],
['text','surfaceHover',4.5,'row title text on row hover background'],['text','bg',4.5,'row title text on bg (rest)'],['text','surfaceActive',4.5,'row title on pressed row'],
['accentHover','surfaceHover',4.5,'row title if styled as link on row hover'],
['focus','bg',3,'NON-TEXT focus-visible ring (2px --focus, 2px offset) on bg'],['focus','surface',3,'NON-TEXT focus ring on surface'],['focus','surfaceHover',3,'NON-TEXT focus ring on hovered row'],['focus','surfaceActive',3,'NON-TEXT focus ring on pressed row'],['focus','accentSubtle',3,'NON-TEXT focus ring in landing wash'],
// Review fix (finding 2): placeholder and Streamlit-internal text
['placeholder','bg',4.5,'input placeholder on bg-coloured input'],['placeholder','surface',4.5,'input placeholder on surface-coloured input'],['placeholder','surfaceHover',4.5,'placeholder on hovered input'],
['helper','bg',4.5,'Streamlit helper/caption text on bg'],['helper','surface',4.5,'helper text on surface'],['helper','popoverBg',4.5,'helper text inside popover'],
['label','bg',4.5,'widget label on bg'],['label','surface',4.5,'widget label on surface'],
['tooltipText','tooltipBg',4.5,'tooltip text on inverted tooltip bg'],
['popoverText','popoverBg',4.5,'popover text on popover bg'],['popoverText','surfaceHover',4.5,'popover item hover'],
['ctrl','popoverBg',3,'NON-TEXT popover border'],
// Review fix (finding 5): citation marks, accent as small text
['accent','bg',4.5,'citation mark in short answer (30px serif, mark 18px, weight 600; below 18.66px bold so held to 4.5)'],['accent','bg',4.5,'citation mark in 18px prose (mark 12.6px, weight 600, small text)'],
['border','bg',1.2,'decorative divider (informational, no WCAG target)'],['hair','bg',1.1,'decorative hairline (informational, no WCAG target)'],
['err','bg',4.5,'error text'],['err','surface',4.5],['err','errBg',4.5,'error text on its tint'],['err','bg',3,'NON-TEXT error icon/border'],
['ok','bg',4.5,'success text'],['ok','surface',4.5],['ok','okBg',4.5],['ok','bg',3,'NON-TEXT success icon/border'],
['warn','bg',4.5,'warning text'],['warn','surface',4.5],['warn','warnBg',4.5],['warn','bg',3,'NON-TEXT warning icon/border'],
['info','bg',4.5,'info text'],['info','surface',4.5],['info','infoBg',4.5],['info','bg',3,'NON-TEXT info icon/border'],
];
let fail=0,out=[],tot=0;
for(const m of ['light','dark']){
 const n=T[m].n;let mono=true;for(let i=1;i<12;i++){const a=cr(n[i],n[1]);}
 // monotonic luminance check: contrast vs bg must be non-decreasing along the ramp
 const seq=[];for(let i=1;i<=12;i++)seq.push(cr(n[i],n[1]));
 for(let i=1;i<12;i++)if(seq[i]<seq[i-1]-1e-9)mono=false;
 out.push(`${mono?'PASS':'FAIL'}  [${m}] neutral ramp 1-12 monotonic in contrast vs ground: ${seq.map(x=>x.toFixed(2)).join(' ')}`);if(!mono)fail++;tot++;
 for(const [f,b,t,note] of pairs){const r=cr(T[m][f],T[m][b]);const p=r>=t;if(!p)fail++;tot++;out.push(`${p?'PASS':'FAIL'}  [${m}] ${f} ${T[m][f]} on ${b} ${T[m][b]}: ${r.toFixed(2)}:1 (target ${t}:1)${note?'  '+note:''}`)}}
console.log(out.join('\n'));console.log(`\n${tot-fail}/${tot} PASS`);
process.exit(fail?2:0);
