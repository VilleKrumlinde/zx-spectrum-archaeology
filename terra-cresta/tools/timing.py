"""Measure when Terra Cresta copies its playfield, and how often the beam would show a torn picture.
python3 timing.py TerraCresta.z80"""
import os,sys,random
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../tools'))
from spec import Spec
FRAME=69888
def run(pause):
    s=Spec(sys.argv[1]); s.at(20,'space',6); s.at(110,'2',6); random.seed(1)
    for f in range(200,3000,8): s.at(f,'J:'+random.choice(['f','f'])+random.choice(['','l','r','u','d']),6)
    s.frames(400); s.poke(0x9538,0xc9)      # no damage
    if not pause: s.poke(0xadcd,0xc9)
    t=[0]; copies=[]
    s.on(0x9acc,lambda s:t.__setitem__(0,s.l.now())); s.on(0x9b2a,lambda s:copies.append((t[0]%FRAME,s.l.now()-t[0])))
    s.frames(2500); torn=0
    for start,cost in copies:
        new=[start+cost/184*(y+1)<=14336+224*y for y in range(184)]; torn+=any(new) and not all(new)
    st=sorted(a for a,_ in copies)
    print('with pause   ' if pause else 'without pause','copies',len(copies),'cycles',max(c for _,c in copies),'start',st[0],'median',st[len(st)//2],st[-1],'torn %.0f%%'%(100*torn/len(copies)))
run(True); run(False)
