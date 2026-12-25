// Runs the game's own scenery scripts (stage 1), one column at a time.
const MEM={},TILE=unb64(GB.tiles),TID={};
GB.seg.forEach(([a,b])=>unb64(b).forEach((v,i)=>MEM[a+i]=v));GB.ids.forEach((k,i)=>TID[k]=i);
const CN={0:'end of stage',4:'return',6:'fill with blanks',8:'repeat end',10:'other tile set'};
class Stream{
  constructor(pc){this.pc=pc;this.st=[];this.loops=[];this.attr=[0,0,0,0];this.log=[];this.read=new Set();}
  b(){this.read.add(this.pc);return MEM[this.pc++];}
  note(t){this.log.push([this.st.length,t]);if(this.log.length>9)this.log.shift();}
  column(env){
    const o=[];let put=[];const flush=()=>{if(put.length)this.note('tiles '+put.map(v=>hex(v)).join(' '));put=[];};
    while(o.length<4){
      const c=this.b();
      if(c===undefined)return null;
      if(c>=32){o.push(c);put.push(c);continue;}
      flush();
      if(c===0){this.note(CN[0]);return null;}
      if(c===1){this.attr=[this.b(),this.b(),this.b(),this.b()];this.note('four colours');}
      else if(c===2){this.attr=this.attr.slice();this.attr[o.length]=this.b();this.note('colour of this row');}
      else if(c===3){const n=this.b(),t=GBSUB+2*n;this.note('piece '+n);this.st.push(this.pc);this.pc=MEM[t]|MEM[t+1]<<8;}
      else if(c===4){this.note(CN[4]);this.pc=this.st.pop();}
      else if(c===5){const l=this.b(),h=this.b();this.note('piece at '+hex(h<<8|l,4));this.st.push(this.pc);this.pc=h<<8|l;}
      else if(c===6){this.note(CN[6]);while(o.length<4)o.push(43);}
      else if(c===7){const n=this.b();this.note('repeat '+n+' times');this.loops.push(n);this.st.push(this.pc);}
      else if(c===8){const l=this.loops.length-1;if(--this.loops[l]){this.pc=this.st[this.st.length-1];}else{this.loops.pop();this.st.pop();this.note(CN[8]);}}
      else if(c===9){const v=this.b();this.note('fill with tile '+hex(v));while(o.length<4)o.push(v);}
      else if(c===10){env.set^=1;this.note(CN[10]);}
      else if(c===11){const v=this.b();this.attr=[v,v,v,v];this.note('one colour');}
    }
    flush();return[o,this.attr.slice()];
  }
}
const GBSUB=0x683C;
class Scenery{
  constructor(){this.env={set:0};this.up=new Stream(GB.start[0]);this.low=new Stream(GB.start[1]);this.cols=[];}
  next(){const u=this.up.column(this.env),l=u&&this.low.column(this.env);if(!l)return false;this.cols.push({t:u[0].concat(l[0]),a:u[1].concat(l[1]),s:this.env.set});return true;}
}
function wholeStage(){const s=new Scenery();while(s.cols.length<400&&s.next());return s.cols;}
const RGB=(v,br)=>{const k=br?255:205;return`rgb(${(v>>1&1)*k},${(v>>2&1)*k},${(v&1)*k})`;};
const inkOf=a=>RGB(a&7,a&64),paperOf=a=>RGB(a>>3&7,a&64);
const row=(c,r,y)=>TILE[TID[c.s<<8|c.t[r]]*8+y];
// one tile at pixel x,y (scale z) with a chosen colour byte; only pixels x0..x1-1 of the tile
function tile(g,c,r,x,y,z,at,x0=0,x1=8){
  if(x1<=x0)return;
  g.fillStyle=paperOf(at);g.fillRect(x+x0*z,y,(x1-x0)*z,8*z);g.fillStyle=inkOf(at);
  for(let l=0;l<8;l++){const v=row(c,r,l);for(let i=x0;i<x1;i++)if(v>>(7-i)&1){let j=i;while(j+1<x1&&v>>(6-j)&1)j++;g.fillRect(x+i*z,y+l*z,(j-i+1)*z,z);i=j;}}
}
// zigzag sprite data -> plain rows
function unzig(d,w){const o=[];for(let y=0;y*w<d.length;y++){const r=[...d.slice(y*w,y*w+w)];o.push(...(y&1?r.reverse():r));}return Uint8Array.from(o);}
