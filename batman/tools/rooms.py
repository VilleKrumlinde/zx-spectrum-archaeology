"""Decode all 151 rooms of Batman, check every door, and compare each room with what the game builds.
python3 rooms.py Batman.z80 [sheet.png]"""
import sys,collections
from common import *
lab=Lab(sys.argv[1]); s=lab.s; m=s.mem()
def table(a):
    r=[]
    while m[a]: r.append((a,m[a])); a+=m[a]+1
    return r,a
macros,e=table(0x5B00); rooms,end=table(0x5BD0); MAC={m[a+1]:a for a,l in macros}
class Bits:
    def __init__(b,a): b.a=a; b.v=0x80
    def get(b,n):
        r=0
        for _ in range(n):
            c=b.v>>7; b.v=b.v<<1&255
            if not b.v: b.a+=1; x=m[b.a]; c=x>>7; b.v=(x<<1|1)&255      # the 1 marks the end of the byte
            r=r<<1|c
        return r
sx=lambda v:v-8 if v&4 else v
def room(a,l):
    b=Bits(a+1); b.get(4); shape,colour,wall,what=[b.get(3) for _ in range(4)]
    doors=[b.get(3) for _ in range(4)]; floor=b.get(3); objs=[]; calls=[0]
    def items(b,X,Y,Z):
        while 1:
            c=b.get(8)
            if c==255: return
            if c>=0xC0:
                x,y,z=b.get(3),b.get(3),b.get(3); calls[0]+=1; items(Bits(MAC[c]+1),X+sx(x),Y+sx(y),Z+z-7); continue
            f=b.get(2)
            if f&2: k=b.get(1)
            while 1:
                if not f&2: k=b.get(1)
                x,y,z=b.get(3),b.get(3),b.get(3)
                if f&1 and (x,y,z)==(7,7,0): break
                objs.append((c,X+x,Y+y,Z+z))
                if not f&1: break
    items(b,0,0,0)
    return dict(doors=doors,floor=floor,objs=objs,calls=calls[0],left=a+l-b.a)
R={m[a+1]<<4|m[a+2]>>4:room(a,l) for a,l in rooms}
print(len(R),'rooms in',end-0x5BD0,'bytes;',len(macros),'macros in',e-0x5B00,'bytes;',sum(len(r['objs']) for r in R.values()),'objects,',sum(r['calls'] for r in R.values()),'macro calls; bytes left over:',{r['left'] for r in R.values()})
def step(i,shift,d): return i&~(15<<shift)|((i>>shift&15)+d&15)<<shift
SIDE=((4,1),(8,1),(4,-1),(8,-1)); n=ok=0
for i,r in R.items():
    for k,(sh,d) in enumerate(SIDE):
        if r['doors'][k]: j=step(i,sh,d); n+=1; ok+=j in R and R[j]['doors'][k^2]>0
print(n,'door sides,',ok,'have a matching door in the room next door')
print(sum(r['floor']==7 for r in R.values()),'rooms without a floor,',sum(r['floor']==7 and step(i,0,1) in R for i,r in R.items()),'of them have a room below')
got=[]; main=[False]
def enter(s): main[0]=s.word(s.regs()['sp'])==0x6A99
def place(s):
    if main[0] and s.word(s.regs()['sp']) in(0x6C3D,0x6C42): got.append(tuple(s.peek(a) for a in(0x6A1B,0x6A1C,0x6A1D)))
s.on(0x6B30,enter); s.on(0x6C44,place); same=0; pics=[]
for i,r in R.items():
    got.clear(); lab.room(i); pics.append(shot(s))
    same+=got==[(x*8+12&255,y*8+12&255,z*6+0x96&255) for c,x,y,z in r['objs']]
print(same,'rooms are built by the game exactly as decoded')
if len(sys.argv)>2: sheet(sys.argv[2],pics,12)
