#!/usr/bin/env python3
"""Turbo Esprit: compare the smugglers' route search with an own copy of it.
usage: routes.py SNAPSHOT.z80 ROM [city 1-4] [questions]"""
import random,sys
sys.dont_write_bytecode=True
from city import start,call,blocked

STEP=((0,1),(1,0),(0,-1),(-1,0))   # north, east, south, west
def exits(m,x,y,h):
    b=blocked(m,x,y); col=m[0x9382+x] if x<32 else 0; row=m[0x93A2+y] if y<32 else 0
    if col&128: b[0 if col&4 else 2]=1          # one-way roads
    if row&128: b[1 if row&4 else 3]=1
    b[h^2]=1                                    # never turn back
    return [d for d in(1,0,3,2) if not b[d]]
def route(m,x,y,h,depth,goal,you):
    """best (times past you, distance to the goal, streets) and the first direction"""
    best=[(255,255,255),255]
    near=lambda a,b:min(a-b&255,b-a&255)
    def go(x,y,h,n,met,first):
        for d in exits(m,x,y,h):
            p=(x+STEP[d][0]&255,y+STEP[d][1]&255); f=d if first is None else first; k=met; dist=0
            if p!=goal:
                k+=p==you
                if n+1<depth: go(*p,d,n+1,k,f); continue
                dist=near(goal[0],p[0])+near(goal[1],p[1])&255
            if (k,dist,n+1)<=best[0]: best[:]=[(k,dist,n+1),f]
    go(x,y,h,0,0,None); return best

if __name__=='__main__':
    if len(sys.argv)<3: sys.exit(__doc__)
    s=start(sys.argv[1],sys.argv[2],sys.argv[3] if len(sys.argv)>3 else '1'); m=s.mem(); r=random.Random(1); same=0
    N=int(sys.argv[4]) if len(sys.argv)>4 else 200
    for i in range(N):
        x,y,a,b=(r.randrange(32) for _ in range(4)); h=r.randrange(4); depth=r.choice((2,3,5)); you=(x+r.randint(-2,2)&31,y+r.randint(-2,2)&31)
        s.poke(0xDCE7,depth); s.poke(0xDD6D,a,b); s.poke(0x7504,*you); s.poke(0x71D5,255); call(s,0xDCE8,hl=y<<8|x,bc=h)
        same+=s.peek(0x71D5)==route(m,x,y,h,depth,(a,b),you)[1]
    print('same first street:',same,'of',N)
