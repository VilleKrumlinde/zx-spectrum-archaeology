"""Let a day pass in Sherlock while the player only waits, and log who moves when.
python3 day.py game.z80 spec48.rom [trains|straker|cabs]     (the last word holds somebody back)
Places are given roughly. The run stops at the end of the game or after about seven hours."""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../tools'))
from spec import Spec
TURNS=0x9860                                              # who, script, saved bytes, next minute
HOLD={'trains':range(0x24,0x2C),'straker':[4],'cabs':[0x1F,0x22],'':[]}
WHO={2:'Lestrade',4:'Straker',0x24:'London train',0x2A:'country train'}
def place(r):
    if r==1: return 'in a cab'
    if r in(2,3,4): return 'on the rails'
    if r in range(16,32): return 'London station'
    if r in(53,54,55): return 'Leatherhead station'
    if 50<=r<=52: return 'Leatherhead, in the street'
    if 62<=r<=91 : return "Mrs Brown's house and garden"
    if 92<=r<=101: return "Mrs Jones's house"
    return 'London, in the street' if r<16 else 'Leatherhead, elsewhere'
class Day:
    def __init__(g,path,rom):
        g.s=s=Spec(path,rom=rom); g.keys=[]; g.wait=False; g.over=None
        s.at(222,'space',8); s.at(300,'enter',6); s.on(0xA064,lambda s:'stop'); s.frames(600); s.off(0xA064)
        s.on(0xC415,g.enter); s.on(0xC41F,g.key)          # wait for a key / look at the keyboard
        for a in(0xC316,0xC388): s.on(a,lambda s:s.ret()) # no scrolling, no letters
        s.on(0x9E74,g.end)
    def enter(g,s): s.regs(af=0x0D00); s.ret()
    def key(g,s):
        k=0
        if s.word(s.regs()['sp'])==0xA53D:                # the line editor is asking
            if not g.keys: g.wait=True; return 'stop'
            k=g.keys.pop(0)|128
        s.regs(af=k<<8); s.ret()
    def end(g,s): g.over=g.minute(); return 'stop'
    def type(g,line):
        g.keys=[ord(c) for c in line.upper()]+[13]*(line!=''); g.wait=False
        while not g.wait and g.over is None: g.s.frames(200)
    def minute(g): return g.s.word(0x9FDD)
    def room(g,i): return g.s.peek(g.s.word(0x8B6F+3*i+1)+15)
def clock(t): return '%02d:%02d'%((480+t)//60%24,t%60)
def run(path,rom,hold='',show=WHO,hours=7):
    g=Day(path,rom); s=g.s; g.type(''); last={}; log=[]
    for a in range(TURNS,TURNS+24*8,8):
        if s.peek(a) in HOLD[hold]: s.poke(a+6,255,255)   # next turn: never
    def minute(s):
        for c in show:
            r=g.room(c)
            if last.get(c)!=r: last[c]=r; log.append((g.minute(),c,r))
    s.on(0xBFD9,minute)
    while g.over is None and g.minute()<hours*60:
        h,m=divmod(480+g.minute()+30,60); g.type('wait until %d:%02d%s'%((h-1)%12+1,m,'am' if h<12 else 'pm'))
    return g,log
if __name__=='__main__':
    if len(sys.argv)<3: sys.exit(__doc__)
    g,log=run(sys.argv[1],sys.argv[2],sys.argv[3] if len(sys.argv)>3 else ''); seen={}
    for t,c,r in log:
        if c<0x24 and seen.get(c)!=place(r): seen[c]=place(r); print(clock(t),WHO[c],seen[c])
    print('trains moved',sum(c>=0x24 for t,c,r in log),'times;','the game ended at '+clock(g.over) if g.over is not None else 'no end by '+clock(g.minute()))
