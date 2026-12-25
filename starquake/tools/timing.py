"""Measure when Starquake draws its six sprites, relative to the start of the TV picture.
python3 timing.py Starquake.z80"""
import sys,random,collections
from rooms import machine
F=69888
if __name__=='__main__':
    s=machine(sys.argv[1]); s.at(50,'0',6); s.frames(300); s.at(310,'p',4); s.frames(60); random.seed(3)
    for f in range(360,3400,14): s.at(f,random.choice('ooopppqam'),random.choice([10,14,28,40]))
    t={k:[] for k in (0xdf70,0xd8b1)}
    for a in t: s.on(a,lambda s,a=a:t[a].append(s.l.now()))
    s.frames(3000,lambda s:s.poke(0xd2cc,4,127,127,127))   # keep BLOB alive
    a,b=t[0xdf70],t[0xd8b1]
    print('updates',len(a),'cycles for six sprites',sorted({y-x for x,y in zip(a,b)}))
    print('start after interrupt',min(x%F for x in a),'to',max(x%F for x in a),'; beam reaches the playfield at',(64+48)*224)
    print('pictures per update',collections.Counter(round((y-x)/F) for x,y in zip(a,a[1:])).most_common(3))
