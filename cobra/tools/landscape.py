"""Decode Cobra's three landscapes, check the rules the drawing depends on, and compare the result with the real screen.
python3 landscape.py Cobra.z80"""
import sys
from common import begin
from spec import Spec
def rules(path):
    b=bytearray(Spec(path).mem()); b[0x63de:0x67de]=b[0xee80:0xf280]      # the game makes this copy itself
    for lev,a in enumerate((0x8000,0x6bde,0x63de)):
        m=b[a:a+2048]; seen={}
        for r in range(8):
            for c0 in range(128):
                n=0; last=None
                for k in range(14):
                    x=m[r*256+(2*(c0+k)&255)]
                    if x and x>>2!=last: n+=1; last=x>>2
                seen[n]=seen.get(n,0)+1
        t=b[0x8d0c+6*lev]|b[0x8d0d+6*lev]<<8
        blank=sum(all((b[t+96*k+6*y+5]&63)==63 for y in range(16)) for k in range(1,9))
        print(f'round {lev+1}: textures needed per 14-cell row {seen}; right pieces ending in 6 empty pixels: {blank} of 8; solid cells {sum(v>>7 for v in m[1::2])} of 1024')
def compare(path,lev):
    s=begin(path,lev,2); s.frames(30); n=[0]*4
    def at(s):
        m=s.mem(); sub=m[0x89fe]; pal=m[0x8c00:0x8c08]; r=m[0x9aba] if sub else m[0x8bfd]-2&255; c0=2+(sub>3)
        for y in range(128):
            row=[]
            for k in range(14):
                x=m[0x8000+(y>>4)*256+(r-2*k&255)]
                if x&3==0: row=[m[0x8bfe]]*2+row
                else: a=0xf000+0x180*(x>>2)+0x60*(sub&3)+6*(y&15)+2*((x&3)-1); row=list(m[a:a+2])+row
            o=0x4000|(y&0xc0)<<5|(y&7)<<8|(y&0x38)<<2; n[0]+=28; n[1]+=sum(p!=q for p,q in zip(row,m[o+c0:]))
        for y in range(16):
            for c in range(max(3,c0),min(30,c0+28)):
                v=m[0x8000+(y>>1)*256+(r-26+(c-c0>>1)*2&255|1)]; n[2]+=1; n[3]+=pal[(v>>3 if y&1 else v)&7]!=m[0x5800+y*32+c]
    s.on(0x8e48,at); s.frames(300)
    print(f'round {lev+1}: {n[1]} of {n[0]} picture bytes and {n[3]} of {n[2]} colours differ from the decoded map')
if __name__=='__main__':
    rules(sys.argv[1])
    for l in range(3): compare(sys.argv[1],l)
