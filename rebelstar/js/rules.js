// The game's rules, written again for the demos. Tested against the running game in Python (see tools/).
const bit=(a,i)=>a[i>>3]>>(7-(i&7))&1,WALLS=unb64(WALL),CLEAR=unb64(SEE),ZR=unb64(ZONES),RT=unb64(ROUTES),NR=unb64(NEAR),PL=unb64(PLANS);
const isWall=(r,c)=>bit(WALLS,r*80+c),isClear=(r,c)=>bit(CLEAR,r*80+c);
function zoneAt(r,c){for(let i=0;i<260;i+=5)if(r>=ZR[i]&&r<ZR[i+1]&&c>=ZR[i+2]&&c<ZR[i+3])return ZR[i+4];return 255;}
const ROWS={};{let i=0;while(i<RT.length-2){while(RT[i]!==255)i++;i++;if(i>=RT.length||RT[i]===255)break;const z=RT[i++],row={to:{},last:null,posts:[]};while(RT[i]!==255){if(RT[i]===254){row.last=[RT[i+1],RT[i+2]];row.posts.push(row.last);i+=3;}else row.to[RT[i++]]=row.last;}ROWS[z]=row;}}
const signpost=(z,g)=>(ROWS[z].to[g]||ROWS[z].last);
const NEARS=[[]];for(const v of NR.subarray(1))v===255?NEARS.push([]):NEARS[NEARS.length-1].push(v);
const near=(a,b)=>a===b?6:(NEARS[Math.max(a,b)][Math.min(a,b)]??6);
// can a droid at a see square b? people: a set of row*80+col
function sees(a,b,people){let[r,c]=a,dr=b[0]-r,dc=b[1]-c;const sr=dr<0?-1:1,sc=dc<0?-1:1;dr=Math.abs(dr);dc=Math.abs(dc);const M=Math.max(dr,dc),n=Math.min(dr,dc);let e=M>>1;if(!M)return true;
 for(;;){e+=n;if(e>=M){e-=M;r+=sr;c+=sc;}else if(dc>=dr)c+=sc;else r+=sr;if(r===b[0]&&c===b[1])return true;if(people.has(r*80+c)||!isClear(r,c))return false;}}
// where a shot goes that misses its perfect line
const rnd=n=>Math.floor(Math.random()*n);
function spread(chance,roll,start,aim){const dx=Math.abs(aim[0]-start[0]),dy=Math.abs(aim[1]-start[1]),d=(2*Math.max(dx,dy)+Math.min(dx,dy))*((roll-chance+1>>1)+1)&65535,n=85+chance+(chance>>1);
 return aim.map(v=>{const q=rnd(n)+65;let k=Math.floor((d>>3)/q);if((d>>3)%q<q>>1)k++;return rnd(100)<50?v-k:v+k;});}
// follow a line dot by dot; lit(x,y) says whether a dot is set
function fly(start,aim,lit,max=700){let[x,y]=start,dx=aim[0]-x,dy=aim[1]-y;const sx=dx<0?-1:1,sy=dy<0?-1:1;dx=Math.abs(dx);dy=Math.abs(dy);const M=Math.max(dx,dy),n=Math.min(dx,dy);let e=M>>1;
 for(let i=0;i<max;i++){const h=lit(x,y);if(h)return{x,y,hit:h};e+=n;if(e>=M){e-=M;x+=sx;y+=sy;}else if(dx>=dy)x+=sx;else y+=sy;}return{x,y,hit:null};}
const dot=(p,x,y)=>p[(y&8?16:0)+(x&8?8:0)+(y&7)]>>(7-(x&7))&1;
const INKS=['#000','#2b55ff','#e33','#e3e','#3d3','#3dd','#dd3','#eee'];
function tile(c,p,x,y,s,at){const paper=at>>3&7;if(paper){c.fillStyle=INKS[paper];c.fillRect(x,y,16*s,16*s);}c.fillStyle=INKS[at&7];for(let j=0;j<16;j++)for(let i=0;i<16;i++)if(dot(p,i,j))c.fillRect(x+i*s,y+j*s,s,s);}
const where=(cv,e)=>{const b=cv.getBoundingClientRect();return[(e.clientX-b.left)*cv.width/b.width,(e.clientY-b.top)*cv.height/b.height];};
