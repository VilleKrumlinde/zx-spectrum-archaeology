"""Change the wait before the hidden picture is copied, and count updates the TV beam would show torn."""
import sys
from common import *
F=69888
def run(path,wait,frames=400):
    s=begin(path,230); s.poke(0x8C09,wait&255,wait>>8); s.frames(4); press(s,'r',frames)
    s.watch(0x4000,0x5000); s.watch(0x5800,0x5A00); s.frames(1); s.writes(); old=bytearray(s.ram[5][:0x1A00]); W=[]
    s.frames(frames,each=lambda s:W.extend((w.frame*F+w.t,w.a-0x4000,w.v) for w in s.writes()))
    U=[]; last=0
    for w in W:
        if not U or w[0]-last>4000: U.append([])
        U[-1].append(w); last=w[0]
    res=[0,0,0,0]
    for u in U:
        new=bytearray(old); when={}
        for t,a,v in u: new[a]=v; when[a]=t
        def ready(a,k):                                  # was this byte new when the beam read it?
            rows=[(a>>8&7)|(a>>5&7)<<3|(a>>11&3)<<6] if a<0x1000 else [(a-0x1800>>5)*8+l for l in range(8)]
            return [when[a]<=k*F+14336+224*y+4*(a&31) for y in rows]
        ch=[a for a in when if new[a]!=old[a]]; first=u[0][0]//F; torn=False
        for k in range(first,first+3):
            q=[r for a in ch for r in ready(a,k)]; torn|=any(q) and not all(q)
        if ch: big=sum(a<0x1000 for a in ch)>1000; res[0 if big else 2]+=1; res[1 if big else 3]+=torn
        old=new
    print('wait %4d: copy starts at %5d, torn scroll steps %d of %d, other updates %d of %d'%(wait,U[0][0][0]%F,res[1],res[0],res[3],res[2]),flush=True)
for w in (1,300,550,700,900,1300): run(sys.argv[1],w)
