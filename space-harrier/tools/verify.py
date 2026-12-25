"""Rebuild the floor, the shrunken pictures, the dragon and the code check of Space Harrier from
the snapshot's own data, and compare each with what the running game does.
PYTHONDONTWRITEBYTECODE=1 python3 verify.py SpaceHarrier.z80"""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../tools'))
from spec import Spec
import random
FLOOR=[0xec80,0xf1a8,0xf6d0]
def start(path,seed=2,play=12000):
    """past the menu with the built-in cheat (it starts the game), then random joystick moves"""
    s=Spec(path); s.frames(5)
    def key(c):   # stand-in for the ROM's keyboard interrupt
        s.poke(0x5c08,ord(c)); s.poke(0x5c3b,s.peek(0x5c3b)|32)
        for _ in range(200):
            s.frames(1)
            if not s.peek(0x5c3b)&32: return
    for c in 'j2\rcheat3FB69': key(c)
    r=random.Random(seed)
    for i in range(play//10): s.at(s.frame+10*i,'J:'+r.choice(['f',''])+r.choice(['','l','r','u','d','lu','rd']),9)
    return s
def addr(y): return 0x4000|(y&0xC0)<<5|(y&7)<<8|(y&0x38)<<2
def floor(m,side,fwd,D):
    """[stored line, colours swapped?] for each screen line from 168-D down to 158"""
    top=168-D; k=97-D; runs=m[0x800c+12*(fwd&3):0x800c+12*(fwd&3)+12]
    st=dict(cnt=runs[0]&127,ri=0,src=0,odd=0,inv=(side<3)^bool(fwd&4)^bool(runs[0]&128)); acc=D//2+1; out=[]
    def adv():
        st['src']+=1; st['cnt']-=1
        if not st['cnt']: st['ri']+=1; st['cnt']=runs[st['ri']]&127 if st['ri']<12 else 99; st['inv']^=True
    def turn():
        if st['odd']: adv()
        st['odd']^=1
    while len(out)<159-top:
        acc-=k
        while acc<0: turn(); acc+=D
        out.append((st['src'],st['inv'])); y=top+len(out)-1
        if acc>=k and not st['odd'] and y<159 and (st['inv'] or y&7!=7):
            out.append((st['src'],st['inv']))
            if st['inv']: acc-=k
            adv(); continue
        turn()
    return out[:159-top]
def check_floor(path):
    s=start(path,play=5000); s.poke(0xb870,0xc9); now=[]; seen={}; bug=set()   # RET instead of drawing sprites
    def pre(s): s.poke(0xe040,255); now[:]=[s.peek(0xfd07),s.peek(0xfd08)&7,s.peek(0x9709)]
    def post(s):
        if not now: return
        m=s.mem(); a,b,D=now; ok=True
        for y,(l,inv) in enumerate(floor(m,a,b,D),168-D):
            q=FLOOR[a%3]+30*l; row=b''.join(m[q+28-2*j:q+30-2*j] for j in range(15))
            ok&=bytes(x^(0xaa*inv) for x in row)==m[addr(y)+1:addr(y)+31]
        seen[a,b,D]=ok
        last=m[addr(159)+1:addr(159)+31]
        if any(x in (0x58,0xf2) for x in last): bug.add((a,b,D))
    s.frames(400); s.on(0x950e,pre); s.on(0x9837,post); s.frames(4500)
    print('floor:',len(seen),'positions,',len({k[:2] for k in seen}),'of 48 views,',sum(seen.values()),'exact; last line wrong in',len(bug))
def plan(n):
    b=32-n; err=max(b,n)//2; i=0; out=[]
    while i<32:
        g=[]; err-=b
        while err<0:
            g.append(i); i+=1; err+=n
            if i==32: return out
        g.append(i); i+=1; out.append(g)
    return out
def shrink(rows,n,ink):
    out=[]
    for g in plan(n):
        v=rows[g[-1]]; o=0
        for i in g: v=v|rows[i] if ink else v&rows[i]
        for h in plan(n): o=o<<1|(int(any(v>>(31-k)&1 for k in h)) if ink else v>>(31-h[-1])&1)
        out.append(((o<<(32-n)|(0 if ink else (1<<(32-n))-1))<<1|(not ink))&0xffffffff)
    return out
def check_shrink(path):
    s=Spec(path); s.frames(5); res=[]; job={}
    rows=lambda m,a,n:[int.from_bytes(m[a+4*i:a+4*i+4],'big') for i in range(n)]
    def pre(s): job.update(n=s.regs()['bc']&255,ink=s.word(0xfd32),mask=s.word(0xfd21))
    def post(s):
        n=job['n']; m=s.mem()
        if n<32: res.extend(shrink(rows(m,job[k],32),n,k=='ink')==rows(m,a,n) for k,a in (('ink',0xe700),('mask',0xe780)))
    s.on(0xa4ac,pre); s.on(0xa4e3,post); s.poke(0x5c08,ord('s')); s.poke(0x5c3b,s.peek(0x5c3b)|32); s.frames(300)
    print('shrinking:',len(res),'results,',sum(res),'exact')
def piece(z,x,a,l):
    away=left=down=False; t=16
    while True:
        t-=1
        if not t:
            t=2
            if away:
                z+=1
                if z>=30: away=False; l=10-l
            else:
                z-=1
                if z<6: t=3
                if z<1: away=True; l=10-l
            v=2 if z<16 else 1; x+=-v if left else v
            if left and x<48: left=False
            elif not left and x>=80: left=True
            a+=-1 if down else 1
            if down and a==4: down=False
            elif not down and a>=16: down=True
        yield z,x,a,l
def check_dragon(path):
    s=start(path,5,9000); model={}; same=[0,0]
    def upd(s):
        if not s.peek(0xfd20)&2 or s.peek(0xfd36)!=1: return
        p=s.peek(0xe801); n=0
        while p!=s.peek(0xfd0c) and n<16:
            o=[s.peek(0xe800+p+i) for i in range(6)]
            if o[1] in (0x3c,0x40):
                if p not in model:     # the first sighting is one update after the start values
                    model[p]=piece(o[3],o[4],o[5],o[2])
                same[0]+=1; same[1]+=next(model[p])==(o[3],o[4],o[5],o[2])
            p=s.peek(0xe7ff+p); n+=1
    s.on(0xb9fc,upd); s.frames(9000); print('dragon:',len(model),'pieces,',same[0],'positions,',same[1],'exact')
def check_guard(path):
    s=Spec(path); s.frames(3); m=bytearray(s.mem())
    def x(m):
        a=0
        for b in m[0xb47a:0xb62f]: a^=b
        return a
    r=[x(m)]; m[0xb5ba]=0x18; r.append(x(m)); m[0xb62e]=0x20; r.append(x(m))
    print('guard: expects %02X, untouched %02X, one byte changed %02X, both changed %02X'%(m[0xb630],*r))
if __name__=='__main__':
    for f in (check_floor,check_shrink,check_dragon,check_guard): f(sys.argv[1])
