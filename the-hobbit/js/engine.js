// The routines of the game, rewritten in JavaScript. Checked against the running program (see the field notes).
const NIB=v=>v>>1|(v&1)<<7;
// ---- pictures ----
function picBytes(name){for(const k in HB.mem){const [a,s]=HB.mem[k],b=unb64(s),[p,n]=HB.pic[name];if(p>=a&&p<a+b.length)return[b,p-a,p,name];}
  const [ta,ts]=HB.mem.troll,[p]=HB.pic[name];return[unb64(ts),p-ta,p,name];}
// name -> list of commands, each with the address it came from. 'cell' runs on into the data of 'dungeon'.
function picCmds(name){
  const [b,o,base]=picBytes(name),q=[{k:'start',border:b[o],attr:b[o+1],at:base,sz:2}];let a=o+2;
  while(b[a]){const s=a,c=b[a++];let r={k:'skip'};
    if(c===8){r={k:'move',x:b[a],y:b[a+1]};a+=2;}
    else if(c&128){const d=b[a++];r={k:'line',d:c&7,n:(c>>1&0x3c|d>>6)+1,len:(d&63)+1};}
    else if(c&64){r={k:'fill',c:c&7,x:b[a],y:b[a+1]};a+=2;}
    else if(c&32){r={k:'paint',c:c&7,p:(b[a]<<8|b[a+1])-0x5800,runs:[]};a+=2;while(b[a]!==255){r.runs.push([b[a]&3,(b[a]>>2)+1]);a++;}a++;}
    r.at=base+s-o;r.sz=a-s;q.push(r);}
  return q;}
class Pic{
  constructor(attr){this.px=new Uint8Array(256*128);this.at=new Uint8Array(512).fill(attr);this.x=127;this.y=63;this.stack=[];this.deep=0;}
  P(x,y){return this.px[(127-y)*256+x];}
  ink(x,y,c){const i=(127-y>>3)*32+(x>>3),v=this.at[i]&0x38;this.at[i]=v|(c<<3===v?c^7:c);}
  dot(x,y,c){this.px[(127-y)*256+x]=1;this.ink(x,y,c);}
  // runs one command; a fill is a generator so that it can be watched
  *run(c){
    if(c.k==='move'){this.x=c.x;this.y=c.y;}
    else if(c.k==='line'){let k=c.n;for(let i=0;i<c.len;i++){this.dot(this.x,this.y,0);const sx=c.d&4?-1:1,sy=c.d&2?-1:1;
      let nx=this.x,ny=this.y;if(c.d&1)ny+=sy;else nx+=sx;if(nx<0||nx>255||ny<0||ny>127)break;this.x=nx;this.y=ny;
      if(--k===0){if(c.d&1)nx+=sx;else ny+=sy;if(nx<0||nx>255||ny<0||ny>127)break;this.x=nx;this.y=ny;k=c.n;}}}
    else if(c.k==='paint'){let i=c.p;for(const [d,n] of c.runs)for(let j=0;j<n;j++){const v=this.at[i]&7;this.at[i]=c.c<<3|(v===c.c?v^7:v);const t=i+[-32,1,32,-1][d];if(t>=0&&t<512)i=t;}}
    else if(c.k==='fill'){this.stack=[[c.x,c.y]];while(this.stack.length){this.deep=Math.max(this.deep,this.stack.length);let [X,Y]=this.stack.pop();
      for(;;){if(this.P(X,Y)){this.ink(X,Y,c.c);X++;break;}if(X===0)break;X--;}
      let up=false,dn=false;
      while(X<256){if(Y<127){const o=!this.P(X,Y+1);if(o&&!up)this.stack.push([X,Y+1]);up=o;}
        if(Y>0){const o=!this.P(X,Y-1);if(o&&!dn)this.stack.push([X,Y-1]);dn=o;}
        this.dot(X,Y,c.c);X++;yield 1;if(X>255||this.P(X,Y))break;}
      if(X<256)this.ink(X,Y,c.c);}}
  }
  paint(cv,s,oy=0){const im=cv.createImageData(256*s,128*s),C=[[0,0,0],[0,0,205],[205,0,0],[205,0,205],[0,205,0],[0,205,205],[205,205,0],[205,205,205]];
    for(let y=0;y<128*s;y++)for(let x=0;x<256*s;x++){const X=x/s|0,Y=y/s|0,a=this.at[(Y>>3)*32+(X>>3)],q=C[this.px[Y*256+X]?a&7:a>>3&7],i=(y*256*s+x)*4;im.data[i]=q[0];im.data[i+1]=q[1];im.data[i+2]=q[2];im.data[i+3]=255;}
    cv.putImageData(im,0,oy);}
}
// ---- words ----
// the game's search: words are in alphabetical order; a short form is enough, and extra letters are forgiven after four
function findWord(t){
  t=t.toLowerCase();const w=HB.words;let i=w.findIndex(x=>x[0][0]===t[0]);if(i<0)return null;
  if(t[0]==='t')i=w.findIndex(x=>x[0]==='take');        // the index for T points at TAKE
  const same=(x)=>{const n=Math.min(x.length,t.length);return x.slice(0,n)===t.slice(0,n);};
  for(;i<w.length&&w[i][0][0]===t[0];i++){const x=w[i][0];if(!same(x))continue;
    if(x.length<t.length){if(x.length<4)continue;const y=w[i+1];if(y&&y[0][0]===t[0]&&same(y[0]))continue;}
    const l=w[i][3];return l?w.find(z=>z[2]===l):w[i];}
  return null;}
function tokens(s){const o=[];for(const m of s.matchAll(/[A-Za-z]+|[.,"]/g)){const t=m[0];
    if(t==='.')o.push({t,c:11,v:0});else if(t===',')o.push({t,c:10,v:0});else if(t==='"')o.push({t,c:9,v:0,q:1});
    else{const w=findWord(t);if(!w){o.push({t,c:-1});break;}o.push({t,c:w[1],v:w[2],w:w[0]});}}
  return o;}
// ---- packed text ----
function unpackWord(b){let s='',i=0,n=0;for(;;){const c=b[i]&31,e=b[i]>>7;i++;if(!c)break;n++;s+=String.fromCharCode(96+c);if(!e||n===2)continue;if(n===3&&b[i-2]>>7)continue;break;}return s;}
const ENDINGS=['s','es','ies','\bies','d','ing','',''];
// ---- fights ----
// random byte 0..255 -> number from about -n to n, as the game does it
function roll(n,A=Math.random()*256|0){while(A>2*n)A>>=1;return A-n;}
const clamp=v=>Math.max(0,Math.min(255,v));
function blow(str,weapon,vs,vd,r1=roll(10),r2=roll(10)){
  const p=clamp(clamp(str+weapon)+r1),d=clamp(vd+r2);
  if(d>=p)return{k:'none',p,d,S:vs,D:vd};
  if(clamp(d+16)<p)return{k:'kill',p,d,S:0,D:vd};
  const x=p-d,q=NIB(NIB(2*x)),a=(q^255)+vs,b=(NIB(q)^255)+vd;
  return{k:'wound',p,d,x,S:a>255?a&255:vs,D:b>255?b&255:vd};}
