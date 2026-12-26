"""Decode the map, tiles and property bytes of stage 1, draw them, and compare with the game's hidden picture."""
import sys
from common import *
import png
PAL=[(0,0,0),(0,0,205),(205,0,0),(205,0,205),(0,205,0),(0,205,205),(205,205,0),(205,205,205)]
def pixels(m,t,l): return m[0x6800+t*64+l*4:0x6804+t*64+l*4]
def colours(m,t,l): a=0x6700+(t&7)*4+(t>>3)*64+(l>>3)*32; return m[a:a+4]
def cell(m,x,y): return m[0x7000+y*64+x]&31
def picture(m):
    out=[]
    for y in range(1024):
        for x in range(64):
            t=cell(m,x,y>>4)
            for p,a in zip(pixels(m,t,y&15),colours(m,t,y&15)): out+=[PAL[a&7] if p>>b&1 else PAL[a>>3&7] for b in range(7,-1,-1)]
    return out
def differences(m):
    """tile lines in the hidden picture that differ from the decoded map"""
    cx,cy=m[0x8A07],m[0x8A08]; n=0
    for y in range(128):
        for x in range(8):
            t=cell(m,cx+x,cy+(y>>4)); o=0xF000+y*32+x*4; c=0xEE00+(y>>3)*32+x*4
            n+=m[o:o+4]!=pixels(m,t,y&15) or m[c:c+4]!=colours(m,t,y&15)
    return n
if __name__=='__main__':
    s=begin(sys.argv[1]); m=s.mem(); tab=m[0xC271]|m[0xC272]<<8
    print('tile properties, floor 8, hook 4, solid 2, hurts 1, left and right half:'); print(' '.join('%d:%02X'%(t,m[tab+t]) for t in range(32)))
    if len(sys.argv)>2: png.write(sys.argv[2],2048,1024,picture(m)); print('stage picture written')
    bad=[]; s.on(0x81C8,lambda s:bad.append(differences(s.mem())))   # top of the main loop: figures are removed
    for k in ('r','r','uf','l','uf','r'): press(s,k,40); s.frames(60)
    print('updates compared',len(bad),'with differences',sum(b>0 for b in bad))
