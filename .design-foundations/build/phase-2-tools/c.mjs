const P=s=>{s=s.replace('#','');return [0,2,4].map(i=>parseInt(s.slice(i,i+2),16)/255)};
const lin=x=>x<=0.04045?x/12.92:Math.pow((x+0.055)/1.055,2.4);
const Lum=h=>{const [r,g,b]=P(h).map(lin);return .2126*r+.7152*g+.0722*b};
export const cr=(a,b)=>{const [x,y]=[Lum(a),Lum(b)].sort((p,q)=>q-p);return (x+.05)/(y+.05)};
export const oklch=h=>{const [r,g,b]=P(h).map(lin);const l=Math.cbrt(.4122214708*r+.5363325363*g+.0514459929*b),m=Math.cbrt(.2119034982*r+.6806995451*g+.1073969566*b),s=Math.cbrt(.0883024619*r+.2817188376*g+.6299787005*b);const L=.2104542553*l+.793617785*m-.0040720468*s,A=1.9779984951*l-2.428592205*m+.4505937099*s,B=.0259040371*l+.7827717662*m-.808675766*s;let H=Math.atan2(B,A)*180/Math.PI;if(H<0)H+=360;return `oklch(${L.toFixed(3)} ${Math.hypot(A,B).toFixed(3)} ${H.toFixed(1)})`};
if (process.argv[2]) for (const h of process.argv.slice(2)) console.log(h, oklch(h));
