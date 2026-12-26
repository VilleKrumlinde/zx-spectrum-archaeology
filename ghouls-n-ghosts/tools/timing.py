"""Measure the stages of one screen update in T-states (processor cycles).
python3 timing.py snapshot.z80"""
import sys
from common import *
MARK={0x8a9c:'start',0x8a9f:'map row programs',0x8aa2:'painting',0x8aa8:'sprites',0x8aab:'end of sprites'}
for sec in range(0,10,2):
    s=begin(sys.argv[1],sec); log={n:[] for n in MARK.values()}
    for i in range(20): s.at(s.frame+i*40,'J:rf' if i%3 else 'J:ru',30)
    for a,n in MARK.items(): s.on(a,lambda m,n=n:log[n].append((m.l.now(),m.frame)))
    s.frames(800); v=list(log.values()); f=[a[1] for a in log['start']]
    print('level',sec//2+1,'TV frames per update',{b-a for a,b in zip(f,f[1:])})
    for name,a,b in (('compile rows',v[0],v[1]),('paint',v[1],v[2]),('draw sprites',v[3],v[4])):
        while b and b[0]<a[0]: b=b[1:]
        d=[y[0]-x[0] for x,y in zip(a,b)]; print('  %-13s %6d to %6d'%(name,min(d),max(d)))
