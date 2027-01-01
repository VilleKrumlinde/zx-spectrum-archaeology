// The sector map as the game stores it: 64 rows of 32 bytes, each byte two pieces of 16 x 16 pixels.
// low half of a byte: which two pieces (0 empty, 1 BC, 2 DE, 3 AF); high half: which texture
const PAIRS=[[0,0],[1,2],[2,2],[2,3],[0,1],[3,0],[1,3],[1,0],[0,3],[3,3],[1,1],[3,2],[2,1],[2,0],[0,2],[3,1]];
const REGS=['HL','BC','DE','AF'];
function unpack(a){const o=[];let p=0;while(o.length<2048){const v=a[p++];if(v<128)o.push(v);else{const n=a[p++];for(let i=0;i<(n?n+1:257);i++)o.push(v&127);}}return o.slice(0,2048);}
const pieceAt=(m,cx,cy)=>{const b=m[(cy&63)*32+(cx>>1&31)];return[PAIRS[b&15][cx&1],b>>4];};
// 16 dots of line y (0-15) of a piece
const dots=(tex,t,w,y)=>{const o=t*96+(y*6)+(w-1)*2;return tex[o]<<8|tex[o+1];};
// paint the window whose top left corner is at world pixel wx,wy
function view(c,m,tex,wx,wy,ox,oy,s,ink,anim=0,W=224,H=128){
  c.fillStyle='#000';c.fillRect(ox,oy,W*s,H*s);c.fillStyle=ink;
  for(let cy=wy>>4;cy<=(wy+H-1)>>4;cy++)for(let cx=wx>>4;cx<=(wx+W-1)>>4;cx++){
    const[w,t]=pieceAt(m,cx,cy);if(!w)continue;
    for(let y=0;y<16;y++){const sy=cy*16+y-wy;if(sy<0||sy>=H)continue;let v=dots(tex,anim||t,w,y),x=0;
      while(x<16){if(!(v>>(15-x)&1)){x++;continue;}let n=x;while(n<16&&v>>(15-n)&1)n++;
        const a=Math.max(0,cx*16+x-wx),b=Math.min(W,cx*16+n-wx);if(b>a)c.fillRect(ox+a*s,oy+sy*s,(b-a)*s,s);x=n;}}}
}
