#!/usr/bin/env python3
"""Turbo Esprit: decode the city in play, from the memory of a running game.
usage: city.py SNAPSHOT.z80 ROM [city 1-4]
Prints the streets, the crossings with traffic lights, and checks the houses against the game's own routine."""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../tools'))
from spec import Spec

def start(snap,rom,city='1'):
    s=Spec(snap,rom=rom)
    for frame,key in((152,'space'),(352,'space'),(552,city),(852,'8')): s.at(frame,key,8)
    s.frames(1250); until(s,0x7300); return s
def until(s,a):
    s.on(a,lambda s:'stop'); s.frames(200); s.off(a); assert s.regs()['pc']==a
def call(s,a,**r):
    """run one routine of the game and come back"""
    old=s.regs(); s.poke(0x5FF0,0xF0,0x5F); s.regs(pc=a,sp=0x5FF0,iff=0,**r)
    until(s,0x5FF0); s.regs(**old)

def blocked(m,x,y):
    """is there NO street to the north, east, south, west?"""
    def g(x,y):
        if not 0<=y<32: return 0x10 if m[0x93C2]==x else 0xFF
        if not 0<=x<32: return 1 if m[0x93C3]==y else 0xFF
        return m[0x9282+(y>>2)*32+x]>>(y&3)
    a,b,c=g(x,y),g(x-1,y),g(x,y-1); return [a&1,a>>4&1,c&1,b>>4&1]
def kind(m,x,y):
    """kind of crossing, from the two road widths and the streets that leave it; 1 = traffic lights"""
    b=blocked(m,x,y); e=b[1]|b[0]<<1|b[3]<<2|b[2]<<3
    i=((m[0x9382+x]&3)*4+(m[0x93A2+y]&3))*16+e; v=m[0x9854+(i>>1)]; return v>>4 if i&1 else v&15
def mix(x,y):
    c=1
    for _ in range((x&7)+1): c=x&1; x=(x>>1|x<<7)&255
    e=x+0xAA+c; c=0
    for _ in range((y&7)+1): c=y>>7; y=(y<<1|y>>7)&255
    return e&255,(y+0xA5+c)&255
def houses(x,y):
    """two rows of six house heights, 1 to 4"""
    o=[]
    for _ in range(2): x,y=mix(x,y); o.append([((y<<8|x)>>2*i&3)+1 for i in range(6)])
    return o

if __name__=='__main__':
    if len(sys.argv)<3: sys.exit(__doc__)
    s=start(sys.argv[1],sys.argv[2],sys.argv[3] if len(sys.argv)>3 else '1'); m=s.mem()
    for y in range(31,-1,-1):
        a=b=''
        for x in range(32):
            n,e,so,w=blocked(m,x,y); a+=' ' if n else '|'; a+=' '
            b+=' ' if n+e+so+w==4 else '*' if kind(m,x,y)==1 else '+'; b+=' ' if e else '-'
        print(a.rstrip()); print(b.rstrip())
    real=[(x,y) for x in range(32) for y in range(32) if 0 in blocked(m,x,y)]
    print(len(real),'crossings,',sum(kind(m,x,y)==1 for x,y in real),'with traffic lights (*)')
    good=bad=0; w=lambda q:m[q]|m[q+1]<<8
    for d in range(4):
        t=0x9816+16*d; step=m[t]-256 if m[t]>127 else m[t]
        for x in range(0,32,3):
            for y in range(0,32,3):
                s.poke(0x7504,x,y); s.poke(0x75F0,d); s.poke(0x75FC,0); call(s,0x958B)
                for p in(t+2,t+8):
                    for row,a in zip(houses(x+m[p]&255,y+m[p+1]&255),(w(p+2),w(p+4))):
                        if [s.peek(a+i*step)&31 for i in range(6)]==row: good+=1
                        else: bad+=1
    print('rows of houses like the game:',good,' different:',bad)
