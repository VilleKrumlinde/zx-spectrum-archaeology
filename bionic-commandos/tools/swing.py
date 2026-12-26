"""Hang a branch at five distances and compare the swinging man with the table of ten poses."""
import sys
from common import *
X=[0,.5,1,1.5,2,2,1.5,1,.5,0]; Y=[-8,-4,0,-4,-8,-8,-4,0,-4,-8]
def swing(path,row,col):
    s=begin(path)
    for r in range(56,63):
        for c in range(16): s.poke(0x7000+r*64+c,0)     # clear the sky
    s.poke(0x7000+row*64+col,9,9,9)                     # one branch
    press(s,'urf',14); log=[]
    def look(s):
        m=s.mem()
        if m[0x97CA]==6: log.append((m[0x9D0F],m[0xED06]-m[0x9D11],m[0xED07]-m[0x9D12],m[0x9D13]-m[0x9D11],m[0x9E18]))
    s.on(0x81D7,look); s.frames(40); press(s,'r',10); s.frames(300); return log[1:]
for row,col in ((61,4),(60,4),(59,5),(58,5),(57,6)):
    L=swing(sys.argv[1],row,col); d=L[1][3]
    print('distance',d,'links',L[1][4],'poses seen',len({l[0] for l in L}),'as in the table:',all(l[1]==int(d*X[l[0]]) and l[2]==Y[l[0]] for l in L))
