"""Measure one game update of Cobra, and count torn pictures with and without waiting for the beam.
python3 timing.py Cobra.z80"""
import sys
from common import begin,FRAME
def run(path,wait):
    s=begin(path); s.frames(60)
    if not wait: s.poke(0x8e42,0,0,0)
    up=[]; loops=[]; s.on(0x8e45,lambda s:loops.append(s.l.now()))
    s.watch(0x4000,0x5000); s.nw.value=0
    f0=s.frame
    for i in range(400):
        s.frames(1)
        for w in s.writes():
            if 0x8900<=w.pc<0x8d00:
                o=w.a-0x4000; y=(o>>8&7)|(o>>5&7)<<3|(o>>11&3)<<6
                if y==0 and (not up or 127 in up[-1]): up.append({})
                if up: up[-1][y]=w.frame*FRAME+w.t
    up=[u for u in up if len(u)==128]; torn=n=0
    for f in range(f0+4,f0+396):
        ids=set()
        for y in range(128):
            beam=f*FRAME+14336+224*y; ids.add(max((j for j,u in enumerate(up) if u[y]<beam),default=-1))
        n+=1; torn+=len(ids)>1
    st=[t%FRAME for t in loops]; gap=[b-a for a,b in zip(loops,loops[1:])]
    print('waiting for the beam:' if wait else 'no waiting:',f'painting starts {min(st)}-{max(st)} cycles after the interrupt, one update every {sum(gap)/len(gap)/FRAME:.2f} TV pictures, torn {torn} of {n}')
run(sys.argv[1],True); run(sys.argv[1],False)
s=begin(sys.argv[1],floating=False); c=[]; s.on(0x8e2c,lambda s:c.append(1)); s.frames(300)
print('machine whose empty port always reads 255:',len(c),'updates in 300 TV pictures')
