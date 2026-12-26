"""Where the time goes in Enduro Racer, what its interrupt routine repairs, and what happens without the repair.
PYTHONDONTWRITEBYTECODE=1 python3 timing.py EnduroRacer.z80"""
import os,sys,collections,random
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../tools'))
from spec import Spec
from verify import start
F=69888
PARTS=[(0xa5fe,'keys, clock, sound'),(0xa688,'bends'),(0xa68b,'hills'),(0xa68e,'road edges'),(0xa691,'rivals: think'),(0xa69c,'rivals: draw'),(0xa69f,'steering, jumps'),(0xa6a9,'your bike'),(0xa6ac,'mountains'),(0xa6bd,'scenery'),(0xa839,'hits'),(0xa948,'copy to the screen'),(0xa94b,'clean the hidden picture'),(0xa94e,'score, speed')]
def play(path,frames=20000):
    s=start(path); r=random.Random(5); T=collections.Counter(); C=collections.Counter(); up=[]; last=[None,0]; cost=[]
    def mark(a):
        def f(s):
            t=s.l.now()
            if last[0]: T[last[0]]+=t-last[1]
            last[:]=[a,t]
            if a==0xa5fe: up.append(t); s.poke(0x5e1f,0x60)
        return f
    for a,_ in PARTS: s.on(a,mark(a))
    def irq(s):
        sp=s.regs()['sp']; C['interrupts']+=1; C['row table' if 0xfe00<=sp<0xff82 else 'stack' if sp>=0xff82 else 'picture']+=1; irq.t=s.l.now(); irq.k=sp<0xff82
    def done(s):
        if irq.k: cost.append(s.l.now()-irq.t)
    s.on(0x643c,irq); s.on(0x6476,done)
    for i in range(frames//50):
        for j in range(5): s.at(s.frame+10*j,'7',10); s.at(s.frame+10*j,r.choice(['5','8','','']) or 'l',9)
        s.frames(50); s.ev=[]
    n=len(up); print(n,'updates,',round((up[-1]-up[0])/(n-1)/F,2),'TV pictures each')
    for a,l in PARTS: print('  %-26s %6d cycles'%(l,T[a]/n))
    print(dict(C),'; saving registers and repairing takes %d to %d cycles'%(min(cost),max(cost)))
def broken(path):
    for wait in (0,200,600,1000):
        s=start(path); n=[0]; s.at(s.frame,'7',9000); s.frames(wait); s.on(0xa5fe,lambda s:n.__setitem__(0,n[0]+1))
        s.poke(0x645d,0x76,0x64); s.frames(500); print('repair off after %d more pictures: %d updates in the next 500 TV pictures'%(wait,n[0]))
if __name__=='__main__': play(sys.argv[1]); broken(sys.argv[1])
