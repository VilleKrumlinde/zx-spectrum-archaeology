"""Make Fairlight II draw each of its script routines 0-83 and save a contact sheet.
python3 rooms.py Fairlight2.z80 out_rooms.png"""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../tools'))
from sheet import *
def boot(path):
    s=Spec(path); s.at(60,'enter',8); s.at(120,'space',8); s.at(180,'1',8); return s
if __name__=='__main__':
    o=[]
    for n in range(84):
        s=boot(sys.argv[1]); done=[]
        def swap(s):                       # $71A3: BC = number of the routine to call
            if s.regs()['bc']==2 and not done: done.append(1); s.regs(bc=n)
        s.on(0x71a3,swap); s.frames(760); o.append(shot(s))
    sheet(sys.argv[2],o,12)
