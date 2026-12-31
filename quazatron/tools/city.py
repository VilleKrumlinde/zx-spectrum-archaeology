"""Decode the eight levels of Quazatron, check that they always go down towards the viewer,
and compare an own drawing of the scenery with the one the running game makes.
usage: python3 city.py snapshot.z80 48.rom"""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../tools'))
from spec import Spec
MAP=0x61C5; PIECES=0x9603; COPY=0x8300
def start(path,rom,level=None):
    """press Enter until play begins; optionally choose the first level"""
    s=Spec(path,rom=rom)
    if level is not None: s.on(0xDF76,lambda s:s.poke(0xAF0B,level))
    s.on(0xE0DC,lambda s:'stop')
    for _ in range(40):
        s.at(s.frame+2,'enter',6); s.frames(100)
        if s.regs()['pc']==0xE0DC: break
    else: raise SystemExit('the game did not start')
    s.off(0xE0DC); s.off(0xDF76); s.ev=[]; return s
def strips(m,a):
    """a piece: number of strips, then dx, dy, kind and rows, data"""
    sg=lambda v:v-256 if v>127 else v; n=m[a]; a+=1; o=[]
    for _ in range(n): r=m[a+2]&63; o.append((sg(m[a]),sg(m[a+1]),m[a+2]>>6,m[a+3:a+3+r])); a+=3+r
    return o
def column(m,level,style,D,E,H=152):
    """16 dots wide, from the back to the front. D and E count quarters of a square"""
    col=[0xFFFF]*H; Y=-16; prev=None; sty=(style&3)*8+2
    def put(A):
        A+=(D>>1&1)^1
        for dx,dy,f,d in strips(m,m[PIECES+2*A-2]|m[PIECES+2*A-1]<<8):
            for r,b in enumerate(d):
                v=b<<(8 if dx==-8 else 0)
                if 0<=Y+dy+r<H: col[Y+dy+r]=col[Y+dy+r]&~v if f else col[Y+dy+r]|v
    def wall(n):
        nonlocal Y
        for i in range(n): put(sty+(1 if i==0 else 5 if i==n-1 else 3)); Y+=8
    while Y<400:
        if 0<=D<64 and 0<=E<64:
            c=m[MAP+256*level+(D>>2)*16+(E>>2)]; h,t=c>>4,c&7; ramp=t in(1,2)
            low=(t==2 and not D&2) or (t==1 and D&2); now=h-ramp
            if prev is None: Y-=8*now
            else:
                wall(prev-(h if low else now))
                if low: Y+=8
            put(t*2+33 if t else sty+7); Y+=8; prev=now
        elif prev is not None: wall(prev); put(1); break
        elif D>=0 and D>=E: break
        else: Y+=8
        D+=2; E-=2
    return col
if __name__=='__main__':
    if len(sys.argv)<3: raise SystemExit(__doc__)
    up=pairs=0
    for lv in range(8):
        s=start(sys.argv[1],sys.argv[2],lv); m=s.mem(); h=lambda x,y:m[MAP+256*lv+16*y+x]>>4
        for y in range(16):
            for x in range(16):
                for X,Y in((x-1,y),(x,y+1)):
                    if X>=0 and Y<16: pairs+=1; up+=h(X,Y)>h(x,y)
        cx,cy=s.peek(0xAF1C),s.peek(0xAF1D); bad=0
        for k in range(16):
            col=column(m,lv,lv+s.peek(0xAF0C),cy-1+2*k,cx+3+2*k)
            for y in range(152): bad+=bin(col[y]^(m[COPY+32*y+2*k]<<8|m[COPY+32*y+2*k+1])).count('1')
        print(f'level {lv+1}: heights {h(0,15)} to {h(15,0)}, wrong dots in the first view: {bad}')
    print(f'{pairs} pairs of neighbours, {up} go up towards the viewer')
