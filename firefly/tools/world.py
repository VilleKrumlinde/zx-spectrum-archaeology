"""Unpack Firefly's 24 sectors, check the rules the painter depends on, rebuild the picture and compare it with the real screen.
python3 world.py Firefly.z80 48k.rom"""
import os,sys,random
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../tools'))
from spec import Spec
TILES=(0x7580,0x7700,0x7880,0x7a00,0xded8,0xe058,0x7b80); PUSH={0xe5:0,0xc5:1,0xd5:2,0xf5:3}
def sector(m,i):
    """record of 27 bytes, then a packed map (2048 bytes) or a plan of 64 blocks"""
    r=m[0xbcb2+27*i:0xbcb2+27*i+27]; a=r[4]|r[5]<<8; start=a; o=bytearray()
    if r[6]: return r[0],None,64
    while len(o)<2048:
        c=m[a]; a+=1
        if c<128: o.append(c)
        else: n=m[a]; a+=1; o+=bytes([c&127])*(n+1 if n else 257)
    return r[0],bytes(o[:2048]),a-start
def textures(m,n):
    """four textures of 16 lines, 48 pixels, each in four copies turned by 0, 2, 4 and 6 pixels"""
    o=[]
    for t in range(4):
        v=[int.from_bytes(m[TILES[n]+t*96+r*6:TILES[n]+t*96+r*6+6],'big') for r in range(16)]
        o.append([[(x>>2*k|x<<48-2*k)&(1<<48)-1 for x in v] for k in range(4)])
    return o
def picture(cells,pair,tex,x,y,fx,fy,anim):
    o=[]; r=14-fy//2; row=y
    for line in range(128):
        b=b''
        for c in range(x-13,x+1):
            v=cells[(row&63)*32+(c>>1&31)]; w=pair[v&15][c&1]
            b+=(tex[v>>4 or anim][fx&3][r]>>48-16*w&0xffff if w else 0).to_bytes(2,'big')
        o.append(b); r+=1
        if r==16: r=0; row+=1
    return o
def enter(path,rom,i):
    s=Spec(path,rom=rom); s.frames(200); s.poke(0xebff,1); s.at(202,'space',5); s.frames(300)   # joystick, start
    for k in ('J:r','J:r'): s.at(s.frame+1,k,8); s.frames(20)
    if i is not None: s.on(0xbb7d,lambda s:s.poke(0xbb65,i*8+1))                                # choose the sector
    s.at(s.frame+1,'J:f',8); s.frames(230); return s
def compare(path,rom,i,m,pair):
    s=enter(path,rom,i); rnd=random.Random(i); tiles,_,_=sector(m,i); tex=textures(m,tiles); st={}; n=[0,0]
    def jump(s):                                                  # a random place before each new picture
        s.poke(0x89fa,rnd.randrange(64),rnd.randrange(64)); s.poke(0x88fc,rnd.randrange(8),4*rnd.randrange(8)); s.poke(0x88fb,1)
    def before(s): st['p']=[s.peek(a) for a in (0x89fa,0x89fb,0x88fc,0x88fd)]; st['a']=(s.peek(0xa16a)-0x8f)//8 if tiles>4 else 0
    def after(s):
        if 'go' not in st: st['go']=1; return                     # the first picture was compiled before our first jump
        x,y,fx,fy=st['p']; p=picture(bytes(s.peek(a) for a in range(0x8000,0x8800)),pair,tex,x,y,fx,fy,st['a'])
        for l in range(128):
            a=(0x4000|(l&0xc0)<<5|(l&7)<<8|(l&0x38)<<2)+2+(fx>>2); n[0]+=28; n[1]+=sum(s.peek(a+k)!=p[l][k] for k in range(28))
    s.on(0x917f,jump); s.on(0xa141,before); s.on(0x9148,after); s.frames(120); return n
if __name__=='__main__':
    path,rom=sys.argv[1:3]; m=Spec(path,rom=rom).mem(); pair=[(PUSH[m[0x88b4+2*i]],PUSH[m[0x88b3+2*i]]) for i in range(16)]
    changes={}; size=0; total=[0,0]
    for i in range(24):
        t,cells,n=sector(m,i); size+=n
        if cells:
            for y in range(64):
                for x in range(64):
                    v=[b>>4 for b in (cells[y*32+(x//2-k&31)] for k in range(8)) if b]; k=sum(a!=b for a,b in zip(v,v[1:])); changes[k]=changes.get(k,0)+1
        a,b=compare(path,rom,i,m,pair); total[0]+=a; total[1]+=b
        print(f'sector {i+1:2}: texture set {t}, {"packed" if cells else "blocks"}, {n} bytes; picture bytes {a}, different {b}')
    print(f'maps: {size} bytes; texture changes in a visible row: {changes}; all pictures: {total[1]} of {total[0]} bytes differ')
