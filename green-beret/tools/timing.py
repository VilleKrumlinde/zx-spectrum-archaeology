"""Does the TV beam ever catch a Green Beret sprite between wiping and drawing? With and without the wait for the beam.
python3 timing.py GreenBeret.z80"""
import os,sys,random
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../tools'))
from spec import Spec
FRAME=69888; LINE=31205/64
def play(path,wait=True,moves=('f','d','',''),frames=3500):
    s=Spec(path); s.regs(pc=65198,bc=65198,iff=1); s.at(300,'2',8); s.at(700,'J:f',6); s.frames(1060)
    s.poke(0xC318,0xC9)                       # the hero can't die
    if not wait: s.poke(0xAD56,0xC9)          # no waiting loop
    random.seed(3); f=s.frame
    for k in range(0,frames+100,60): s.at(f+k,'J:'+random.choice(moves),50)
    copy=[0]; y=[0]; log=[]
    s.on(0xA9C4,lambda s:copy.__setitem__(0,s.l.now()))
    s.on(0xA78F,lambda s:y.__setitem__(0,s.peek(s.regs()['hl']+1)))
    s.on(0xA833,lambda s:copy[0] and log.append((copy[0],y[0],s.l.now())))
    s.frames(frames); caught=0
    for start,top,done in log:
        for l in range(max(top,104),min(top+24,168)):
            wiped=start+(l-103)*LINE; b=14336+l*224; b+=((wiped-b)//FRAME+1)*FRAME      # next time the beam is here
            if b<done: caught+=1; break
    return len(log),caught
if __name__=='__main__':
    for name,k in (('standing, with the wait',{}),('standing, without it',{'wait':False}),('scrolling',{'moves':('r','r','rf','ru')})):
        print('%-26s sprites %5d  caught by the beam %5d'%((name,)+play(sys.argv[1],**k)))
