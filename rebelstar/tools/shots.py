"""Fire many shots in the running game. Compare hits with the chance on the screen, and landing points with a copy of the rules.
usage: python3 shots.py SNAPSHOT ROM [shots]"""
import os,sys,random
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../tools'))
from spec import Spec

def idle(s,most=60000):
    """run until the player's own key loop is reached"""
    hit=[]; s.on(0x77B6,lambda s:(hit.append(1),'stop')[1]); f=s.frame
    while not hit and s.frame-f<most: s.frames(500)
    s.off(0x77B6); assert hit,'the game did not come back to the player'
def start(path,rom,level='8'):
    s=Spec(path,rom=rom); s.frames(150); s.at(s.frame+2,level,8); idle(s); return s
def where(s):
    m=s.mem()[0xC350:0xD2F0]; return {m[i]:(i//80,i%80) for i in range(4000) if m[i]>=200}
def put(s,u,q):
    """lift a unit from the map and set it down elsewhere"""
    w=where(s); r=0xB608+40*(u-200)
    if u in w: s.poke(0xC350+80*w[u][0]+w[u][1],s.peek(r+0x14))
    s.poke(r+0x14,s.peek(0xC350+80*q[0]+q[1])); s.poke(0xC350+80*q[0]+q[1],u)

def pixel(m,x,y,skip=None):
    c,r=x>>4,y>>4
    if (r,c)==skip: return 0
    t=m[0xc350+80*r+c]; p=m[0xd5f0+3*t]|m[0xd5f1+3*t]<<8
    return m[p+(16 if y&8 else 0)+(8 if x&8 else 0)+(y&7)]>>(7-(x&7))&1
def spread(m_ch,over,start,aim,rnd):
    dx,dy=abs(aim[0]-start[0]),abs(aim[1]-start[1]); d=2*max(dx,dy)+min(dx,dy)
    # over = drawn number minus chance plus 1
    tot=(d*(over//2+1))&65535; o=[]
    for v in aim:
        de=next(rnd)+65; hl=tot>>3; c=hl//de; 
        if hl%de<de//2: c+=1      # (the game rounds the wrong way round)
        c&=255
        o.append(v-c if next(rnd)<50 else v+c)
    return tuple(o)
def fly(m,start,aim,rng):
    x,y=start; dx,dy=aim[0]-x,aim[1]-y; sx=1 if dx>=0 else -1; sy=1 if dy>=0 else -1; dx=abs(dx);dy=abs(dy)
    M,n=max(dx,dy),min(dx,dy); e=M>>1; dist=0; own=(y>>4,x>>4)
    while 1:
        if not(0<=x<1280 and 0<=y<800): return None,(x,y),dist
        if pixel(m,x,y,own): return m[0xc350+80*(y>>4)+(x>>4)],(x,y),dist
        e+=n
        if e>=M: e-=M; x+=sx; y+=sy; dist+=3
        else:
            dist+=2
            if dx>=dy: x+=sx
            else: y+=sy
        if dist>=rng: return 0,(x,y),dist

if __name__=='__main__':
    path,rom=sys.argv[1:3]; n=int(sys.argv[3]) if len(sys.argv)>3 else 200; random.seed(1)
    def until(s,a):
        hit=[]; s.on(a,lambda s:(hit.append(1),'stop')[1])
        while not hit: s.frames(200)
        s.off(a)
    for unit,name in ((250,'master droid'),(232,'android'),(241,'patrol droid')):
        for d in (2,5,8):
            s=start(path,rom); q=(28,40+d)
            for u,p in list(where(s).items()):
                if 27<=p[0]<=34 and 28<=p[1]<=59: put(s,u,(48,u-200))
            put(s,200,(28,40)); put(s,unit,q); s.poke(0xB608+0x13,154); s.poke(0xB609,18)       # his photon gun, 18 shots
            for a in (0x8587,0xA712,0xA75B): s.on(a,lambda s:s.ret())                            # no pauses, no sound
            s.poke(0x82B8,23,35); s.poke(0x84DE,5,5); s.poke(0x8765,200); s.at(s.frame+1,'s',8); until(s,0x9653); s.frames(15)
            s.at(s.frame+1,'f',8); until(s,0x9945); s.frames(20); s.poke(0x84DE,5*16+8,(q[1]-35)*16+8); until(s,0x9945)
            keep=[s.peek(a) for a in range(0x4000,0x10000)],s.regs(); m=s.mem(); hits=same=exact=0
            S=(40*16+8,28*16+8); T=(q[1]*16+8,q[0]*16+8)
            for i in range(n):
                [s.ram[b].__setitem__(slice(None),keep[0][k:k+16384]) for b,k in((5,0),(2,16384),(0,32768))]; s.regs(**keep[1]); s.poke(0x5C78,random.randrange(256)); s.regs(pc=0x9963,r=random.randrange(128))
                R=[]; end=[]; s.on(0x7A79,lambda s:R.append(s.regs()['af']>>8))
                s.on(0x9B32,lambda s:end.append((s.peek(0x82B9)*16+s.peek(0x7D78),s.peek(0x82B8)*16+s.peek(0x7D7A))))
                until(s,0x9942); ch=s.peek(0x813C); exact+=R[0]<ch; aim=T if R[0]<ch else spread(ch,R[0]-ch+1,S,T,iter(R[1:]))
                what,pos,_=fly(m,S,aim,1024); same+=pos==end[0]; hits+=what==unit
            print(f'{name}, {d} squares away: shown {ch}%, perfect {100*exact/n:.0f}%, hit {100*hits/n:.0f}% of {n} shots; {same} ended on the predicted dot')
