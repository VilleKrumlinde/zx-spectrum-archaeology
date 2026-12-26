"""Start Ghouls 'n' Ghosts from its snapshot and decode the map of the level in memory."""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../tools'))
from spec import Spec
# The snapshot was saved while the BASIC loader waits for a key (PAUSE 0). Its next command is
# USR 23400, so we start the processor there. The stub moves the game into place and jumps to $AC05.
START=23400
def begin(path,section=0,wait=300):
    """run to the start of a half level: section 0,2,4,6,8 is the first half of level 1 to 5"""
    s=Spec(path); s.regs(pc=START,bc=START,iff=1); s.frames(150); once=[]
    def choose(m):
        if not once: once.append(1); m.poke(0x8014,section-1&255)
    s.on(0x8b3b,choose)
    for f in range(170,480,40): s.at(f,'0',5)
    s.frames(60+wait); s.poke(0x8019,1)            # 1 = read a Kempston joystick
    s.poke(0x9817,0xc9)                            # ignore hits
    return s
def tile(m,rowset,phase,t):
    """16 lines of tile 1..5; phase 3 is unshifted, 2, 1, 0 are moved left by 2, 4, 6 pixels"""
    a=0xd080+(rowset*4+phase)*160+(t-1)*2
    return [m[a+10*l]<<8|m[a+10*l+1] for l in range(16)]
def cell(m,cx,r): b=m[0x7400+r*128+(cx>>1)]; return b&15 if cx&1 else b>>4
def rowset(m,cx,r): b=m[0x7300+(cx>>5)*24+r]; return (b if cx&16 else b>>4)&7
def paint(m,x,y):
    """the playfield as the game's painter leaves it: 160 lines of 32 bytes"""
    out=bytearray(5120); right=0x1d if x&8 else 0x1e; ph=3-(x>>1&3); cache={}
    for ln in range(160):
        r,l=y+ln>>4,y+ln&15; z=rowset(m,x>>4,r)
        for i in range(14):
            c=cell(m,(x>>4)+14-i,r); q=ln*32+right-2*i-2
            if c:
                if (z,c) not in cache: cache[z,c]=tile(m,z,ph,c)
                out[q:q+2]=cache[z,c][l].to_bytes(2,'big')
    return out
