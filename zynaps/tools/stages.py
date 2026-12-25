"""Decode the landscapes of Zynaps and check them against the game's own routine.
python3 stages.py Zynaps.z80"""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../tools'))
from spec import Spec
s=Spec(sys.argv[1]); m=s.mem(); W=lambda a:m[a]|m[a+1]<<8

def halves(n,st,out):
    """a stage list -> [half screen, switch, colour set]"""
    a=W(0x72E1+2*n)
    while m[a]!=255:
        b=m[a]; a+=1
        if b<128: out.append((b,st[0],st[1]))
        elif b==128: keep=st[0]; halves(m[a],st,out); st[0]=keep; a+=1
        elif b&32: st[0]=(b&15)<<4
        else: st[1]=b&7
    return out

def shapes(k,switch):
    a=W(0x749A+2*k)
    while m[a]!=255:
        b=m[a]
        if b&128:
            if (b<<1&255)&switch: yield from shapes(m[a+1],switch)
            a+=2
        else:
            if m[a+1]&switch: yield b&31,m[a+1]&15,b>>5,m[a+2]
            a+=3

def cells(k,switch,colours):
    """one half screen -> {(row,column): (tile, colour change and flips)}"""
    g={}
    for y,x,flip,shape in shapes(k,switch):
        a=W(0x7783+2*shape); h=m[a]; a+=1
        for i in range(h):
            colour,used=m[a],m[a+1]; a+=2
            if colour&1: colour=m[0x72A9+8*colours+(colour>>1|128)-0xD8]
            row=y+h-1-i if flip&1 else y+i
            for c in range(8):
                if used>>(7-c)&1:
                    if row<18 or flip&1: g[row,x+(7-c if flip&2 else c)]=(m[a],colour|flip)
                    a+=1
    return g

def by_game(k,switch,colours):
    """let the game's reader place the same half screen and note what it writes"""
    for i in range(8): s.poke(0xFFD8+i,m[0x72A9+8*colours+i])
    s.poke(0x8021,switch); s.poke(0x801E,0x60); s.poke(0x7F76,0); s.poke(0x5BA0,0x10,0x5B)
    s.writes(); s.regs(pc=0x8DCA,sp=0x5BA0,af=k<<8,iff=0); s.frames(12)
    w=s.writes(); t=[(x.a,x.v) for x in w if x.pc==0x8EB9]; c=[x.v for x in w if x.pc==0x8EBC]; g={}
    for (a,v),q in zip(t,c):
        d=a-0xB700-0x60; g[d>>7,d&127]=(v,q)
    return g

s.on(0x8D69,lambda s:s.ret()); s.on(0x5B10,lambda s:'stop'); s.watch(0xB700,0xC000)
seen=set(); allpairs=set()
for n in range(1,15):
    o=halves(n,[0,0],[]); g={}
    for i,h in enumerate(o):
        c=cells(*h); seen.add(h)
        for (y,x),v in c.items(): g[y,i*16+x]=v
    pairs=set()
    for y in range(18):
        for x in range(-1,len(o)*16):
            a,b=[g.get((y,x+d),(0,0)) for d in(0,1)]
            if a[0] or b[0]: pairs.add((a[0],a[1]&3 if a[0] else 0,b[0],b[1]&3 if b[0] else 0))
    allpairs|=pairs; print('map',n,'columns',len(o)*16,'cells',len(g),'kinds of pair',len(pairs))
bad=sum(cells(*h)!=by_game(*h) for h in seen)
print('kinds of pair in all maps:',len(allpairs)); print('half screens checked:',len(seen),'different from the game:',bad)
