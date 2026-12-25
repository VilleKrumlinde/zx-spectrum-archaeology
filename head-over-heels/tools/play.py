"""Walk through some rooms with random keys and save a contact sheet.
python3 play.py HeadOverHeels.z80 out_hoh.png"""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../tools'))
import random
from sheet import *
s=Spec(sys.argv[1]); s.at(20,'enter',6); s.at(260,'enter',6); random.seed(11)
for f in range(760,9000,30): s.at(f,random.choice('poqa '),28)
s.frames(760); o=[shot(s)]
for i in range(11): s.frames(400); o.append(shot(s))
sheet(sys.argv[2],o,4)
print('hottest code:',s.top(12,64))
