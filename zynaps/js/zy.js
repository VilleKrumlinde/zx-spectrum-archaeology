// Decoder for the stage format of Zynaps. Works on the original bytes in data.js.
const zyShape=k=>{const b=unb64(ZY.shp[k]),rows=[];let p=1;for(let i=0;i<b[0];i++){const c=b[p++],mk=b[p++],r=[];for(let x=0;x<8;x++)if(mk>>(7-x)&1)r.push([x,b[p++]]);rows.push([c,r]);}return rows;};
// the list of half screens of one stage: [block, variant mask, palette]
function zyMap(n,st={m:0,p:0},out=[]){const b=unb64(ZY.map[n]);for(let p=0;b[p]!==255;){const v=b[p++];if(v<128)out.push([v,st.m,st.p]);else if(v===128){const k=st.m;zyMap(b[p++],st,out);st.m=k;}else if(v&32)st.m=(v&15)<<4;else st.p=v&7;}return out;}
// the shapes of one half screen: [y, x, flips, shape]
function zyParts(k,m,out=[]){const b=unb64(ZY.blk[k]);for(let p=0;b[p]!==255;){const v=b[p];if(v&128){if((v<<1&255)&m)zyParts(b[p+1],m,out);p+=2;}else{if(b[p+1]&m)out.push([v&31,b[p+1]&15,v>>5,b[p+2]]);p+=3;}}return out;}
// place one shape on a grid: key y*4096+x -> [tile, code]
function zyPut(g,part,pal,x0=0){const [y,x,f,k]=part,R=zyShape(k),P=unb64(ZY.pal[pal]);R.forEach(([c,r],i)=>{const yy=f&1?y+R.length-1-i:y+i;if(yy>17)return;const code=(c&1?P[(c>>1|128)-0xD8]:c)|f;for(const [q,t] of r)g.set(yy*4096+x0+x+(f&2?7-q:q),[t,code]);});}
function zyStage(n){const g=new Map(),bl=zyMap(n);bl.forEach(([k,m,p],i)=>zyParts(k,m).forEach(a=>zyPut(g,a,p,i*16)));return{g,w:bl.length*16,bl};}
const zyCol=['#000','#2230ff','#ff3030','#ff30ff','#30e030','#30e0e0','#ffe030','#f4f4f4'];
const zyTile=t=>unb64(ZY.tl[t]);
function zyDraw(c,cell,x,y,s,col){const b=zyTile(cell[0]),f=cell[1];c.fillStyle=col||zyCol[cell[1]>>3&7];for(let r=0;r<8;r++){const v=b[f&1?7-r:r];for(let i=0;i<8;i++)if(v>>(f&2?i:7-i)&1)c.fillRect(x+i*s,y+r*s,s,s);}}
