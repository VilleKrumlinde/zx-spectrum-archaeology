"""Measure some of Batman's rules: jumps, the 1-in-4 extra life, and the two pills that trade places.
python3 rules.py Batman.z80"""
import sys,collections,random
from common import *
lab=Lab(sys.argv[1]); s=lab.s
print('jump, holding the direction key'); 
for name,ab,pill in(('boots',4,0),('boots+belt',6,0),('boots+thruster',5,0),('all three',7,0),('boots+pill',4,5),('all three+pill',7,5)):
    lab.room(0x723); s.poke(0x8EFD,ab); s.poke(0x8EFF,pill); s.poke(0x8F1D,40,18,0xC0)
    s.at(s.frame,'o',300); s.at(s.frame+16,'space',5); tr=[]
    for _ in range(34): s.frames(4); tr.append(lab.pos())
    air=[i for i,t in enumerate(tr) if t[2]<192]
    print(' ',name,'height',192-min(t[2] for t in tr),'steps in the air',len(air)+1,'distance',tr[air[-1]+1][1]-tr[air[0]-1][1])
random.seed(1); r=collections.Counter(); end=[]
s.on(0x70A2,lambda s:(end.append('extra life'),'stop')[1]); s.on(0x6594,lambda s:(end.append('game over'),'stop')[1])
for _ in range(200):
    lab.restore(); end.clear(); s.poke(0x7DD7,*[random.randrange(256) for _ in range(3)],random.randrange(128)); s.poke(0x8F01,0); s.poke(0x9B06,1)
    while not end: s.frames(1)
    r[end[0]]+=1
print('dying with 0 lives left:',dict(r)); r.clear()
for d in range(40):
    t=boot(sys.argv[1]); t.at(155,'enter',6); t.at(200+d,'enter',6); t.at(330+d,'enter',6); t.frames(420)
    r['swapped' if t.peek(0x7984)==9 else 'as stored']+=1
print('the two pills in 40 new games:',dict(r))
