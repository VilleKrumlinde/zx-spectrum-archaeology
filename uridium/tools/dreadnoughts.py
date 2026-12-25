"""Decode the 15 dreadnoughts of Uridium, compare them with the game's own routine, and rebuild the shifted tile table.
python3 dreadnoughts.py Uridium.z80"""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../tools'))
from spec import Spec
WIDE,BASE,SIZE=354,0xa222,354*16+30
s=Spec(sys.argv[1]); m=s.mem(); w=lambda a:m[a]|m[a+1]<<8
a=w(0x6a18); pieces=[a]                       # find the start of each piece
while len(pieces)<m[0x6a17]:
    while not m[a+3]&0x80: a+=4
    a+=4; pieces.append(a)
def piece(g,hl,step,rep,n):
    for _ in range(rep):
        p=hl; a=pieces[n]
        while 1:
            d,v,f=w(a),m[a+2],m[a+3]; count=f&15 or 256
            if f&0x40: p=piece(g,p,d,count,v)            # call another piece
            elif f&0x20:                                 # repeat one character
                for _ in range(count): g[p&65535]=v; p+=d
            else:                                        # repeat a stamp
                t=w(0x6a1a)+3*v; q=w(t); wd,h=m[t+2]&15,m[t+2]>>4
                for _ in range(count):
                    for y in range(h):
                        for x in range(wd): g[p+y*WIDE+x&65535]=m[q+y*wd+x]
                    p+=d
            if f&0x80: break
            a+=4
        hl+=step
    return hl
def level(n):
    g=bytearray(65536); a=w(0x7091+2*n)
    while m[a:a+2]!=b'\xff\xff':
        c,b=m[a],m[a+1]; a+=2; e=0x70af+(b&0xfe); pos=0xa240+c+((b&1)<<8)
        for q in range(w(e),w(e+2),3): piece(g,pos+w(q)&65535,0,1,m[q+2])
    return bytes(g[BASE:BASE+SIZE])
def call(a):
    s.poke(0x5af0,0x18,0xfe); s.poke(0x5b00,0xf0,0x5a); s.regs(pc=a,sp=0x5b00,iff=0); s.on(0x5af0,lambda s:'stop'); s.frames(400)
call(0x94ed); idx=m[0x6200:0x627b]+bytes([254]); second=m[0x6100:0x61fe]; pairs=set()
for n in range(15):
    s.poke(0xdb1b,0x78,0xdb); s.poke(0xdb78,n); call(0x947c); mine=level(n)
    P=set(zip(mine,mine[1:])); pairs|=P; ok=all(b in second[idx[a]:idx[a+1]] for a,b in P)
    print(n+1,'same as the game:',s.mem()[BASE:BASE+SIZE]==mine,'pairs',len(P),'all in the list:',ok)
print('different pairs in all ships',len(pairs),'of',len(second))
call(0x9533); t=s.mem(); bad=0
for c in range(123):
    for i in range(idx[c],idx[c+1]):
        for k in range(4):
            for y in range(8):
                v=t[0xdd00+8*idx[c]+y]<<8|t[0xdd00+8*idx[second[i]]+y]
                bad+=(v<<2*k>>8&255)!=t[0xdd00+0x800*k+8*i+y]
print('wrong bytes in my rebuilt tile table',bad,'of',254*32)
