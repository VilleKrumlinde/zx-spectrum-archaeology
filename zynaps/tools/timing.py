"""Measure when Zynaps paints and whether the picture tears, with and without the wait for each row.
python3 timing.py Zynaps.z80 [stage, 0 to 11; default 1, the empty one]"""
import os,sys,random
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../tools'))
from spec import Spec
F=69888
def start(path,stage):
    s=Spec(path,contend=True); hit=[]             # with an approximate model of the slow video memory
    for f in range(170,400,20): s.at(f,'J:f',5)
    s.on(0xB062,lambda s:s.poke(s.regs()['ix']+6,stage))
    s.on(0xB1E6,lambda s:hit.append(1) or 'stop'); s.frames(1500); s.off(0xB1E6); assert hit,'the game did not start'
    s.poke(0xFFD7,255)                            # the unused switch: the ship can't be destroyed
    return s
def pilot(seed=1):
    r=random.Random(seed); st=['',0]
    def each(s):
        if s.frame>=st[1]: st[:]=[r.choice(['r','l','u','d','ur','dr','ul','dl','','']),s.frame+r.randrange(4,24)]
        s.ev[:]=[(s.frame,s.frame+2,'J:'+st[0]+('f' if s.frame%8<4 else ''))]
    return each
def torn(t):
    base=t[0]//F*F
    for k in range(3):
        kind=set()
        for r in range(18):
            b=base+k*F+14336+(8+8*r)*224
            kind.add('new' if t[r+1]<=b else 'old' if t[r]>=b+1792 else 'mixed')
        if len(kind)>1: return True
    return False
stage=int(sys.argv[2]) if len(sys.argv)>2 else 1
for wait in (True,False):
    s=start(sys.argv[1],stage); cur=[]; ups=[]
    if not wait: s.poke(0x86B6,0x3C,0x20,0xFD,0,0,0,0)
    s.on(0x85CA,lambda s:cur.clear()); s.on(0x86CE,lambda s:cur.append(s.l.now()))
    s.on(0x85E0,lambda s:ups.append(cur+[s.l.now()]))
    s.frames(1500,pilot()); d=[u[-1]-u[0] for u in ups]
    print('with the wait:' if wait else 'without it:','updates',len(ups),'painting',min(d),'to',max(d),'cycles, torn',sum(map(torn,ups)))
