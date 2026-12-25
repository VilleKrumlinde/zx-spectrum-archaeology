// The game's tower builder, rewritten in JavaScript. Data comes from js/data.js (window size: 20 rows of 18 bytes).
const T={};for(const k in NB)T[k]=unb64(NB[k]);
const ROWS=47;
// unpack the first tower: 16 yes/no bits per row, then one byte for each yes
function unpack(){const g=Array.from({length:16},()=>new Uint8Array(256));let p=0;for(let r=0;r<ROWS;r++)for(let c=0;c<16;c++)if(T.mask[r*2+(c>>3)]>>(c&7)&1)g[c][r]=T.cells[p++];return g;}
const GAME=[11,10,9,8,12,13,14,15,'wall',7,6,5,4,0,1,2,3];
// dir: drawing angle 0..127, cam: height of the lowest visible line in steps of 2 pixels
function build(grid,dir,cam,order=GAME,anim=0,upto=99){
  const b=new Uint8Array(360),fine=dir&7,rot=dir>>3,row0=cam>>2;let n=0;
  const put=(p,bits,mask)=>{for(let i=0;i<4;i++){const s=24-8*i,m=mask>>>s&255;if(m)b[p+i]=b[p+i]&~m|bits>>>s&255;}};
  for(const o of order){if(n++>=upto)break;
    if(o==='wall'){for(let r=0;r<20;r++){const k=(fine+((r&1)!==(cam>>2&1)?4:0))%8;for(let i=0;i<12;i++)b[r*18+3+i]=T.brick[k*12+i];}continue;}
    const a=fine+8*o,col=grid[o-rot&15],x1=T.ledge[a],x2=T.pole[a];if(x1&128)continue;
    for(let r=0;r<20;r++){const v=col[row0+r&255];if(!(v&128))continue;const base=(19-r)*18,s1=2*(x1&3),s2=2*(x2&3);
      if(v&12&&v&1)put(base+(x1>>2),0x0ffff000>>>s1,0x3ffffc00>>>s1);
      else if((v&3)===1)put(base+(x1>>2),0x1bfba400>>>s1,0xffffff00>>>s1);
      else if((v&3)===0){if(!(x2&128))put(base+(x2>>2),0x2f800000>>>s2,0xfff00000>>>s2);}
      else if((v&3)===2){if(!(x2&128))put(base+(x2>>2),[0x3fc00000,0x2a800000,0x15400000][anim]>>>s2,0xfff00000>>>s2);}
      else if(a<64){let p=base+3+T.doorx[a];const e=T.doorw[a],cut=i=>b[p]=b[p]&T.dm[i]|T.dm[i+1];
        if(e&128)cut((e&15)*2);else{cut((e&3)*2+32);p++;for(let i=e>>4&3;i--;)b[p++]=0;cut((e>>2&3)*2+40);}}}}
  const top=cam<0x3d8?row0+20-ROWS:0;for(let r=0;r<Math.min(20,top);r++)b.fill(0,r*18,r*18+18);
  return b;}
// the second version of a byte: every pair of bits goes one shade up
const lift=v=>{let r=0;for(let s=6;s>=0;s-=2){const d=v>>s&3;r|=(d===1?2:d===2?3:d)<<s;}return r;};
// a 160 x 160 pixel screen: 1 = lit. ox: left margin in pixels
function expand(b){const W=144,p=new Uint8Array(W*160);for(let r=0;r<20;r++)for(let x=0;x<18;x++){const v=b[r*18+x],a=lift(v);for(let l=1;l<8;l++){const w=l&1?a:v;for(let i=0;i<8;i++)p[(r*8+l)*W+x*8+i]=w>>7-i&1;}}return p;}
// draw the hero (a frame of 20 lines, 6 bytes each: mask, mask, data, mask, data, mask)
function hero(p,set,f,x,y){for(let l=0;l<20;l++){const o=f*120+l*6,m=[set[o],set[o+1],set[o+3],set[o+5]],d=[0,set[o+2],set[o+4],0];for(let k=0;k<4;k++)for(let i=0;i<8;i++){const q=(y+l)*144+x+k*8+i;if(y+l<0||y+l>159)continue;if(!(m[k]>>7-i&1))p[q]=0;if(d[k]>>7-i&1)p[q]=1;}}}
const off=document.createElement('canvas');off.width=144;off.height=160;const oc=off.getContext('2d');
function show(c,p,x,y,s,rgb=[255,212,59]){const im=oc.createImageData(144,160);for(let i=0;i<p.length;i++){const v=p[i];im.data[i*4]=v?rgb[0]:0;im.data[i*4+1]=v?rgb[1]:0;im.data[i*4+2]=v?rgb[2]:0;im.data[i*4+3]=255;}oc.putImageData(im,0,0);c.imageSmoothingEnabled=false;c.drawImage(off,x,y,144*s,160*s);}
