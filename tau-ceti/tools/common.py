"""Start Tau Ceti from a snapshot that waits in the BASIC loader, and call single routines of the game."""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../tools'))
from spec import Spec

def flying(path,rom):
    s=Spec(path,rom=rom)
    s.at(2,'1',8); s.frames(400)                                   # leave the loader; the demo starts
    for k in '^ ': s.at(s.frame+1,k,60)                            # BREAK
    s.frames(800)
    for k in ['l','a','u','n','c','h','enter']: s.at(s.frame+1,k,6); s.frames(14)
    s.frames(500); return s

def call(s,addr,**r):
    """run one routine until it returns, interrupts off; gives the cycles used"""
    sp=r.pop('sp',0x5bf0); s.poke(sp-2,0x01,0x5b); s.regs(pc=addr,sp=sp-2,iff=0,halt=0,**r)
    s.on(0x5b01,lambda s:'stop'); t=s.l.now(); s.frames(500); s.off(0x5b01)
    assert s.regs()['pc']==0x5b01; return s.l.now()-t

signed=lambda v:v-65536 if v&32768 else v
