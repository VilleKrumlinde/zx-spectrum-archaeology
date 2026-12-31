// A JavaScript copy of the game's drawing code. A view is 128 x 128 pixels, 16 bytes per line.
const prof=t=>PROFS[t]||(PROFS[t]=unb64(PROF[t])),PROFS={};
const MASK=i=>i<8?255>>i:(65280>>(i-7))&255;           // 0-7: right part of a byte, 8-15: left part
const u16=v=>v&65535,s16=v=>(v&65535)<<16>>16;
// direction (65536 = full circle), distance, scale and ground line of an object, dx and dy away from the viewer
function geometry(dx,dy,h=0,eye=64){
  const X=Math.abs(dx),Y=Math.abs(dy);let a=X||Y?Math.floor(Math.atan(Math.floor(Math.min(X,Y)*256/Math.max(X,Y))/256)/Math.PI*512+.5)*64:0;
  if(X>=Y)a=16384-a;if(dy<0)a=32768-a;if(dx<0)a=-a;
  const d=Math.floor(Math.sqrt(dx*dx+dy*dy)),v=d?Math.floor(Math.abs(h-eye)*32/d):0;
  return{bear:u16(a),dist:d,scale:d?Math.floor(16320/d):0,base:96+(h<=eye?v:-v)};
}
const screenX=(bear,head)=>(s16(head-bear)>>6)+64;
// which brightness pattern, and where the light ends (0-127, left to right)
function lighting(bear,level,ir){let a=-(bear>>8)&255,p=level*8;if(ir)p=36;if(a&128){a-=128;if(!ir)p+=4;}return{a,p};}
function paint(buf,t,x,base,scale,a,p,win=32){
  const P=prof(t),step=scale?Math.floor(65535/scale):0;let pos=0;
  for(let n=scale;n>0;n--){
    const v=P[pos>>8]||0,w=v&127,y=base-(scale-n),q=v>127?win:p,o=n&1;pos=u16(pos+step);
    if(y<0)return;if(y>=128)continue;if(!w)return;
    const h=w*scale>>8,L=x-h;let B=a*h*4>>8&255,C=2*h&255,D=255,c=0,k=0;
    if(L>=127||L<-255)continue;
    if(L>=0){C=C+(L&7)&255;B=B+(L&7)&255;D=MASK(L&7);c=L>>3;}
    else{if(C<-L)continue;C+=L;if(B<-L)k=2;B=B+L&255;}
    for(;c<16;c++){
      let e=LIGHT[q+k+o];B-=8;
      if(B<0){const m=MASK(B+8);k+=2;e=e&~m|LIGHT[q+k+o]&m;B&=255;}
      C-=8;if(C<0)D&=MASK(16+C);
      const i=y*16+c;buf[i]=buf[i]&~D|e&D;if(C<0)break;D=255;
    }
  }
}
// height of the sun and brightness level after so many minutes (the day has 60)
function sunAt(min){let A=Math.floor(min*6)%360>>1;if(A>=90)A=180-A;A+=30;return{row:A-16,level:A<69?0:A<90?1:A<111?2:3};}
function show(c,buf,x,y,s,ink='#ffd43b'){c.fillStyle='#000';c.fillRect(x,y,128*s,128*s);bits(c,buf,16,128,x,y,s,ink,null);}
function drawSun(buf,x,row){for(let j=-3;j<4;j++)for(let i=-3;i<4;i++){const X=x+i,Y=row+j;if(i*i+j*j<11&&X>=0&&X<128&&Y>=0&&Y<96)buf[Y*16+(X>>3)]|=128>>(X&7);}}
