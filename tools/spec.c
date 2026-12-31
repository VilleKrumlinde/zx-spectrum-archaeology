/* Spectrum 48K/128K core for analysis, built as a shared library and driven from
 * Python (see spec.py). There is no ROM: calls into it stop the run so the caller
 * can decide. Contention is approximate and optional.
 *   cc -O2 -w -shared -fPIC -o libspec.so spec.c */
#include <stdint.h>
#include <string.h>
typedef uint8_t u8; typedef uint16_t u16; typedef int8_t s8;
u8 ram[8][16384], romimg[16384]; static u8*pg[4]; static int bankof[4];
static u8 A,F,B,C,D,E,H,L,A_,F_,B_,C_,D_,E_,H_,L_,I,R; static u16 IX,IY,SP,PC;
static int iff,im,halted,eid,nbad; static long long T;
int is128,contend,flen=69888; u8 keys[8],joy,border,ay[16],aysel,p7; long long nextint=69888; int frames;
u16 hist[256]; u8 hi_; unsigned prof[65536]; unsigned long long proft[65536]; u8 bp[65536],wmap[65536]; long long haltT;
struct w{long long t;int frame;u16 pc,a;u8 v,old,bank,pad;} wlog[1<<21]; int nw_; static u16 ipc;
struct w olog[1<<18]; int no_; int logout;
static void page(int s,int b){pg[s]=ram[b];bankof[s]=b;}
static void wait_(void){ static const int pat[8]={6,5,4,3,2,1,0,0}; long t=T-(nextint-flen); int ln=is128?228:224,st=is128?14361:14335; t-=st; if(t<0||t>=192L*ln)return; t%=ln; if(t<128)T+=pat[t&7]; }
static inline int slow(u16 a){return (a>>14)==1||(is128&&(a>>14)==3&&(bankof[3]&1));}
static inline u8 rd(u16 a){if(contend&&slow(a))wait_();return a<0x4000?romimg[a]:pg[a>>14][a&16383];}
static inline void wr(u16 a,u8 v){ if(contend&&slow(a))wait_(); if(wmap[a]&&nw_<(1<<21)){struct w*q=wlog+nw_++;q->t=T-(nextint-flen);q->frame=frames;q->pc=ipc;q->a=a;q->v=v;q->old=a<0x4000?romimg[a]:pg[a>>14][a&16383];q->bank=a<0x4000?255:bankof[a>>14];} if(a>=0x4000)pg[a>>14][a&16383]=v; }
static u8 in(u16 p){ if(!(p&1)){u8 r=0x1f;for(int i=0;i<8;i++)if(!(p>>(8+i)&1))r&=~keys[i];return r|0xa0;} if((p&0xff)==0x1f)return joy; if(p==0xfffd)return ay[aysel&15]; return 0xff;}
static void out(u16 p,u8 v){ if(logout&&no_<(1<<18)){struct w*q=olog+no_++;q->t=T-(nextint-flen);q->frame=frames;q->pc=ipc;q->a=p;q->v=v;}
 if(!(p&1))border=v; if(is128&&!(p&0x8002)&&!(p7&32)){p7=v;page(3,v&7);} if((p&0xc002)==0xc000)aysel=v; else if((p&0xc002)==0x8000)ay[aysel&15]=v;}
enum{CF=1,NF=2,PF=4,HF=16,ZF=64,SF=128};
static u8 szp[256];

static u16 rw(u16 a){return rd(a)|rd(a+1)<<8;} static void ww(u16 a,u16 v){wr(a,v);wr(a+1,v>>8);}
static void push(u16 v){SP-=2;wr(SP+1,v>>8);wr(SP,v);} static u16 pop(){u16 v=rw(SP);SP+=2;return v;}
#define BC (B<<8|C)
#define DE (D<<8|E)
#define HL (H<<8|L)
static void sBC(u16 v){B=v>>8;C=v;} static void sDE(u16 v){D=v>>8;E=v;} static void sHL(u16 v){H=v>>8;L=v;}
static u8 nx(){return rd(PC++);} static u16 nw(){u16 v=rw(PC);PC+=2;return v;}
static void alu(int op,u8 v){ int r,c=F&CF; switch(op){
 case 0:case 1: r=A+v+(op?c:0); F=(szp[r&255]&~PF)|((A^v^r)&HF)|(((A^~v)&(A^r)&0x80)?PF:0)|(r>>8&1); A=r;break;
 case 2:case 3:case 7: r=A-v-(op==3?c:0); F=(szp[r&255]&~PF)|((A^v^r)&HF)|(((A^v)&(A^r)&0x80)?PF:0)|(r>>8&1)|NF; if(op!=7)A=r;break;
 case 4: A&=v;F=szp[A]|HF;break; case 5: A^=v;F=szp[A];break; case 6: A|=v;F=szp[A];break;}}
static u8 inc(u8 v){u8 r=v+1;F=(F&CF)|(szp[r]&~PF)|((r&15)?0:HF)|(r==0x80?PF:0);return r;}
static u8 dec(u8 v){u8 r=v-1;F=(F&CF)|(szp[r]&~PF)|((v&15)?0:HF)|(v==0x80?PF:0)|NF;return r;}
static u8 rot(int op,u8 v){int c;u8 r;switch(op){case 0:c=v>>7;r=v<<1|c;break;case 1:c=v&1;r=v>>1|c<<7;break;case 2:c=v>>7;r=v<<1|(F&CF);break;case 3:c=v&1;r=v>>1|(F&CF)<<7;break;
 case 4:c=v>>7;r=v<<1;break;case 5:c=v&1;r=(v>>1)|(v&0x80);break;case 6:c=v>>7;r=v<<1|1;break;default:c=v&1;r=v>>1;}F=szp[r]|c;return r;}
static u16 add16(u16 a,u16 b){int r=a+b;F=(F&(SF|ZF|PF))|(((a^b^r)>>8)&HF)|(r>>16&1);return r;}
static int cond(int c){switch(c){case 0:return !(F&ZF);case 1:return F&ZF;case 2:return !(F&CF);case 3:return F&CF;case 4:return !(F&PF);case 5:return F&PF;case 6:return !(F&SF);default:return F&SF;}}
static u16 *ixp; 
static u8 g(int n){switch(n){case 0:return B;case 1:return C;case 2:return D;case 3:return E;case 4:return ixp?*ixp>>8:H;case 5:return ixp?*ixp:L;case 7:return A;}return 0;}
static u8 gp(int n){u16*s=ixp;ixp=0;u8 r=g(n);ixp=s;return r;}
static void st(int n,u8 v){switch(n){case 0:B=v;break;case 1:C=v;break;case 2:D=v;break;case 3:E=v;break;case 4:if(ixp)*ixp=(*ixp&255)|v<<8;else H=v;break;case 5:if(ixp)*ixp=(*ixp&0xff00)|v;else L=v;break;case 7:A=v;}}
static void stp(int n,u8 v){u16*s=ixp;ixp=0;st(n,v);ixp=s;}
static u16 hlx(){return ixp?*ixp:HL;} static void shlx(u16 v){if(ixp)*ixp=v;else sHL(v);}
static u16 ea(){if(!ixp)return HL;s8 d=nx();T+=8;return *ixp+d;}
static u16 g16(int n){return n==0?BC:n==1?DE:n==2?hlx():SP;} static void s16(int n,u16 v){if(n==0)sBC(v);else if(n==1)sDE(v);else if(n==2)shlx(v);else SP=v;}
#define SWP(a,b){u8 t=a;a=b;b=t;}
/* the refresh counter: one step for each opcode byte fetched, prefixes included, and also while halted and when an interrupt is accepted */
#define REFRESH() (R=(R&128)|((R+1)&127))
static void step(){ ixp=0; u8 op=nx(); REFRESH();
 while(op==0xdd||op==0xfd){ixp=op==0xdd?&IX:&IY;op=nx();REFRESH();T+=4;}
 int x=op>>6,y=op>>3&7,z=op&7;
 if(op==0xcb){ u16 a=0;u8 v; if(ixp){a=*ixp+(s8)nx();op=nx();x=op>>6;y=op>>3&7;z=op&7;v=rd(a);T+=x==1?16:19;}else{op=nx();REFRESH();x=op>>6;y=op>>3&7;z=op&7;v=z==6?rd(HL):g(z);a=HL;T+=z==6?(x==1?12:15):8;}
  int mm=ixp||z==6; if(x==1){F=(F&CF)|HF|((v>>y&1)?(y==7?SF:0):ZF|PF);return;}
  v=x==0?rot(y,v):x==2?v&~(1<<y):v|1<<y; if(mm)wr(a,v); if(z!=6)stp(z,v);return;}
 if(op==0xed){ ixp=0;op=nx();REFRESH();x=op>>6;y=op>>3&7;z=op&7;T+=8; if(x==1){switch(z){
   case 0:{u8 v=in(BC);T+=4;F=(F&CF)|szp[v];if(y!=6)st(y,v);break;} case 1:T+=4;out(BC,y==6?0:g(y));break;
   case 2:{int a=HL,b=g16(y>>1),c=F&CF,r;T+=7;if(y&1){r=a+b+c;F=(((a^~b)&(a^r)&0x8000)?PF:0);}else{r=a-b-c;F=NF|(((a^b)&(a^r)&0x8000)?PF:0);}F|=(((a^b^r)>>8)&HF)|(r>>16&1)|((r&0xffff)?0:ZF)|(r>>8&SF);sHL(r);break;}
   case 3:{u16 a=nw();T+=12;if(y&1)s16(y>>1,rw(a));else ww(a,g16(y>>1));break;}
   case 4:{u8 v=A;A=0;alu(2,v);break;} case 5:PC=pop();iff=1;T+=6;break; case 6:im=(y&3)<2?0:(y&3)-1;break;
   case 7:if(y==0){I=A;T++;}else if(y==1){R=A;T++;}else if(y==2||y==3){A=y==2?I:R;F=(F&CF)|(szp[A]&~PF)|(iff?PF:0);T++;}else if(y==4){u8 v=rd(HL);wr(HL,A<<4|v>>4);A=(A&0xf0)|(v&15);F=(F&CF)|szp[A];T+=10;}else if(y==5){u8 v=rd(HL);wr(HL,v<<4|(A&15));A=(A&0xf0)|v>>4;F=(F&CF)|szp[A];T+=10;}}}
  else if(x==2&&y>3&&z<2){int d=(y&1)?-1:1;T+=8; if(z==0){wr(DE,rd(HL));sHL(HL+d);sDE(DE+d);sBC(BC-1);F=(F&(SF|ZF|CF))|(BC?PF:0);if(y>5&&BC){PC-=2;T+=5;}}
   else{u8 v=rd(HL);u8 r=A-v;F=(F&CF)|NF|(szp[r]&~PF)|((A^v^r)&HF);sHL(HL+d);sBC(BC-1);if(BC)F|=PF;if(y>5&&BC&&r){PC-=2;T+=5;}}}
  else if(x==2&&y>3&&z<4){int d=(y&1)?-1:1;T+=8; if(z==2){wr(HL,in(BC));sBC(BC-0x100);}else{u8 v=rd(HL);sBC(BC-0x100);out(BC,v);}
   sHL(HL+d);F=(F&CF)|NF|(BC>>8&SF)|(BC>>8?0:ZF);if(y>5&&BC>>8){PC-=2;T+=5;}}   /* INI OUTI and family */
  else nbad++;return;}
 T+=4;
 if(x==0)switch(z){
  case 0:if(y==0)break;if(y==1){SWP(A,A_)SWP(F,F_)break;}{s8 d=nx();if(y==2){T+=4;B--;if(B){PC+=d;T+=5;}}else{T+=3;if(y==3||cond(y-4)){PC+=d;T+=5;}}}break;
  case 1:if(y&1){T+=7;shlx(add16(hlx(),g16(y>>1)));}else{T+=6;s16(y>>1,nw());}break;
  case 2:if(y<4){T+=3;u16 a=(y>>1)?DE:BC;if(y&1)A=rd(a);else wr(a,A);}else{u16 a=nw();T+=y<6?12:9;if(y==4)ww(a,hlx());else if(y==5)shlx(rw(a));else if(y==6)wr(a,A);else A=rd(a);}break;
  case 3:T+=2;s16(y>>1,g16(y>>1)+((y&1)?-1:1));break;
  case 4:case 5:if(y==6){u16 a=ea();T+=7;wr(a,z==4?inc(rd(a)):dec(rd(a)));}else st(y,z==4?inc(g(y)):dec(g(y)));break;
  case 6:if(y==6){u16 a=ea();if(ixp)T-=3;T+=6;wr(a,nx());}else{T+=3;st(y,nx());}break;
  case 7:switch(y){case 0:{int c=A>>7;A=A<<1|c;F=(F&(SF|ZF|PF))|c;break;}case 1:{int c=A&1;A=A>>1|c<<7;F=(F&(SF|ZF|PF))|c;break;}case 2:{int c=A>>7;A=A<<1|(F&CF);F=(F&(SF|ZF|PF))|c;break;}case 3:{int c=A&1;A=A>>1|(F&CF)<<7;F=(F&(SF|ZF|PF))|c;break;}
   case 4:{u8 a=A;int c=F&CF,d=0;if((F&HF)||(a&15)>9)d=6;if(c||a>0x99){d|=0x60;c=1;}u8 r=(F&NF)?a-d:a+d;F=(F&NF)|szp[r]|((a^r)&HF)|c;A=r;break;}
   case 5:A=~A;F|=HF|NF;break;case 6:F=(F&(SF|ZF|PF))|CF;break;case 7:F=(F&(SF|ZF|PF))|((F&CF)?HF:CF);}}
 else if(x==1){if(op==0x76){halted=1;PC--;}else if(z==6){u16 a=ea();T+=3;stp(y,rd(a));}else if(y==6){u16 a=ea();T+=3;wr(a,gp(z));}else st(y,g(z));}
 else if(x==2){if(z==6){u16 a=ea();T+=3;alu(y,rd(a));}else alu(y,g(z));}
 else switch(z){
  case 0:T++;if(cond(y)){PC=pop();T+=6;}break;
  case 1:if(y&1){if(y==1){PC=pop();T+=6;}else if(y==3){SWP(B,B_)SWP(C,C_)SWP(D,D_)SWP(E,E_)SWP(H,H_)SWP(L,L_)}else if(y==5)PC=hlx();else{SP=hlx();T+=2;}}else{T+=6;u16 v=pop();if(y==6){A=v>>8;F=v;}else s16(y>>1,v);}break;
  case 2:{u16 a=nw();T+=6;if(cond(y))PC=a;break;}
  case 3:if(y==0){PC=nw();T+=6;}else if(y==2){u8 n=nx();out(A<<8|n,A);T+=7;}else if(y==3){A=in(A<<8|nx());T+=7;}else if(y==4){u16 v=rw(SP);ww(SP,hlx());shlx(v);T+=15;}else if(y==5){SWP(D,H)SWP(E,L)}else if(y==6)iff=0;else{iff=1;eid=1;}break;
  case 4:{u16 a=nw();T+=6;if(cond(y)){push(PC);PC=a;T+=7;}break;}
  case 5:if(y&1){u16 a=nw();push(PC);PC=a;T+=13;}else{T+=7;push(y==6?A<<8|F:g16(y>>1));}break;
  case 6:T+=3;alu(y,nx());break;
  case 7:push(PC);PC=y*8;T+=7;}
}

static int interrupt(void){ if(!iff)return 0; REFRESH(); if(halted){halted=0;PC++;} iff=0; push(PC); if(im==2){PC=rw(I<<8|0xff);T+=19;}else{PC=0x38;T+=13;} return 1; }
/* run until T-state budget is used. returns 0 budget, 1 breakpoint (before executing it), 2 PC in ROM, 3 frame edge */
int run(long long budget,int stopframe){ long long end=T+budget; static int stopped=-1; int from=stopped; stopped=-1; ixp=0; /* 'from': the breakpoint we resume from, not to be hit again at once */
 while(T<end){ if(T>=nextint){ nextint+=flen; frames++; if(!eid)interrupt(); else eid=2; if(stopframe)return 3; }
  if(halted){ REFRESH(); T+=4; haltT+=4; continue; }
  if(bp[PC]&&PC!=from){stopped=PC;return 1;} if(PC<0x4000&&romimg[PC]==0xff&&PC!=0){return 2;} from=-1;
  ipc=PC; hist[hi_++]=PC; u16 p=PC; long long t=T; int was=eid; step(); prof[p]++; proft[p]+=T-t; if(was==2){eid=0;interrupt();} else if(was)eid=0; }
 return 0; }
void init(int is){ is128=is; flen=is?70908:69888; for(int i=0;i<256;i++){int p=0;for(int b=0;b<8;b++)p^=i>>b&1;szp[i]=(i&0x80)|(i?0:ZF)|(p?0:PF);} page(1,5);page(2,2);page(3,0);T=0;nextint=flen;frames=0;halted=0;}
void setpage(int v){p7=v;page(3,v&7);}
/* registers as an array: AF BC DE HL AF' BC' DE' HL' IX IY SP PC I R IFF IM HALT */
void setregs(int*q){A=q[0]>>8;F=q[0];sBC(q[1]);sDE(q[2]);sHL(q[3]);A_=q[4]>>8;F_=q[4];B_=q[5]>>8;C_=q[5];D_=q[6]>>8;E_=q[6];H_=q[7]>>8;L_=q[7];IX=q[8];IY=q[9];SP=q[10];PC=q[11];I=q[12];R=q[13];iff=q[14];im=q[15];halted=q[16];}
void getregs(int*q){q[0]=A<<8|F;q[1]=BC;q[2]=DE;q[3]=HL;q[4]=A_<<8|F_;q[5]=B_<<8|C_;q[6]=D_<<8|E_;q[7]=H_<<8|L_;q[8]=IX;q[9]=IY;q[10]=SP;q[11]=PC;q[12]=I;q[13]=R;q[14]=iff;q[15]=im;q[16]=halted;}
long long now(void){return T;} void addT(int n){T+=n;} int peek(int a){return a<0x4000?romimg[a]:pg[a>>14][a&16383];} void poke(int a,int v){if(a>=0x4000)pg[a>>14][a&16383]=v;}
