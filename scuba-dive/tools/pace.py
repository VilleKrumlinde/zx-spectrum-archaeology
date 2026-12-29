"""Rounds of the main program per second in all four skills, with and without the game's own wait.   python3 pace.py game.z80"""
import sys
from common import *
def rate(skill,x,y,seed,wait):
    s=boot(sys.argv[1],skill,seed); place(s,x,y); s.on(0xe2a8,lambda s:s.ret())          # the diver stays out of it
    if not wait: s.poke(0x5b1a,0,0,0,0,0)
    t=[]; s.on(LOOP,lambda s:t.append(s.l.now())); s.frames(200)
    return 3.5e6*(len(t)-1)/(t[-1]-t[0])
print('skill  animals  rounds/s  without the wait')
for sk in (1,2,3,4):
    m=boot(sys.argv[1],sk).mem(); n=sum(m[a] for a in range(0x5b15,0x5b1a))
    r=[sum(rate(sk,x,y,q,w) for x,y in ((99,12),(99,30),(100,54),(134,100)) for q in (1234,77))/8 for w in (1,0)]
    print(f'{sk:5}  {n:7}  {r[0]:8.0f}  {r[1]:16.0f}')
