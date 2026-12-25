"""Decode the attack script of Space Harrier from start to end and check that it uses every byte.
PYTHONDONTWRITEBYTECODE=1 python3 script.py SpaceHarrier.z80 [-v]"""
import os,sys,collections
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../tools'))
from spec import Spec
# number of parameter bytes after each command; bytes below 80 hex create an object instead
PAR=dict.fromkeys([0xFE,0xFB,0xF9,0xF5,0xF3,0xF0,0xEF,0xEC,0xEB,0xE3,0xE2],1); PAR[0xF6]=2
def decode(m,pc=0x6241,show=False):
    back=None; used=set(); n=collections.Counter(); stage=1
    while m[pc]!=0xFF:
        a=m[pc]; at=pc; n['steps']+=1; jump=None
        if a<0x80: size=3; name='object'
        elif a==0xFD: assert back is None; size=3; name='call'; back=pc+3; jump=m[pc+1]|m[pc+2]<<8
        elif a==0xFC: size=1; name='return'; jump=back; back=None
        elif a==0xE0:                     # text, ends with FF
            q=pc+1+(m[pc+1]==0xFF)
            while m[q]!=0xFF: q+=1
            size=q+1-pc; name='text'
        else: size=1+PAR.get(a,0); name={0xF9:'new picture',0xF4:'next stage'}.get(a,'command %02X'%a)
        if show: print(stage,'%04X'%at,name,m[at+1:at+size].hex(' ') if name!='text' else '')
        n[name]+=1; used.update(range(at,at+size)); stage+=a==0xF4; pc=pc+size if jump is None else jump
        if a==0xFD: n['sub %04X'%jump]+=1
    used.add(pc); return used,n,stage
if __name__=='__main__':
    u,n,st=decode(Spec(sys.argv[1]).mem(),show='-v' in sys.argv)
    print(st,'stages,',len(u),'bytes from %04X to %04X,'%(min(u),max(u)),max(u)-min(u)+1-len(u),'unused')
    print({k:v for k,v in n.items() if k[:3] not in('sub','com')},sum(k[:3]=='sub' for k in n),'subroutines')
