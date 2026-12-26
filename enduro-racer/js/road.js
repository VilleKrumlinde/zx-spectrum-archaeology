// The road of Enduro Racer, rebuilt from its own tables. Depth runs from 0 (at your wheels) to 127 (the horizon).
const T={};for(const k of['flat','hill','bend','size','half','edgeA','edgeB','slope','shape','course'])T[k]=unb64(ER[k]);
// screen height of every depth; cur and next are the hill codes of two pieces of road, left = depth where the next one starts
function hills(cur,next,left){
  const H=[...T.flat].map(v=>(v>>1)+112),put=(z,p)=>H[z]=(T.flat[z]*T.hill[p&127]>>9)+112;let z=0;
  if(cur===0){if(next)for(let i=0;i<128-left;i++)put(left+i,[0,i,2*i,i>>1][next]);}
  else if(cur===1){let p=128-left;while(z<128){put(z++,p);p=p+1&127;if(!p&&!next)break;}}
  else if(cur===2){let p=((left-1&63)*2)^127,n=left;for(;;){for(let i=0;i<n;i++){put(z++,p);p=p+2&127;}if(z>=128||!next)break;n=128-left;}}
  else{let a=(left-1>>1)^63,n=128;if(!next){a+=64;n=left;}for(let i=0;i<n;i++)put(z++,a+(i>>1));}
  return H;}
// sideways shift of every depth for two pieces of road
function bends(cur,next,left){
  const t=k=>T.bend.slice(128*k-128,128*k),o=Array(128).fill(0);
  if(!cur){if(next){const b=t(next);for(let z=left;z<128;z++)o[z]=b[z-left];}return o;}
  const b=[...t(cur)];if(next||left>127)return b;
  const st=(left>15?b[left]-b[left-16]:T.slope[cur+left])*16;let v=b[left]*256;
  for(let z=left;z<128;z++){b[z]=v>>8;v=Math.min(65535,v+st);}return b;}
// which depth is seen on each screen line, from the horizon down. Returns [first line, list]
function lineList(H){let c=H[127];const L=[],top=c;for(let z=127;z>0;z--)if(H[z]>c){for(let i=H[z]-c;i--;)L.push(z);c=H[z];}return[top-1,L];}
// screen column of the point x to the side of the middle, at depth z
function column(z,x,bend,mirror){let v=x+bend[z];if(bend[z]===255||Math.abs(v)>255)return null;const d=(Math.abs(v)*T.size[z]*4&65535)>>8;return 128+((v<0)!==mirror?-d:d);}
// both road edges as [line, left, right, graphics, offset of the graphics]
function roadEdges(H,bend,px,mirror,travel){
  const[y,L]=lineList(H),o=[],mid=z=>column(z,px,bend,mirror);let i=0;
  while(i<L.length){const z=L[i];let n=1;while(L[i+n]===z)n++;
    const g=(z+travel)&4?T.edgeA:T.edgeB,k=3*(Math.min(T.size[z]>>1,112)&248),c=mid(z),h=T.half[z],q=L[i+n]||0,c2=n>1?mid(q):0,h2=T.half[q];
    if(c!==null&&c2!==null)for(let j=0;j<n;j++){const at=(a,b)=>{if(n===1)return a;const s=Math.floor(Math.abs(b-a)*256/n);return a+((b>=a?s:-s-1)*j>>8);};o.push([y+i+j,at(c-h,c2-h2),at(c+h,c2+h2),g,k]);}
    i+=n;}
  return o;}
function drawEdge(c,y,x,g,k,s,oy,col){c.fillStyle=col;const b=x>>3;for(let i=0;i<3;i++){const v=g[k+(x&7)*3+i];if(b+i<0||b+i>31)continue;for(let j=0;j<8;j++)if(v>>(7-j)&1)c.fillRect(((b+i)*8+j)*s,(y-oy)*s,s,s);}}
// an object picture: list of [largest depth, centre, height, bytes per line, data]
const PIC={};for(const k of['oak','bike','rock'])PIC[k]=ER[k].map(p=>[...p.slice(0,4),unb64(p[4])]);
const pick=(k,z)=>PIC[k].find(p=>z<p[0]);
function ink(c,p,x,yb,s,oy,col,paper){const[,,h,w,d]=p;for(let r=0;r<h;r++){let a=w*8,e=-1;for(let i=0;i<w*8;i++)if(d[r*w+(i>>3)]>>(7-(i&7))&1){a=Math.min(a,i);e=i;}
  if(paper&&e>=0){c.fillStyle=paper;c.fillRect((x+a)*s,(yb-h+r-oy)*s,(e-a+1)*s,s);}
  c.fillStyle=col;for(let i=0;i<w*8;i++)if(d[r*w+(i>>3)]>>(7-(i&7))&1)c.fillRect((x+i)*s,(yb-h+r-oy)*s,s,s);}}
