// Rebuilds the landscape the way the game does: map cell -> piece of a 48-pixel texture, in four ready-shifted copies.
const MAP=unb64(CB.map),TEX=unb64(CB.tex),ROW=CB.n*2;
const ZX=['#000','#0000d7','#d70000','#d700d7','#00d700','#00d7d7','#d7d700','#d7d7d7'],ZXB=['#000','#00f','#f00','#f0f','#0f0','#0ff','#ff0','#fff'];
const paper=a=>(a&64?ZXB:ZX)[a>>3&7];
// one line of a texture (48 bits) turned round by n pixels to the right
function line(t,y,n){let v=[...TEX.slice(96*t+6*y,96*t+6*y+6)].map(b=>b.toString(2).padStart(8,'0')).join('');n%=48;return n?v.slice(48-n)+v.slice(0,48-n):v;}
const cell=(r,c)=>MAP[r*ROW+2*c],look=(r,c)=>MAP[r*ROW+2*c+1];
const colour=(r,c,low)=>CB.pal[(low?look(r,c)>>3:look(r,c))&7];
// 0/1 string of one screen line, `cells` cells wide, landscape slid right by n pixels (0..14, even)
function bitsOf(r,c0,cells,y,n,sky){let o='';const by=n>=8?8:0,sh=n%8;for(let k=0;k<cells;k++){const x=cell(r,c0+k),p=x&3;o+=p?line((x>>2)+1,y,sh).slice((p-1)*16,p*16):sky;}return [o,by];}
