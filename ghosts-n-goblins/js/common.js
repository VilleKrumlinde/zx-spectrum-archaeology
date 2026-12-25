// Shared helpers. Plain scripts, no build step, works from file://.
const $=s=>document.querySelector(s);
const unb64=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0));
const hex=(n,w=2)=>n.toString(16).toUpperCase().padStart(w,'0');
const css=v=>getComputedStyle(document.documentElement).getPropertyValue(v).trim();
function zxColour(c,bright){const v=bright?255:205;return[(c>>1&1)*v,(c>>2&1)*v,(c&1)*v];}
// offset (0..6143) -> [x byte, y line] in the Spectrum's interleaved bitmap
const zxPos=o=>[o&31,(o>>8&7)|(o>>5&7)<<3|(o>>11&3)<<6];
// draw a 6912-byte screen; tint(offset,rgb) may recolour a byte
function zxDraw(ctx,scr,tint){
  const im=ctx.createImageData(256,192),d=im.data;
  for(let o=0;o<6144;o++){
    const[x,y]=zxPos(o),at=scr[6144+(y>>3)*32+x],b=scr[o];
    let ink=zxColour(at&7,at&64),pap=zxColour(at>>3&7,at&64);
    if(tint)[ink,pap]=tint(o,ink,pap);
    for(let i=0;i<8;i++){const c=b>>(7-i)&1?ink:pap,p=(y*256+x*8+i)*4;d[p]=c[0];d[p+1]=c[1];d[p+2]=c[2];d[p+3]=255;}
  }
  ctx.putImageData(im,0,0);
}
siteNav([['index.html',"Ghosts 'n Goblins"],['beam.html','Beam'],['collision.html','Collision'],['map.html','Map'],['walk.html','Walk'],['stack.html','Stack'],['lists.html','Lists'],['tricks.html','Small tricks'],['notes.html','Field notes']]);
// requestAnimationFrame loop with play/pause button; starts paused for reduced-motion users
function player(btn,step,auto=true){
  let on=auto&&!matchMedia('(prefers-reduced-motion: reduce)').matches,last=0;
  const lab=()=>btn.textContent=on?'Pause':'Play';
  btn.onclick=()=>{on=!on;lab();};lab();
  const f=t=>{const dt=Math.min(100,t-last);last=t;if(on)step(dt);requestAnimationFrame(f);};requestAnimationFrame(f);
  return{pause(){on=false;lab();}};
}
