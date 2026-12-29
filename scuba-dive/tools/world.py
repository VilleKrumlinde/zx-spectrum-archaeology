"""Let the game build a world and draw all of it.   python3 world.py game.z80 [seed] [skill] [out.png]"""
import sys
from common import *
import png
path=sys.argv[1]; seed=int(sys.argv[2]) if len(sys.argv)>2 else 1234; skill=int(sys.argv[3]) if len(sys.argv)>3 else 2; out=sys.argv[4] if len(sys.argv)>4 else 'world.png'
s=boot(path,skill,seed); m=s.mem(); rows=32                 # tunnels can go deeper than the shaft
print(f'the shaft ends at row {skill*4+16} of 32. shells placed: {m[0x5b00]}')
a=0xa27e; kinds={}
marks=[]
while m[a]!=0x80:
    k='chest' if m[a]&64 else 'air bottle' if m[a]&32 else 'small shell' if m[a]&2 else 'large shell'
    kinds[k]=kinds.get(k,0)+1; marks.append((m[a+1],m[a+2],k)); a+=4
print(kinds)
W,H=1024,rows*32; img=[(0,0,0)]*(W*H)
for y in range(H):                              # every second dot of the world
    for x in range(W):
        X,Y=x*2,y*2; b=m[0xac5d+(Y>>6)*32+(X>>6)]; t=m[0xa4dd+b*64+(Y>>3&7)*8+(X>>3&7)]
        if m[0x9134+t*8+(Y&7)]>>(7-(X&7))&1: img[y*W+x]=(205,0,0)
for x,y,k in marks:
    r=4 if k in('chest','air bottle') else 2; col={'chest':(255,212,59),'air bottle':(34,184,207)}.get(k,(255,255,255))
    for j in range(r):
        for i in range(r):
            q=(y*4+j)*W+x*4+i
            if q<W*H: img[q]=col
png.write(out,W,H,img); print('wrote',out)
