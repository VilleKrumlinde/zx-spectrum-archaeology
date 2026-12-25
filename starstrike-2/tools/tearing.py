"""Fly through the tunnel and count torn pictures, with the game's pause and without it.
python3 tearing.py Starstrike2.z80"""
import os,sys,random
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../tools'))
from spec import Spec
FRAME=69888
def fly(pause):
    random.seed(4); s=Spec(sys.argv[1]); copies=[]
    s.at(60,'enter',6); s.at(150,'b',8); s.at(200,'enter',8)      # start, keyboard
    def gauges(s):
        for a in (0xfe22,0xfe24,0xfe26): s.poke(a,0x60)
    def menu(s): s.poke(0xfeab,1 if s.peek(0xfe54)&0x7f in (1,2) else 2)
    s.on(0xd927,gauges); s.on(0xa8ad,menu); s.on(0xa8c7,lambda s:s.ret())
    s.frames(700); s.poke(0xfe54,0x8b); s.frames(60)               # phase 11: the tunnel
    if pause: s.poke(0xe73a,pause&255,pause>>8)
    s.on(0x8021,lambda s:copies.append(s.l.now()))
    for f in range(s.frame,s.frame+1200,10): s.at(f,random.choice('qaop'),random.randint(3,25))
    s.frames(1200); torn=0
    for t in copies:
        base=t-t%FRAME; bad=False
        for n in range(3):      # is the copy ahead of the beam on some lines and behind on others?
            ahead=[t+40+536*k<base+n*FRAME+14336+(24+k)*224 for k in range(128)]
            bad|=any(ahead) and not all(ahead)
        torn+=bad
    print('pause',pause or s.word(0xe73a),':',len(copies),'pictures,',torn,'torn')
fly(None); fly(1)
