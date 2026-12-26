// The first-person picture, drawn the way the game does it: far to near, with two columns of numbers per shape.
const EDGE=unb64(D.edge),MD=D.model;           // edge bytes; objects as lists of points and faces
const TILE1=[0x3c,4,4,8,8,8,4,8,0,4,8,4,4,8,8,4,0,0,8,4,8,0,8,4,0,0,4,8,4,0,4,8],DIAG=[0,0,0,0,0,0,1,1,0,0,0,0,0,0,1,1];
function screen(){const s=new Uint8Array(32*192);for(let y=8;y<192;y++)if(y&1)s.fill(255,y*32+1,y*32+31);return s;}
// the outline: an edge that goes up is written to the left column, one that goes down to the right column
function outline(pts){const L=new Int32Array(256),R=new Int32Array(256);let lo=255,hi=0,any=false,mn=1e9,mx=-1e9;
  pts.forEach((p,i)=>{const q=pts[(i+1)%pts.length];if(p[1]===q[1])return;const up=q[1]>p[1],T=up?L:R,a=up?q:p,b=up?p:q;   // a is the upper end
    let x=a[0],y=a[1];const dx=Math.abs(b[0]-x),dy=y-b[1],st=b[0]>x?1:-1;any=true;lo=Math.min(lo,b[1]);hi=Math.max(hi,y);
    const w=(y,x)=>{if(y>=0x38&&y<0xF0)T[y]=x;};
    if(dy>dx){let e=-1-(dy>>1);w(y,x);for(let i=0;i<dy;i++){y--;e+=dx;if(e>=0){e-=dy;x+=st;}w(y,x);}}
    else{const every=(st<0)===up;let e=-1-(dx>>1);w(y,x);for(let i=0;i<dx;i++){x+=st;e+=dy;if(e>=0){e-=dx;y--;w(y,x);}else if(every)w(y,x);}}});
  if(!any){for(const p of pts){mn=Math.min(mn,p[0]);mx=Math.max(mx,p[0]);}const y=pts[0][1];if(y<0x38||y>=0xF0)return null;L[y]=mn;R[y]=mx;lo=hi=y;}
  return{L,R,lo:Math.max(lo,0x38),hi:Math.min(hi,0xEF)};}
function fill(s,pts,col,far){const o=outline(pts);if(!o||o.lo>o.hi)return false;const m=o.lo+o.hi>>1;if(o.R[m]<o.L[m])return false;       // wrong way round: a back side
  const f=col>>2&3,v=[8,0,12,4][f]|(far||(col&3)===f?16:0);
  for(let y=o.hi;y>=o.lo;y--){let l=o.L[y],r=o.R[y];if(r<l)break;const ln=247-y,odd=239-y&1;if(r<8||l>=248)continue;
    const base=ln*32,k=(v|odd)<<3,pat=[0,255,odd?0x55:0xaa,odd?0x33:0xcc][v>>2&3];
    let ca=0,cb=31;let ma=255,mb=255;const ga=l>=8,gb=r<248;ca=ga?l>>3:1;cb=gb?r>>3:30;
    for(let c=ca;c<=cb;c++){let val=pat,keep=0;const le=ga&&c===ca,re=gb&&c===cb;
      if(le){keep|=0xff00>>(l&7)&255;val=EDGE[k+(l&7)];}if(re){keep|=0x7f>>(r&7);const w=EDGE[k+16+(r&7)];val=le?val&w:w;}
      s[base+c]=s[base+c]&keep|val&~keep;}}
  return true;}
// list everything to paint, in order. eye = a slot of the world w
function paintList(w,me,yaw,pitch){const m=w.o[me],eye=m.h*256+m.f,q=(yaw+32&255)>>6,out=[];
  const X=a=>(s16(a-((yaw-10&255)<<8))+0xAB)*12>>8,Y=(dy,d)=>s16(polar(dy,d).a-0x20-(pitch<<8))>>4;
  const real=(u,v)=>q===0?[u,v]:q===1?[v,31-u]:q===2?[31-u,31-v]:[31-v,u];
  const mu=[m.x,30-m.z,30-m.x,m.z][q],mv=[m.z,m.x,30-m.z,30-m.x][q],cache=new Map();
  const P=(u,v)=>{const k=v*32+u;if(!cache.has(k)){const[x,z]=real(u,v),p=polar((x-m.x)*256-128,(z-m.z)*256-128);cache.set(k,[X(p.a),Y(w.h[z][x]*256-eye,p.d),p.a]);}return cache.get(k);};
  const add=(pts,col,far,what)=>{const xs=pts.map(p=>p[0]);if(Math.max(...xs)<8||Math.min(...xs)>=248||Math.max(...xs)-Math.min(...xs)>1200)return;out.push({pts,col,far,...what});};
  const tile=(u,v)=>{const x=[u,v,30-u,30-v][q],z=[v,30-u,30-v,u][q],on=w.tile.get(z*32+x),s=on===undefined?w.shape[z][x]:0;
    const a=P(u,v),b=P(u,v+1),c=P(u+1,v+1),d=P(u+1,v),what={x,z};
    if(!s)add([a,b,c,d],TILE1[(u^v)&1?8:0],false,what);
    else{let k=s,e=(s-4*q)&15,g;if(s===4||s===12)g=q&1;else{if((e&3)===1){add([a,b,c,d],TILE1[s],false,what);k=-1;}g=DIAG[e];if(((s>>2&1)+q-2&255)<2)k|=16;}
      if(k>=0){add(g?[a,b,d]:[a,b,c],TILE1[k],false,what);add(g?[c,d,b]:[c,d,a],TILE1[k^16],false,what);}}
    if(on!==undefined)stack(on,what);};
  const stack=(s,what)=>{const l=[];for(;s!==undefined;s=w.o[s].under)l.unshift(s);while(l.length){const o=w.o[l[0]],d=eye-o.h*256-o.f;if(d<0||d===0&&o.type===6)break;body(l.shift(),what);}while(l.length)body(l.pop(),what);};
  const body=(s,what)=>{const o=w.o[s],g=MD[o.type];if(!g)return;const p=polar(o.x-m.x<<8,o.z-m.z<<8),dy=o.h*256+o.f-eye,R=s16(p.a-((yaw-10&255)<<8));
    const V=g.v.map(([a,r,h])=>{const t=((o.a===undefined?0:o.a)+a<<8)-p.a,q=sincos(t),sn=(q.sin>>8)*r>>8,cs=(q.cos>>8)*r>>8,n=polar(q.sin&1?-sn:sn,p.d+(q.cos&1?-cs:cs));return[(R+s16(n.a)+0xAB)*12>>8,Y(dy+h,n.d)];});
    const back=g.two===3?dy>0:g.two===2?(((o.a<<8)-p.a>>8)+0xC0&128)>0:false;      // some objects are painted in two halves
    for(const ps of back?[0,1]:[2])for(const f of g.f)if(ps===2||f.b===ps)add(f.i.map(i=>V[i]),f.c,p.d>>8>=15,{...what,obj:o.type});};
  for(let v=30;v>=mv;v--){for(let u=0;u<mu;u++)tile(u,v);for(let u=30;u>mu;u--)tile(u,v);if(v>mv)tile(mu,v);}
  const b=P(mu,mv+1),c=P(mu+1,mv+1);add([[X((yaw-11&255)<<8),-255],[b[0],b[1]],[c[0],c[1]],[X((yaw+10&255)<<8),-255]],TILE1[(mu^mv)&1?8:0],false,{x:m.x,z:m.z});
  return out;}
