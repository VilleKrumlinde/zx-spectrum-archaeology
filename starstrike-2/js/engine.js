// A small copy of the game's 3D methods, used by the demos.
// Corner n of the box lives at address $E3CC+6n, stored point n at $E300+6n.
const CORNER=[[1,1,-1],[1,1,1],[-1,1,1],[-1,1,-1],[1,-1,-1],[1,-1,1],[-1,-1,1],[-1,-1,-1]];
function readShape(b64){
  const b=unb64(b64);let p=0;const ops=[],faces=[];
  for(let n=b[p++];n--;p+=2){const lo=b[p],hi=b[p+1],a=0xC000|(hi&63)<<8|lo;ops.push({op:hi>>6===0?'load':hi>>6===1?'store':'half',addr:a,name:a>=0xE3CC?'corner '+((a-0xE3CC)/6+1):'point '+((a-0xE300)/6+1)});}
  const np=b[p++];for(let n=b[p++];n--;p+=4)faces.push([b[p],b[p+1],b[p+2],b[p+3]]);
  return{ops,np,faces,bytes:b.length,used:p};
}
function rotate([x,y,z],a,b){const c=Math.cos(a),s=Math.sin(a),d=Math.cos(b),e=Math.sin(b);const X=c*x+s*z,Z=c*z-s*x;return[X,d*y-e*Z,d*Z+e*y];}
// run the first n steps; returns the memory and the point in hand
function runShape(sh,corners,n=sh.ops.length){
  const mem={};corners.forEach((c,i)=>mem[0xE3CC+6*i]=c);let cur=null,from=null;
  for(let i=0;i<n;i++){const o=sh.ops[i];from=null;if(o.op==='load')cur=mem[o.addr];else if(o.op==='store')mem[o.addr]=cur;else{from=[cur,mem[o.addr]];cur=cur.map((v,k)=>(v+mem[o.addr][k])/2);}}
  const pts=[];for(let i=0;i<sh.np;i++)pts.push(mem[0xE300+6*i]);return{mem,cur,from,pts};
}
const newBuf=()=>new Uint8Array(4096);
// fill a triangle in a 256 by 128 buffer, one byte at a time
function fillTri(buf,p,pat){
  const [A,B,C]=p.map(q=>[Math.round(q[0]),Math.round(q[1])]).sort((a,b)=>a[1]-b[1]),[base,flip]=SS.pat[pat];
  const edge=(a,b,y)=>a[1]===b[1]?a[0]:a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1]);
  for(let y=Math.max(0,A[1]);y<=Math.min(127,C[1]);y++){let l=edge(A,C,y),r=y<B[1]?edge(A,B,y):edge(B,C,y);if(l>r)[l,r]=[r,l];
    l=Math.max(0,Math.round(l));r=Math.min(255,Math.round(r));if(l>r)continue;const v=y&1?base^flip:base;
    for(let x=l>>3;x<=r>>3;x++){let m=255;if(x===l>>3)m&=255>>(l&7);if(x===r>>3)m&=255<<(7-(r&7))&255;const i=y*32+x;buf[i]=buf[i]&~m|v&m;}}
}
const facing=(a,b,c)=>(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])<0;
function project([x,y,z],dist){return[x*256/(z+dist)+128,y*256/(z+dist)+64];}
function drawShape(buf,sh,a,b,size,dist){
  const c=CORNER.map(v=>rotate(v.map(k=>k*size),a,b)),q=runShape(sh,c).pts.map(p=>project(p,dist));let n=0;
  for(const [i,j,k,pat] of sh.faces)if(facing(q[i],q[j],q[k])){n++;fillTri(buf,[q[i],q[j],q[k]],pat);}return n;
}
function showBuf(ctx,buf,rgb=[232,212,77]){
  const im=ctx.createImageData(256,128);for(let i=0;i<32768;i++){const on=buf[i>>3]>>(7-(i&7))&1,o=i*4;im.data[o]=on?rgb[0]:0;im.data[o+1]=on?rgb[1]:0;im.data[o+2]=on?rgb[2]:0;im.data[o+3]=255;}ctx.putImageData(im,0,0);
}
// the game's division by logarithms, with its own tables: x*256/z
const LOG=(()=>{const l=unb64(SS.logLo),h=unb64(SS.logHi);return Array.from(l,(v,i)=>{const w=v|h[i]<<8;return w>32767?w-65536:w;});})(),EXP=unb64(SS.exp);
function log2(v){let n=0;while(v>255){v>>=1;n++;}return LOG[v]+256*n;}
function logDiv(x,z){const s=x<0?-1:1,d=log2(Math.abs(x))+2048-log2(z);if(d<0)return 0;return s*Math.floor((256+EXP[d&255])*2**((d>>8)-8));}
