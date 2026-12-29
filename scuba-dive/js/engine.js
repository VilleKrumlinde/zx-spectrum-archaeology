// The game's own cave builder, translated from its machine code.
// The map has 32 rows of 32 blocks. A block is 8 by 8 characters.
function rng(seed){let x=seed&65535;return{next(){x=(x*1509+41)&65535;return x;},get x(){return x;}};}
function* growCave(start,seed,skill){
 const M=new Uint8Array(1024).fill(1),r=rng(seed),at=(h,l)=>((h*32)&0xff00)|((h*32)&255)|(l&255);
 const get=(h,l)=>M[at(h,l)&1023],rock=(h,l)=>!((l&0xe0)||(h&0xe0))&&get(h,l)===1;
 M.set(start);const log=[];const set=(h,l,v)=>{const a=at(h,l)&1023;M[a]=v;log.push([a,v]);};
 const fill=(a,n,v)=>{for(let i=0;i<n;i++)M[a+i]=v;};
 fill(0x62,28,0x16);M[0x7e]=6;fill(0x7f,34,1);fill(0xa2,28,0x1a);M[0xc0]=2;M[0xdf]=6;fill(0xe2,28,0x16);fill(0x100,768,1);
 let l=(r.next()>>8&15)+7,h;
 set(3,l,0);set(3,l+1,0);set(5,l+1,0);set(5,l,0);set(4,l,0x1c);set(4,l+1,0x1d);
 for(let a=0x60;a<0x100;a++)if([2,6,0x16,0x1a].includes(M[a])&&r.next()&0x2000)M[a]++;
 let width=2,w2;l=(r.next()>>8&15)+7;set(7,l,0);set(7,l+1,0);set(8,l+1,0x1d);set(8,l,0x1c);
 let left=l-1;h=8;const end=skill*4+16;yield{M,log,h,phase:'floor'};
 // a side tunnel. dir -1 goes left, 1 goes right
 function* tunnel(h,l,dir){
  const L=dir<0;l=(l+dir)&255;
  for(;;){const q=r.next(),D=q>>8,E=q&255;let bent=false;
   if(D&(L?2:4)){
    if(!(E&0x40)){if(rock(h+1,l)&&rock(h+1,(l+dir)&255)){set(h+1,l,L?0x0d:0x0f);set(h,l,L?0x0c:0x0e);h++;bent=true;}}
    else if(h!==9&&rock(h-1,l)&&rock(h-1,(l+dir)&255)){set(h-1,l,L?0x0e:0x0c);set(h,l,L?0x0f:0x0d);h--;bent=true;}
   }
   if(!bent){
    const n=(l+dir)&255;
    if(!rock(h,n)){
     if(L?n===255:(n&31)===0){const o=L?31:0;if(get(h,o)===(L?0x14:0x15)){set(h,L?31:0,L?0x0b:0x0a);set(h,L?0:31,L?0x0a:0x0b);return;}}
     set(h,l,L?0x15:0x14);return;
    }
    const up=get(h-1,l)-0x10;
    if(E&0x80&&up>=0&&up<4){set(h,l,0x18);set(h-1,l,0x19);}else set(h,l,0x10+(D&3));
   }
   l=(l+dir)&255;yield{M,log,h,phase:'tunnel'};
  }
 }
 for(;;){
  h++;w2=width;l=left;const C=end-1;
  if(h===end){h--;for(let i=0;i<width;i++){const D=r.next()>>8;l++;set(h,l,D&2?0x17:0x16);}yield{M,log,h,phase:'done',seed:r.x};return;}
  let q=r.next(),D=q>>8,E=q&255;
  const plain=()=>set(h,l,2+(D>>6&1));
  if(!(D&7))plain();
  else if(E&0xc0&&rock(h,l-1&255)){set(h,l,0x0b);yield*tunnel(h,l,-1);}
  else{
   const narrow=()=>{if(width+l===0x1e||w2===1)plain();else{w2--;width--;l++;left=l;set(h,l,4);}};
   if(E&16){if(l===0)plain();else if(h===C)narrow();else{set(h,l,5);left=l-1;w2++;}}else narrow();
  }
  for(let i=0;i<width;i++){l++;set(h,l,0);}
  l++;q=r.next();D=q>>8;E=q&255;
  const plainR=()=>set(h,l,D&64?6:7);
  if(!(D&7))plainR();
  else if(E&0xc0&&rock(h,l+1)){set(h,l,0x0a);yield*tunnel(h,l,1);}
  else if(E&16&&w2!==1){w2--;l--;set(h,l,8);}
  else if(l>=0x1e||h===C)plainR();
  else{set(h,l,9);w2++;}
  width=w2;yield{M,log,h,phase:'shaft'};
 }
}
function cave(start,seed,skill){let s;for(s of growCave(start,seed,skill));return s;}
// chests, shells and air bottles: the second pass over the finished map
function treasure(M,blocks,seed){
 const r=rng(seed), list=[];let chests=3,n=0,h=32,l=255;
 for(;;){
  l=(l+1)&255;if(!(l&31)){l=0;if(--h===0)break;}
  const c=M[h*32+l];
  if(((c===0x14&&l===31)||(c===0x15&&l===0))&&chests){list.push({f:0x40,x:l?0xfb:4,y:h*8+(l?6:4),v:chests--});continue;}
  let i=0x30;                       // only the two lowest rows of a block are searched
  const tile=k=>(k<1920?blocks[k]:M[k-1920])-0x1c;
  for(let b=16;b;b=(b-1)&255){const a=tile(c*64+i++);if(a<0||a>3)continue;const a2=tile(c*64+i++);if(a2<0||a2>3)continue;if(!(i&7))continue;
   if(r.next()&0x200)continue;if(n+1===100)continue;n++;
   list.push({f:h<4?10:0,x:l*8+((i-2)&7),y:h*8+(i>>3&7),v:r.x&127});i++;b=(b-1)&255; }                    // the counter goes down twice, and can pass zero
 }
 return{list,n,seed:r.x};
}
// One decision of a fish, taken in the middle of every character cell. A copy of the game's rule.
// f: x,y in cells, dx,dy, deep,shallow = its depth limits, speed; k: height in cells, width+1, frames to turn
// solid(x,y) looks in the map, colour(x,y) on the screen (6 = water), dice = 0..127
function swimRule(f,k,solid,colour,dice){
 if(f.turning){if(--f.turning)return'turning';f.dx=f.next;return'turned';}
 const x=(f.x+(f.dx<0?-3:2+k.w1))&255,y=f.y;
 let why=solid(x,y)?'rock':solid(x,y+1)?'rock':'';
 if(!why&&colour(x,y+1)!==6)why='colour';
 if(!why&&dice===0)why='whim';
 if(!why){f.dy=dice&64?0:dice&4?(f.y>=f.deep?0:1):(f.shallow>=f.y?0:-1);return'on';}
 f.next=f.dx<0?f.speed:-f.speed;f.dx=f.dy=0;f.turning=k.turn;return why;
}

// ---- helpers for the demos ----
const RED='#cd0000',AIR='#cdcd00',WATER='#000';
// tile number at a character position of the world
const tileAt=(M,x,y)=>SD.blocks[M[(y>>3&31)*32+((x&255)>>3)]*64+(y&7)*8+(x&7)];
const rockDot=(M,x,y)=>{const t=tileAt(M,x>>3,y>>3);return SD.tiles[t*8+(y&7)]>>(7-(x&7))&1;};
// paint a rectangle of the world, w by h characters, dot size s
function paintWorld(c,M,x0,y0,w,h,ox,oy,s,wall){
 c.fillStyle=WATER;c.fillRect(ox,oy,w*8*s,h*8*s);
 for(let y=0;y<h;y++)for(let x=0;x<w;x++){const t=tileAt(M,x0+x,y0+y),X=ox+x*8*s,Y=oy+y*8*s;
  if(t===50){if(wall){c.fillStyle='#22b8cf55';c.fillRect(X,Y,8*s,8*s);}continue;}if(!t)continue;c.fillStyle=RED;
  if(t===1){c.fillRect(X,Y,8*s,8*s);continue;}
  for(let r=0;r<8;r++){const v=SD.tiles[t*8+r];for(let i=0;i<8;i++)if(v>>(7-i)&1)c.fillRect(X+i*s,Y+r*s,s,s);}}
}
function dots(c,d,off,stride,rows,x,y,s,col,x0=-1e9,x1=1e9){c.fillStyle=col;for(let r=0;r<rows;r++)for(let i=0;i<stride*8;i++)if(d[off+r*stride+(i>>3)]>>(7-(i&7))&1){const X=x+i*s;if(X>=x0&&X<x1)c.fillRect(X,y+r*s,s,s);}}
