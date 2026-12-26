"""Draw the same view four times: normal, without the angle table, without the hidden squares, without both.
python3 costs.py game.z80 [landscape ...]"""
import random,sys
from common import boot,save,load,enter
from landscape import generate
def wait(s,a,limit):
    hit=[]; s.on(a,lambda s:(hit.append(1),'stop')[1]); end=s.frame+limit
    while not hit and s.frame<end: s.frames(end-s.frame)
    s.off(a); return bool(hit)
def four(s):
    q=save(s); ret=s.word(q[1]['sp']); out=[]; pics=set()
    for table in (1,0):
        for hidden in (1,0):
            load(s,q); s.regs(iff=0)
            if not table: s.poke(0x8174,0)
            if not hidden: s.poke(0x7380,*[255]*128)
            t=s.l.now(); assert wait(s,ret,2000); out.append((s.l.now()-t)/3.5e6); m=s.mem(); pics.add(m[0x4000:0x5800]+m[0xc640:0xe500])
    load(s,q); s.l.run(20,1); return [out[i] for i in (0,2,1,3)],len(pics)==1      # one step past the breakpoint
def measure(path,n,turns=12):
    s=boot(path); assert enter(s,n,generate(n).code,preview=True); r=random.Random(n); rows=[]; same=0
    s.at(s.frame+30,'space',10); wait(s,0x9da5,1500)
    while True:
        a,b=four(s); rows.append(a); same+=b
        if len(rows)>turns: break
        s.frames(200)
        while True:
            s.ev.clear(); s.at(s.frame+2,r.choice('sssddlk'),12)
            if wait(s,0x9da5,150): break
    first,rest=rows[0],rows[1:]; f=lambda v:' '.join('%.2f'%x for x in v)
    print(f'landscape {n:04d}: first view {f(first)}   average of {turns} turns {f([sum(c)/turns for c in zip(*rest)])}   same picture {same} of {len(rows)}')
if __name__=='__main__':
    print('seconds: normal, no angle table, no hidden squares, neither')
    for n in map(int,sys.argv[2:] or ['777']): measure(sys.argv[1],n)
