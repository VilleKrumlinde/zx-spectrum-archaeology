"""Decode the six tunes and check the start of every note of the title tune against the real player.
python3 music.py snapshot.z80"""
import sys
from common import *
ARGS=dict(zip(range(0x80,0x93),[1,0,1,0,2,0,1,1,2,3,1,3,1,4,0,4,2,1,1]))
def voice(m,p,ticks,used):
    """follow one voice: returns the start tick of each note, and how it ended"""
    t=0; back=[]; count=fixed=0; loop=p; notes=[]
    while t<ticks:
        c=m[p]; n=1 if c>127 else 0; k=ARGS[c] if n else (0 if fixed else 1); a=m[p+1:p+1+k]; used.update(range(p,p+1+k)); p+=1+k
        if not n: notes.append(t); t+=fixed or a[0]
        elif c==0x80: count=a[0]; loop=p                    # repeat ...
        elif c==0x81: count-=1; p=loop if count else p      # ... until here
        elif c==0x82: fixed=a[0]                            # all notes the same length
        elif c==0x83: return notes,t,'ends'
        elif c==0x84: back.append(p); p=a[0]|a[1]<<8        # play a pattern
        elif c==0x85: p=back.pop()
        elif c==0x90: return notes,t,'repeats'
    return notes,t,'cut'
s=Spec(sys.argv[1]); s.regs(pc=START,bc=START,iff=1); ticks=[]; real=[[],[],[]]
s.on(0xc00c,lambda m:[ticks.clear()]+[v.clear() for v in real] and None)
s.on(0xc0da,lambda m:ticks.append(m.frame))
for v,a in enumerate((0xc160,0xc3bd,0xc61c)): s.on(a,lambda m,v=v:real[v].append(len(ticks)-1))
s.frames(2500); m=bytearray(65536); m[0xc000:]=s.bank(3); used=set()
for tune in range(6):
    for v,tab in enumerate((0xcce4,0xccf8,0xcd0c)):
        p=m[tab+2*tune]|m[tab+2*tune+1]<<8; n,t,e=voice(m,p,99999,used); line=f'tune {tune} voice {"ABC"[v]}: {len(n)} notes, {t} ticks, {e}'
        if tune==0: w=[x for x in n if x<len(ticks)]; line+=f'; {sum(a==b for a,b in zip(w,real[v]))} of {len(real[v])} played notes start where decoded'
        print(line)
print('bytes of music:',len(used))
