// The painter, the skeleton and the little scripts of Thanatos, written again in JavaScript.
const sg=v=>v<<24>>24,shapes={};
{const b=unb64(SHAPES);let p=0;for(const[n,l]of SHAPE_LEN){shapes[n]=b.subarray(p,p+l);p+=l;}}
// a stored shape: [joints] height, width+kind, outline, picture. Rows run from the bottom up.
const decoded={};
function shape(n){
  if(decoded[n])return decoded[n];
  const m=shapes[n],s={joints:[],move:null,h:0,rows:[],mask:[]};if(!m)return decoded[n]=s;let p=0;
  if(m[0]&128){const f=m[p++];for(let i=0;i<(f&15);i++,p+=3)s.joints.push([m[p]>>1,sg(m[p+1]),sg(m[p+2])]);if(f&16){s.move=[sg(m[p]),sg(m[p+1])];p+=2;}}
  s.h=m[p++];if(!s.h)return decoded[n]=s;
  s.w=m[p]&63;s.kind=m[p++]>>6;s.wb=s.w+7>>3;const q=p;
  if(s.kind>=2)for(let r=0;r<s.h;r++){const R=[];
    if(s.kind===3){const b=m[p++];if(b)R.push([b&7,(b&7)+(b>>3)]);}
    else{let x=0,n;do{x+=m[p++];n=m[p++];R.push([x,x+(n&127)]);x+=n&127;}while(n&128);}
    s.mask.push(R);}
  s.maskBytes=p-q;for(let r=0;r<s.h-2;r++,p+=s.wb)s.rows.push(m.subarray(p,p+s.wb));
  s.picBytes=s.wb*(s.h-2);return decoded[n]=s;
}
// a picture of 256 x 128 dots with one ink colour for each cell of 8 x 8
const picture=(hor=96)=>({pix:new Uint8Array(32768),ink:new Uint8Array(512).map((_,i)=>i>>5<hor>>3?1:0),hor,clip:128});
// opt: nomask, noclaim = leave out the outline or the rule about colours
function paint(P,s,x,y,flags,col,opt={}){
  if(!s.h)return;const mir=flags&128,up=flags&64,W=(s.w+7&56)-1;
  if(!(col&128)){const t=up?y:y-s.h+2,b=up?y+s.h-2:y-1,c1=x+s.w-1>>3;
    for(let cy=Math.max(0,t>>3);cy<=Math.min(15,b>>3);cy++)for(let cx=Math.max(0,x>>3);cx<=Math.min(31,c1);cx++){const i=cy*32+cx;
      if(P.ink[i]===col)continue;if(P.ink[i]<3&&!opt.noclaim)for(let r=0;r<8;r++)P.pix.fill(0,(cy*8+r)*256+cx*8,(cy*8+r)*256+cx*8+8);P.ink[i]=col;}}
  for(let r=0;r<s.h;r++){const yy=up?y+r:y-r;if(yy<0||yy>=P.clip)continue;
    if(s.kind>=2&&!(flags&32)&&!opt.nomask)for(const[a,b]of s.mask[r])for(let q=a;q<b;q++){const X=x+(mir?W-q:q);if(X>=0&&X<256)P.pix[yy*256+X]=0;}
    if(r&&r<=s.h-2){const R=s.rows[r-1];for(let q=0;q<s.wb*8;q++)if(R[q>>3]>>7-(q&7)&1){const X=x+(mir?W-q:q);if(X>=0&&X<256)P.pix[yy*256+X]=1;}}}
}
// read a jointed object into a list of parts
function parts(m,page){
  let p=0;const b0=m[p++];if(b0&16)p++;const n=(m[p++]&31)+1,col0=b0&7|(b0&8)<<4,L=[];
  for(let i=0;i<n;i++){const at=p,c=m[p],f=m[p+1];p+=2;let k=f,col=col0,anim=null;const set=[];
    while(k&1){k=m[p];if((k&192)===192){set.push([k>>1&15,sg(m[p+1]),sg(m[p+2])]);p+=3;}else if(k&64){col=k>>2&7|k&128;p++;}else if(k&128)p+=1+3*(k>>1&15);else{anim=k;p++;}}
    L.push({at,shape:anim===null?c:page[c],anim,joint:f>>1&15,flags:f&0xE0,col,set});}
  return{base:b0&0xC0,parts:L};
}
// follow the joints: every part gets its place from a point that an earlier part left behind
function place(m,page,x,y,J){
  const o=parts(m,page),out=[];J=J||Array.from({length:16},()=>[0,0]);
  for(const q of o.parts){for(const[i,a,b]of q.set)J[i]=[a,b];
    let[jx,jy]=J[q.joint];const s=shape(q.shape),from=[jx,jy],left=[];
    for(const[i,a,b]of s.joints){J[i]=[jx+a,jy+b];left.push(J[i]);}
    if(s.move){jx+=s.move[0];jy+=s.move[1];}
    const X=o.base&128?-(jx+(s.w+7&56)):jx,Y=o.base&64?-jy:jy;
    out.push({n:q.shape,s,x:x+X,y:y+Y,flags:o.base^q.flags,col:q.col,joint:q.joint,from,left,anim:q.anim});}
  return out;
}
// one step of the scripts. m: the object (it starts at address $7A99), page: 256 bytes at $7700
function animate(m,page,frame,rnd){
  for(const q of parts(m,page).parts){if(q.anim===null||q.anim&8)continue;
    const sp=q.anim>>1&3;let go=sp===1||sp===0&&!(rnd()&7)||sp===2&&!(frame&1)||sp===3&&!(frame&3),c=m[q.at];
    if(!go&&page[c]!==7)continue;
    do{c++;for(;;){const v=page[c];if(v<0xFD)break;
        if(v===0xFD)c=page[c+1];
        else if(v===0xFF)c=rnd()&7?c+2:page[c+1];
        else{let n=page[c+1];c+=2;while(n--){const a=page[c]|page[c+1]<<8;if(a>>8===0x77)page[a&255]=page[c+2];else if(a>=0x7A99&&a<0x7AD1)m[a-0x7A99]=page[c+2];c+=3;}}}
    }while(page[c]===7);
    m[q.at]=c;}
}
function pose(name){const m=unb64(POSES[name]),page=new Uint8Array(256);page.set(unb64(SCRIPT));page[0x50]=AIM[name][0];page[0x52]=AIM[name][1];return{m,page};}
const INK=['#000','#1f2bff','#e03131','#f03df0','#2bd94a','#22c3d6','#f2e63a','#eee'];
function show(c,P,s=2,ox=0,oy=0){
  c.fillStyle='#000';c.fillRect(ox,oy,256*s,P.hor*s);c.fillStyle=INK[1];c.fillRect(ox,oy+P.hor*s,256*s,(128-P.hor)*s);
  for(let y=0;y<128;y++)for(let x=0;x<256;x++)if(P.pix[y*256+x]){let n=1;while(x+n<256&&(x+n&7)&&P.pix[y*256+x+n])n++;c.fillStyle=INK[P.ink[(y>>3)*32+(x>>3)]&7];c.fillRect(ox+x*s,oy+y*s,n*s,s);x+=n-1;}
}
// perspective: a place along the road, a height and a distance plane give a dot
const project=(x,cam,h,pl)=>{const[w,k,base]=PLANES[pl];return[((x-cam+w)*k>>7)-160,base-(h*k>>7)];};
function line(P,a,b,ink=2){let[x,y]=a,[X,Y]=b;const dx=Math.abs(X-x),dy=Math.abs(Y-y),sx=Math.sign(X-x),sy=Math.sign(Y-y);let e=dx-dy;
  for(;;){if(x>=0&&x<256&&y>=0&&y<128){P.pix[y*256+x]=1;P.ink[(y>>3)*32+(x>>3)]=ink;}if(x===X&&y===Y)break;const t=2*e;if(t>-dy){e-=dy;x+=sx;}if(t<dx){e+=dx;y+=sy;}}}
// fill a wall column by column of cells: smear the line's dots inwards, then only colour the cells
function smear(P,c0,c1,solid){let cells=0,bytes=0;const go=(cx,rows,down)=>{let i=0;while(i<rows.length&&P.ink[rows[i]*32+cx]!==2)i++;if(i===rows.length)return;
    let v=0;for(;i<rows.length&&P.ink[rows[i]*32+cx]===2&&!solid[rows[i]*32+cx];i++)for(let r=0;r<8;r++){const y=rows[i]*8+(down?r:7-r),o=y*256+cx*8;for(let b=0;b<8;b++){if(P.pix[o+b])v|=1<<b;if(v>>b&1)P.pix[o+b]=1;}bytes++;}
    for(;i<rows.length;i++){solid[rows[i]*32+cx]=1;cells++;}};
  for(let cx=Math.max(0,c0);cx<=Math.min(31,c1);cx++){go(cx,[0,1,2,3,4,5,6,7,8,9,10,11],true);go(cx,[15,14,13,12],false);}return{cells,bytes};}
