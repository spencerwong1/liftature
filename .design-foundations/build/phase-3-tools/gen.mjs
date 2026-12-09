// oklch -> hex with gamut clamp; prints tinted neutral ramps for Phase 3
const f=x=>{x=Math.min(1,Math.max(0,x));return x<=0.0031308?12.92*x:1.055*Math.pow(x,1/2.4)-0.055};
export const hex=(L,C,H)=>{const a=C*Math.cos(H*Math.PI/180),b=C*Math.sin(H*Math.PI/180);
const l=(L+.3963377774*a+.2158037573*b)**3,m=(L-.1055613458*a-.0638541728*b)**3,s=(L-.0894841775*a-1.291485548*b)**3;
const r=4.0767416621*l-3.3077115913*m+.2309699292*s,g=-1.2684380046*l+2.6097574011*m-.3413193965*s,bl=-.0041960863*l-.7034186147*m+1.707614701*s;
return '#'+[r,g,bl].map(v=>Math.round(f(v)*255).toString(16).padStart(2,'0')).join('')};
const W=85,N=263;
// [L,C,H] for steps 2..11
const light=[[.962,.007,W],[.945,.008,W],[.925,.009,W],[.90,.010,W],[.865,.014,N],[.82,.018,N],[.74,.024,N],[.595,.030,N],[.53,.036,N],[.47,.040,N]];
const dark=[[.205,.030,N],[.235,.032,N],[.265,.033,N],[.30,.034,N],[.345,.034,N],[.40,.034,N],[.50,.034,N],[.575,.034,N],[.65,.032,N],[.80,.022,N]];
if(process.argv[2]==='print'){for(const [n,r] of [['light',light],['dark',dark]]){console.log(n,r.map((v,i)=>`--neutral-${i+2}: ${hex(...v)};`).join(' '))}}
export const ramps={light:light.map(v=>hex(...v)),dark:dark.map(v=>hex(...v))};
