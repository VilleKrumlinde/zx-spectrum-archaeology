"""How fast is Tau Ceti in its 32 towns, and what would a field-of-view check have saved?
usage: python3 measure.py SNAPSHOT ROM"""
import math,random,statistics as st,sys
from common import flying,call,signed
s=flying(*sys.argv[1:3]); start=[s.peek(a) for a in range(0x4000,0x10000)]; regs=s.regs(); skip=False; n=[0,0]; T=[]

def looked(s):              # an object is in range, its offsets are known, the arithmetic is about to start
    r=s.regs(); x,y=signed(r['bc']),signed(r['de']); n[0]+=1
    d=(math.atan2(x,y)/math.tau*256-s.peek(0xDEC7)+128)%256-128
    if skip and abs(d)>=41 and math.hypot(x,y)>=64: s.regs(pc=0xC725)
s.on(0xC5F5,looked); s.on(0xC6B3,lambda s:n.__setitem__(1,n[1]+1)); s.on(0xB638,lambda s:T.append(s.l.now()))
mean={}
for skip in (False,True):
    random.seed(5); R=[]
    for town in range(32):
        for _ in range(4):
            s.regs(**regs)
            for i,b in enumerate(start):
                if s.l.peek(0x4000+i)!=b: s.l.poke(0x4000+i,b)
            call(s,0x7C95,af=town<<8,sp=0x5bd0); x,y,h=random.randrange(-1024,1024),random.randrange(-1024,1024),random.randrange(256)
            s.poke(0xDEBC,0,x&255,x>>8&255,0,y&255,y>>8&255); s.poke(0xDEC5,h); s.poke(0xDEC8,0)
            s.regs(pc=0xB629,sp=0x5be0,iff=1,iy=0xDEA8); n[:]=[0,0]; T.clear(); s.frames(40)
            if len(T)>2: R.append(((T[-1]-T[0])/(len(T)-1)/69888,n[0]/len(T),n[1]/len(T)))
    a,b,c=[st.mean(r[i] for r in R) for i in range(3)]; mean[skip]=a
    print(f"{'with check' if skip else 'as it is'}: {len(R)} places, {a:.2f} TV frames per picture ({min(r[0] for r in R):.1f} to {max(r[0] for r in R):.1f}), {50/a:.1f} pictures per second; in range {b:.1f}, in view {c:.1f}")
print(f'speed-up {100*(mean[False]/mean[True]-1):.0f}%')
