// The Sentinel's own arithmetic, rewritten in JavaScript from the Z80 code. Numbers are kept as 8 and 16 bit integers.
const T0=unb64(D.atanLo),T1=unb64(D.atanHi),TH=unb64(D.hyp);      // the game's tables: arctangent, and length from slope
const s16=v=>v<<16>>16;
const mul16=(v,k)=>(v>>8)*k+((v&255)*k>>8)&0xffff;                 // 16 bit value times k/256
// ---- random numbers and landscapes
function rng(n){const d=String(n).padStart(4,'0');let b=[parseInt(d.slice(2),16),parseInt(d.slice(0,2),16),1,0,0];
  const f=()=>{f.n++;for(let i=0;i<8;i++){let c=b[2]>>3&1^b[4]&1;for(let j=0;j<5;j++){const v=b[j]<<1|c;b[j]=v&255;c=v>>8;}}return b[4];};f.n=0;f.state=()=>b.slice();return f;}
function shapeOf(M,x,z){const a=M[z][x],d=M[z][x+1],c=M[z+1][x+1],b=M[z+1][x];
  if(a===d){if(a===b)return a===c?0:a<c?10:3;if(c===b)return b<d?1:9;if(c!==d)return 12;return d<b?6:15;}
  if(a===b){if(c===d)return d<b?5:13;if(c===b)return b<d?14:7;return 4;}
  if(c===d){if(d!==b)return 4;return d>=a?2:11;}return 12;}
function generate(n,snap=()=>{},pairs=0,each=0){
  const r=rng(n),buf=new Array(256).fill(0),M=[...Array(32)].map(()=>Array(32).fill(0)),copy=()=>M.map(q=>q.slice());
  for(let i=80;i>=0;i--)buf[i]=r();
  const two=()=>{const a=r();return(a>>3&15)+(a&7);},scale=n?two()+14:24;
  for(let z=31;z>=0;z--)for(let x=31;x>=0;x--)M[z][x]=r();
  snap('noise',copy());
  const line=(get,put,spikes)=>{for(let c=34;c>=0;c--)buf[c]=get(c&31);
    if(spikes)for(let c=31;c>=0;c--){const a=buf[c],m=buf[c+1],b=buf[c+2];if(m<b&&m<a)buf[c+1]=Math.min(a,b);else if(m>b&&m>a)buf[c+1]=Math.max(a,b);}
    else for(let c=0;c<32;c++)buf[c]=buf[c]+buf[c+1]+buf[c+2]+buf[c+3]>>2;
    for(let c=31;c>=0;c--)put(c,buf[c]);};
  const smooth=(s,name)=>{for(let k=0;k<2;k++){for(let z=31;z>=0;z--)line(c=>M[z][c],(c,v)=>M[z][c]=v,s);for(let x=31;x>=0;x--)line(c=>M[c][x],(c,v)=>M[c][x]=v,s);snap(name+(k+1),copy());}};
  smooth(false,'smooth');
  for(let z=0;z<32;z++)for(let x=0;x<32;x++){let h=((M[z][x]-128)*scale>>8)+6;M[z][x]=Math.min(Math.max(h,0)+1,11);}
  snap('scaled',copy());smooth(true,'spikes');
  const L={n,scale,h:M,shape:M.map((q,z)=>q.map((_,x)=>x<31&&z<31?shapeOf(M,x,z):0)),objs:[]};
  // how many watchers
  const hi=n/100|0,H=(hi/10|0)*16+hi%10,lo=n%100,maxW=H?8:Math.min(8,(lo/10|0)+1);let cnt=1;
  if(n)for(;;){const a=r(),v=a<<1&255;let e=v?Math.clz32(v)-24:7;if(a&128)e=~e;e=e+(H>>4)+2&255;if(e<8){cnt=Math.min(e+1,maxW);break;}}
  // the highest flat square of every 4 by 4 block
  const top=new Array(256).fill(0),bx=[],bz=[],used=new Set();let cur=0;
  for(let c=0;c<64;c++){const x0=(c&7)*4,z0=(c>>3)*4;for(let z=z0;z<Math.min(31,z0+4);z++)for(let x=x0;x<Math.min(31,x0+4);x++)
    if(!L.shape[z][x]&&M[z][x]>=top[16+c]){top[16+c]=M[z][x];bx[c]=x;bz[c]=z;cur=Math.max(cur,M[z][x]);}}
  const put=(slot,type,x,z)=>{L.objs.push({slot,type,x,z,h:M[z][x],a:(r()&0xf8)+0x60&255});used.add(z*32+x);};
  let k=0;L.blocks=[];
  while(k<cnt){let cand=[];while(cur>0){for(let c=63;c>=0;c--)if(top[16+c]===cur)cand.push(c);if(cand.length)break;cur--;}
    if(!cand.length)break;
    const mask=(255>>Math.clz32(cand.length)-24);let e;do e=r()&mask;while(e>=cand.length);
    const c=cand[e];L.blocks.push(c);for(const o of[-9,-8,-7,-1,0,1,7,8,9])top[16+c+o]=0;
    if(!k){put(63,6,bx[c],bz[c]);L.objs[0].a=0;}put(k,k?1:5,bx[c],bz[c]);r();k++;}
  L.watchers=k;L.low=cur;let slot=62;
  const co=()=>{let v;do v=r()&31;while(v===31);return v;};
  const place=h=>{let t=0;for(;;){t=t-1&255;if(!t&&++h>=12)return null;const x=co(),z=co();if(used.has(z*32+x)||L.shape[z][x]||M[z][x]>=h)continue;return[x,z];}};
  if(!n)put(slot,0,8,17);else{let p;while(!(p=place(Math.min(L.low,6))));put(slot,0,...p);}
  slot--;let t=Math.min(48-3*k,two()+10);L.trees=0;
  while(t--){const p=place(L.low);if(!p)break;put(slot--,2,...p);L.trees++;}
  const pair=()=>{let a=r()&15,b=r()>>4;return''+(b>9?b-6:b)+(a>9?a-6:a);};
  for(let i=0;i<38;i++)pair();for(let i=0;i<pairs;i++)pair();   // pairs, each: what the traps for crackers change
  L.code='';for(let i=0;i<4;i++){L.code+=pair();for(let k=0;k<each;k++)r();}L.draws=r.n;return L;}
// ---- angles. 65536 is a full circle
function atan(num,den){              // num <= den. returns [angle, slope in 1/256]
  if(num>=den)return[0x2000,255];
  let q=0,h=num;for(let i=0;i<16;i++){q=q*2;h=h*2;if(h>=den){h-=den;q++;}}
  const e=q>>8,a=T0[e]|T1[e+1]<<8,b=T0[e+1]|T1[e+2]<<8;             // two neighbours in the table, blended in quarters
  switch(q>>6&3){case 0:return[a,e];case 2:return[a+b>>1,e];case 1:return[a+b+(a-b>>1)>>1,e];default:return[a+b+(b-a>>1)>>1,e];}}
function polar(dx,dz){                // two differences -> bearing and distance. bearing 0 is +z, 0x4000 is +x
  const X=Math.abs(dx),Z=Math.abs(dz);let a,s,big,small;
  if(Z>=X){big=Z;small=X;if(!big)return{a:dz<0?0x8000:0,d:0};[a,s]=atan(X,Z);if((dx<0)!==(dz<0))a=-a;if(dz<0)a+=0x8000;}
  else{big=X;small=Z;[a,s]=atan(Z,X);if((dx<0)===(dz<0))a=-a;a+=dx<0?0xC000:0x4000;}
  return{a:a&0xffff,d:big+(mul16(small,TH[(s>>1)+(s&1)])>>1)};}
// ---- sine and cosine without a table: x - x*x*x/6 for small angles, 1 - x*x/2 of the rest for large ones
function part(r){if(r>>8<0x7A){const h=r>>8,c=(0xAB*h>>8)*h;return(r-mul16(c,h))*2&0xfffe;}
  const y=0xC900-r,t=mul16(y,y>>8)*2&0xffff;return t?65536-t&0xfffe|0:0xfffe;}
function sincos(a){const hi=a>>8&255,r=mul16(a<<2&0xffff,0xC9),q=[part(r),part(0xC900-r)],k=hi>>6&1;
  return{sin:q[k]|hi>>7,cos:q[k^1]|(hi>>7^hi>>6)&1};}              // bit 0 holds the sign
function smul(a,b){let neg=b&1;if(a<0){a=-a;neg^=1;}
  const v=((a>>8)*(b&255)+(a&255)*(b>>8)+128>>8)+(a>>8)*(b>>8);return neg?-v:v;}
const sh4=v=>v&1?-(v>>4):v>>4;
function vector(yaw,pitch){const p=sincos(pitch),y=sincos(yaw),c=sh4(p.cos);return{x:smul(c,y.sin),y:sh4(p.sin),z:smul(c,y.cos)};}
// ---- follow a ray through the landscape
// w={h:[z][x], shape:[z][x], tile: Map key z*32+x -> top slot, o: slots {type,x,z,h,f,under}}
function march(w,me,v,mode,target,trace){
  const m=w.o[me];let x=m.x*65536+0x8000,z=m.z*65536+0x8000,y=(m.h*256+m.f)*256,hit=false,tree=false;
  const end=(ok,why)=>({ok,hit,tree,why,x:x>>16,z:z>>16});
  for(;;){x+=v.x;y+=v.y;z+=v.z;const cx=x>>16&255,cz=z>>16&255;if(cx>=31||cz>=31)return end(false,'edge');
    const fx=x>>8&255,fz=z>>8&255,yy=y>>8,yh=yy>>8;let lim=0x80,frac=0,boulder=false,solid=false,height=w.h[cz][cx];
    if(trace)trace.push([x/65536,yy/256,z/65536]);
    let s=w.tile.get(cz*32+cx),flat=w.shape[cz][cx]===0;
    if(s!==undefined){flat=true;const d=Math.max(...[fx,fz].map(q=>q<128?127-q:q-128));
      for(;s!==undefined;s=w.o[s].under){const o=w.o[s],at=o.h*256+o.f;if(s===target)hit=true;
        if(o.type===6&&d<0x64){lim=0x10;frac=o.f+0x20&255;height=o.h+(o.f+0x20>>8);break;}
        if(o.type===3&&d<0x40){boulder=true;const q=at-0x60;frac=q&255;height=q>>8;break;}
        if(o.type===2){if(d<0x40){const q=at-yy+0xE0;if(q>=0&&q>>2<256&&(q>>2)>=d&&!hit)tree=true;}}
        else if(o.type===3||o.type===6)solid=true;}
    }
    if(flat){const d=height*256+frac-yy;if(d<0)continue;if(d>>8||(d&255)>=lim||solid)return end(false,'ground');
      if(!(mode||boulder)&&v.y>=0)return end(false,'ground');
      if(cx===m.x&&cz===m.z)continue;return end(true,'landed');}
    const c=[w.h[cz][cx],w.h[cz+1][cx],w.h[cz+1][cx+1],w.h[cz][cx+1]];c.push(c[0]);let k=w.shape[cz][cx];
    if(k===4||k===12){if(c.some(q=>yh>=q))continue;return end(false,'slope');}
    if((k&3)===1)k=k>>2&1;else{k=k&1?(k>>2)+2&3:k>>2;const u=k&1?255-fx:fx;k=[0,3,1,0,1,2,2,3][k*2+(u>=fz?1:0)];}
    let u=k&1?fx:fz;if(k&2)u=255-u;const g=c[k]*256+(c[k+1]<c[k]?-(c[k]-c[k+1])*u:(c[k+1]-c[k])*u);
    if(yy>=g)continue;return end(false,'slope');}}
// can object 'me' see object 't'? two rays: one to the eyes, one to the square
function sees(w,me,t,traces){const a=w.o[me],b=w.o[t],q=polar(b.x-a.x<<8,b.z-a.z<<8),dy=b.h*256+b.f-a.h*256-a.f;
  const ray=d=>{const p=polar(d,q.d),tr=traces&&[];const r=march(w,me,vector(q.a,p.a),true,t,tr);if(traces)traces.push(tr);return r;};
  const eye=b.type===0?ray(dy):null,foot=ray(dy-0xE0);return{eye:!!(eye&&eye.hit),foot:foot.hit,tree:foot.tree||!!(eye&&eye.tree),behind:!!(eye&&eye.tree),yaw:q.a};}
function world(L){const w={h:L.h,shape:L.shape,tile:new Map(),o:{}};
  for(const q of L.objs){const key=q.z*32+q.x,u=w.tile.get(key);let h=q.h,f=0xE0;if(u!==undefined){h=w.o[u].h+1;f=w.o[u].f;}
    w.o[q.slot]={type:q.type,x:q.x,z:q.z,h,f,under:u,a:q.a};w.tile.set(key,q.slot);}return w;}
// ---- helpers for the pages
const NAMES=['your robot','sentry','tree','boulder','meanie','the Sentinel','tower'];
const shade=(h,flat)=>`hsl(${flat?150:205} ${flat?45:30}% ${16+h*5}%)`;
function drawMap(c,L,x0,y0,s,col){for(let z=0;z<31;z++)for(let x=0;x<31;x++){c.fillStyle=(col&&col(x,z))||shade(L.h[z][x],!L.shape[z][x]);c.fillRect(x0+x*s,y0+(30-z)*s,s-.5,s-.5);}
  for(const o of L.objs){if(o.type===6)continue;const X=x0+(o.x+.5)*s,Y=y0+(30.5-o.z)*s;c.fillStyle={0:'#fff',1:COL.y,2:'#1fae5b',5:COL.r}[o.type];c.beginPath();c.arc(X,Y,s*(o.type===2?.26:.45),0,7);c.fill();}}
function showBits(c,s,x0,y0,k,ink,from=1,to=31,shift=0){c.fillStyle='#000';c.fillRect(x0,y0,(to-from)*8*k,184*k);c.fillStyle=ink;for(let y=8;y<192;y++)for(let b=from;b<to;b++){const v=s[y*32+b];if(!v)continue;if(v===255){c.fillRect(x0+(b-from)*8*k,y0+(y-8)*k,8*k,k);continue;}for(let i=0;i<8;i++)if(v>>7-i&1)c.fillRect(x0+((b-from)*8+i)*k,y0+(y-8)*k,k,k);}}
const INK=['#0f0','#ff0','#f33','#f3f','#fff','#0ff','#ff0','#0f0'];
