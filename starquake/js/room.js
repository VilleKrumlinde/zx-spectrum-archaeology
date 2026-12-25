// Rebuild a Starquake room from its 12 bytes. Checked against the game's own output.
const ZX=['#000','#0000d8','#d80000','#d800d8','#00d800','#00d8d8','#d8d800','#d8d8d8','#000','#0000ff','#ff0000','#ff00ff','#00ff00','#00ffff','#ffff00','#fff'];
// the game's 16-bit random numbers; the start value is the address of the room's own data
function roomRandom(seed,first){let a=seed,b=first|(first^0x5f)<<8,c=seed,k1=3,k2=3;return()=>{const r=((a>>8|(a&255)<<8)+a+0x29+b)&65535;
  if(--k1===0){k1=5;b=(b*17+0xc5+c)&65535;if(--k2===0){k2=11;c=((c*2+r)*2+0x4bbb)&65535;}}return a=r;};}
function buildRoom(n,seed){const bytes=SQ.rooms[n],next=roomRandom(seed??0x7530+12*n,bytes[0]),pal=[];next();
  while(pal.length<4){const r=next();let v=pal.length===3?(r>>8&63)%5:r&3;if(v>1)v++;v+=2;if(!pal.includes(v))pal.push(v);}
  const steps=[];let ink=pal[0];
  bytes.forEach((big,i)=>SQ.big[big].forEach((sm,q)=>{const t=SQ.type[sm]>>4,r=next();if(t>=1&&t<=4)ink=pal[t-1];
    const x0=i%4*8+(1-q%2)*4,y0=(i>>2)*6+(q<2?3:0),d=unb64(SQ.blk[sm]),n=(d.length-6)/9,cells=[];let k=0,rnd=r&7;if(rnd<2)rnd=(y0+6)&7|2;
    for(let y=0;y<6;y++)for(let x=0;x<8;x++)if(d[n+y]>>(7-x)&1){let a=d[k];if((a&63)===0x36)a=a&0xc0|ink;else if((a&63)===0)a=a&0xf8|rnd;cells.push([x0+x,y0+y,a,d.slice(n+6+k*8,n+14+k*8)]);k++;}
    steps.push({i,big,q,sm,cells});}));
  return{bytes,pal,steps};}
// screen: 32 x 18 cells, each {a: colour byte, g: 8 rows}
function roomCells(room,upto=48){const s=Array.from({length:576},()=>({a:0x47,g:null}));room.steps.slice(0,upto).forEach(st=>st.cells.forEach(([x,y,a,g])=>{if(x<32&&y<18)s[y*32+x]={a,g};}));return s;}
function drawCell(c,x,y,cell,s,ox=0,oy=0){const b=cell.a>>3&8;c.fillStyle=ZX[cell.a>>3&7|b];c.fillRect(ox+x*8*s,oy+y*8*s,8*s,8*s);if(!cell.g)return;c.fillStyle=ZX[cell.a&7|b];for(let r=0;r<8;r++)for(let i=0;i<8;i++)if(cell.g[r]>>(7-i)&1)c.fillRect(ox+(x*8+i)*s,oy+(y*8+r)*s,s,s);}
// one 24 x 16 picture out of four
function pic(c,data,f,x,y,s,col){c.fillStyle=col;for(let r=0;r<16;r++)for(let b=0;b<3;b++){const v=data[f*48+r*3+b];for(let i=0;i<8;i++)if(v>>(7-i)&1)c.fillRect(x+(b*8+i)*s,y+r*s,s,s);}}
