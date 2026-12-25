// Helpers shared by the newer reports. Plain scripts, no build step, works from file://.
const $=s=>document.querySelector(s);
const unb64=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0));
const hex=(n,w=2)=>n.toString(16).toUpperCase().padStart(w,'0');
const COL={y:'#ffd43b',c:'#22b8cf',g:'#4ade80',r:'#ff6b6b',dim:'#aaa',panel:'#1b1d24'};
// offset in the Spectrum's interleaved bitmap -> [x byte, y line]
const zxPos=o=>[o&31,(o>>8&7)|(o>>5&7)<<3|(o>>11&3)<<6];
// draw a 1-bit picture: bytes, row length in bytes, rows, at x,y with pixel size s
function bits(c,data,stride,rows,x,y,s,ink='#eee',paper='#000',cols=stride){
  if(paper){c.fillStyle=paper;c.fillRect(x,y,cols*8*s,rows*s);}
  c.fillStyle=ink;
  for(let r=0;r<rows;r++)for(let b=0;b<cols;b++){const v=data[r*stride+b];for(let i=0;i<8;i++)if(v>>(7-i)&1)c.fillRect(x+(b*8+i)*s,y+r*s,s,s);}
}
function text(c,t,x,y,col='#eee',font='15px system-ui,sans-serif',al='left'){c.fillStyle=col;c.font=font;c.textAlign=al;c.fillText(t,x,y);c.textAlign='left';}
// requestAnimationFrame loop with a play/pause button; starts paused for reduced-motion users
function player(btn,step,auto=true){
  let on=auto&&!matchMedia('(prefers-reduced-motion: reduce)').matches,last=0;
  const lab=()=>btn.textContent=on?'Pause':'Play';
  btn.onclick=()=>{on=!on;lab();};lab();
  const f=t=>{const dt=Math.min(100,t-last);last=t;if(on)step(dt);requestAnimationFrame(f);};requestAnimationFrame(f);
  return{pause(){on=false;lab();}};
}
