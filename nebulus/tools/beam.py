"""Count the TV pictures in which the beam meets a damaged hero, with the game's silent pause and with shorter ones.
python3 beam.py Nebulus.z80"""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../tools'))
from spec import Spec
def beam(o):
    y=(o>>8&7)|(o>>5&7)<<3|(o>>11&3)<<6; return 14336+y*224+(o&31)*4,y
HERO=[(o,beam(o)[0]) for o in range(6144) if 84<=beam(o)[1]<104 and 14<=(o&31)<18]
def run(path,pause,n=600):
    s=Spec(path,contend=True); s.regs(pc=0x8000,sp=0x5ffe,iff=0)      # start the program from its first instruction
    for i in range(4): s.at(80+30*i,'0',8)
    s.on(0x8064,lambda s:'stop'); s.frames(1500); s.off(0x8064); s.ev=[]
    s.poke(0x6017,4); s.poke(0x60a3,255); s.poke(0xa50f,pause&255,pause>>8)   # joystick, no extra enemy, pause
    for c in range(16):
        for r in range(100):
            a=0xf000+(c<<8)+r; v=s.peek(a)
            if 9<=r<14 or v<128 and v&0x70: s.poke(a,0)               # no enemies, room above row 8
        s.poke(0xf008+(c<<8),0x81)                                    # a ledge all the way round
    s.poke(0x60b9,68); s.poke(0x60ba,36,0); s.poke(0x60bc,36,0); s.poke(0x6030,0xfc,3); s.frames(40)
    s.at(s.frame,'J:r',n+9); s.watch(0x4000,0x5800); s.frames(1); s.writes(); scr=bytearray(s.mem()[0x4000:0x5800]); bad=0
    when=dict(HERO)
    for _ in range(n):
        s.frames(1); old=bytes(scr); seen=bytearray(old)
        for w in s.writes():
            o=w.a-0x4000; scr[o]=w.v
            if o in when and w.t<=when[o]: seen[o]=w.v
        bad+=any(seen[o]!=old[o] and seen[o]!=scr[o] for o,_ in HERO)
    return bad
for name,p in(('original pause',875),('half',437),('none',1)): print(f'{name:15} damaged hero in {run(sys.argv[1],p)} of 600 pictures')
