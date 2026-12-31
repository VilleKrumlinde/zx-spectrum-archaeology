"""Compare a Python copy of Tau Ceti's painter, geometry and robot rule with the game itself.
usage: python3 solids.py SNAPSHOT ROM"""
import math,random,sys
from common import flying,call
s=flying(*sys.argv[1:3]); m=s.mem(); random.seed(1)
MASK=[255>>i for i in range(8)]+[0xFF00>>(i+1)&255 for i in range(8)]

def solid(buf,prof,x,base,scale,angle,pat,lamp):
    step=65535//scale; pos=0
    for n in range(scale,0,-1):
        v=prof[pos>>8]; w=v&127; pos=pos+step&65535; y=base-(scale-n); P=lamp if v>127 else pat; o=n&1
        if y<0: return
        if y>=128: continue
        if not w: return
        h=w*scale>>8; B=angle*h*4>>8&255; C=2*h&255; L=x-h; D=255; c=k=0
        if L>=127 or L<-255: continue
        if L>=0: C=C+(L&7)&255; B=B+(L&7)&255; D=MASK[L&7]; c=L>>3
        elif C<-L: continue
        else: C+=L; k=2*(B<-L); B=B+L&255
        while c<16:
            e=P[k+o]; B-=8
            if B<0: f=MASK[B+8]; k+=2; e=e&~f|P[k+o]&f; B&=255
            C-=8; a=y*16+c
            if C<0: D&=MASK[16+C]
            buf[a]=buf[a]&~D|D&e; c+=1; D=255
            if C<0: break

same=0; N=2000
for _ in range(N):
    t=random.randrange(27); scale=random.randrange(1,256); base=random.randrange(40,200); level=random.randrange(4)
    head=random.randrange(65536); bear=head+random.randrange(-6000,6000)&65535
    call(s,0xD0FF); s.poke(0x9C00,t,*[0]*19); s.poke(0x9C10,bear&255,bear>>8,scale,base)
    s.poke(0xDEC6,head&255,head>>8); s.poke(0xFF10,0,1,1,0,0,0); s.poke(0xC528,0x10+8*level,0xF8); call(s,0xC738)
    d=head-bear&65535; x=((d^32768)-32768>>6)+64; a=-(bear>>8)&255; q=0xF810+8*level+(4 if a&128 else 0)
    hi=s.bank(0); b=bytearray(2048); solid(b,m[(128+t)*256:(129+t)*256],x,base,scale,a&127,hi[q-0xC000:q-0xC000+12],hi[0x3830:0x383C])
    same+=bytes(b)==hi[0x3000:0x3800]
print(f'painter: {same} of {N} pictures identical')

same=n=0
for _ in range(2000):
    x,y=random.randrange(-1792,2048),random.randrange(-1792,2048); h=random.randrange(125); eye=random.randrange(73); d=math.isqrt(x*x+y*y)
    if d<65: continue
    X,Y=abs(x),abs(y); a=int(math.atan(min(X,Y)*256//max(X,Y)/256)/math.tau*1024+.5)*64
    if X>=Y: a=16384-a
    if y<0: a=32768-a
    if x<0: a=-a
    v=abs(h-eye)*32//d; want=(a&65535,d,16320//d,96+(v if h<=eye else -v)&255)
    s.poke(0x9C00,1,x&255,x>>8&255,y&255,y>>8&255,h,*[0]*14,255); s.poke(0xDEBD,0,0); s.poke(0xDEC0,0,0); s.poke(0xDEC2,eye); s.poke(0xDEC6,a&255,a>>8&255)
    call(s,0xC599); call(s,0xC5A8); n+=1; same+=(s.word(0x9C10),s.word(0x9C0E),s.peek(0x9C12),s.peek(0x9C13))==want
print(f'direction, distance, size, ground line: {same} of {n} identical')

DIR=[(0,-2),(-1,-1),(-2,0),(-1,1),(0,2),(1,1),(2,0),(1,-1)]
KIND={9:(2,6,4,8),10:(3,7,-2,7),11:(2,5,2,6)}                         # near, far, turn, speed
def rule(kind,state,dist,bear,v):
    near,far,turn,speed=KIND[kind]
    if state&128:
        if dist<far: return state,v
        i=state; state=0
    elif dist<near: state|=128; i=(bear>>4)+turn
    else:
        state+=1; i=bear>>4
        if state<16: return state,v
        state=0
    dx,dy=DIR[(i&14)>>1]; return state,(dx*speed&255,dy*speed&255)
same=0
for _ in range(N):
    k=random.choice(list(KIND)); st=random.randrange(16)|random.choice((0,128)); d=random.randrange(8); b=random.randrange(256); v=(random.randrange(256),random.randrange(256))
    s.poke(0x9C00,k,0,3,0,3,0x7C,0x10,*v,st,0,128,0,0,0,d,0,b,0,0,255); s.poke(0xDEA8,0); call(s,0xB76A,ix=0x9C00,iy=0xDEA8)
    same+=(s.peek(0x9C09),(s.peek(0x9C07),s.peek(0x9C08)))==rule(k,st,d,b,v)
print(f'robots: {same} of {N} decisions identical')
