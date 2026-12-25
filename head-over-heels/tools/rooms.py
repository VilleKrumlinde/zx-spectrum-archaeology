"""Decode every room of Head over Heels.  python3 rooms.py HeadOverHeels.z80"""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../tools'))
from spec import Spec
m=Spec(sys.argv[1]).mem()
# room tables: [len][id hi][id lo nibble|..]...
tot=0;rooms=[]
for base in(0x5C71,0x6B16):
    a=base;n=0
    while m[a]:
        rooms.append((a,m[a],m[a+1]<<8|m[a+2]));n+=1;a+=m[a]+1
    print(hex(base),n,'rooms',a+1-base,'bytes to',hex(a))
a=0x5B00;mac=[]
p=a
while m[p]!=0 and p<0x5C71:
    mac.append((p,m[p],m[p+1]));p+=m[p]+1
print('macros',len(mac),[ (hex(x[2]),x[1]) for x in mac],hex(p))
# decode: port of $780E..$7920
class Bits:
    def __init__(s,a): s.a=a;s.b=0x80
    def get(s,n):
        # ($7703) shift register with sentinel
        r=0
        for _ in range(n):
            c=s.b>>7;s.b=s.b<<1&255
            if s.b==0: s.a+=1;v=m[s.a];c=v>>7;s.b=(v<<1|1)&255
            r=r<<1|c
        return r
sx=lambda v:(v|0xf8)-256 if v&4 else v
def room(addr):
    # addr points at length byte; bitstream starts after id byte
    bs=Bits(addr+1); st=dict(objs=[],calls=0,maxdepth=0,bits=0,hist=[])
    bs.get(4)      # 7A88
    shape=bs.get(3);a7714=bs.get(3);a7715=bs.get(3)
    wall=bs.get(3); doors=[]
    for i in range(4): doors.append(bs.get(3))
    floor=bs.get(3)
    def items(bs,off,depth):
        st['maxdepth']=max(st['maxdepth'],depth)
        while True:
            c=bs.get(8)
            if c==255: return
            if c>=0xC0:
                x,y,z=(bs.get(3) for _ in range(3))
                st['calls']+=1
                o=(off[0]+sx(x),off[1]+sx(y),off[2]+z-7)
                st['hist'].append((c,o,depth))
                q=[p for p,l,i in mac if i==c]
                assert q,hex(c)
                items(Bits(q[0]+1),o,depth+1);continue
            f=bs.get(2)
            one=None
            if not f&2: one=None
            k=None
            if f&2: k=bs.get(1)
            while True:
                if not f&2: k=bs.get(1)
                x,y,z=(bs.get(3) for _ in range(3))
                if f&1:
                    if (x&y&(~z)&7|0)==7 and (z==0): pass
                    if x==7 and y==7 and z==0: break
                st['objs'].append((c,k,off[0]+x,off[1]+y,off[2]+z,depth))
                if not f&1: break
    items(bs,(0,0,0),0)
    st.update(shape=shape,pal=a7714,wall=wall,doors=doors,floor=floor,left=addr+m[addr]-bs.a)
    return st
if __name__=='__main__':
    ok=0;import collections;tb=0;objs=0;calls=0;md=0;used=collections.Counter();lefts=collections.Counter()
    for a,l,i in rooms:
        try: r=room(a)
        except Exception as e: 0 and print('fail',hex(a),hex(i),repr(e));continue
        ok+=1;tb+=l+1;objs+=len(r['objs']);calls+=r['calls'];md=max(md,r['maxdepth']);lefts[r['left']]+=1
        for h in r['hist']:used[h[0]]+=1
    print(ok,'decoded',tb,'bytes',objs,'objects',calls,'macro calls','depth',md,lefts); print(used.most_common(40))
