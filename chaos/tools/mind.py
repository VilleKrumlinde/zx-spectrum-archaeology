"""Check a copy of the computer wizard's rules against the running game, and count its dice.
usage: python3 mind.py snapshot.z80 48.rom [games] [restore]
'restore' repairs the address that the animation interrupt spoils. Then every decision matches."""
import sys,collections
from common import *
if len(sys.argv)<3: sys.exit(__doc__)
KEY=b'QWEDCXZA'; DIR=[(-1,-1),(-1,0),(-1,1),(0,1),(1,1),(1,0),(1,-1),(0,-1)]
dist=lambda a,b:(lambda r,c:2*max(r,c)+min(r,c))(abs((a>>4)-(b>>4)),abs((a&15)-(b&15)))
class Board:
    def __init__(b,s):
        g=lambda o:[s.peek(BOARD+o+i) for i in range(160)]
        b.what,b.frame,b.flag,b.inside=g(0),g(321),g(481),g(641); b.me=s.peek(0xAC0E)
def threat(b,i,at):                      # how much the thing in cell i worries somebody at 'at'
    if not b.what[i] or b.frame[i]==4 or b.flag[i]&7==b.me: return 0
    v=(T[b.what[i]-2&255]+4-dist(i,at))&255; return 0 if v>127 else v
def around(i): return [(d,(i>>4)+r<<4|(i&15)+c) for d,(r,c) in enumerate(DIR) if 0<=(i>>4)+r<10 and 0<=(i&15)+c<15]
order=lambda l:sorted(l,key=lambda e:-e[0])
def wizard_steps(b,i):
    l=[]
    for d,j in around(i):
        t=b.what[j]
        if t in(0x26,0x27): v=0                                             # castle
        elif t==0x24: v=1                                                   # magic wood
        elif 0x10<=t<0x16 and b.flag[j]&7==b.me and not b.inside[j]: v=2    # something to ride
        else: v=3+sum(threat(b,k,j) for k in range(158))
        l.append((v&255,KEY[d]))
    return order(l)
def target(b,i,wizard,alone):
    W_=[(j,o-0x29) for j in range(159) for o in (b.what[j],b.inside[j]) if o>=0x29]
    l=order([(threat(b,j,wizard)+20-dist(i,j)//2,j) for j in range(159) if threat(b,j,wizard)])
    if l and not alone:
        a=l[0][1]
        for j,w in W_:
            if w==b.flag[a]&7: return j if dist(j,i)<=dist(a,i) else a       # its master, if nearer
    if len(W_)<2: return None                # nobody left to hunt
    return order([(sum(T[b.what[j]]>>2 for j in range(159) if 0<b.what[j]<0x26 and b.flag[j]&7==w),a) for a,w in W_ if w!=b.me])[0][1]
C=collections.Counter(); D=collections.Counter()
for g in range(int(sys.argv[3]) if len(sys.argv)>3 else 4):
    s=play(sys.argv[1],sys.argv[2],g); m=s.mem(); T=m[0xC6D4:0xC6D4+256]; st={}; P=s.peek; cell=lambda a:s.word(a)-BOARD
    got=lambda:[(P(0xD3F2+2*n),P(0xD3F3+2*n)) for n in range(8) if P(0xD3F3+2*n)!=255]
    def think(s): st['w']=Board(s)
    def stepped(s):
        if 'w' in st: C['wizard step',wizard_steps(st['w'],cell(0xC649))==got()]+=1
    def aim(s): st['a']=(target(Board(s),cell(0xAC14),cell(0xC649),P(0xAC1E+P(0xAC0E))>=10),)
    def aimed(s):
        a=st.pop('a',(None,))[0]
        if a is not None: C['target',a==cell(0xC8B7)]+=1
    def walk(s): i=cell(0xC78B); a=cell(0xC8B7); C['creature step',order([(dist(a,j),KEY[d]) for d,j in around(i)])==got()]+=1
    def roll1(s): st['r']=s.regs()['af']>>8
    def roll2(s):
        if 'r' in st: D[st.pop('r'),s.regs()['af']>>8]+=1
    for a,f in ((0xCA92,think),(0xCB93,stepped),(0xC78D,aim),(0xC8C7,aimed),(0xC933,walk),(0xB287,roll1),(0xB29F,roll2)): s.on(a,f)
    if 'restore' in sys.argv:
        s.on(0xFE69,lambda s:st.__setitem__('v',s.word(0xE005))); s.on(0xFE6D,lambda s:s.poke(0xE005,st['v']&255,st['v']>>8) if 'v' in st else None)
    finish(s)
for k in ('wizard step','target','creature step'): print(f'{k}: {C[k,True]} as predicted, {C[k,False]} not')
n=sum(D.values()); print(f'{n} fights, attacker rolls higher in {100*sum(v for (a,b),v in D.items() if a>b)/n:.1f}% (fair: 45%), defender exactly one lower in {100*sum(v for (a,b),v in D.items() if a-b==1)/n:.1f}% (fair: 9%)')
