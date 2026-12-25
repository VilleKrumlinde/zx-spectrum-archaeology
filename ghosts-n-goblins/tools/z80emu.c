/* Instrumented Z80/48K Spectrum emulator for analysis. No ROM needed: the few
 * ROM entry points the game uses are emulated at high level (see rom()).
 * usage: z80emu mem.bin regs.json|- out_prefix frames [key@from-to ...] [opts]
 *   key: 0..9, a..z, space, enter     opts: beam (tearing stats), snap=N (dump every N loops), prof, log=F (log writes of loop F), poke=ADDR:VAL@loop (held from then on), once=ADDR:VAL@loop, trace=ADDR[,ADDR] (print regs)
 * No contention model: timings are nominal T-states. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef uint8_t u8; typedef uint16_t u16; typedef int8_t s8;
static u8 m[65536]; static u8 A,F,B,C,D,E,H,L,A_,F_,B_,C_,D_,E_,H_,L_,I,R; static u16 IX,IY,SP,PC; static int iff,halted; static long long T;
static int mainloop=0,frame=0; static unsigned prof[65536]; static unsigned long long proft[65536]; static u8 seen[65536];
static FILE *lg; static int logloop=-1; static long long T0;
enum{CF=1,NF=2,PF=4,HF=16,ZF=64,SF=128};
static u8 szp[256];
static inline u8 rd(u16 a){return m[a];}
/* beam analysis: first/last write time of every bitmap byte in this loop, relative to the last interrupt before the loop */
static long long ft[0x1800],lt[0x1800],Tint; static int beam; static u8 b0[0x1800];
static inline void wr(u16 a,u8 v){ if(a>=0x4000){ if(beam&&a<0x5800){int i=a-0x4000;if(!ft[i])ft[i]=T;lt[i]=T;} if(lg&&mainloop==logloop&&a<0x5b00) fprintf(lg,"%lld %04X %02X %02X %04X\n",T-T0,a,m[a],v,PC); m[a]=v; } }
static u16 rw(u16 a){return rd(a)|rd(a+1)<<8;} static void ww(u16 a,u16 v){wr(a,v);wr(a+1,v>>8);}
static void push(u16 v){SP-=2;wr(SP+1,v>>8);wr(SP,v);} static u16 pop(){u16 v=rw(SP);SP+=2;return v;}
#define BC (B<<8|C)
#define DE (D<<8|E)
#define HL (H<<8|L)
static void sBC(u16 v){B=v>>8;C=v;} static void sDE(u16 v){D=v>>8;E=v;} static void sHL(u16 v){H=v>>8;L=v;}
static u8 keys[8];
static u8 in(u16 p){ if(!(p&1)){u8 r=0x1f;for(int i=0;i<8;i++)if(!(p>>(8+i)&1))r&=~keys[i];return r|0xa0;} if((p&0xff)==0x1f)return 0; return 0xff;}
static u8 f8(int x){return ++x,x;}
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
static void step(){ ixp=0; u8 op=nx(); R=(R&128)|((R+1)&127);
 while(op==0xdd||op==0xfd){ixp=op==0xdd?&IX:&IY;op=nx();T+=4;}
 int x=op>>6,y=op>>3&7,z=op&7;
 if(op==0xcb){ u16 a=0;u8 v; if(ixp){a=*ixp+(s8)nx();op=nx();x=op>>6;y=op>>3&7;z=op&7;v=rd(a);T+=x==1?16:19;}else{op=nx();x=op>>6;y=op>>3&7;z=op&7;v=z==6?rd(HL):g(z);a=HL;T+=z==6?(x==1?12:15):8;}
  int mm=ixp||z==6; if(x==1){F=(F&CF)|HF|((v>>y&1)?(y==7?SF:0):ZF|PF);return;}
  v=x==0?rot(y,v):x==2?v&~(1<<y):v|1<<y; if(mm)wr(a,v); if(z!=6)stp(z,v);return;}
 if(op==0xed){ ixp=0;op=nx();x=op>>6;y=op>>3&7;z=op&7;T+=8; if(x==1){switch(z){
   case 0:{u8 v=in(BC);T+=4;F=(F&CF)|szp[v];if(y!=6)st(y,v);break;} case 1:T+=4;break;
   case 2:{int a=HL,b=g16(y>>1),c=F&CF,r;T+=7;if(y&1){r=a+b+c;F=(((a^~b)&(a^r)&0x8000)?PF:0);}else{r=a-b-c;F=NF|(((a^b)&(a^r)&0x8000)?PF:0);}F|=(((a^b^r)>>8)&HF)|(r>>16&1)|((r&0xffff)?0:ZF)|(r>>8&SF);sHL(r);break;}
   case 3:{u16 a=nw();T+=12;if(y&1)s16(y>>1,rw(a));else ww(a,g16(y>>1));break;}
   case 4:{u8 v=A;A=0;alu(2,v);break;} case 5:PC=pop();iff=1;T+=6;break; case 6:break;
   case 7:if(y==0){I=A;T++;}else if(y==1){R=A;T++;}else if(y==2||y==3){A=y==2?I:R;F=(F&CF)|(szp[A]&~PF)|(iff?PF:0);T++;}else if(y==4){u8 v=rd(HL);wr(HL,A<<4|v>>4);A=(A&0xf0)|(v&15);F=(F&CF)|szp[A];T+=10;}else if(y==5){u8 v=rd(HL);wr(HL,v<<4|(A&15));A=(A&0xf0)|v>>4;F=(F&CF)|szp[A];T+=10;}}}
  else if(x==2&&y>3&&z<2){int d=(y&1)?-1:1;T+=8; if(z==0){wr(DE,rd(HL));sHL(HL+d);sDE(DE+d);sBC(BC-1);F=(F&(SF|ZF|CF))|(BC?PF:0);if(y>5&&BC){PC-=2;T+=5;}}
   else{u8 v=rd(HL);u8 r=A-v;F=(F&CF)|NF|(szp[r]&~PF)|((A^v^r)&HF);sHL(HL+d);sBC(BC-1);if(BC)F|=PF;if(y>5&&BC&&r){PC-=2;T+=5;}}}
  else fprintf(stderr,"ED %02X at %04X\n",op,PC);return;}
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
  case 3:if(y==0){PC=nw();T+=6;}else if(y==2){nx();T+=7;}else if(y==3){A=in(A<<8|nx());T+=7;}else if(y==4){u16 v=rw(SP);ww(SP,hlx());shlx(v);T+=15;}else if(y==5){SWP(D,H)SWP(E,L)}else if(y==6)iff=0;else iff=1;break;
  case 4:{u16 a=nw();T+=6;if(cond(y)){push(PC);PC=a;T+=7;}break;}
  case 5:if(y&1){u16 a=nw();push(PC);PC=a;T+=13;}else{T+=7;push(y==6?A<<8|F:g16(y>>1));}break;
  case 6:T+=3;alu(y,nx());break;
  case 7:push(PC);PC=y*8;T+=7;}
}
/* ---- high-level ROM ---- */
static const char*rowk[8]={"^zxcv","asdfg","qwert","12345","09876","poiuy","\nlkjh"," ~mnb"};
static void rom(){ static int warned[0x4000];
 if(PC==0x0038){ /* IM1: FRAMES++, set LAST_K */ frame++; for(int r=0;r<8;r++)for(int b=0;b<5;b++)if(keys[r]>>b&1){u8 k=rowk[r][b];m[0x5c08]=k=='\n'?13:k;m[0x5c3b]|=0x20;} iff=1; T+=900; PC=pop(); return;}
 if(PC==0x028e){ int any=0;for(int i=0;i<8;i++)any|=keys[i]; D=0xff;E=any?1:0xff;F=ZF;T+=600;PC=pop();return;}
 if(PC==0x03b5){ T+=(long long)(DE+1)*2*(HL*4+118/2); PC=pop(); return;}
 if(!warned[PC]++)fprintf(stderr,"ROM call %04X from %04X\n",PC,rw(SP)); PC=pop(); }
static long js(const char*s,const char*k){char b[32];sprintf(b,"\"%s\":",k);const char*p=strstr(s,b);return p?strtol(p+strlen(b),0,10):0;}
static int tr[16],ntr; struct ev{int r,b,f,t;}evs[4096];int nev;struct pk{int a,v,f,once;}pks[64];int npk;
static void dump(const char*p,const char*sfx,int n){char fn[512];sprintf(fn,"%s%s%05d.mem",p,sfx,n);FILE*f=fopen(fn,"wb");fwrite(m,1,65536,f);fclose(f);}
int main(int c,char**v){ FILE*f=fopen(v[1],"rb");fread(m,1,65536,f);fclose(f);char js_[4096]={0};f=fopen(v[2],"rb");fread(js_,1,4095,f);fclose(f);
 for(int i=0;i<256;i++){int p=0;for(int b=0;b<8;b++)p^=i>>b&1;szp[i]=(i&0x80)|(i?0:ZF)|(p?0:PF);}
 long a=js(js_,"af");A=a>>8;F=a;sBC(js(js_,"bc"));sDE(js(js_,"de"));sHL(js(js_,"hl"));a=js(js_,"af_");A_=a>>8;F_=a;a=js(js_,"bc_");B_=a>>8;C_=a;a=js(js_,"de_");D_=a>>8;E_=a;a=js(js_,"hl_");H_=a>>8;L_=a;IX=js(js_,"ix");IY=js(js_,"iy");SP=js(js_,"sp");PC=js(js_,"pc");I=0x3f;
 int frames=atoi(v[4]),snap=0,doprof=0,stats=0;
 for(int i=5;i<c;i++){char*s=v[i];if(!strncmp(s,"snap=",5))snap=atoi(s+5);else if(!strcmp(s,"prof"))doprof=1;else if(!strcmp(s,"stats"))stats=1;else if(!strcmp(s,"beam"))beam=1;else if(!strncmp(s,"log=",4)){logloop=atoi(s+4);char fn[512];sprintf(fn,"%slog.txt",v[3]);lg=fopen(fn,"w");}
  else if(!strncmp(s,"trace=",6)){char*q=s+6;while(*q){tr[ntr++]=strtol(q,&q,16);if(*q==',')q++;}}
  else if(!strncmp(s,"once=",5)){unsigned aa,vv;int ff=0;sscanf(s+5,"%x:%x@%d",&aa,&vv,&ff);pks[npk++]=(struct pk){aa,vv,ff,1};}
  else if(!strncmp(s,"poke=",5)){unsigned aa,vv;int ff=0;sscanf(s+5,"%x:%x@%d",&aa,&vv,&ff);pks[npk++]=(struct pk){aa,vv,ff};}
  else{char*at=strchr(s,'@');int fr,to;sscanf(at+1,"%d-%d",&fr,&to);int k=at-s==1?*s:!strncmp(s,"space",5)?' ':'\n';for(int r=0;r<8;r++)for(int b=0;b<5;b++)if(rowk[r][b]==k)evs[nev++]=(struct ev){r,b,fr,to};}}
 long long nextint=69888,lastloop=0; int lastframe=0; FILE*sf=0; if(stats){char fn[512];sprintf(fn,"%sstats.csv",v[3]);sf=fopen(fn,"w");fprintf(sf,"loop,frames,busyT,idleT,cost,mode,scroll\n");}
 long long haltT=0,hs=0,delT=0,ds=0; int cost=0;
 while(frame<frames){
  if(T>=nextint){ static long long pi; pi=nextint; if(halted)Tint=pi; nextint+=69888; memset(keys,0,8);for(int i=0;i<nev;i++)if(frame>=evs[i].f&&frame<evs[i].t)keys[evs[i].r]|=1<<evs[i].b;
   if(iff){ if(halted){halted=0;PC++;haltT+=T-hs;} iff=0;push(PC);PC=0x38;T+=13;} else frame++; }
  if(halted){T+=4;continue;}
  if(PC<0x4000){rom();continue;}
  if(PC==0x8cf4&&beam){ static long long base; static FILE*bf; if(!bf){char fn[512];sprintf(fn,"%sbeam.csv",v[3]);bf=fopen(fn,"w");fprintf(bf,"loop,paint0,paint1,half,split,written\n");}
   int half=0,before=0,after=0,wrt=0; long long p0=1LL<<60,p1=0;
   for(int i=0;i<0x1800;i++)if(ft[i]){int y=(i>>8&7)|(i>>5&7)<<3|(i>>11&3)<<6,x=i&31; if(y<16||x>=30)continue; wrt++;
     long long f_=ft[i]-base,l_=lt[i]-base; if(f_<p0)p0=f_; if(l_>p1)p1=l_;
     long long b1=14336+224*y+4*x,b2=b1+69888; if((f_<b1&&l_>b1)||(f_<b2&&l_>b2))half++; if(l_<b1)before++; else if(l_>b2)after++; }
   if(mainloop&&wrt)fprintf(bf,"%d,%lld,%lld,%d,%d,%d\n",mainloop,p0,p1,half,before+after,wrt); memset(ft,0,sizeof ft); base=Tint; }
  if(PC==0x8cf4){ if(sf&&mainloop)fprintf(sf,"%d,%d,%lld,%lld,%d,%d,%d\n",mainloop,frame-lastframe,T-lastloop-haltT-delT,haltT+delT,cost,m[0xbfa7],m[0xbf8f]|m[0xbf90]<<8);
   mainloop++;for(int i=0;i<npk;i++)if(pks[i].once?pks[i].f==mainloop:pks[i].f<=mainloop)m[pks[i].a]=pks[i].v; if(snap&&mainloop%snap==0)dump(v[3],"L",mainloop); lastloop=T;T0=T;haltT=delT=0;lastframe=frame; }
  if(PC==0x8dd6){ds=T;cost=m[0xbfa2];} if(PC==0x8deb)delT+=T-ds;
  for(int i=0;i<ntr;i++)if(PC==tr[i])printf("%d %04X A%02X F%02X BC%04X DE%04X HL%04X IX%04X SP%04X BC'%04X HL'%04X T%lld phase%d col%d y%d yv%d\n",mainloop,PC,A,F,BC,DE,HL,IX,SP,B_<<8|C_,H_<<8|L_,T-T0,m[0xdf15],m[0xdf16],m[0xdf17],(s8)m[0xdf1e]);
  u16 p=PC;long long t=T;step(); if(halted)hs=T; prof[p]++;proft[p]+=T-t; }
 dump(v[3],"end",frame);fprintf(stderr,"loops %d PC %04X SP %04X frames %d\n",mainloop,PC,SP,frame);
 if(doprof){char fn[512];sprintf(fn,"%sprof.txt",v[3]);f=fopen(fn,"w");for(int i=0;i<65536;i++)if(prof[i])fprintf(f,"%04X %u %llu\n",i,prof[i],proft[i]);fclose(f);}
 if(sf)fclose(sf); return 0;}
