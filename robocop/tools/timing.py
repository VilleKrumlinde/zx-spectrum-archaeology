"""Measure RoboCop's update rate in the first stage, with and without its HALT.
usage: python3 timing.py snapshot.z80      (the snapshot must be in the title loop)"""
import collections,os,random,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../tools'))
from spec import Spec
def run(path,halt):
    s=Spec(path); s.frames(100)
    for key in ('1','space'):
        for j in range(3): s.at(s.frame+5+40*j,key,20)
        s.frames(260)
    s.poke(0x9A74,0xC9)                 # no damage
    if not halt: s.poke(0x84F7,0)
    rnd=random.Random(3)
    for i in range(40): s.at(s.frame+15*i,rnd.choice('kllla'),12)
    start=[]; s.on(0x9362,lambda s:start.append(s.frame)); s.frames(600)
    return collections.Counter(b-a for a,b in zip(start,start[1:]))
if __name__=='__main__':
    for halt in (True,False): print('with HALT   ' if halt else 'without HALT',{f'{k} TV pictures':v for k,v in sorted(run(sys.argv[1],halt).items())})
