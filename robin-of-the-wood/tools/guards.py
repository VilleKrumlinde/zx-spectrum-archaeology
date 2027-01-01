"""Predict every step of the guards with an own copy of their rule and compare with the game.
Robin wanders with random stick movements. usage: python3 guards.py snapshot.z80 48.rom [TV pictures]"""
import os,sys,random,collections
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../tools'))
from spec import Spec
s=Spec(sys.argv[1],rom=sys.argv[2]); N=int(sys.argv[3]) if len(sys.argv)>3 else 15000
s.frames(200); s.at(s.frame,'0',60); s.on(0xC446,lambda s:'stop'); s.frames(2000); s.off(0xC446)
s.poke(0xD737,0x64,0xD6)                          # read the Kempston joystick
get=lambda a,n:[s.peek(a+i) for i in range(n)]
B={}; stat=collections.Counter(); rnd=random.Random(1)
def before(s):
    s.poke(0xC434,15)                             # Robin stays healthy
    k=(s.peek(0xAF32)-1) or 4; a=s.word(0xCA11)+3*(k-1)
    B.update(a=a,g=get(a,3),room=s.peek(0xCA0D)&15,x=s.peek(0xD147),rows=get(0xE36D,96),die=None)
def die(s): B['die']=s.regs()['af']>>8
def after(s):
    if not B: return
    room,x,f=B['g']; d=(room-B['room']+1)&15
    if d<3 and not f&16:                          # alive, and on this screen or next door
        i=28*d+(x>>2); wall=any(B['rows'][i:i+3+(x&3>0)]); old=(f&128)>>1
        if wall: f=f&63|old|(f^128)&128; stat['turned at a wall']+=1
        elif B['die']==0: f=f&63|old|(128 if 28+(B['x']>>2)>=i else 0); stat['looked']+=1
        stat['moves']+=1
        if f&128:
            x+=1
            if x>=112: x-=112; room=room+1&15
        else:
            x-=1
            if x<0 or x>127: x=x+112&255; room=room-1&15
    stat['same' if get(B['a'],3)==[room,x,f] else 'different']+=1
s.on(0xAF31,before); s.on(0xAFC4,die); s.on(0xAFF6,after)
end=s.frame+N
while s.frame<end: n=rnd.randrange(20,120); s.at(s.frame,'J:'+rnd.choice('rrrllud'),n); s.frames(n)
print(dict(stat))
