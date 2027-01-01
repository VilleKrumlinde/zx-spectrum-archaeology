// The city rules of Turbo Esprit, rewritten from the game's code.
const ALLC=unb64(TE.city),KINDS=unb64(TE.kinds);
const city=k=>ALLC.subarray(339*k,339*k+339);
// 1 = no street. Order of the answers: north, east, south, west.
function blocked(m,x,y){
  const g=(x,y)=>y<0||y>31?(m[320]===x?0x10:0xFF):x<0||x>31?(m[321]===y?1:0xFF):m[(y>>2)*32+x]>>(y&3);
  const a=g(x,y),b=g(x-1,y),c=g(x,y-1);return[a&1,a>>4&1,c&1,b>>4&1];
}
const roadX=(m,x)=>x<0||x>31?0:m[256+x],roadY=(m,y)=>y<0||y>31?0:m[288+y];
const LANES=[6,4,2,2];
function junctionKind(m,x,y){
  const b=blocked(m,x,y),e=b[1]|b[0]<<1|b[3]<<2|b[2]<<3,i=((roadX(m,x)&3)*4+(roadY(m,y)&3))*16+e,v=KINDS[i>>1];
  return i&1?v>>4:v&15;
}
// twelve house heights, 1 to 4, from the two coordinates alone
function mix(x,y){
  let c=1,a=x;for(let n=(x&7)+1;n--;){c=a&1;a=(a>>1|a<<7)&255;}
  const e=a+0xAA+c&255;c=0;let b=y;for(let n=(y&7)+1;n--;){c=b>>7;b=(b<<1|b>>7)&255;}
  return[e,b+0xA5+c&255];
}
function houses(x,y){const o=[];for(let s=0;s<2;s++){[x,y]=mix(x,y);const v=y<<8|x;o.push([0,1,2,3,4,5].map(i=>(v>>2*i&3)+1));}return o;}
const STEP=[[0,1],[1,0],[0,-1],[-1,0]];
function exits(m,x,y,h){
  const b=blocked(m,x,y);let v=roadX(m,x);if(v&128)b[v&4?0:2]=1;v=roadY(m,y);if(v&128)b[v&4?1:3]=1;
  b[h^2]=1;return[1,0,3,2].filter(d=>!b[d]);
}
// the smugglers' route search: [score, first direction (255 = no way), number of routes tried]
function route(m,x,y,h,depth,tx,ty,px,py){
  let best=[255,255,255],dir=255,n=0;const near=(a,b)=>{const d=a-b&255;return d<128?d:256-d;};
  const rec=(x,y,h,k,meet,first)=>{for(const d of exits(m,x,y,h)){
    const X=x+STEP[d][0]&255,Y=y+STEP[d][1]&255,f=first??d;let q=meet,D=0;
    if(X!==tx||Y!==ty){if(X===px&&Y===py)q++;if(k+1<depth){rec(X,Y,d,k+1,q,f);continue;}D=near(tx,X)+near(ty,Y)&255;}
    n++;const v=[q,D,k+1],c=v[0]-best[0]||v[1]-best[1]||v[2]-best[2];if(c<=0){best=v;dir=f;}
  }};
  rec(x,y,h,0,0);return[best,dir,n];
}
function drawCity(c,m,S,lights=true){
  c.fillStyle='#15171c';c.fillRect(0,0,c.canvas.width,c.canvas.height);const P=v=>v*S+S/2,Q=v=>(31-v)*S+S/2;
  for(let x=0;x<32;x++)for(let y=0;y<32;y++){const b=blocked(m,x,y);
    for(const[d,t]of[[0,roadX(m,x)],[1,roadY(m,y)]]){if(b[d])continue;c.strokeStyle=t&128?'#7c8cff':'#9aa0aa';c.lineWidth=LANES[t&3]*S/16;c.beginPath();c.moveTo(P(x),Q(y));c.lineTo(P(x+STEP[d][0]),Q(y+STEP[d][1]));c.stroke();}
  }
  if(lights)for(let x=0;x<32;x++)for(let y=0;y<32;y++)if(blocked(m,x,y).includes(0)&&junctionKind(m,x,y)===1){c.fillStyle=COL.y;c.beginPath();c.arc(P(x),Q(y),S*.3,0,7);c.fill();}
}
const clampC=v=>Math.max(0,Math.min(31,v));
function cellAt(cv,ev,S){const r=cv.getBoundingClientRect();return[clampC(Math.floor((ev.clientX-r.left)*cv.width/r.width/S)),clampC(31-Math.floor((ev.clientY-r.top)*cv.height/r.height/S))];}
