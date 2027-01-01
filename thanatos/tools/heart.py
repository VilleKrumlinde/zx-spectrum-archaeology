"""Measure the pace of Thanatos in play, and check the rule for hits with the game's own routine.
usage: python3 heart.py snapshot.z80 48.rom"""
import os,sys,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from dragon import start
JOBS={0xF417:'control',0xF463:'far',0xF46B:'landscape',0xF46E:'held thing',0xF474:'enemies',0xF47F:'falling',0xF48D:'dragon',0xF4BE:'copy',0xF4C4:'keys'}
def call(s,pc,**k):
    """run one routine of the game and come back"""
    s.poke(0x5F00,0x00,0x5E); s.regs(pc=pc,sp=0x5F00,**k); s.on(0x5E00,lambda s:'stop'); s.frames(3); s.off(0x5E00)
if __name__=='__main__':
    if len(sys.argv)<3: sys.exit(__doc__)
    s=start(sys.argv[1],sys.argv[2]); T=collections.Counter(); last=[]; rounds=[]
    def mark(name):
        def f(s):
            t=s.l.now()
            if last: T[last[0]]+=t-last[1]
            last[:]=[name,t]
            if name=='control': rounds.append(t)
        return f
    for a,n in JOBS.items(): s.on(a,mark(n))
    s.at(s.frame,'a',60); s.at(s.frame,'m',800); s.frames(800)
    for a in JOBS: s.off(a)
    d=sorted(b-a for a,b in zip(rounds,rounds[1:])); print('rounds',len(d),'median cycles',d[len(d)//2],'pictures per second %.1f'%(3.5e6/d[len(d)//2]))
    for n,t in T.most_common(5): print('  %-10s %4.1f%%'%(n,100*t/sum(T.values())))
    res=collections.Counter()
    for blow in (10,12,16,0x94,0x9E,0xA8):            # bit 7: a heavy blow
        for skill in range(8):
            for castles in range(4):
                for ground in (0,1):
                    s.poke(0xCE0E,200); s.poke(0x7AEE,skill); s.poke(0x8F9D,castles); s.poke(0xEAA0,s.peek(0xEAA0)&0xFE|1-ground)
                    call(s,0xCDE8,af=blow<<8,iff=0)
                    h=200-(blow&127)-(skill+2*castles)*(1+ground)*(1+(blow>>7)); res[s.peek(0xCE0E)==(h if h>=20 else 15)]+=1
    print('hits as predicted',res[True],'not',res[False])
