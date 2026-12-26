"""Run The Sentinel from a snapshot. The game needs two services of the Spectrum's ROM: a clock and a table of keys. Both are supplied here."""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../tools'))
from spec import Spec
ROWS=[(' ','\x0e','M','N','B'),('\r','L','K','J','H'),('P','O','I','U','Y'),'09876','12345','QWERT','ASDFG',('\xe3','Z','X','C','V')]
def boot(path):
    """a machine that has just asked for the landscape number"""
    s=Spec(path)
    for r,row in enumerate(ROWS):
        for b,c in enumerate(row): s.rom[0x205+r+(4-b)*8]=ord(c)          # made from the keyboard layout
    s.on(0x38,lambda s:s.poke(0x5c78,(s.peek(0x5c78)+1)&255))             # the clock
    for a in range(0x6a96,0x6aa0):                                         # ten damaged bytes in this snapshot: use the second copy
        if s.mem()[0x6a60:0x6a90]==s.mem()[0xee60:0xee90]: s.poke(a,s.peek(a+0x8400))
    s.frames(300)
    for k,n in (('1',800),('space',200)): s.at(s.frame+5,k,10); s.frames(n)
    s.at(s.frame+5,'0',10); s.frames(60); return s
def save(s): return s.mem()[0x4000:],s.regs()
def load(s,q):
    for i,v in enumerate(q[0]): s.l.poke(0x4000+i,v)
    s.regs(**q[1])
def enter(s,n,code,check=None,preview=False):
    """go through the menu with this number and code. returns True if the game starts"""
    d='%04d'%n; end=[]; seen=[]
    s.on(0xafc9,lambda s:s.regs(bc=int(d[2:],16),de=int(d[:2],16)))
    def at_check(s):
        seen.append(1)
        if check: check(s)
        for i in range(4): s.poke(0x60f3-i,int(code[2*i:2*i+2],16))
    s.on(0x8592,at_check); s.on(0xb1b0,lambda s:(end.append(True),'stop')[1]); s.on(0x8042,lambda s:(end.append(False),'stop')[1] if seen else None)
    if not preview: s.on(0x8465,lambda s:s.ret())                         # leave out the slow preview picture
    s.ev.clear(); s.at(s.frame+5,'enter',8); g=0
    while not end and g<150:
        s.frames(20); g+=1
        if g%3==2: s.at(s.frame+1,'enter' if g<12 else 'space',8)
    for a in (0xafc9,0x8592,0xb1b0,0x8042,0x8465): s.off(a)
    s.ev.clear(); return end[0] if end else None
