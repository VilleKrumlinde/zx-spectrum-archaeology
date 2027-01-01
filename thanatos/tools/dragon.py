"""Count the stored pictures of Thanatos, then walk every skeleton with an own copy
and compare where each part goes with what the game does.
usage: python3 dragon.py snapshot.z80 48.rom [rounds of 40 frames]"""
import os,sys,random,collections
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../tools'))
from spec import Spec
s8=lambda v:(v&255^128)-128
def W(m,a): return m[a]|m[a+1]<<8
def addr(m,t,n):
    g=t+(n&0xF8); a=W(m,g)
    for i in range(n&7): a+=m[g+2+i]
    return a
def head(m,p):
    """shape at p -> (joints list, rebase, body address)"""
    j=[];re=None
    if m[p]&0x80:
        f=m[p]; p+=1
        for i in range(f&15): j.append((m[p],m[p+1],m[p+2])); p+=3
        if f&16: re=(m[p],m[p+1]); p+=2
    return j,re,p
def decode(m,p):
    h=m[p]
    if h==0: return None
    w=m[p+1]&63; kind=m[p+1]>>6; p+=2; q=p; wb=(w+7)//8; mask=[]
    if kind==3:
        for r in range(h):
            b=m[p]; p+=1; mask.append([(b&7,(b&7)+(b>>3))] if b else [])
    elif kind==2:
        for r in range(h):
            x=0; R=[]
            while 1:
                x+=m[p]; n=m[p+1]; p+=2; R.append((x,x+(n&127))); x+=n&127
                if not n&128: break
            mask.append(R)
    mb=p-q
    if kind==1:
        bm=[m[p+r*wb:p+r*wb+wb] for r in range(h-2)]; p+=wb*(h-2); mb=wb*(h-2)
        mask=bm
    rows=[bytes(m[p+r*wb:p+r*wb+wb]) for r in range(h-2)]; p+=wb*(h-2)
    return dict(h=h,w=w,wb=wb,kind=kind,mask=mask,rows=rows,end=p,mb=mb,gb=wb*(h-2))

def start(snap,rom):
    """from the snapshot through title and menu into play"""
    s=Spec(snap,rom=rom); s.frames(200); s.at(s.frame+1,'s',6); s.frames(150); s.at(s.frame+1,'4',100); hit=[]
    s.on(0xCD0E,lambda s:(hit.append(1),'stop')[1]); s.frames(400); s.off(0xCD0E)
    if not hit: sys.exit('the game did not start')
    s.ev=[]; s.frames(1); return s
def parts(m,p,tab=0x7228):
    """list the parts of the jointed object at p, as they stand in m (no animation step)"""
    b0=m[p];p+=1
    if b0&16: p+=1
    b1=m[p];p+=1
    base=b0&0xF0; col0=b0&7|(b0&8)<<4; out=[]
    for _ in range((b1&31)+1):
        q=p; c=m[p]; f=m[p+1]; p+=2; col=col0; J=[]; anim=None; line=None
        more=f&1
        while more:
            k=m[p]
            if k&0xC0==0xC0: J.append((k>>1&15,s8(m[p+1]),s8(m[p+2]))); p+=3
            elif k&0xC0==0x40: col=k>>2&7|(k&0x80); p+=1
            elif k&0xC0==0x80:
                n=k>>1&15; p+=1; L=[]
                for _ in range(n):
                    L.append((m[p],m[p+1],m[p+2])); p+=3
                line=L
            else: anim=k; p+=1
            more=k&1
        out.append(dict(at=q,shape=m[0x7700+c] if anim is not None else c,ptr=c if anim is not None else None,anim=anim,joint=f>>1&15,flags=f&0xE0,col=col,set=J,line=line))
    return b0,b1,out
def place(m,p,x,y,tab=0x7228,jt=None):
    """walk the skeleton -> [(body address, left x, y, flags, colour)] as the painter gets them"""
    b0,b1,P=parts(m,p); base=b0&0xC0
    jt=jt or [(s8(m[0x7400+2*i]),s8(m[0x7401+2*i])) for i in range(16)]; out=[]
    for q in P:
        for i,a,b in q['set']: jt[i]=(a,b)
        jx,jy=jt[q['joint']]
        hs,re,body=head(m,addr(m,tab,q['shape']))
        for i,a,b in hs: jt[i>>1]=(jx+s8(a),jy+s8(b))
        if re: jx+=s8(re[0]); jy+=s8(re[1])
        X,Y=jx,jy
        if base&0x80: X=-(X+((m[body+1]+7)&0x38))
        if base&0x40: Y=-Y
        out.append((body,x+X,y+Y,base^q['flags'],q['col']))
    return out

if __name__=='__main__':
    if len(sys.argv)<3: sys.exit(__doc__)
    s=start(sys.argv[1],sys.argv[2]); m=bytes(s.mem()); random.seed(5)
    kinds=collections.Counter(); size=collections.Counter(); seen=set()
    for t,n in ((0x7228,0xD8),(0x7300,0x60)):        # two tables of shapes: 7 per group of 8
        for i in range(1,n):
            if i&7==7: continue
            a=head(m,addr(m,t,i))[2]; d=a not in seen and decode(m,a); seen.add(a)
            if d: kinds[d['kind']]+=1; size['dots']+=d['gb']; size['outlines']+=d['mb']; size['outlines as pictures']+=d['wb']*d['h']*(d['kind']>0)
    print('shapes by kind of outline',dict(kinds),'bytes',dict(size))
    print('parts of the dragon',len(parts(m,0x7A99)[2]))
    res=collections.Counter(); cur={}
    def first(s):
        r=s.regs(); x=s8(r['bc'])*8+(r['af']>>8); cur.update(hl=r['hl'],x=x,y=s8(r['bc']>>8),tab=s.word(0x7CC0),got=[])
    def part(s):
        if cur: r=s.regs(); cur['got'].append((r['hl'],s8(r['bc'])*8+(r['af']>>8),s8(r['bc']>>8),s.peek(0x7AD2)&0xE0,s.peek(0x7AD3)))
    def last(s):
        if not cur: return
        byte=lambda L:[(a,x,y&255,f,c) for a,x,y,f,c in L]      # the game keeps heights in one byte
        ok=byte(cur['got'])==byte(place(s.mem(),cur['hl'],cur['x'],cur['y'],cur['tab']))
        res['dragon' if cur['hl']==0x7A99 else 'others','same' if ok else 'different']+=1; cur.clear()
    s.on(0x7BC9,first); s.on(0x7DF6,part); s.on(0x7D45,last)
    for k in range(int(sys.argv[3]) if len(sys.argv)>3 else 12):
        s.at(s.frame,random.choice('mmmazn'),40); s.frames(40)
        if k%3==2: s.at(s.frame,'space',30)
    print('skeletons walked',dict(res))
