"""Decode the 3D objects of Starstrike II and print their size.
python3 shapes.py Starstrike2.z80 [object number, hex]"""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../tools'))
from spec import Spec
m=Spec(sys.argv[1]).mem(); w=lambda a:m[a]|m[a+1]<<8
def recipe(p):
    out=[]
    for i in range(m[p]):
        v=w(p+1+2*i); a=(v&0x3fff)|0xc000
        point='corner %d'%((a-0xe3cc)//6+1) if a>=0xe3cc else 'point %d'%((a-0xe300)//6+1)
        out.append((('load','store','halfway to','halfway to')[v>>14],point))
    return out,p+1+2*m[p]
def faces(p): return [tuple(m[p+1+4*i:p+5+4*i]) for i in range(m[p])],p+1+4*m[p]
def lines(p):
    out=[]
    while m[p]:
        out+=[(m[p+1+2*i],m[p+2+2*i]) for i in range(m[p])]; p+=1+2*m[p]
    return out,p+1
def shape(i):
    a=w(0xe000+2*i); kind=w(a)      # the first word is the drawing routine
    if kind not in (0x998e,0xb289,0x9a38,0xb280): return None
    ops,p=recipe(a+5); n=m[p]; p+=1; f=[]; l=[]
    if kind in (0x998e,0xb289): f,p=faces(p)
    if kind!=0x998e: l,p=lines(p)
    if kind==0xb280: f,p=faces(p)
    return dict(addr=a,end=p,ops=ops,points=n,faces=f,lines=l)
S={i:s for i in range(0x4c) if (s:=shape(i))}
if len(sys.argv)>2:
    s=S[int(sys.argv[2],16)]
    for o in s['ops']: print(*o)
    print('triangles (a, b, c, pattern):',s['faces']); print('lines:',s['lines'])
else:
    for i,s in S.items(): print('%02X at %04X: %3d commands, %2d points, %2d triangles, %2d lines'%(i,s['addr'],len(s['ops']),s['points'],len(s['faces']),len(s['lines'])))
    t=lambda k:sum(len(s[k]) for s in S.values())
    print(len(S),'objects,',sum(s['end']-s['addr'] for s in S.values()),'bytes,',sum(s['points'] for s in S.values()),'points,',t('faces'),'triangles,',t('lines'),'lines')
