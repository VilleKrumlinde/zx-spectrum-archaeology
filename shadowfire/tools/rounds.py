"""Start a game, leave the heroes at home, and measure how fast the ship lives and how the guards move.
usage: python3 rounds.py snapshot.z80 [TV pictures]"""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../tools'))
from spec import Spec
def start(path):
    s=Spec(path,contend=True); s.regs(pc=33027,bc=33027,iff=1); s.frames(650)     # past the BASIC loader
    for k in '10': s.at(s.frame+2,k,10); s.frames(60)                              # keyboard, select
    s.at(s.frame,'a',400)
    while abs(s.peek(0xD1DC)-0xB0)>4: s.frames(1)                                  # cursor down to "new game"
    s.ev=[]; s.frames(10); s.at(s.frame,'x',400)
    while s.peek(0xD1DB)>16: s.frames(1)
    s.ev=[]; s.frames(14); s.at(s.frame,'1',8); s.frames(200); return s
if __name__=='__main__':
    n=int(sys.argv[2]) if len(sys.argv)>2 else 20000; s=start(sys.argv[1])
    assert s.peek(0xBEE6)==0,'the game did not start'
    rounds=[]; s.on(0x83D6,lambda s:rounds.append(s.frame))
    room=[s.peek(0x7C10+9*i) for i in range(50)]; moves=[0]*50
    for _ in range(n//20):
        s.frames(20)
        for i in range(50):
            r=s.peek(0x7C10+9*i)
            if r!=room[i]: room[i]=r; moves[i]+=1
    print(f'{len(rounds)} rounds in {n} TV pictures, {(rounds[-1]-rounds[0])/(len(rounds)-1):.1f} pictures each')
    print('moves of the guards 20 to 49:',moves[20:])
