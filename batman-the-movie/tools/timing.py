"""Speed of each level, music steps, torn pictures, the tile cache and the swap of the programs.
python3 timing.py Batman.z80"""
import sys
from common import play,FRAME,UPDATE
COPY={1:(0xDD00,0xDEC8),2:(0xCDC0,0xCF16),4:(0xCDC0,0xCF16),5:(0xE280,0xE3C6)}      # code that copies the buffer to the screen
def measure(path,lev,keys,delay=0):
    s=play(path,lev); f=s.frame
    for i in range(40): s.at(f+15*i,keys[i%len(keys)],12)
    T=[]; music=[0]; s.on(UPDATE,lambda s:T.append(s.l.now())); s.on(0x60DE,lambda s:music.__setitem__(0,music[0]+1))
    if delay: s.on(0xDD8A,lambda s:s.l.addT(delay))
    s.watch(0x4000,0x5800); s.writes(); up=[]; a,b=COPY.get(lev,(0,0))
    for i in range(400):
        s.frames(1)
        for w in s.writes():
            if a<=w.pc<b:
                o=w.a-0x4000; y=(o>>8&7)|(o>>5&7)<<3|(o>>11&3)<<6; x=o&31
                if y==8 and x==15: up.append({})
                if up: up[-1][y,x>15]=w.frame*FRAME+w.t
    torn=0
    for g in range(f+6,f+390):          # which update does the beam meet on each line?
        torn+=len({max((j for j,u in enumerate(up) if u.get((y,h),1e18)<g*FRAME+14361+228*y+64*h),default=-1) for y in range(8,136) for h in (0,1)})>1
    d=[q-p for p,q in zip(T,T[1:])]
    print(f'level {lev}'+(f', copying delayed by {delay} cycles' if delay else '')+f': one update every {sum(d)/len(d)/FRAME:.2f} TV pictures, {music[0]} music steps in 400 pictures'+(f', torn {torn} of 384' if up else ''))
def cache(path):
    s=play(path,2); s.at(s.frame,'q',3000); n=dict(hit=0,miss=0); t=[0]; c=[]; most=[0]
    s.on(0xCBC3,lambda s:n.__setitem__('hit',n['hit']+1))
    def miss(s): n['miss']+=1; t[0]=s.l.now()
    def made(s):
        if t[0]: c.append(s.l.now()-t[0]); t[0]=0
    s.on(0xCBD6,miss); s.on(0xCBCD,made); s.on(UPDATE,lambda s:most.__setitem__(0,max(most[0],sum(0<s.peek(0x8540+i)<255 for i in range(32)))))
    s.frames(2000); print('tile cache:',n,'cycles to make one pair',set(c),'most places in use',most[0],'of 32')
def swap(path):
    s=play(path,1); t=[]; s.on(0x620B,lambda s:t.append(s.l.now())); s.on(0x626D,lambda s:t.append(s.l.now()))
    s.regs(pc=0x61A3,iff=0); s.frames(150); print(f'swapping 35955 bytes takes {t[1]-t[0]} cycles, {(t[1]-t[0])/3546900:.2f} seconds')
if __name__=='__main__':
    p=sys.argv[1]
    for l,k in ((1,'llkq'),(2,'qqqq'),(3,'llkl'),(4,'qakl'),(5,'llkq')): measure(p,l,k)
    measure(p,1,'llkq',45000); cache(p); swap(p)
