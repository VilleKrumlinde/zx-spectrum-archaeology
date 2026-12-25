"""Decode the whole route of Commando and check it uses exactly the bytes it should.
python3 route.py Commando.z80"""
import os,sys,collections
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../tools'))
from spec import Spec
m=Spec(sys.argv[1]).mem(); p=start=0x9236
kinds=collections.Counter(); steps=objects=0; areas=[]; a=p; a_steps=a_obj=0
while m[p]&127!=127:                       # 7F ends the list
    kind,arg=m[p]&127,m[p+1]; p+=2         # the top bit of the kind is never used
    if kind==0: a_steps+=arg+1             # wait: one step to load the counter, then count it down
    else: kinds[kind]+=1; a_obj+=1
    if kind==0x22 and arg==1:              # a gate: the scrolling stops, the area ends
        areas.append((a_steps,a_obj,p-a)); steps+=a_steps; objects+=a_obj; a=p; a_steps=a_obj=0
print('bytes',p+1-start,'ends at',hex(p),'objects',objects,'scroll steps',steps,'pixels',steps*2)
for i,(s,o,b) in enumerate(areas,1): print(f'area {i}: {s} steps, {o} objects, {b} bytes')
print('kinds',{hex(k):v for k,v in sorted(kinds.items())})
# the scenery masks: is each one the picture itself, one step (two lines) higher?
W=lambda a:m[a]|m[a+1]<<8
def unpack(a,cols,lines):
    g=[];k=[]
    for y in range(lines):
        row=[(m[a+2*i],m[a+2*i+1]) for i in range(cols)]; a+=2*cols
        if y&1: row.reverse()              # every second line runs right to left
        g.append([r[0] for r in row]); k.append([~r[1]&255 for r in row])
    return g,k
OBJ=[(0xc01e,1,24),(0xc01c,3,16),(0xc014,3,22),(0xc016,2,18),(0xc018,3,18),(0xc01a,2,18),(0xc00a,3,22),(0xc00c,3,22),(0xc008,2,16),(0xc028,2,12),(0xc02a,4,12),(0xc02c,2,12),(0xc020,5,66),(0xc024,6,64),(0xc026,6,64),(0xc006,8,50),(0xc00e,2,16),(0xc010,2,16),(0xc012,1,80),(0xc03e,2,18)]
n=same=cover=0
for ptr,c,h in OBJ:
    g,k=unpack(W(ptr),c,h)
    for y in range(h):
        for x in range(c):
            old=g[y+2][x] if y+2<h else 0; n+=1; same+=k[y][x]==old; cover+=(old&~k[y][x])==0
print(f'eraser bytes: {n}, identical to the picture two lines lower: {same}, erasing all of it: {cover}')
