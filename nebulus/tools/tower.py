"""Decode the eight towers of Nebulus and check the column positions against a sine curve.
python3 tower.py Nebulus.z80 [tower 1-8 to print]"""
import collections,math,os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../tools'))
from spec import Spec
m=Spec(sys.argv[1]).mem()
def tower(n):
    """returns 16 columns, the number of rows, and the first and next address of the contents"""
    rows=m[0x7a10+n]; bits=0x6a00+n*512; start=p=0x6a00+(m[0x7a00+n]|m[0x7a08+n]<<8)
    g=[[0]*256 for _ in range(16)]
    for r in range(rows):
        for c in range(16):
            if m[bits+2*r+(c>>3)]>>(c&7)&1: g[c][r]=m[p]; p+=1
    return g,rows,start,p
T=[tower(n) for n in range(8)]; count=collections.Counter()
for n,(g,rows,a,b) in enumerate(T):
    doors=[(c,r) for c in range(16) for r in range(rows) if g[c][r]==0x83]
    print(f'tower {n+1}: {rows} rows, contents {a:04X}-{b-1:04X}, joins the next: {n==7 or T[n+1][2]==b}, doors with a door or exit opposite: {sum(g[c+8&15][r] in (0x83,0xc3) for c,r in doors)} of {len(doors)}')
    count.update(v for c in g for v in c if v)
print('cells by value:',{f'{k:02X}':v for k,v in sorted(count.items())})
seen=[a for a in range(128) if m[0x6200+a]<128]
print('ledge positions equal to 30+30*sin:',sum(m[0x6200+a]==round(30+30*math.sin((a-32)*math.pi/64)) for a in seen),'of',len(seen))
if len(sys.argv)>2:
    g,rows,_,_=T[int(sys.argv[2])-1]
    for r in range(rows-1,-1,-1): print(f'{r:3}',' '.join(f'{g[c][r]:02X}' if g[c][r] else '..' for c in range(16)))
