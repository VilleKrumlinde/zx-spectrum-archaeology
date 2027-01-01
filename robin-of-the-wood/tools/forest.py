"""Rebuild all 320 screens from the lists and compare them with the game's own builder.
usage: python3 forest.py snapshot.z80 48.rom"""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../tools'))
from spec import Spec
MAP,SHARED,OWN,INDEX=0x7EF9,0x8039,0x8A11,0x6000
REV=[int(f'{i:08b}'[::-1],2) for i in range(256)]
def skip(m,a,n):                       # step over n lists: a count, then two bytes per piece
    for _ in range(n): a+=1+2*m[a]
    return a
def place(m,pix,col,a,mirror):
    for i in range(m[a]):
        p,t=m[a+1+2*i],m[a+2+2*i]; d=m[INDEX+2*(t&127)]|m[INDEX+1+2*(t&127)]<<8
        row=p>>3; x=((p&7)^7 if mirror else p&7)*4; h=m[d]&7
        dots=m[d+1:d+1+32*h]; k=d+1+32*h; cols=[m[k]]*(4*h) if m[d]&64 else m[k:k+4*h]
        flip=bool(t&128)^mirror^bool(m[d]&128)      # a piece knows how it is facing now
        for y in range(8*h):
            for c in range(4):
                if row*8+y<144: pix[(row*8+y)*32+x+c]=REV[dots[y*4+3-c]] if flip else dots[y*4+c]
        for y in range(h):
            for c in range(4):
                if row+y<18: col[(row+y)*32+x+c]=cols[y*4+(3-c if flip else c)]
def screen(m,n):
    pix,col,v=bytearray(4608),bytearray(576),m[MAP+n]
    place(m,pix,col,skip(m,SHARED,v&127),v>127)
    if n<256: place(m,pix,col,skip(m,OWN,n),v>127)
    return bytes(pix),bytes(col)
def call(s,a):
    s.poke(0x5FE0,0,0x5B); s.regs(pc=a,af=0,sp=0x5FE0,iff=0); s.on(0x5B00,lambda s:'stop'); s.frames(50)
if __name__=='__main__':
    s=Spec(sys.argv[1],rom=sys.argv[2]); m=s.mem(); same=0; seen=set()
    for n in range(320):
        mine=screen(m,n); seen.add(mine); s.poke(0xCA0D,n&255,n>>8); call(s,0xD501); call(s,0xC537)
        g=s.mem(); same+=mine==(g[0xEB00:0xFD00],g[0xE800:0xEA40])
    print(f'{same} of 320 screens identical, {len(seen)} different pictures')
    own=[m[skip(m,OWN,n)] for n in range(256)]
    print('mirrored screens',sum(m[MAP+n]>127 for n in range(320)),'| screens with private pieces',sum(x>0 for x in own),'| private pieces',sum(own))
    print('pieces in shared lists',sum(m[skip(m,SHARED,n)] for n in range(39)),'| bytes: map 320, shared',skip(m,SHARED,39)-SHARED,', private',skip(m,OWN,256)-OWN,', graphics',MAP-INDEX)
