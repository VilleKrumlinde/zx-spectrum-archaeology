"""Run Scuba Dive from a snapshot. The game needs the ROM's interrupt (clock and keyboard) while its menu is shown. It is imitated here."""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../tools'))
from spec import Spec
LOOP=0xd9c0; DIVER=0xe33b
def boot(path,skill=1,seed=1234):
    """a machine that has just built a world and reached the main loop"""
    s=Spec(path)
    def irq(s):
        on=[b for r in s.keys for b in range(5) if r>>b&1]; row3=s.keys[3]
        key=next((49+b for b in range(5) if row3>>b&1),0)
        s.poke(0x5c78,(s.peek(0x5c78)+1)&255); s.poke(0x5c05,key and 5)
        if key: s.poke(0x5c08,key)
    s.on(0x38,irq); s.poke(0x5b05,seed&255,seed>>8); s.at(5,str(skill),6); to_loop(s); return s
def to_loop(s):
    s.on(LOOP,lambda s:'stop'); s.frames(500); s.off(LOOP)
    assert s.regs()['pc']==LOOP,'the game did not reach its main loop'
def call(s,a,**r):
    """call a routine of the game from the main loop"""
    sp=s.regs()['sp']-2; s.poke(sp,LOOP&255,LOOP>>8); s.regs(pc=a,sp=sp,**r); to_loop(s)
def place(s,x,y):
    """put the diver at character x,y of the world and repaint the window"""
    L,H=(x-11>>3)&31,max(0,y-11>>3); d=DIVER
    s.poke(0x5b03,L,H); s.poke(d,x-L*8&255,y-H*8,4,4)
    for o,v in ((6,4),(13,0x18),(15,1),(16,0x81),(19,8),(20,8),(26,y),(30,5-s.peek(0x5b10)),(32,1),(34,0),(38,3),(40,7)): s.poke(d+o,v)
    s.poke(0xde5b,255,255); s.poke(0xdf11,255)
    call(s,0x9c56,hl=H<<8|L); s.poke(d+13,0x18); call(s,0xbdba)
