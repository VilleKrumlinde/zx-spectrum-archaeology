"""Measure when Uridium paints and whether the picture tears, with and without its waiting loop.
python3 timing.py Uridium.z80"""
import os,sys,random
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../tools'))
from spec import Spec
F=69888
def start(path):
    s=Spec(path); hit=[]
    for f in (110,170,230,290): s.at(f,'0',6)
    s.on(0x7a7b,lambda s:hit.append(1) or 'stop'); s.frames(1500); s.off(0x7a7b); assert hit,'the game did not start'
    s.poke(0xd87c,255)                        # the unused switch: no collisions for the player
    return s
def pilot(seed=1):
    r=random.Random(seed); d=['x']            # x right, z left, h up, space down, enter fire
    def each(s):
        if s.frame%6: return
        x=s.word(0xff54); d[0]='z' if x>0xa00 else 'x' if x<0x160 else d[0]
        k=[d[0]]+([r.choice(['h','space'])] if r.random()<.5 else [])+(['enter'] if s.frame%12<6 else [])
        s.ev[:]=[(s.frame+1,s.frame+7,q) for q in k]
    return each
for wait in (True,False):
    s=start(sys.argv[1]); p=pilot(); s.frames(300,each=p)
    if not wait: s.poke(0x9731,0x18,0x0a)     # jump over the loop
    a,b,c,d=[],[],[],[]
    for ad,l in((0x973d,a),(0x97bc,b),(0x983f,c),(0x9840,d)): s.on(ad,lambda s,l=l:l.append(s.l.now()))
    s.frames(1500,each=p); torn=n=0
    for t in a[1:-1]:
        for f in range(3):
            new=[t-t%F+f*F+14336+(40+8*r)*224+1000>t+(r+1)*4605 for r in range(16)]; n+=1; torn+=len(set(new))>1
    b=[y for y in b if y>a[0]]; paint=[y-x for x,y in zip(a,b)]; sound=[y-x for x,y in zip(c,d)]
    print('with the wait:' if wait else 'without it:','updates',len(a),'start',min(t%F for t in a),'to',max(t%F for t in a),'painting',min(paint),'to',max(paint),'torn',torn,'of',n,'sound time',sum(sound)//len(sound))
