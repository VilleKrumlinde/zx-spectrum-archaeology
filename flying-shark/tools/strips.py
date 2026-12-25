"""Unpack the 57 landscape strips of Flying Shark and check their lengths.
python3 strips.py FlyingShark.z80"""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../tools'))
import collections
from spec import Spec
m=Spec(sys.argv[1]).mem()
def strip(n):
    p=0x6e06
    if n:
        for _ in range(n): p+=m[p]
    L=m[p]; p+=1; k=[p*2]
    def nib(): v=m[k[0]>>1]; v=v>>4 if k[0]%2==0 else v&15; k[0]+=1; return v
    rows=nib(); meth=nib(); st=[0,0]; g=[[None]*9 for _ in range(rows)]
    def tile():
        if st[0]==0:
            st[1]=nib()<<4|nib(); st[0]=nib()<<4|nib()
        st[0]-=1; return (nib()+st[1])&255
    if meth==0:
        for r in range(rows):
            for c in (range(9) if r%2==0 else range(8,-1,-1)): g[r][c]=tile()
    else:
        for c in range(9):
            for r in (range(rows) if c%2==0 else range(rows-1,-1,-1)): g[r][c]=tile()
    return rows,meth,g,L,(k[0]+1)//2-p
tot=rowsT=0;res=[];p=0x6e06
for n in range(128):
    q=0x6e06+0
    r,me,g,L,u=strip(n)
    if me>1 or L!=u+1: print('stop at',n,me,L,u); break
    res.append((r,me,g)); tot+=L; rowsT+=r
print(len(res),'strips bytes',tot,'rows',rowsT,'tiles',rowsT*9,collections.Counter(x[1] for x in res))
