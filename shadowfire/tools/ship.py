"""Decode Shadowfire's rooms, exits, plan and guard routes, and check them against each other.
usage: python3 ship.py snapshot.z80"""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../tools'))
from spec import Spec
def rooms(m,w):
    out=[]
    for i in range(164):
        p=w(0x6000+2*i); q=p+3; ex={}
        for k in range(8):                      # one bit per compass direction, clockwise from north
            if m[p+2]>>(7-k)&1: ex[m[q]]=(k,m[q+1]>>3,m[q+1]&7); q+=2
        out.append((m[p],m[p+1],ex))
    return out
def plan(m,w):
    rows=[]; end=0
    for y in range(65):                         # the last one is empty and lies below the ship
        a=w(0x94D3+2*y); r=[]
        while len(r)<72:
            if m[a]: r.append(m[a]); a+=1
            else: r+=[0]*m[a+1]; a+=2           # zero, then how many empty tiles
        rows.append(r[:72]); end=max(end,a)     # a count may run past the edge
    return rows[:64],end
def routes(m,w):
    out=[]
    for i in range(31):
        p=w(0x7A2C+2*i); out.append([(m[p+1+2*k],m[p+2+2*k]) for k in range(m[p]//2)])
    return out
if __name__=='__main__':
    m=Spec(sys.argv[1]).mem(); w=lambda a:m[a]|m[a+1]<<8
    R=rooms(m,w); exits=[(i,d,*e) for i,r in enumerate(R) for d,e in r[2].items()]
    D=[(0,-1),(1,-1),(1,0),(1,1),(0,1),(-1,1),(-1,0),(-1,-1)]; sg=lambda v:(v>0)-(v<0)
    good=sum((sg(R[d][0]-R[i][0]),sg(R[d][1]-R[i][1]))==D[k] for i,d,k,_,_ in exits)
    print(f'{len(R)} rooms, {len(exits)} exits, {good} point the right way, {sum(1 for e in exits if e[3])} have a door that can be locked')
    print('one-way:',[(i,d) for i,d,*_ in exits if i not in R[d][2]])
    rows,end=plan(m,w); n=sum(map(len,rows)); print(f'plan: {n} tiles, {sum(r.count(0) for r in rows)} empty, {end-0x94D3} bytes with row addresses')
    P=routes(m,w); jumps=[(n,a,b) for n,p in enumerate(P) for (a,_),(b,_) in zip(p,p[1:]) if b not in R[a][2]]
    print(f'{len(P)} routes, {sum(map(len,P))} stops, steps without a door between the rooms:',jumps)
