"""Run an own copy of the grapple board beside Quazatron and compare them step by step.
usage: python3 duel.py snapshot.z80 48.rom [number of duels]"""
import os,sys,random
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from city import start
L,R,OFF=0x16,0x11,0x10
def gen(rnd):
    """grow both circuits: 2 sides x 12 rows x 4 cells of (piece, colour)"""
    m=[6,0x10]*96
    for side in(2,1):
        base,B,O=(0,L,R) if side==2 else (96,R,L); C=B|128; hl=base
        def split(p):      # one wire into two
            m[p],m[p+1]=1,B; m[p+8],m[p+9]=2,C
            if m[p+10]==6: m[p+10],m[p+11]=0,0x90
            q=p+14
            if m[q]==6: m[q]=5
            m[q+1]=C; m[q+2],m[q+3]=3,B
        def join(p):
            m[p],m[p+1]=1,C
            if m[p+6]==6: m[p+6]=5
            m[p+7]=C; m[p+8],m[p+9]=2,B; m[p+16],m[p+17]=3,C; m[p+18],m[p+19]=0,0x90
        for rows in range(12,0,-1):
            for col in(1,2):
                p=base+(12-rows)*8+col*2; t=m[p]
                if t==6:
                    r=rnd()&15
                    if r==0: m[p],m[p+1]=7,B
                    elif r==1 and rows>=3 and m[p-2] not in(1,2,3): m[p-2],m[p-1]=5,C; split(p)
                    elif r==2 and rows>=3 and m[p+2] not in(1,2,3): m[p+2],m[p+3]=0,0x90; join(p)
                    elif r==3 and col==2: m[p],m[p+1]=4,O
                    elif r==4 and col==2: m[p],m[p+1]=5,C
                elif t==0:
                    if rnd()&15==0 and rows>=3: split(p)
                    else: m[p+2],m[p+3]=0,0x90
                elif t==5:
                    if rnd()&15==0 and rows>=3: join(p)
    return m
def step(m,lamps,side,tick,time):
    """let the current of one side flow once"""
    base,B,O=(0,L,R) if side==2 else (96,R,L)
    for col in range(3):
        for row in range(12):
            p=base+8*row+2*col; t,st=m[p],m[p+1]
            if t>=16:
                on=True
                if time==0 or tick&7==0:
                    t-=16; m[p]=t
                    if t&0xF0==0: m[p],m[p+1]=6,0x10; on=False; t=6
                sig=B if on else 0x10
            else:
                if st>=128: continue
                sig=st
                if t==2 and m[p-7]!=0x90 and m[p+9]!=0x90: sig=m[p+9]&127
            q=p+2; n=m[q]
            if n==2:
                for k in(q-7,q+9): m[k]=m[k]&128|sig
            elif n==4: m[q+1]=0x10 if sig==0x10 else O
            elif n==7:
                if sig!=0x10: m[q+1]=sig
            else: m[q+1]=m[q+1]&128|sig
    for row in range(12):
        v=m[base+8*row+7]&127
        if v!=0x10: lamps[row]=L if v==L else R

def duel(path,rom,seed,T):
    s=start(path,rom,seed%8); s.frames(20+7*seed); dice=[]; st={}
    def meet(s): s.poke(0xA001,s.peek(0xAF8C),s.peek(0xAF8D),s.peek(0xAF8E)|128); s.poke(0xAF68,1)
    s.on(0xD5BB,meet); s.on(0xC700,lambda s:'stop'); s.frames(200)     # put the first droid on KLP-2, in grapple mode
    assert s.regs()['pc']==0xC700; s.off(0xD5BB); s.off(0xC700)
    board=lambda:[s.peek(0xE700+i) for i in range(192)]
    lamps=lambda:[L if s.peek(0x58CF+32*i)==0x30 else R for i in range(12)]
    s.on(0xB5B7,lambda s:dice.append(s.regs()['af']>>8)); s.on(0xC715,lambda s:dice.clear())
    def grown(s): q=list(dice); T['board',gen(lambda:q.pop(0))==board() and not q]+=1
    def before(s): st.update(m=board(),l=lamps(),a=(s.peek(0xCEB7),s.peek(0xCECC),s.peek(0xCEDB)))
    def after(s):
        if st: step(st['m'],st['l'],*st['a']); T['current',st['m']==board() and st['l']==lamps()]+=1; st.clear()
    def choice(s): r=dice[-1]&15; T['droid',(r if r<12 else r-6)==s.regs()['af']>>8]+=1
    s.on(0xC87B,grown); s.on(0xCD05,before); s.on(0xCE6E,after); s.on(0xCB68,choice)
    random.seed(seed); s.at(s.frame+150,'enter',6); s.frames(200)
    for _ in range(24): s.at(s.frame+1,random.choice('dv'),random.randint(3,20)); s.at(s.frame+25,'enter',5); s.frames(40)
if __name__=='__main__':
    if len(sys.argv)<3: raise SystemExit(__doc__)
    import collections; T=collections.Counter()
    for i in range(int(sys.argv[3]) if len(sys.argv)>3 else 6): duel(sys.argv[1],sys.argv[2],i,T)
    for (what,ok),n in sorted(T.items()): print(what,'same as the game' if ok else 'DIFFERENT',n)
