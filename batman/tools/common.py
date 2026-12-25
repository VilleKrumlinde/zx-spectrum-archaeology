"""Start Batman (1986) from a snapshot and put it into any room."""
import os,sys,ctypes
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../tools'))
from sheet import *
# The snapshot was taken while its BASIC loader was still running. The last thing the
# loader does is USR 65327, which moves the program into place and starts it. We do that here.
ENTRY=65327
def boot(path):
    s=Spec(path); s.regs(pc=ENTRY,bc=ENTRY,iff=1); return s
class Lab:
    """A running game whose state can be put back before every experiment."""
    def __init__(l,path):
        l.s=s=boot(path)
        for i in range(9): s.at(155+60*i,'enter',6)     # through the menus into the first room
        s.frames(755); l.base=s.regs(); l.ram=[bytes(b) for b in s.ram]
    def restore(l):
        for i,b in enumerate(l.ram): ctypes.memmove(l.s.ram[i],b,16384)
        l.s.regs(**l.base); l.s.ev=[]
    def room(l,rid,frames=30):
        s=l.s; l.restore(); s.poke(0x658B,rid<<4&0xF0,rid>>4); s.poke(0x9B05,0); s.poke(0x9B06,0)
        s.regs(pc=0x65B3,sp=0xFFF4,iff=1); s.frames(frames)
    def pos(l): return tuple(l.s.peek(0x8F1D+i) for i in range(3))   # x, y, height (counts downwards)
