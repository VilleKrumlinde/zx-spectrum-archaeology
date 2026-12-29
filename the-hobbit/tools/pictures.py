"""Decode the 22 pictures and compare them with what the game itself draws.
python3 pictures.py game.z80"""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../tools'))
from spec import Spec
def commands(m,p):
    """-> list of commands, end address"""
    a=p+2; o=[]
    while m[a]:
        b=m[a]; a+=1
        if b==8: o.append(('move',m[a],m[a+1])); a+=2
        elif b&128: c=m[a]; a+=1; o.append(('line',b&7,(b>>1&0x3c|c>>6)+1,(c&63)+1))
        elif b&64: o.append(('fill',b&7,m[a],m[a+1])); a+=2
        elif b&32:
            i=(m[a]<<8|m[a+1])-0x5800; a+=2; r=[]
            while m[a]!=255: r.append((m[a]&3,(m[a]>>2)+1)); a+=1
            a+=1; o.append(('paint',b&7,i,r))
    return o,a+1
def render(attr,cs):
    px=bytearray(256*128); at=bytearray([attr])*512; x,y=127,63; deep=0
    P=lambda x,y:px[(127-y)*256+x]
    def ink(x,y,c): i=(127-y>>3)*32+(x>>3); v=at[i]&0x38; at[i]=v|(c^7 if c<<3==v else c)
    def dot(x,y,c): px[(127-y)*256+x]=1; ink(x,y,c)
    for c in cs:
        if c[0]=='move': x,y=c[1:]
        elif c[0]=='line':
            _,d,n,length=c; k=n; sx=-1 if d&4 else 1; sy=-1 if d&2 else 1
            for _ in range(length):
                dot(x,y,0); nx,ny=(x,y+sy) if d&1 else (x+sx,y)
                if not(0<=nx<256 and 0<=ny<128): break
                x,y=nx,ny; k-=1
                if k==0:
                    nx,ny=(x+sx,y) if d&1 else (x,y+sy)
                    if not(0<=nx<256 and 0<=ny<128): break
                    x,y=nx,ny; k=n
        elif c[0]=='paint':
            _,col,i,r=c
            for d,n in r:
                for _ in range(n):
                    v=at[i]&7; at[i]=col<<3|(v^7 if v==col else v); j=i+(-32,1,32,-1)[d]
                    if 0<=j<512: i=j
        else:
            _,col,X,Y=c; stack=[(X,Y)]
            while stack:
                deep=max(deep,len(stack)); X,Y=stack.pop()
                while not P(X,Y) and X: X-=1
                if P(X,Y): ink(X,Y,col); X+=1
                up=down=False
                while X<256:
                    if Y<127:
                        o=not P(X,Y+1)
                        if o and not up: stack.append((X,Y+1))
                        up=o
                    if Y:
                        o=not P(X,Y-1)
                        if o and not down: stack.append((X,Y-1))
                        down=o
                    dot(X,Y,col); X+=1
                    if X>255 or P(X,Y): break
                if X<256: ink(X,Y,col)
    return px,at,deep
if __name__=='__main__':
    s=Spec(sys.argv[1]); s.at(5,'space',12); s.frames(40); m=s.mem(); a=0xcc00; total=0; good=0; used=set(); T=0; n=0
    while m[a]!=255:
        room,p=m[a],m[a+1]|m[a+2]<<8; a+=3; cs,e=commands(m,p); px,at,deep=render(m[p+1],cs); used|=set(range(p,e))
        s.regs(pc=0x7fa7,sp=0x5e00,hl=p); s.poke(0x5e00,0,0x70); s.on(0x7000,lambda s:'stop'); t=s.l.now(); s.frames(3000); t=s.l.now()-t; g=s.mem()
        same=all(g[0x4000|(y&0xc0)<<5|(y&7)<<8|(y&0x38)<<2|x>>3]>>(7-(x&7))&1==px[y*256+x] for y in range(128) for x in range(256)) and g[0x5800:0x5a00]==bytes(at)
        good+=same; T+=t; n+=1; print(f'place {room:02X}: {e-p:4} bytes, {len(cs):3} commands, fill stack {deep:2}, {t/3.5e6:5.2f} s, {"same" if same else "DIFFERENT"}')
    print(f'{good} of {n} the same. {len(used)} bytes of data. Average {T/3.5e6/n:.2f} s')
