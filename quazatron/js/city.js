// Draws the city the way the game does: one column of 16 pixels at a time, from far to near.
// A picture is one number per dot, 1 = dark ink.
function strips(b){const o=[];let p=1;const sg=v=>v>127?v-256:v;for(let i=0;i<b[0];i++){const f=b[p+2],n=f&63;o.push([sg(b[p]),sg(b[p+1]),f>>6,b.subarray(p+3,p+3+n)]);p+=3+n;}return o;}
function pic(w,h,v=0){return{w,h,d:new Uint8Array(w*h).fill(v)};}
// paint strips at x,y; kind 0 adds dark dots, kind 2 cuts light ones. x0..x1 limits the width
function paint(P,st,x,y,x0=0,x1=P.w,y0=0,y1=P.h){for(const[dx,dy,f,d]of st)for(let r=0;r<d.length;r++){const Y=y+dy+r;if(Y<y0||Y>=y1)continue;for(let i=0;i<8;i++)if(d[r]>>(7-i)&1){const X=x+dx+i;if(X>=x0&&X<x1)P.d[Y*P.w+X]=f&2?0:1;}}}
const CITY=typeof QZ==='undefined'?null:{land:QZ.land.map(s=>strips(unb64(s))),map:Object.fromEntries(Object.entries(QZ.map).map(([k,v])=>[k,unb64(v)])),spr:Object.fromEntries(Object.entries(QZ.spr).map(([k,v])=>[k,strips(unb64(v))]))};
const CITY_H=440,CITY_OY=280;
// column j (0..31) of a level into picture P. cells = 256 bytes: height in the high half, kind in the low bits
function cityColumn(P,cells,style,j,log){
  const S=2+4*j,sty=(style&3)*8+2;let D=S/2-34,E=S-D,Y=-144,prev=null,top=null,end=null;
  const x=16*j;for(let y=0;y<P.h;y++)P.d.fill(1,y*P.w+x,y*P.w+x+16);
  const put=A=>{A+=D>>1&1^1;paint(P,CITY.land[A-1],x+8,Y+CITY_OY,x,x+16);if(log)log.push(A);};
  for(;Y<P.h;D+=2,E-=2){
    if(D>=0&&D<64&&E>=0&&E<64){
      const c=cells[(D>>2)*16+(E>>2)],h=c>>4,t=c&7,half=D&2,flag=t===2&&!half||t===1&&half,now=t===1||t===2?h-1:h;
      if(prev===null){Y-=8*h;if(t===1||t===2)Y+=8;top=Y+CITY_OY;}
      else{const n=prev-(flag?h:now);if(n<0)Y+=8*n;/* never needed in the game's own maps */for(let i=0;i<n;i++){put(sty+(i===0?1:i===n-1?5:3));Y+=8;}if(flag)Y+=8;}
      put(t?t*2+33:sty+7);Y+=8;prev=now;
    }else if(prev!==null){for(let i=0;i<prev;i++){put(sty+(i===0?1:i===prev-1?5:3));Y+=8;}put(1);end=Y+CITY_OY+8;break;}
    else{if(D>=0&&D>=E)break;Y+=8;}
  }
  // everything above and below the city belongs to the sky
  for(let y=0;y<P.h;y++)if(top===null||y<top||y>=end+8)for(let i=0;i<16;i++)P.d[y*P.w+x+i]=2;
}
function drawCity(cells,style){const P=pic(512,CITY_H);for(let j=0;j<32;j++)cityColumn(P,cells,style,j);return P;}
// show a picture on a canvas, z = dot size. colours: light, dark, sky
function show(c,P,x,y,z,col=['#e5e7eb','#111318','#1e3a8a']){for(let v=0;v<3;v++){c.fillStyle=col[v];for(let r=0;r<P.h;r++){let a=-1;for(let i=0;i<=P.w;i++){const on=i<P.w&&P.d[r*P.w+i]===v;if(on&&a<0)a=i;if(!on&&a>=0){c.fillRect(x+a*z,y+r*z,(i-a)*z,z);a=-1;}}}}}
