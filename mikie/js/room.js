// The game's drawing language, rewritten in JavaScript. It runs the original script bytes from data.js.
const MEM=new Uint8Array(65536);for(const [a,b] of MK.seg)MEM.set(unb64(b),a);
const MOVE=[[0,-1],[1,-1],[1,0],[1,1],[0,1],[-1,1],[-1,0],[-1,-1]],DIRN=['up','up-right','right','down-right','down','down-left','left','up-left'];
// run room r, stop after `limit` commands; returns bitmap (one byte per cell line), colours, depth map and a log
function room(r,limit=1e9){
  const M=MEM.slice(),bm=new Uint8Array(6144),at=new Uint8Array(768),dp=new Uint8Array(768).fill(255),log=[];
  let x=0,y=0,margin=0,adv=2,mode=0,attr=255,font=0xF550,tall=0,dep=0,base=0,dOn=false,n=0,last=null;
  const W=a=>M[a]|M[a+1]<<8,STOP={};
  const say=(a,d,t)=>{if(n++>=limit)throw STOP;log.push({a,d,t});if(log.length>9)log.shift();};
  const step=d=>{x=x+MOVE[d][0]&31;y=y+MOVE[d][1]&255;};
  const char=c=>{const h=tall||1;last=[x,y,h];if(dOn&&y<24)dp[y*32+x]=dep+base&255;
    for(let i=0;i<8*h;i++){const yy=y*8+i,v=M[font+c*8+(i/h|0)],o=yy*32+x;if(yy>191)break;bm[o]=[v,bm[o]^v,bm[o]|v,v^255][mode];if(attr!==255)at[(yy>>3)*32+x]=attr;}step(adv);};
  const run=(a,d,end=255)=>{for(;;){const c=M[a++];if(c===end)return a;a=cmd(c,a,d);}};
  const cmd=(c,a,d)=>{const v=M[a],p=a-1;
    if(c>=32){say(p,d,'draw tile '+c);char(c);return a;}
    switch(c){
      case 0:say(p,d,`go to column ${v}, row ${M[a+1]}`);x=v;y=M[a+1];return a+2;
      case 1:say(p,d,'after each tile, move '+DIRN[v]);adv=v;return a+1;
      case 2:if(v<4){say(p,d,'drawing mode: '+['replace','invert','add','negative'][v]);mode=v;return a+1;}
        if(v===4){say(p,d,'tiles '+M[a+1]+' times as tall');tall=M[a+1];return a+2;}
        if(v===5){say(p,d,'back to normal settings');tall=mode=base=margin=x=y=0;dOn=false;adv=2;attr=255;font=0xF550;return a+1;}
        say(p,d,'depth off');dOn=false;return a+1;
      case 3:say(p,d,'left margin '+v);margin=v;return a+1;
      case 4:say(p,d,`draw tile ${v}, ${M[a+1]} times`);for(let i=0;i<M[a+1];i++)char(v);return a+2;
      case 5:say(p,d,v===255?'leave colours alone':'colour '+v);attr=v;return a+1;
      case 6:font=W(a);return a+2;
      case 7:return a+1;
      case 8:{const t=W(a);a+=2;
        if(t===0x7585){say(p,d,'fill rectangles with colour');while(M[a]!==255){for(let j=M[a+1];j<=M[a+3];j++)for(let i=M[a];i<=M[a+2];i++)at[j*32+i]=M[a+4];a+=5;}return a+1;}
        if(t===0x769E){say(p,d,'write 8 colours into the shared shell');let q=0x7766;for(let i=0;i<8;i++){do{M[W(q)]=M[a];q+=2;}while(M[q]!==255);q++;a++;}return a;}
        say(p,d,'call machine code (draws the pupils)');return a;}
      case 9:say(p,d,'run a sub-script');run(W(a),d+1);return a+2;
      case 10:bm.fill(0);return a;
      case 11:at.fill(0);return a;
      case 13:say(p,d,'next row, back to the margin');x=margin;y++;return a;
      case 14:say(p,d,'step '+DIRN[v]);step(v);return a+1;
      case 15:say(p,d,`repeat a piece ${v} times`);for(let i=0;i<v;i++)run(W(a+1),d+1,15);return a+3;
      case 16:say(p,d,'draw shared object '+v);run(W(0x774C+2*v),d+1);return a+1;
      case 17:say(p,d,'margin = this column');margin=x;return a;
      case 18:x=v;return a+1;
      case 19:y=v;return a+1;
      case 20:say(p,d,'depth on, offset '+v);dep=v;dOn=true;return a+1;
      case 21:say(p,d,'depth number '+v);base=v;return a+1;
      case 22:say(p,d,'depth number '+(v>127?v-256:'+'+v));base=base+v&255;return a+1;
      case 23:dp.fill(255);return a;
      case 24:font=0xF550;return a;
      case 25:font=0x6C9C;return a;
    }return a;};
  try{run(MK.rooms[r],0);}catch(e){if(e!==STOP)throw e;}
  return{bm,at,dp,log,n,last};
}
const zxCol=(a,ink)=>{const v=a&64?255:205,c=ink?a&7:a>>3&7;return`rgb(${(c>>1&1)*v},${(c>>2&1)*v},${(c&1)*v})`;};
// paint a room at x0,y0 with pixel size s; `over` may change a byte: (offset, value) -> value
function paintRoom(c,R,x0,y0,s,over=(o,v)=>v,rows=24){
  for(let j=0;j<rows;j++)for(let i=0;i<32;i++){const a=R.at[j*32+i];c.fillStyle=zxCol(a,0);c.fillRect(x0+i*8*s,y0+j*8*s,8*s,8*s);c.fillStyle=zxCol(a,1);
    for(let l=0;l<8;l++){const o=(j*8+l)*32+i,v=over(o,R.bm[o]);for(let b=0;b<8;b++)if(v>>(7-b)&1){let e=b;while(e<7&&v>>(6-e)&1)e++;c.fillRect(x0+(i*8+b)*s,y0+(j*8+l)*s,(e-b+1)*s,s);b=e;}}}
}
// hero pictures: 0,1 walk right; 2,3 walk down. Four stored positions each, 3 columns of 32 lines
const HERO=unb64(MK.hero),heroByte=(f,sh,col,l)=>col<0||col>2||l<0||l>31?0:HERO[f*384+sh*96+col*32+l];
