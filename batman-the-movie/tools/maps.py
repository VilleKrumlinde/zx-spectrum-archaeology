"""Decode the maps of the platform levels and the streets, and test the rules the drawing depends on.
python3 maps.py Batman.z80"""
import sys,collections
from common import play
def word(m,a): return m[a]|m[a+1]<<8
def platform(m,lev,start,w,h,blocks):
    """a map byte is a block of 4x4 tiles (stored by columns); a tile is 16x16 pixels, drawn once in place and once moved by 4 pixels"""
    B=lambda b:m[blocks+(b&15)*256+(b&0xf0):][:16]
    def rows(t,moved): p=word(m,0x7e00+256*moved+t); return [m[p+2*y]<<8|m[p+2*y+1] for y in range(16)]
    col=lambda x,y:B(m[start+y//4*w+x//4])[x%4*4+y%4]
    ts=set(); pairs=set(); bad=n=0
    for y in range(4*h):
        for x in range(4*w-1):
            a,b=col(x,y),col(x+1,y); ts|={a,b}; pairs.add((a,b)); n+=1
            bad+=any(p&15!=q>>12 for p,q in zip(rows(a,1),rows(b,0)))
    chance=sum(all(p&15==q>>12 for p,q in zip(rows(a,1),rows(b,0))) for a in ts for b in ts)/len(ts)**2
    print(f'level {lev}: map {w}x{h} bytes, {len(set(m[start:start+w*h]))} blocks, {len(ts)} tiles, {len(pairs)} different pairs of neighbours')
    print(f'  4 pixels borrowed from the right neighbour: wrong at {bad} of {n} places (two random tiles would fit in {100*chance:.0f}% of cases)')
def groups(m,lev,a,end):
    g=e=0
    while a<end: e+=m[a+2]; a+=3+3*m[a+2]; g+=1
    print(f'level {lev}: {g} trigger zones, {e} enemies, bytes consumed exactly: {a==end}')
def streets(m):
    p=0xB7C5; route=[]
    while True:
        p+=1; r=0x8500+m[p]
        if not m[r]: break
        route.append((m[r],word(m,r+3)))
    ts=set(); pairs=set()
    for n,a in set(route):
        c=[m[0x9000+b*16+4*k:][:4] for b in m[a:a+n] for k in range(4)]
        for u,v in zip(c,c[1:]): pairs|=set(zip(u,v)); ts|=set(u)|set(v)
    print(f'level 2: {len(route)} streets on the route, {len(set(route))} different, {len(ts)} tiles, {len(pairs)} pairs; all pairs in 4 positions = {128*len(pairs)} bytes, the cache = 4096')
if __name__=='__main__':
    p=sys.argv[1]; a=play(p,1).mem(); b=play(p,2).mem(); c=play(p,5).mem()
    platform(a,1,0x96E0,48,10,0x9900); groups(a,1,0x7AA0,0x7BAE)
    platform(c,5,0x9583,22,49,0x9A00); groups(c,5,0x7882,0x7A4A); streets(b)
