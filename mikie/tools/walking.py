"""Compare rebuilt walking rules (corner help, teachers) with the running game.
python3 walking.py Mikie.z80"""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),"../../tools"))
from spec import Spec
import random
def play(path,lev):
    s=Spec(path); s.frames(20); done=[]
    for i in range(6): s.at(60+25*i,'2',8)
    s.poke(0xC100,0,0,0,0); s.poke(0xC0C3,0,0,0,0)        # nobody can catch the hero
    s.on(0x9E72,lambda s:None if done else (s.poke(0xFF88,lev),done.append(1))[0])
    s.on(0x9F07,lambda s:'stop'); s.frames(1000); s.off(0x9F07); return s
def rnd(s,n):
    random.seed(1)
    for i in range(n//20): s.at(s.frame+i*20,'J:'+random.choice(['l','r','u','d','f','lf','rf','uf']),18)
    s.frames(n)
def bit(wm,c,i): return wm[i+(c>>3)]>>(7-(c&7))&1
def move(wm,x,y,d):
    if d>=4: return x,y
    dx,dy=((0,-2),(2,0),(0,2),(-2,0))[d]; nx=(x+dx)&255; ny=(y+dy)&255
    if ny>=0xA2: return nx,y
    c=(nx>>3)+1; i=((ny+30)&0xF8)>>1
    if not bit(wm,c,i): return nx,ny
    if d&1:
        a=bit(wm,c,i-4); b=bit(wm,c,i+4); D=a-b
        if not a and not b: D=1 if ((y-2)&6)>>2 else -1
        ny=y+2*D
        return (x,y) if ny>=0xA0 else (x,ny)
    D=bit(wm,c-1,i)-bit(wm,c+1,i); return (x+2*D)&255,y
DIR={1:1,2:3,4:2,8:0}
def free(wm,x,y):
    c=(x>>3)+1; i=((y+30)&0xF8)>>1; return wm[i+(c>>3)]>>(7-(c&7))&1==0
def flags(x,y,px,py): return (2 if x>=px else 1)|(8 if y>=py else 4)
def ai(wm,x,y,d,px,py,f1,r81,r82):
    ox,oy=x,y
    # C00B: move, and turn when level with the player
    if d<4:
        dx,dy=((0,-2),(2,0),(0,2),(-2,0))[d]; x=(x+dx)&255; ny=(y+dy)&255
        if ny>=0xA2: d=4
        else: y=ny
        if d<4:
            if d&1:
                if x==px: k=flags(x,y,px,py); d=2 if k&12==4 else 0
            elif y==py: k=flags(x,y,px,py); d=3 if k&3==2 else 1
    # BF46: blocked? step back and choose
    if d<4 and free(wm,x,y): return x,y,d
    x,y=ox,oy
    e=0
    c=(x>>3)+1; i=((y+30)&0xF8)>>1
    fr=lambda c,i:wm[i+(c>>3)]>>(7-(c&7))&1==0
    if fr(c,i-4): e|=8
    if fr(c+1,i): e|=1
    if fr(c,i+4): e|=4
    if fr(c-1,i): e|=2
    want=0
    if f1&3==0:
        k=flags(x,y,px,py); h=0 if k&3&e else k&3; v=k&12
        if v&e: want=v if (r81&1==0 or not h) else h
        else: want=h
        if want: return x,y,DIR[want]
    pick=RB[r82&3]&e
    if pick:
        n=DIR[pick]
        return x,y,(n^2 if n==d else n)
    return x,y,d^2
if __name__=='__main__':
    for lev in (0,2,4,6,8):
        s=play(sys.argv[1],lev); m=s.mem(); RB=m[0xA7CA:0xA7CE]; w=s.word(0xFF92); wm=m[w:w+128]; H=[]; T=[]; st={}
        get=lambda s,*a:tuple(s.peek(x) for x in a)
        def h1(s): st['h']=get(s,0xAEA0,0xAEA1,0xAEA8)
        def h2(s):
            if 'h' in st: H.append((st.pop('h'),get(s,0xAEA0,0xAEA1)))
        def t1(s): x=s.regs()['ix']; st['t']=get(s,x+1,x+2,x+9,0xFFB8,0xFFB9,0xFFA1,0xFF81,0xFF82)
        def t2(s): x=s.regs()['ix']; T.append((st['t'],get(s,x+1,x+2,x+9)))
        s.on(0xB35E,h1); s.on(0xB1E1,h2); s.on(0xBEED,t1); s.on(0xBEF3,t2); rnd(s,3000)
        print('stage',lev,'hero moves',len(H),'wrong',sum(move(wm,*i)!=o for i,o in H),'teacher moves',len(T),'wrong',sum(ai(wm,*i)!=o for i,o in T))
