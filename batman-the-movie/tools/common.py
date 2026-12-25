"""Start Batman: The Movie from its 128K snapshot and jump to any of the five levels."""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../tools'))
from spec import Spec
FRAME=70908; UPDATE=0x601E          # length of a TV picture; a routine every level calls once per update
def play(path,level=1,updates=6,safe=True):
    """choose keyboard in the menu, then use the game's own 'next level' routine until the level runs"""
    s=Spec(path)
    for i in range(6): s.at(60+40*i,'1',6)
    s.frames(420)
    while s.peek(0x6114)<level: s.regs(pc=0x61A3,iff=0); s.frames(140)
    f=s.frame; n=[0]; s.at(f+130,'0',6); s.at(f+300,'0',6)          # the title card waits for a key
    s.on(UPDATE,lambda s:n.__setitem__(0,n[0]+1))
    while n[0]<updates and s.frame<f+3000: s.frames(1)
    s.off(UPDATE); s.ev.clear()
    if safe: s.poke(0x6131,0xC9)                                     # no loss of energy
    return s
