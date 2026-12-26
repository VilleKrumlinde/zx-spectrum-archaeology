"""Rebuild the road, the hills and the course of Enduro Racer from the game's own tables,
and compare each with what the running game does.
PYTHONDONTWRITEBYTECODE=1 python3 verify.py EnduroRacer.z80"""
import os,sys,collections
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../tools'))
from spec import Spec
def start(path):
    s=Spec(path)
    for i in range(3): s.at(170+60*i,'space',8)      # menu: start game
    s.frames(500); s.ev=[]; return s
# ---------------------------------------------------------------- hills, $9CB7
def hills(m,H):
    """height on screen of 128 depths. m[$5E30], m[$5E31]: shape of this and the next piece of road"""
    F=m[0x7800:0x7880]; P=m[0x7a00:0x7a80]; cur,nxt,left=m[0x5e30],m[0x5e31],m[0x5e26]; H=list(H); z=0
    def put(z,p): H[z]=(F[z]*P[p&127]>>9)+0x70
    def flat(z):
        for i in range(z,128): H[i]=(F[i]>>1)+0x70
    if cur==0:
        if left<128 and nxt:
            for i in range(128-left): put(left+i,{1:i,2:2*i,3:i>>1}[nxt])
    elif cur==1:
        p=128-left
        while z<128:
            put(z,p); p=p+1&127; z+=1
            if p==0 and nxt==0: flat(z); break
    elif cur==2:
        p=((left-1&63)*2)^127; n=left
        while True:
            for i in range(n): put(z,p); p=p+2&127; z+=1
            if z>=128: break
            if nxt==0: flat(z); break
            n=128-left
    else:
        a=(left-1>>1)^63; n=128
        if nxt==0: a+=64; n=left
        for i in range(n): put(z,a+(i>>1)); z+=1
        flat(z)
    return H
def lines(H):
    """$9DFF: walk from the horizon towards the rider; a depth gets a line only if it is lower than all before"""
    c=H[127]; top=c-0x71; L=[]
    for z in range(127,0,-1):
        if H[z]>c: L+=[z]*(H[z]-c); c=H[z]
    return top&255,L
# ---------------------------------------------------------------- road edges, $931E
def div(d,n):
    return d*256//n
def row(y): return 0xeb00+(y-40)*32 if y<64 else ((y&0xC0)<<5|(y&7)<<8|(y&0x38)<<2)+0xe600
def road(m):
    top,L=lines(m[0x5c00:0x5c80]); y=112+top; out={}; i=0
    minus,px,mir=m[0x93a0]==0xd6,m[0x93a1],m[0x93b7]==0x28; stripe=m[0x5e26]^255
    def centre(z):
        o=m[0x5b80+z]
        if o==255: return None
        v=o-px if minus else o+px; carry=not 0<=v<=255; v&=255
        if carry:
            if v<128: return None
            v=256-v
        d=(v*m[0x7f00+z]*4&0xffff)>>8
        return 128+(-d if carry!=mir else d)
    def put(y,x,g):
        for k in range(3):
            if 0<=(x>>3)+k<32: out.setdefault(y,{})[(x>>3)+k]=m[g+(x&7)*3+k]
    while i<len(L):
        z=L[i]; n=1
        while i+n<len(L) and L[i+n]==z: n+=1
        g=(0x7880 if (z+stripe)&4 else 0x7a80)+3*(min(m[0x7f00+z]>>1,0x70)&0xf8); c=centre(z); h=m[0x7f80+z]
        if n==1:
            if c is not None: put(y+i,c-h,g); put(y+i,c+h,g)
        else:
            q=L[i+n] if i+n<len(L) else 0; c2=centre(q); h2=m[0x7f80+q]
            if c is not None and c2 is not None:
                for a,b in ((c-h,c2-h2),(c+h,c2+h2)):
                    st=div(b-a,n) if b>=a else -div(a-b,n)-1
                    for k in range(n): put(y+i+k,a+(st*k>>8),g)
        i+=n
    return out
# ---------------------------------------------------------------- course, $ABA1
class Course:
    def __init__(s,m,p=0x60d0): s.m=m; s.p=p; s.stk=[]; s.wild=0; s.used=set()
    def next(s):
        """address, kind, distance from the one before, sideways position"""
        m=s.m; s.p+=2
        while True:
            b=m[s.p]; op=b>>4; s.used.add(s.p)
            if op==15: s.p+=1                                               # loose ground begins or ends
            elif op==14: s.used|=set(range(s.p,s.p+5)); s.stk.append([s.p+5,m[s.p+3]|m[s.p+4]<<8,0]); s.p=m[s.p+1]|m[s.p+2]<<8
            elif op==13: s.p=s.stk.pop()[0]                                 # end of a pattern
            elif op==12: s.used.add(s.p+1); o=m[s.p+1]; s.p+=2+(o-256 if o>127 else o)
            elif op==11: s.wild=b&15; s.p+=1                                # choose the local plant
            else:
                g=(b&15)*2
                for k in range(len(s.stk)-1,-1,-1):                         # a pattern ends after its distance
                    s.stk[k][2]+=g
                    if s.stk[k][2]>=s.stk[k][1]: s.p=s.stk[k][0]; del s.stk[k:]; break
                else:
                    s.used.add(s.p+1); return s.p,(s.wild if op==10 else op),g,m[s.p+1]
def main(path):
    s=start(path); m0=s.mem(); st={}; R=collections.Counter(); real=[]
    s.at(s.frame,'7',10**6)                                                 # throttle
    def each(s):
        s.poke(0x5e1f,0x60); s.poke(0x5cea,0); s.poke(0x916e,0); s.poke(0xa1c9,0)   # full clock, no jumps, no crashes
        x=(R['n']*7)%120-60; s.poke(0x913f,0,x&255); R['n']+=1                      # wander over the road
    def a(s): st['m']=s.mem()
    def b(s):
        m=s.mem()
        if 'm' in st and m[0x5e23]!=2:
            H=hills(st['m'],st['m'][0x5c00:0x5c80]); R['hills']+=1; R['hills ok']+=H==list(m[0x5c00:0x5c80])
            R['hill in view']+=st['m'][0x5e30]+st['m'][0x5e31]>0
        t,L=lines(m[0x5c00:0x5c80]); R['lists']+=1; R['lists ok']+=t==m[0x9177] and bytes(L)==m[0x5b00:0x5b00+len(L)]
        st['r']=m
    def c(s):
        m=st.pop('r',None)
        if not m or m[0x5e23]>3 or m[0x5e33]!=255 or R['n']%3: return   # stage 5 has its own painter; loose ground has no edges
        o=road(m); n=s.mem(); R['roads']+=1; R['left bends']+=m[0x93b7]==0x28
        for y in range(112,192):
            g=bytearray(32)
            for k,v in o.get(y,{}).items(): g[k]=v
            R['lines']+=1; R['lines ok']+=bytes(g)==n[row(y):row(y)+32]
    s.on(0xa5fe,each); s.on(0xa68b,a); s.on(0xa68e,b); s.on(0xa691,c); s.on(0xaf56,lambda s:real.append(s.regs()['hl']))
    while s.peek(0x5e23)<5 and s.frame<40000: s.frames(200)
    C=Course(m0); mod=[C.next() for _ in real]
    print('hills: %(hills)d pictures, %(hills ok)d exact, %(hill in view)d of them with a hill in view'%R)
    print('line lists: %(lists)d, %(lists ok)d exact'%R)
    print('road edges: %(roads)d pictures (%(left bends)d mirrored), %(lines)d lines, %(lines ok)d exact'%R)
    print('course: %d objects met, %d as decoded, %d bytes read; %d units long'%(len(real),sum(a==b[0] for a,b in zip(real,mod)),len(C.used),sum(x[2] for x in mod)))
    p=0x5e80; k=[0]
    while len(k)<6: k[-1]+=1; k+=[0]*(m0[p]>>5&1); p+=1
    print('road shape: pieces per stage',k[:5],'=',sum(k),'bytes of 128 units')
if __name__=='__main__': main(sys.argv[1])
