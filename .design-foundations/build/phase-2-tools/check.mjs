import {cr} from './c.mjs';
const T={
 light:{bg:'#FAF8F4',text:'#0F1B33',text2:'#60636a',surface:'#eff0f3',surfaceHover:'#e6e8ec',hair:'#cfd2d9',ctrl:'#666c77',accent:'#0A6464',accentHover:'#084F4F',onAccent:'#FAF8F4',accentSubtle:'#e0f6f5',err:'#974843',ok:'#337437',warn:'#76602f',info:'#3d6886'},
 dark:{bg:'#0B1220',text:'#EDE9DF',text2:'#b4b7be',surface:'#212224',surfaceHover:'#292a2d',hair:'#393c41',ctrl:'#787d88',accent:'#5CC4BA',accentHover:'#7AD4CB',onAccent:'#0B1220',accentSubtle:'#142625',err:'#f49c95',ok:'#88cb8a',warn:'#cdb482',info:'#90bedf'}};
const pairs=[['text','bg',7],['text2','bg',4.5],['text','surface',4.5],['text','surfaceHover',4.5],['text2','surfaceHover',4.5],['accent','bg',4.5],['accent','surfaceHover',4.5],['accent','accentSubtle',4.5],['text','accentSubtle',4.5],['onAccent','accent',4.5],['onAccent','accentHover',4.5],['ctrl','bg',3],['accent','bg',3,'non-text: plates/rule'],['hair','bg',1,'decorative hairline (no target)'],['err','bg',4.5],['ok','bg',4.5],['warn','bg',4.5],['info','bg',4.5]];
let fail=0;
for(const m of ['light','dark']){for(const [f,b,t,n] of pairs){const r=cr(T[m][f],T[m][b]);const p=r>=t;if(!p)fail++;console.log(`${p?'PASS':'FAIL'}  [${m}] ${f} ${T[m][f]} on ${b} ${T[m][b]}: ${r.toFixed(2)}:1 (target ${t}:1)${n?' '+n:''}`)}}
process.exit(fail?2:0);
