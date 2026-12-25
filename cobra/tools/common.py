"""Start Cobra from its snapshot and supply the one thing the shared emulator lacks: the floating bus."""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../tools'))
from spec import Spec
import random
FRAME=69888; START=44816
def bus(s):
    """what the video chip is fetching at the moment IN reads the port (48K timing, no contention)"""
    t=(s.l.now()-1)%FRAME-14338; y,x=divmod(t,224)
    if t<0 or y>=192 or x>=128 or x&7>3: return 255
    c=(x>>3)*2+((x&7)>>1)
    return s.peek(0x5800+(y>>3)*32+c if x&1 else 0x4000|(y&0xc0)<<5|(y&7)<<8|(y&0x38)<<2|c)
def begin(path,level=0,seed=1,frames=3000,floating=True):
    """run to the first game update, then steer with random joystick moves; the player can't die"""
    s=Spec(path); s.regs(pc=START,bc=START,iff=1)
    if floating: s.on(0x9604,lambda s:s.regs(af=bus(s)<<8|s.regs()['af']&255))
    for i in range(12): s.at(260+25*i,['2','space','enter','0'][i%4],6)
    s.poke(0x8e8b,0x18)
    if level: s.on(0x9a17,lambda s:s.poke(0xfcdd,level))
    go=[]; s.on(0x8e2c,lambda s:(go.append(s.frame),s.off(0x8e2c)))
    while not go and s.frame<4000: s.frames(10)
    r=random.Random(seed); f=s.frame; end=f+frames
    while f<end:
        d=r.choice([6,12,20,40]); s.at(f,'J:'+r.choice(['r','r','r','rf','rf','u','ru','f','l','d','rd','lf','f']),d-1); f+=d
    return s
