"""Decode the five level maps, compare the decoded picture with the real painter, and test the baked-in neighbours.
python3 maps.py snapshot.z80"""
import sys,random
from common import *
def screen(s):
    o=bytearray()
    for y in range(160): a=(y&0xc0)<<5|(y&7)<<8|(y&0x38)<<2; o+=bytes(s.ram[5][a:a+32])
    return o
random.seed(1); good=pairs=0
for sec in range(0,10,2):
    s=begin(sys.argv[1],sec); todo=[(random.randrange(0,3584)&~1,random.randrange(224)) for _ in range(30)]; now=[]; same=[]
    def place(m):
        if not todo: return 'stop'
        now[:]=todo.pop(); x,y=now; m.poke(0x802c,x&255,x>>8,y,0)
    def check(m):
        x,y=now; a,b=paint(m.mem(),x,y),screen(m); w=29 if x&8 else 30
        same.append(all(a[r*32+w-28:r*32+w]==b[r*32+w-28:r*32+w] for r in range(160)))
    s.on(0x829b,place); s.on(0x8aa2,check); s.frames(80); m=s.mem(); ok=n=0
    for r in range(24):
        for c in range(255):
            t,u=cell(m,c,r),cell(m,c+1,r)
            if t>5 or u>5: continue
            left=tile(m,rowset(m,c,r),0,t) if t else [0]*16; right=tile(m,rowset(m,c,r),3,u) if u else [0]*16
            n+=1; ok+=[v&63 for v in left]==[v>>10 for v in right]
    good+=ok; pairs+=n
    print('level',sec//2+1,'painter agrees in',sum(same),'of',len(same),'views; neighbour pixels right in',ok,'of',n,'pairs')
print('all levels',good,'of',pairs,'= %.1f%%'%(100*good/pairs))
