"""Decode all 512 rooms of Starquake and compare each with what the game itself draws.
python3 rooms.py Starquake.z80"""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../tools'))
from spec import Spec
def machine(path):
    """The emulator has no ROM: replace its multiply routine and picture counter. Printed text is left out."""
    s=Spec(path)
    def mul(s): r=s.regs(); s.regs(hl=r['hl']*r['de']&65535); s.l.addT(900); s.ret()
    s.on(0x30A9,mul); run=s.frames
    def tick(s): v=s.word(23672)+1; s.poke(23672,v&255,v>>8&255)
    s.frames=lambda n,each=None: run(n,lambda s:(tick(s),each and each(s)))
    return s
def call(s,a):
    r=s.regs(); sp=r['sp']-2&65535; s.poke(sp,2,0x5b); done=[]
    s.on(0x5b02,lambda s:done.append(1) or 'stop'); s.regs(pc=a,sp=sp,iff=0)
    while not done: s.frames(20)
    s.off(0x5b02); s.regs(**r)
def blocks(m,room):
    """yield (type, x, y, random number, cells) for the 48 small blocks, and the four scheme colours"""
    p=0x7530+12*room; a,b,c,k1,k2=p,m[p]|(m[p]^0x5f)<<8,p,3,3
    def rnd():
        nonlocal a,b,c,k1,k2
        r=((a>>8|(a&255)<<8)+a+0x29+b)&65535; k1-=1
        if k1==0:
            k1=5; b=(b*17+0xc5+c)&65535; k2-=1
            if k2==0: k2=11; c=((c*2+r)*2+0x4bbb)&65535
        a=r; return r
    rnd(); pal=[]
    while len(pal)<4:
        r=rnd(); v=(r>>8&63)%5 if len(pal)==3 else r&3
        v+=2+(v>1)
        if v not in pal: pal.append(v)
    out=[]
    for i in range(12):
        for q in range(4):
            n=m[0x9840+4*m[p+i]+q]; g=m[0xeb23+2*n]|m[0xeb24+2*n]<<8; mask=m[g:g+6]; at=g-1; g+=6; cells=[]
            for y in range(6):
                for x in range(8):
                    if mask[y]<<x&128: cells.append((x,y,m[at],m[g:g+8])); at-=1; g+=8
            out.append((m[0x9740+n]>>4,i%4*8+(1-q%2)*4,i//4*6+(3 if q<2 else 0)+6,rnd(),cells))
    return pal,out
def render(m,room,ink):
    px=bytearray(6144); at=bytearray([0x47]*768); pal,bl=blocks(m,room)
    for t,x0,y0,r,cells in bl:
        if 1<=t<=4: ink=pal[t-1]
        rn=r&7 if r&7>1 else y0&7|2
        for x,y,a,g in cells:
            x+=x0; y+=y0
            for k in range(8): px[(y&24)<<8|k<<8|(y&7)<<5|x]=g[k]
            at[y*32+x]=a&0xc0|ink if a&63==0x36 else a&0xf8|rn if a&63==0 else a
    return px,at
if __name__=='__main__':
    s=machine(sys.argv[1]); s.at(50,'0',6); s.frames(200); m=s.mem()
    s.poke(0xaa30,0xc9)   # leave out loose items
    bad=0
    for n in range(512):
        ink=s.peek(0xea63); s.poke(0xd2c8,n&255,n>>8); call(s,0xa647); s.poke(0xea60,0x20,0x5b); call(s,0xa7fc)
        scr=bytes(s.ram[5]); px,at=render(m,n,ink)
        bad+=any(px[i]!=scr[i] for i in range(6144) if (i>>8&24|i>>5&7)>=6) or bytes(at[192:])!=scr[6336:6912]
    print('rooms',512,'different',len({m[0x7530+12*n:0x753c+12*n] for n in range(512)}),'colour schemes',len({tuple(blocks(m,n)[0]) for n in range(512)}),'mismatches',bad)
