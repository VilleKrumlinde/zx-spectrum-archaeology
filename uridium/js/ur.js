// Decoders for the data excerpts. Addresses follow the game's memory.
const U={};for(const k in UR)U[k]=unb64(UR[k]);
const M=a=>U.map[a-0x6a16],MW=a=>M(a)|M(a+1)<<8,WIDE=354;
const rev=v=>{let r=0;for(let i=0;i<8;i++)r|=(v>>i&1)<<7-i;return r;};
const charRow=(c,r)=>U.ch[c*8+r];
const PIECES=(()=>{let a=MW(0x6a18),o=[a];while(o.length<M(0x6a17)){while(!(M(a+3)&128))a+=4;a+=4;o.push(a);}return o;})();
// Run a dreadnought's drawing program. log(cells, text) is called once per command that draws.
function dread(n,log){
  const g=new Uint8Array(1<<16),B=0xa240;
  const put=(p,v,w)=>{p&=65535;g[p]=v;w.push([p-B,v]);};
  const piece=(hl,step,rep,id,path)=>{for(let k=0;k<rep;k++){let p=hl,a=PIECES[id];for(;;){const d=MW(a),v=M(a+2),f=M(a+3),c=f&15||256,w=[];
    if(f&64)p=piece(p,d,c,v,path.concat(v));
    else if(f&32){for(let i=0;i<c;i++){put(p,v,w);p+=d;}if(log)log(w,path,`${c} \u00d7 character ${v}`);}
    else{const t=MW(0x6a1a)+3*v,q=MW(t),W=M(t+2)&15,H=M(t+2)>>4;for(let i=0;i<c;i++){for(let y=0;y<H;y++)for(let x=0;x<W;x++)put(p+y*WIDE+x,M(q+y*W+x),w);p+=d;}if(log)log(w,path,`${c} \u00d7 stamp ${v} (${W} by ${H})`);}
    if(f&128)break;a+=4;}hl+=step;}return hl;};
  for(let a=MW(0x7091+2*n);;a+=2){const c=M(a),b=M(a+1);if(b===255&&c===255)break;const e=0x70af+(b&254),end=MW(e+2),pos=B+c+((b&1)<<8);for(let q=MW(e);q!==end;q+=3)piece(pos+MW(q)&65535,0,1,M(q+2),[M(q+2)]);}
  return g.slice(B,B+WIDE*16);
}
// ship frame as 24 rows of [picture, mask] pairs, 2 bytes wide. The second column is stored mirrored.
function ship(f,left){const o=[];for(let r=0;r<24;r++){const a=f*96+r*2,b=a+48,A=[U.ship[a],U.ship[a+1]],B=[U.ship[b],U.ship[b+1]];const [p,q]=left?[B,A]:[A,B];o.push([p,[rev(q[0]),rev(q[1])]]);}return o;}
