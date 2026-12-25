"""Decode Terra Cresta's map and compare it with the tile rows the running game builds.
python3 map.py TerraCresta.z80 [TV pictures, default 75000 = one full lap]"""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../tools'))
from spec import Spec
s=Spec(sys.argv[1]); m=s.mem()
MAP=m[0x7700:0x8000]; BLOCK=m[0x6f00:0x7700]; COLOUR=m[0x9000:0x9100]; START=m[0x8ea5:0x8eb5]
def tilerow(k):
    """16 tile numbers of row k, counted upwards from the start of the journey"""
    flight,r=divmod(k,288); r,t=divmod(r,4)
    return bytes(BLOCK[MAP[r*32+START[flight%16]+c]*16+(3-t)*4+j] for c in range(4) for j in range(4))
lap=[tilerow(k) for k in range(16*288)]; n=len(lap)*16
print('starting columns',list(START),'pixels per lap',len(lap)*8)
print('cells that keep the colour below: %.0f%%'%(100*sum(COLOUR[t]==255 for r in lap for t in r)/n))
print('ground targets',{hex(t):sum(r.count(t) for r in lap) for t in (0x5e,0x5a,0xca)})
s.at(20,'space',6); s.at(110,'2',6); s.frames(290)
s.poke(0x9538,0xc9); s.poke(0xaaec,0xc9)   # no damage, no enemies
rows=[]; s.on(0xb278,lambda s:rows.append(bytes(s.peek(0x8c03+i) for i in range(16))))
s.frames(int(sys.argv[2]) if len(sys.argv)>2 else 75000)
print('rows built by the game',len(rows),'different from the decoder',sum(r!=tilerow(k+1) for k,r in enumerate(rows)))
