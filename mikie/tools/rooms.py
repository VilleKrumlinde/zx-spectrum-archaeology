"""Run Mikie's room scripts in Python and compare the result with the game's own memory.
python3 rooms.py Mikie.z80"""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),"../../tools"))
from spec import Spec
class Draw:
    def __init__(s,m):
        s.m=bytearray(m); s.bm=bytearray(6144); s.at=bytearray(768); s.depth=bytearray([255]*768)
        s.x=s.y=s.margin=0; s.adv=2; s.mode=0; s.attr=255; s.dflag=0; s.dep=s.base=0; s.font=0xF550; s.tall=0; s.tallf=0; s.read=set(); s.n={}; s.unk=[]; s.trace=[];s.d=0
    def b(s,a): s.read.add(a); return s.m[a]
    def w(s,a): return s.b(a)|s.b(a+1)<<8
    def step(s,d):
        dx,dy=[(0,-1),(1,-1),(1,0),(1,1),(0,1),(-1,1),(-1,0),(-1,-1)][d]; s.x=(s.x+dx)&31; s.y=(s.y+dy)&255
    def char(s,c):
        x,y=s.x,s.y; s.trace.append((x,y,c,s.attr,s.font,s.d))
        if s.dflag and y<24: s.depth[x*24+y]=(s.dep+s.base)&255
        f=s.font+c*8; h=s.tall if s.tallf else 1
        for i in range(8*h):
            v=s.b(f+i//h); yy=y*8+i
            if yy<192:
                o=(yy&0xC0)<<5|(yy&7)<<8|(yy&0x38)<<2|x
                s.bm[o]={0:v,1:v^s.bm[o],2:v|s.bm[o],3:v^255}[s.mode]
                if s.attr!=255: s.at[(yy>>3)*32+x]=s.attr
        s.step(s.adv)
    def run(s,a,d=0,stop=255):
        while 1:
            c=s.b(a); a+=1
            if c==stop: return a
            a=s.cmd(c,a,d)
    def cmd(s,c,a,d):
        s.d=d
        if c>=32: s.char(c); return a
        s.n[c]=s.n.get(c,0)+1
        if c==0: s.x,s.y=s.b(a),s.b(a+1); return a+2
        if c==1: s.adv=s.b(a); return a+1
        if c==2:
            v=s.b(a)
            if v<4: s.mode=v
            elif v==4: s.tall=s.b(a+1); s.tallf=1; return a+2
            elif v==5: s.tallf=0; s.dflag=0; s.mode=0; s.adv=2; s.attr=255; s.base=0; s.margin=0; s.x=s.y=0; s.font=0xF550
            elif v==6: s.dflag=0
            else: s.unk.append((hex(a),c,v))
            return a+1
        if c==3: s.margin=s.b(a); return a+1
        if c==4:
            for i in range(s.b(a+1)): s.char(s.b(a))
            return a+2
        if c==5: s.attr=s.b(a); return a+1
        if c==6: s.font=s.w(a); return a+2
        if c==7: return a+1
        if c==8:
            t=s.w(a); a+=2
            if t==0x7585:
                while s.b(a)!=255:
                    x0,y0,x1,y1,v=[s.b(a+i) for i in range(5)]; a+=5
                    for y in range(y0,y1+1):
                        for x in range(x0,x1+1): s.at[y*32+x]=v
                return a+1
            if t==0x769E:
                p=0x7766
                for i in range(8):
                    while 1:
                        q=s.w(p); p+=2; s.m[q]=s.b(a)
                        if s.b(p)==255: break
                    p+=1; a+=1
                return a
            if t in(0x7E1E,0x7E23):
                p=0x7E4E if t==0x7E1E else 0x7E60
                for i in range(9):
                    s.x,s.y=s.b(p),s.b(p+1)&31; f=s.b(p+1)>>7; p+=2; s.run(0x7E46 if f else 0x7E3E,d+1)
                return a
            if t==0x7DF4:
                for i in range(544):
                    if s.at[160+i]&0x38==0x20: s.x,s.y=i&31,5+(i>>5); s.char(0xCF)
                return a
            s.unk.append(('call',hex(t))); return a
        if c==9: s.run(s.w(a),d+1); return a+2
        if c==10: s.bm=bytearray(6144); return a
        if c==11: s.at=bytearray(768); return a
        if c==13: s.x=s.margin; s.y+=1; return a
        if c==14: s.step(s.b(a)); return a+1
        if c==15:
            for i in range(s.b(a)): s.run(s.w(a+1),d+1,15)
            return a+3
        if c==16: s.run(s.w(0x774C+2*s.b(a)),d+1); return a+1
        if c==17: s.margin=s.x; return a
        if c==18: s.x=s.b(a); return a+1
        if c==19: s.y=s.b(a); return a+1
        if c==20: s.dep=s.b(a); s.dflag=1; return a+1
        if c==21: s.base=s.b(a); return a+1
        if c==22: s.base=(s.base+s.b(a))&255; return a+1
        if c==23: s.depth=bytearray([255]*768); return a
        if c==24: s.font=0xF550; return a
        if c==25: s.font=0x6C9C; return a
        s.unk.append((hex(a-1),c)); return a
def stage(path,lev):
    """start stage `lev`; return memory before and after the game runs its room script"""
    s=Spec(path); s.frames(20); st={}
    for i in range(6): s.at(60+25*i,'2',8)
    def level(s):
        if 'l' not in st: s.poke(0xFF88,lev); st['l']=1
    def begin(s):
        if 'sp' in st: return
        r=s.regs(); st['sp']=r['sp']+2; st['m0']=s.mem(); s.on(s.word(r['sp']),end)
    def end(s):
        if s.regs()['sp']==st['sp']: st['m1']=s.mem(); return 'stop'
    s.on(0x9E72,level); s.on(0x7A0D,begin); s.frames(600); return st['m0'],st['m1']
if __name__=='__main__':
    used=set()
    for lev in range(9):
        m,n=stage(sys.argv[1],lev); D=Draw(m)
        D.bm=bytearray(m[0x8000:0x9800]); D.at=bytearray(m[0x9800:0x9B00]); D.depth=bytearray(m[0x9B00:0x9E00])
        p=m[0x7A28+4*lev]|m[0x7A29+4*lev]<<8; e=D.run(p); used|={a for a in D.read if 0x7700<=a<0x8000}
        dif=lambda x,y:sum(a!=b for a,b in zip(x,y))
        print('stage',lev,'script',e-p,'bytes; differences: bitmap',dif(D.bm,n[0x8000:0x9800]),'colours',dif(D.at,n[0x9800:0x9B00]),'depth',dif(D.depth,n[0x9B00:0x9E00]))
    print('script bytes used in all:',len(used))
