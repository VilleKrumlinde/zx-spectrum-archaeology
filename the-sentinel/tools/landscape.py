"""Build The Sentinel's landscapes without the game, then compare them with the game itself.
python3 landscape.py game.z80 [how many]"""
import random,sys
from common import boot,save,load,enter
class Rng:
    def __init__(s,n):   # n = 0..9999 ; the number is kept as four decimal digits, two per byte
        d='%04d'%n; s.b=[int(d[2:],16),int(d[:2],16),1,0,0]   # $607B..$607F
        s.n=0
    def __call__(s):
        s.n+=1; b=s.b
        x=b[0]|b[1]<<8|b[2]<<16|b[3]<<24|b[4]<<32
        for i in range(8):
            t=(x>>19^x>>32)&1; x=(x<<1|t)&0xffffffffff
        s.b=[x>>8*i&255 for i in range(5)]
        return x>>32
def mulhi(a,b): return a*b>>8
def bcd(b): return (b>>4)*10+(b&15)
def heights(n):
    r=Rng(n); buf=[0]*256
    for i in range(0x50,-1,-1): buf[i]=r()
    hs=24 if n==0 else hsc(r)+14
    M=[[0]*32 for z in range(32)]           # M[z][x]
    for z in range(31,-1,-1):
        for x in range(31,-1,-1): M[z][x]=r()
    def line(get,put,mode):
        for c in range(0x22,-1,-1): buf[c]=get(c&31)
        if mode:
            for c in range(31,-1,-1):
                a,m,b=buf[c],buf[c+1],buf[c+2]
                if m<b and m<a: buf[c+1]=min(a,b)
                elif m>b and m>a: buf[c+1]=max(a,b)
        else:
            for c in range(32): buf[c]=sum(buf[c:c+4])>>2
        for c in range(31,-1,-1): put(c,buf[c])
    def smooth(mode):
        for k in range(2):
            for z in range(31,-1,-1): line(lambda c:M[z][c],lambda c,v:M[z].__setitem__(c,v),mode)
            for x in range(31,-1,-1): line(lambda c:M[c][x],lambda c,v:M[c].__setitem__(x,v),mode)
    smooth(0)
    for z in range(32):
        for x in range(32):
            v=M[z][x]-128; p=abs(v)*hs; h,l=p>>8,p&255      # the product is negated as a 16-bit number
            if v<0: h=(-p>>8)&255
            h=h+6&255; h=0 if h&128 else h
            M[z][x]=min(h+1,11)
    smooth(1)
    return r,M,hs
def hsc(r): a=r(); return (a>>3&15)+(a&7)
def shape(M,x,z):
    a,d,c,b=M[z][x]&15,M[z][x+1]&15,M[z+1][x+1]&15,M[z+1][x]&15       # $6573 here, $6576 x+1, $6575 both, $6574 z+1
    if a==d:
        if a==b: return 0 if a==c else (10 if a<c else 3)
        if c==b: return 1 if b<d else 9
        if c!=d: return 12
        return 6 if d<b else 15
    if a==b:
        if c==d: return 5 if d<b else 13
        if c==b: return 14 if b<d else 7
        return 4
    if c==d:
        if d!=b: return 4
        return 2 if d>=a else 11
    return 12
def randheight(r,top):                     # how many watchers: $B00C
    while 1:
        a=r(); v=a<<1&255; e=7 if v==0 else 8-v.bit_length()
        if a&128: e=~e
        e=e+top&255
        if e<8: return e+1
class Land: pass
def generate(n):
    L=Land(); r,M,hs=heights(n); L.scale=hs; L.corner=[row[:] for row in M]
    H=[[(M[z][x]&15)<<4|(shape(M,x,z) if x<31 and z<31 else 0) for x in range(32)] for z in range(32)]
    L.map=[row[:] for row in H]; L.rng1=r.b[:]
    d='%04d'%n; hi=int(d[:2],16); lo=int(d[2:],16)
    cnt=1 if n==0 else min(randheight(r,(hi>>4)+2),8 if hi else min(8,(lo>>4)+1))
    L.obj=[]                               # (slot,type,x,z,ground height,angle)
    top=[0]*256; bx=[0]*64; bz=[0]*64; cur=0
    for c in range(64):
        x0=(c&7)*4; z0=(c&56)>>1
        for z in range(z0,z0+(3 if z0>=28 else 4)):
            for x in range(x0,x0+(3 if x0>=28 else 4)):
                if H[z][x]&15==0 and H[z][x]&0xf0>=top[16+c]:
                    top[16+c]=H[z][x]&0xf0; bx[c]=x; bz[c]=z; cur=max(cur,top[16+c])
    used=set()
    def put(slot,typ,x,z): a=(r()&0xf8)+0x60&255; L.obj.append([slot,typ,x,z,H[z][x]>>4,a]); used.add((x,z))
    L.turn=[]; k=0
    while k<cnt:
        while 1:
            cand=[c for c in range(63,-1,-1) if top[16+c]==cur]
            if cand: break
            cur-=16
            if cur==0: cnt=k; break
        if not cand: break
        mask=0xff>>8-len(cand).bit_length() if len(cand)&len(cand)-1 or 1 else 0
        while 1:
            e=r()&mask
            if e<len(cand): break
        c=cand[e]
        for o in (7,8,9,15,16,17,23,24,25): top[o+c]=0
        if k==0: put(63,6,bx[c],bz[c]); L.obj[-1][5]=0
        put(k,5 if k==0 else 1,bx[c],bz[c]); L.turn.append((r()&1) and -20 or 20); k+=1
    L.count=cnt; L.low=cur>>4; slot=62
    def place(h):
        t=0
        while 1:
            t=t-1&255
            if t==0:
                h+=1
                if h>=12: return None
            def co():
                while 1:
                    v=r()&31
                    if v<31: return v
            x=co(); z=co()
            if (x,z) in used or H[z][x]&15: continue
            if H[z][x]>>4>=h: continue
            return x,z
    if n==0: put(slot,0,8,17)
    else:
        p=None
        while not p: p=place(min(L.low,6))
        put(slot,0,*p)
    slot-=1; t=min(0x30-3*cnt,hsc(r)+10); L.trees=0
    while t:
        p=place(L.low)
        if not p: break
        put(slot,2,*p); slot-=1; t-=1; L.trees+=1
    def two():
        a=r()&15; a=a-6 if a>9 else a; b=r()&0xf0; b=b-0x60 if b>=0xa0 else b; return '%X%X'%(b>>4,a)
    for i in range(38): two()
    L.code=''.join(two() for i in range(4)); L.draws=r.n
    return L
def compare(s,L):
    """squares and objects that differ between the game's memory and L"""
    m=s.mem(); want=[r[:] for r in L.map]
    for slot,typ,x,z,h,a in L.obj:
        if typ!=6: want[z][x]=0xc0|slot
    bad=sum(want[z][x]!=m[0x6100+(x&3)*256+((x<<3)&0xe0|z)] for z in range(32) for x in range(32))
    for slot,typ,x,z,h,a in L.obj: bad+=[typ,x,z,a]!=[m[0xfac0+slot],m[0xf800+slot],m[0xf880+slot],m[0xf8c0+slot]]
    return bad+abs(sum(v<128 for v in m[0x5e00:0x5e40])-len(L.obj))
if __name__=='__main__':
    count=int(sys.argv[2]) if len(sys.argv)>2 else 40
    s=boot(sys.argv[1]); q=save(s); same=ok=refused=0
    todo=[1,9,10,99,100,999,1000,9999]+random.Random(1).sample(range(1,10000),max(0,count-8))
    for n in todo[:count]:
        L=generate(n); r=[]; load(s,q); ok+=enter(s,n,L.code,lambda s:r.append(compare(s,L))) is True; same+=r==[0]
        i=n%8; wrong=L.code[:i]+str((int(L.code[i])+1)%10)+L.code[i+1:]; load(s,q); refused+=enter(s,n,wrong) is False
    print(f'{count} landscapes: {same} identical, {ok} codes accepted, {refused} codes with one wrong digit refused')
