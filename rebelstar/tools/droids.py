"""Predict every decision of the computer player and compare with the running game.
usage: python3 droids.py SNAPSHOT ROM [turns] [seed]"""
import os,sys,random
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../tools'))
from spec import Spec

def idle(s,most=60000):
    """run until the player's own key loop is reached"""
    hit=[]; s.on(0x77B6,lambda s:(hit.append(1),'stop')[1]); f=s.frame
    while not hit and s.frame-f<most: s.frames(500)
    s.off(0x77B6); assert hit,'the game did not come back to the player'
def start(path,rom,level='8'):
    s=Spec(path,rom=rom); s.frames(150); s.at(s.frame+2,level,8); idle(s); return s
def where(s):
    m=s.mem()[0xC350:0xD2F0]; return {m[i]:(i//80,i%80) for i in range(4000) if m[i]>=200}
def put(s,u,q):
    """lift a unit from the map and set it down elsewhere"""
    w=where(s); r=0xB608+40*(u-200)
    if u in w: s.poke(0xC350+80*w[u][0]+w[u][1],s.peek(r+0x14))
    s.poke(r+0x14,s.peek(0xC350+80*q[0]+q[1])); s.poke(0xC350+80*q[0]+q[1],u)

NB=[(-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)]
def dist(a,b):
    x=abs(a[0]-b[0]);y=abs(a[1]-b[1]); return (2*max(x,y)+min(x,y))&255
class AI:
    def __init__(s,m,row,col,iy,hist):
        s.m=bytearray(m); s.pos=(row,col); s.u=iy; s.hist=hist
        s.uid=200+(iy-0xb608)//40
        blk=bytes(m[0x6bf6:0x6fc6]); s.zones=[tuple(m[0x6fc6+5*i:0x6fcb+5*i]) for i in range(52)]
        s.near=[list(x) for x in bytes(m[0x70c9:0x7530]).split(b'\xff')][1:]
    def f(s,k,u=None): return s.m[(u or s.u)+k]
    def rec(s,i): return 0xb608+40*(i-200)
    def cell(s,p): return s.m[0xc350+80*p[0]+p[1]]
    def ter(s,t,k): return s.m[0xf3e8+10*t+k]
    def zone(s,p):
        for a,b,c,d,z in s.zones:
            if a<=p[0]<b and c<=p[1]<d: return z
        return 255
    def raiders(s):
        for i in range(4000):
            t=s.m[0xc350+i]
            if t>=200 and s.f(0x12,s.rec(t))==0: yield t,(i//80,i%80)
    def sees(s,a,b,t):
        dr,dc=b[0]-a[0],b[1]-a[1]; sr=1 if dr>=0 else -1; sc=1 if dc>=0 else -1; dr=abs(dr);dc=abs(dc)
        major,minor=max(dr,dc),min(dr,dc); e=major>>1; r,c=a
        colmaj=dc>=dr
        while 1:
            e+=minor; diag=e>=major
            if diag: e-=major; r+=sr; c+=sc
            elif colmaj: c+=sc
            else: r+=sr
            x=s.cell((r,c))
            if x==t: return True
            if x>=200: return False
            if x>=146: continue
            if s.ter(x,6)==0: return False
    def visible(s,p): return [q for t,q in s.raiders() if s.sees(p,q,t)]
    def cost(s,q):      # -> (code,cost): 5 can go, 2 too few points, others blocked
        x=s.cell(q); c=0
        if x>=200:
            u=s.rec(x)
            if s.f(0x12,u)!=1: return (3 if s.f(0x14)>=200 else 0),0
            if s.f(3)+s.f(3,u)>=21: return 4,0
            x=s.f(0x14,u)
        if x>=146:
            c=s.m[0xf1fe+16*(x-146)+10]; x=s.ground(q)
        t=s.ter(x,s.f(5)) if x<146 else s.m[0xf3e8+10*x+s.f(5)]
        if t==255: return 1,0
        c+=t
        if q[0]!=s.pos[0] and q[1]!=s.pos[1]: c+=1
        return (5 if s.f(7)>=c else 2),c
    def ground(s,q):
        # the game looks up the droid's own square here, not the one it is about to enter,
        # and keeps the previous answer when nothing lies there
        for i in range(200):
            g=s.m[0xf99c+5*i:0xf9a1+5*i]
            if g[0] and (g[1],g[2])==s.pos: s.m[0x8bad]=g[3]
        return s.m[0x8bad]
    def step(s,goal,ev,hide=False):
        L=[(dist((s.pos[0]+a,s.pos[1]+b),goal),(s.pos[0]+a,s.pos[1]+b)) for a,b in NB]
        L.sort(key=lambda x:x[0])
        for d,q in L:
            code,c=s.cost(q)
            if hide and s.cell(q)>=200: continue
            if code==2: break
            if not hide and q in s.hist[:24]: continue
            if code==5:
                s.m[s.u+7]-=c; p=s.pos
                s.m[0xc350+80*p[0]+p[1]]=s.f(0x14); s.m[s.u+0x14]=s.cell(q); s.m[0xc350+80*q[0]+q[1]]=s.uid
                s.pos=q; s.hist.append(q);
                if s.f(0x14)>=146: s.ground(q)
                ev.append(('move',q,c)); 
                if s.f(0x14)<200: s.safe=(q,s.f(7),s.f(0x14))
                return 2
        if s.f(0x14)>=200: ev.append(('undo',))
        return 1
    def weights(s):
        z=s.zone(s.pos); prof=s.f(0x11)-200; w=[0]*40; full=[0]*40
        for t,q in s.raiders():
            k=s.zone(q)
            if k==255: continue
            v=s.m[0x677b+40*prof+k]*(s.f(2,s.rec(t))>>2); w[k]=w[k]+v&255; full[k]+=v
        n=[s.nearness(z,k) for k in range(40)]
        return [a*b&255 for a,b in zip(w,n)],[a*b for a,b in zip(full,n)]
    def nearness(s,z,k):
        big,small=max(z,k),min(z,k); b=0;a=0x70c9
        while 1:
            a=a+1&65535
            if s.m[a]==255:
                b=b+1&255
                if b==big: break
        v=s.m[a+small+1&65535]; return 6 if v==255 else v
    def route(s,z,goal):
        a=0x6bf6; wp=(s.m[0x62d5],s.m[0x62d6])
        while 1:
            while s.m[a]!=0xff: a+=1
            a+=1
            if s.m[a]==z: break
        a+=1
        while 1:
            if s.m[a]==0xfe: wp=(s.m[a+1],s.m[a+2]); a+=3
            if s.m[a]==goal: return wp
            if s.m[a]==0xff: return wp
            a+=1
    def decide(s):
        """events until the next shot or the end of this droid's turn"""
        ev=[]
        V=s.visible(s.pos)
        if V: return s.fight(ev)
        w,_=s.weights(); s.w=w; best=max(w)
        if best==0: ev.append(('end',)); return ev
        g=w.index(best); ev.append(('goal',g))
        for guard in range(400):
            z=s.zone(s.pos)
            if z==g:
                R=[(dist(q,s.pos),q) for t,q in s.raiders() if s.zone(q)==g]; R.sort(key=lambda x:x[0]); wp=R[0][1]
            else: wp=s.route(z,g)
            ev.append(('way',wp))
            while 1:
                r=s.step(wp,ev)
                if r==1: ev.append(('end',)); return ev
                if s.f(0x14)<200 and s.visible(s.pos): return s.fight(ev)
                if z!=g and s.pos==wp: break
        return ev
    def fight(s,ev):
        wpn=s.f(0x13); snap=8*s.f(6)//s.m[0xf1fe+16*(wpn-146)+7]
        if s.f(7)>=snap+3: ev.append(('fire',)); return ev
        while 1:
            n=[]
            old=s.cell(s.pos); s.m[0xc350+80*s.pos[0]+s.pos[1]]=0
            for a,b in [(0,0)]+NB:
                q=(s.pos[0]+a,s.pos[1]+b)
                n.append((len(s.visible(q)) if s.ter(s.cell(q),6) else 255,q))
            s.m[0xc350+80*s.pos[0]+s.pos[1]]=old
            n.sort(key=lambda x:x[0]); 
            if n[0][1]==s.pos:
                ev.append(('fire',) if s.f(7)>=snap else ('end',)); return ev
            ev.append(('hide',n[0][1]))
            if s.step(n[0][1],ev,True)==1: ev.append(('end',)); return ev
            if not s.visible(s.pos): ev.append(('end',)); return ev

if __name__=='__main__':
    turns=int(sys.argv[3]) if len(sys.argv)>3 else 6; random.seed(int(sys.argv[4]) if len(sys.argv)>4 else 1)
    s=start(sys.argv[1],sys.argv[2]); ok=bad=0; cur=None; log=[]; seen={}
    def close(last):
        global cur,ok,bad
        if cur is None: return
        ai,plan=cur; cur=None
        for e in plan: seen[e[0]]=seen.get(e[0],0)+1
        if [e for e in plan if e[0] in('move','fire','end')]==log+[last]: ok+=1
        else: bad+=1; print('differs: unit',ai.uid,'model',plan,'game',log+[last])
    def enter(s):
        global cur
        close(('fire',)); log.clear(); m=s.mem(); h=[]; a=0x649B
        while a<s.word(0x64D1) and m[a]!=255: h.append((m[a],m[a+1])); a+=2
        ai=AI(m,m[0x8BDC],m[0x8BDD],s.word(0x93AA),h); cur=(ai,ai.decide())
    s.on(0x64D3,enter); s.on(0x673C,lambda s:log.append(('move',(s.peek(0x679F),s.peek(0x67A0)),s.peek(0x8BE0)))); s.on(0x6479,lambda s:close(('end',)))
    for t in range(turns):
        m=s.mem(); free=[(r,c) for r in range(4,46) for c in range(11,76) if m[0xC350+80*r+c] in(0,124)]
        for u in where(s):                       # scatter the Raiders, to give the droids something to do
            if u<220 and random.random()<.7: q=random.choice(free); free.remove(q); put(s,u,q)
        s.at(s.frame+1,'0',8); s.frames(25); idle(s)
        print(f'turn {t+1}: {ok} decisions as predicted, {bad} different',seen)
