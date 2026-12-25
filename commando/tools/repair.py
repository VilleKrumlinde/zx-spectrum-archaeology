"""Switch off the interrupt's repair of the graphics and count the damage.
python3 repair.py Commando.z80"""
import os,sys,random
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../tools'))
from spec import Spec
def play(path,repair,frames=6000):
    s=Spec(path); s.poke(0x7564,0x1f)      # the game reads Kempston at port 8, the emulator answers at 31
    for f,k in((40,'j'),(80,'1'),(130,'s')): s.at(f,k,8)
    s.frames(300); base=s.mem(); hits=[0,0]
    s.on(0x7357,lambda s:hits.__setitem__(0,hits[0]+1))
    def graphics(s):
        if 0x8000<=s.word(0xfd8d)<0xf000: hits[1]+=1
    s.on(0x7405,graphics)
    # no dying: clear the "hit" flag at the top of the main loop
    s.on(0xde91,lambda s:s.poke(0xfde2,s.peek(0xfde2)&~1))
    if not repair: s.poke(0x7405,0xc9)
    r=random.Random(1)
    for f in range(s.frame,s.frame+frames,16): s.at(f,'J:'+r.choice(['u','u','u','ul','ur','l','r']),15); s.at(f,'J:f',8)
    s.frames(frames); m=s.mem()
    return hits,sum(m[a]!=base[a] for a in range(0x8000,0xf000))
m=Spec(sys.argv[1]).mem(); ok=0
for c in range(256):
    x=0
    for page in range(0x80,0xf0): x^=m[page*256+c]
    ok+=x==m[0xfa00+c]
print('check bytes that match:',ok,'of 256')
for rep in (True,False):
    h,bad=play(sys.argv[1],rep); print('repair on ' if rep else 'repair off','interrupts',h[0],'while reading graphics',h[1],'damaged bytes',bad)
