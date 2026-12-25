"""Decode the scenery scripts of all four Green Beret stages, compare every column with the game's own
routine and count the bytes. Optionally draw the stages as PNG files.
python3 scenery.py GreenBeret.z80 [output-folder]"""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../tools'))
from spec import Spec
import png
PIECES=0x683C; STARTS=0x6D87; TILES=(0x7048,0x7748)
def boot(path):
    s=Spec(path); s.regs(pc=65198,bc=65198,iff=1); s.frames(60); return s
class Stream:
    def __init__(s,m,pc,used): s.m,s.pc,s.used=m,pc,used; s.stack=[]; s.loops=[]; s.attr=[0]*4
    def byte(s): s.used.add(s.pc); s.pc+=1; return s.m[s.pc-1]
    def column(s,env):
        out=[]
        while len(out)<4:
            c=s.byte()
            if c>=32: out.append(c)
            elif c==0 or c==4 and not s.stack: return None      # the harbour ends with a stray "return"
            elif c==1: s.attr=[s.byte() for _ in range(4)]
            elif c==2: s.attr[len(out)]=s.byte()
            elif c==3: a=PIECES+2*s.byte(); s.used|={a,a+1}; s.stack.append(s.pc); s.pc=s.m[a]|s.m[a+1]<<8
            elif c==4: s.pc=s.stack.pop()
            elif c==5: a=s.byte()|s.byte()<<8; s.stack.append(s.pc); s.pc=a
            elif c==6: out+=[0x2B]*(4-len(out))
            elif c==7: s.loops.append(s.byte()); s.stack.append(s.pc)
            elif c==8:
                s.loops[-1]-=1
                if s.loops[-1]: s.pc=s.stack[-1]
                else: s.loops.pop(); s.stack.pop()
            elif c==9: out+=[s.byte()]*(4-len(out))
            elif c==10: env[0]^=1
            elif c==11: s.attr=[s.byte()]*4
            else: raise ValueError('command %d at %04X'%(c,s.pc-1))
        return out,list(s.attr)
def stage(m,n,used):
    w=lambda a:m[a]|m[a+1]<<8
    env=[0]; up=Stream(m,w(STARTS+4*n),used); low=Stream(m,w(STARTS+2+4*n),used); cols=[]
    while True:
        u=up.column(env); l=u and low.column(env)
        if not l: return cols
        cols.append((u[0]+l[0],u[1]+l[1],env[0]))
def check(path,n,cols):
    """let the game make the same columns"""
    s=boot(path); s.on(0xF900,lambda s:'stop'); s.poke(0xFFDF,n); s.poke(0xFFAF,0); s.poke(0xFFAD,0x48,0x70)
    def call(a): s.poke(0xFEF0,0,0xF9); s.regs(pc=a,sp=0xFEF0,iy=0xFF82,iff=0); s.frames(20)
    call(0x6D51); good=0
    for t,a,k in cols:
        call(0x66C8); good+=[s.peek(0x5B2F+i) for i in range(8)]==t and [s.peek(0x5B27+i) for i in range(8)]==a and (s.peek(0xFFAF)!=0)==bool(k)
    return good
def draw(m,cols,f,N=120):
    H=(len(cols)+N-1)//N*72; W=N*8; im=[(60,60,60)]*(W*H); rgb=lambda c,b:tuple((255 if b else 205)*(c>>k&1) for k in (1,2,0))
    for i,(t,a,k) in enumerate(cols):
        for y in range(64):
            v=m[TILES[k]+t[y>>3]*8+(y&7)]; at=a[y>>3]
            for x in range(8): im[(i//N*72+y)*W+i%N*8+x]=rgb(at&7 if v>>(7-x)&1 else at>>3&7,at&64)
    png.write(f,W,H,im)
if __name__=='__main__':
    m=boot(sys.argv[1]).mem(); used=set(); total=0
    for n in range(4):
        cols=stage(m,n,used); total+=len(cols); print('stage',n+1,'columns',len(cols),'same as the game',check(sys.argv[1],n,cols))
        if len(sys.argv)>2: draw(m,cols,os.path.join(sys.argv[2],'stage%d.png'%(n+1)))
    print('script bytes',len(used),'columns',total,'plain size',total*16)
