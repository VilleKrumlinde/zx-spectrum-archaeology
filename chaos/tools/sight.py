"""Predict from the picture on screen whether the game sees a free line, and compare with its answer.
usage: python3 sight.py snapshot.z80 48.rom [games]"""
import sys,collections
from common import *
if len(sys.argv)<3: sys.exit(__doc__)
SEE_THROUGH=(0x23,0x1D,0x1F)      # fire, ghost, wraith
def dots(a,b):                                  # the stepping of the ROM's DRAW command, from cell a to cell b
    x,y=(a&15)*16+16,(a&240)+15; X,Y=(b&15)*16+16,(b&240)+15; dx,dy=abs(X-x),abs(Y-y); sx,sy=(X>x)*2-1,(Y>y)*2-1; big,small=max(dx,dy),min(dx,dy); e=big>>1
    for _ in range(big):
        e+=small
        if e>=big: e-=big; x+=sx; y+=sy
        elif dx>=dy: x+=sx
        else: y+=sy
        yield x,y
C=collections.Counter()
for g in range(int(sys.argv[3]) if len(sys.argv)>3 else 4):
    s=play(sys.argv[1],sys.argv[2],g,6); st={}; P=s.peek
    def look(s):
        scr=bytes(s.ram[5]); a,b=s.word(0xAC14)-BOARD,s.word(0xAC12)-BOARD
        def hit(x,y):
            c=(y-8>>4)*16+(x-8>>4)
            if 0<=c<160 and (c in(a,b) or P(BOARD+c) in SEE_THROUGH or P(BOARD+321+c)==4): return 0       # these are wiped first
            return scr[(y&0xC0)<<5|(y&7)<<8|(y&0x38)<<2|x>>3]>>(7-(x&7))&1
        st['p']=any(hit(x,y) for x,y in dots(a,b))
    def answer(s):
        if 'p' in st: real=P(0xB754)!=0; C['blocked' if real else 'free',st.pop('p')==real]+=1
    s.on(0xBA78,look); s.on(0x98EC,answer); s.on(0xB99C,answer); finish(s)
for k in ('free','blocked'): print(f'{k}: {C[k,True]} predicted, {C[k,False]} not')
