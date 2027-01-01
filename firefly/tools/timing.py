"""When does each part of an update run, and what happens to the enemies if the radar is wiped?
python3 timing.py Firefly.z80 48k.rom"""
import sys,random
from world import enter,PUSH
F=69888
def steer(s,seed,n):
    r=random.Random(seed); f=s.frame; end=f+n
    while f<end: d=r.choice([10,25,50,80]); s.at(f,'J:'+r.choice(['r','l','u','d','ru','lu','rd','ld','uf','df','rf','lf','']),d); f+=d
def timeline(path,rom):
    s=enter(path,rom,None); s.frames(200); steer(s,3,1300); P={0x9125:'stars',0x9128:'sparks',0x912e:'shots',0x9145:'painter',0x9148:'ship and objects',0x914b:'enemies',0x914e:'steering',0x917f:'row programs',0x9182:'end'}
    T={a:[] for a in P}; b=[0]; starts=[]
    s.on(0x9121,lambda s:(b.__setitem__(0,s.l.now()//F*F),starts.append(s.l.now()//F)))
    for a in P: s.on(a,lambda s,a=a:b[0] and T[a].append(s.l.now()-b[0]))
    s.frames(1200); g=[q-p for p,q in zip(starts,starts[1:])]; print('TV pictures per update:',{k:g.count(k) for k in set(g)})
    for a,n in P.items(): v=sorted(T[a]); print(f'{n:17} starts at cycle {v[len(v)//2]:6} (middle value), {v[0]} to {v[-1]}')
def radar(path,rom,wipe):
    s=enter(path,rom,None); s.frames(200); steer(s,7,3200); cells=bytes(s.peek(a) for a in range(0x8000,0x8800)); n=[0,0,0]
    pair=[(PUSH[s.peek(0x88b4+2*i)],PUSH[s.peek(0x88b3+2*i)]) for i in range(16)]
    if wipe:
        for y in range(128,192):
            for x in range(13,20): s.poke(0x4000|(y&0xc0)<<5|(y&7)<<8|(y&0x38)<<2|x,0)
    def ask(s): e=s.regs()['de']; x=(e&255)-100; y=(e>>8)-128; n[0]+=1; n[1]+=bool(pair[cells[(y&63)*32+(x>>1&31)]&15][x&1])
    def answer(s): n[2]+=not s.regs()['af']&0x40
    s.on(0x9657,ask); s.on(0x9662,answer); s.frames(3000)
    print('radar','wiped: ' if wipe else 'normal:',f'{n[0]} questions, {n[1]} from inside a wall, {n[2]} answers "wall"')
if __name__=='__main__':
    timeline(*sys.argv[1:3]); radar(*sys.argv[1:3],False); radar(*sys.argv[1:3],True)
