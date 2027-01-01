// The game's room builder, rewritten in JavaScript. A picture is 32 x 18 squares:
// p holds the dots (8 rows per square), a holds one colour byte per square.
const W8=32,H8=18,flip8=b=>{let r=0;for(let i=0;i<8;i++)r|=(b>>i&1)<<(7-i);return r;};
const PIECE={};for(const k in DATA.pieces){const d=unb64(DATA.pieces[k]),h=d[0]&7,one=d[0]&64;PIECE[k]={h,left:d[0]>>7,dots:d.slice(1,1+h*32),col:Array.from({length:h*4},(_,i)=>d[1+h*32+(one?0:i)])};}
const SPR={};for(const k in DATA.spr)SPR[k]=DATA.spr[k].map(unb64);
// all pieces of a room: {row,col,t,turn,own}; mirror: null = as in the game
function recipe(n,mirror=null){const r=DATA.rooms[n],m=mirror===null?r.m:+mirror,out=[];
  for(const [L,own] of[[DATA.tpl[r.t],0],[r.x,1]])for(let i=0;i<L.length;i+=2){const c=L[i]&7;out.push({row:L[i]>>3,col:(m?7-c:c)*4,t:L[i+1]&127,turn:(L[i+1]>>7)^m,own});}
  return out;}
function paint(list){const p=new Uint8Array(W8*H8*8),a=new Uint8Array(W8*H8);
  for(const q of list){const P=PIECE[q.t],f=q.turn!==P.left;
    for(let y=0;y<P.h*8;y++)for(let x=0;x<4;x++){const Y=q.row*8+y;if(Y<H8*8)p[Y*W8+q.col+x]=f?flip8(P.dots[y*4+3-x]):P.dots[y*4+x];}
    for(let y=0;y<P.h;y++)for(let x=0;x<4;x++)if(q.row+y<H8)a[(q.row+y)*W8+q.col+x]=P.col[y*4+(f?3-x:x)];}
  return{p,a};}
const RGB=[[0,0,0],[40,80,255],[255,60,50],[230,70,230],[40,210,70],[60,215,230],[250,220,60],[240,240,240]];
// draw squares x0..x1 of a picture into a canvas context at pixel position X,Y with size z
function show(c,R,X,Y,z,x0=2,x1=30){const w=(x1-x0)*8,h=H8*8,k=document.createElement('canvas');k.width=w;k.height=h;const q=k.getContext('2d'),im=q.createImageData(w,h);
  for(let y=0;y<h;y++)for(let x=0;x<w;x++){const b=x0+(x>>3),on=R.p[y*W8+b]>>(7-(x&7))&1,at=R.a[(y>>3)*W8+b],v=RGB[on?at&7:at>>3&7],i=(y*w+x)*4;im.data[i]=v[0];im.data[i+1]=v[1];im.data[i+2]=v[2];im.data[i+3]=255;}
  q.putImageData(im,0,0);c.imageSmoothingEnabled=false;c.drawImage(k,X,Y,w*z,h*z);}
const copyOf=R=>({p:R.p.slice(),a:R.a.slice()});
// flip a 24 x 32 figure to face the other way
const flipSpr=s=>s.map((_,i)=>flip8(s[i-i%3+2-i%3]));
// add a figure at dot position x,y: dots by exclusive-or. Returns the squares it touches.
function stamp(R,s,x,y){const t=new Set();
  for(let r=0;r<32;r++)for(let i=0;i<24;i++)if(s[r*3+(i>>3)]>>(7-(i&7))&1){const X=x+i,Yy=y+r;if(X>=0&&X<256&&Yy>=0&&Yy<H8*8)R.p[Yy*W8+(X>>3)]^=128>>(X&7);}
  for(let r=y>>3;r<=y+31>>3;r++)for(let c=x>>3;c<=x+23>>3;c++)if(c>=0&&c<W8&&r>=0&&r<H8)t.add(r*W8+c);return t;}
