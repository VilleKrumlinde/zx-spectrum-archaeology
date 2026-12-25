"""Measure when Flying Shark starts painting, with and without its waiting loops, and whether the picture tears.
python3 timing.py FlyingShark.z80"""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../tools'))
from spec import Spec
import random
FRAME=69888; PAINT=84094
# Entries of the object-type table that point into the damaged part of this snapshot
BAD=[3,4,5,6,9,10,12,13,14,17]
def boot(path,seed=2,play=3000):
    s=Spec(path)
    for i in BAD: s.poke(0xa052+2*i,0x59,0xc3)
    for i,k in enumerate(['enter','space','1','0','s','J:f']): s.at(60+10*i,k)
    random.seed(seed)
    for f in range(250,250+play,6): s.at(f,'J:'+random.choice(['f',''])+random.choice(['','l','r','u','d']),5)
    s.frames(250); return s
if __name__=='__main__':
    for wait in (True,False):
        s=boot(sys.argv[1]); s.frames(400)
        if not wait: s.poke(0xbd89,0xc9); s.poke(0xbce0,0xc9)
        st=[]; s.on(0xc772,lambda s:st.append(s.l.now())); s.frames(600); torn=n=0
        for t in st:
            for f in range(3):
                new=[t-t%FRAME+f*FRAME+14336+r*1792>t+(r+1)*PAINT/24 for r in range(24)]
                n+=1; torn+=any(a!=b for a,b in zip(new,new[1:]))
        a=[t%FRAME for t in st]; print('waiting' if wait else 'no waiting','starts at',min(a),'to',max(a),'torn',torn,'of',n)
