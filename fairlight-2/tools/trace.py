"""List the script commands that draw the first room of Fairlight II, with the bytes each one changed.
python3 trace.py Fairlight2.z80"""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../tools'))
from rooms import boot
s=boot(sys.argv[1]); s.frames(400); st=dict(on=0,prev=None,lab=None)
def step(s):                               # $6CB5: IX = next script byte
    ix=s.regs()['ix']
    if ix==0xc288: st['on']=1
    if ix==0xda83: st['on']=0
    if not st['on']: return
    now=bytes(s.peek(a) for a in range(0xa100,0xb900))
    if st['lab']: print(st['lab'],sum(a!=b for a,b in zip(now,st['prev'])))
    st['prev']=now; st['lab']='%04X  %s'%(ix,' '.join('%02X'%s.peek(ix+i) for i in range(6)))
s.on(0x6cb5,step); s.frames(240)
