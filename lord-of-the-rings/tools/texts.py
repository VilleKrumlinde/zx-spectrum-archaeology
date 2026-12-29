"""Decode the dictionary, the things and the places of Lord of the Rings: Game One, and count what the packing saves.
python3 texts.py game.z80
Prints counts and one short sample. The messages inside the scripts are not included (they need the script decoder)."""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../tools'))
from spec import Spec
END={0:'s',1:'es',2:'ies',3:'ies',4:'d',5:'ed',6:'ing',7:'ing',8:'ly',9:'ous',12:"'",13:"'s",14:"s'"}
class Game:
    DICT,PLACES,THINGS,VERBS,SHORT=0x5E71,0xA30F,0xB2F0,0x9FC1,0xBFB8
    def __init__(g,m):
        g.m=m; g.words={}; first={g.le(0x5E00+2*i) for i in range(27)}; a=g.DICT+1; prev=''
        while a<0x71F7:
            if a-g.DICT in first: prev=''
            prev,kind,e=g.word(a,prev); g.words[a-g.DICT]=(prev,kind); a=e
        g.end=a
    def le(g,a): return g.m[a]|g.m[a+1]<<8
    def be(g,a): return g.m[a]<<8|g.m[a+1]
    def word(g,a,prev):
        """class and ending, letters kept and new, then five bits for each new letter"""
        kind,h=g.m[a],g.m[a+1]; n=h&15; v=int.from_bytes(g.m[a+2:a+12],'big')
        s=prev[:h>>4]+''.join(chr(96+(v>>75-5*i&31)) for i in range(n)); return s.replace('{',"'").replace('|','-'),kind,a+2+(n*5+7)//8+2*(kind>>4==14)
    def ref(g,t):
        s,kind=g.words[t&0x1FFF]; e=kind&15
        if t&0x2000 and e in END: s=(s[:-1] if e in(3,7) else s)+END[e]
        return s.capitalize() if t&0x4000 else s
    def text(g,a):
        """one text, without following jumps to shared parts. returns words, address after it"""
        o=[]; m=g.m
        while True:
            c=m[a]
            if c&128: o.append(g.ref(g.be(a))); a+=2
            elif c>=0x60: o.append(g.ref(g.be(g.SHORT+2*(c-0x60)))); a+=1
            elif c>=0x20: o.append(chr(c)); a+=1
            elif c==0x0F: s,_,a=g.word(a+1,''); o.append(s)
            elif c in(6,7):
                a+=3
                if c==6: return o,a
            elif c in(0x0A,0x0B,0x11,0x12,0x13,0x14,0x15): o.append('X'); a+=2
            else:
                a+=1
                if c in(0,1,2,9,0x0E,0x10): o.append('X')
                if c in(0x1C,0x1D,0x1E,0x1F): return o,a
    def texts(g,a,e):
        o=[]
        while a<e: t,a=g.text(a); o.append(t)
        return o,a==e
    def things(g):
        p=[g.le(g.THINGS+2*i) for i in range(133)]+[0xCC8]
        for i in range(133):
            a,e=g.THINGS+p[i],g.THINGS+p[i+1]
            if g.m[a+1]&64: yield i,'copy',0,[],e==a+4; continue
            n=8 if g.m[a+5]&64 else 6; k=g.m[a+n]; s=a+n+1+2*k; yield i,'person' if n==8 else 'thing',e-s,*g.texts(s,e)
    def places(g):
        p=[g.le(g.PLACES+2*i) for i in range(101)]+[0xFE1]
        for i in range(1,101):
            a,e=g.PLACES+p[i],g.PLACES+p[i+1]; n=g.m[a]&31; a+=1
            for _ in range(n): a+=3 if g.m[a]&128 else 2
            yield i,n,e-a,*g.texts(a,e)
def letters(ts):
    s=0
    for t in ts:
        x=' '.join(t)
        for q in ',.;:?!': x=x.replace(' '+q,q)
        s+=len(x)
    return s
if __name__=='__main__':
    g=Game(Spec(sys.argv[1]).mem()); W=g.words
    print('dictionary: %d words, %d letters in %d bytes, ends at $%04X'%(len(W),sum(len(w) for w,_ in W.values()),g.end-g.DICT-1,g.end))
    T=list(g.things()); R=list(g.places())
    print('things: %d of %d read exactly; %d people, %d copies'%(sum(t[4] for t in T),len(T),sum(t[1]=='person' for t in T),sum(t[1]=='copy' for t in T)))
    print('places: %d of %d read exactly; %d exits'%(sum(r[4] for r in R),len(R),sum(r[1] for r in R)))
    for n,L in (('names of things',T),('places',R)): print('%s: %d bytes, about %d as letters, not counting phrases shared between texts'%(n,sum(x[2] for x in L),sum(letters(x[3]) for x in L)))
    print('one name as stored: door 86 =',' '.join(T[86][3][0]))
