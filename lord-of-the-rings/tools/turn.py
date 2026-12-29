"""Measure turns of Lord of the Rings: Game One: total time, share of each part of the program, and of each character.
python3 turn.py game.z80 [command ...]      (needs no ROM: the few ROM services are replaced here)"""
import collections,os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../tools'))
from spec import Spec
PARTS=[(0xCA7E,0xCC4A,'giving out memory'),(0xCCCC,0xD12B,'letters and scrolling'),(0xD12B,0xD3B0,'picture'),(0xD7BF,0xE200,'helpers'),(0xE200,0xE584,'dictionary'),(0xE584,0xE8B4,'comparing and printing texts'),(0xE8B4,0xE93F,'places'),(0xE93F,0xEE01,'parser'),(0xEE01,0xF10A,'things'),(0xF10A,0xFB06,'the language')]
class Game:
    def __init__(g,path,start=0xC500):
        g.s=s=Spec(path); s.regs(pc=start); g.keys=[]; g.wait=False
        for c in range(32,128):                                     # simple blocks instead of letters
            for r in range(1,7): s.rom[0x3D00+8*(c-32)+r]=0x78
        s.rom[0x1E]=0                                               # ends the search in an empty list
        s.on(0x38,lambda s:s.poke(0x5C78,s.peek(0x5C78)+1&255)); s.on(0x3B5,lambda s:s.ret()); s.on(0x24BA,g.line); s.on(0xCC7E,g.key)
        g.run()
    def line(g,s):
        """draws from the last point: BC = height, width; DE = directions"""
        r=s.regs(); h,w,dy,dx=r['bc']>>8,r['bc']&255,r['de']>>8,r['de']&255; x,y=s.peek(0x5C7D),s.peek(0x5C7E); n,k=max(h,w),min(h,w); e=n//2
        for _ in range(n):
            e+=k; both=e>=n; e-=n*both
            if both or w>=h: x=x+dx&255
            if both or w<h: y=y+dy&255
            q=175-y&255; a=0x4000|(q&0xC0)<<5|(q&7)<<8|(q&0x38)<<2|x>>3; s.poke(a,s.peek(a)|128>>(x&7))
        s.poke(0x5C7D,x,y); s.ret()
    def key(g,s):
        p=s.regs()['sp']
        if s.word(p)==0xCC77 and s.word(p+2)==0xCC4D and s.word(p+4)==0xCD8B: s.regs(af=0xA080); s.ret()      # "more"
        elif g.keys: s.regs(af=(g.keys.pop(0)|128)<<8|0x80); s.ret()
        else: g.wait=True; return 'stop'
    def run(g,limit=4000):
        g.wait=False; f=g.s.frame
        while not g.wait and g.s.frame-f<limit: g.s.frames(50)
    def type(g,line): g.keys+=[*line.upper().encode(),13]; g.run()
def measure(g,line):
    s=g.s; who=collections.Counter(); st=[None,0,0]
    for i in range(65536): s.prof[i]=s.proft[i]=0
    def instruction(s):
        t=s.l.now()
        if st[0] is not None: who[st[0]]+=t-st[1]
        st[0],st[1]=s.peek(0xDB91),t; st[2]+=1
    s.on(0xF7F0,instruction); g.type(line); s.off(0xF7F0); T=sum(s.proft)
    print('%s: %.1f s, %d instructions of the language'%(line,T/3.5e6,st[2]))
    print('  '+', '.join('%s %.1f%%'%(n,100*sum(s.proft[a:b])/T) for a,b,n in PARTS))
    print('  by character: '+', '.join('%d: %.0f%%'%(k,100*v/T) for k,v in who.most_common(7)))
if __name__=='__main__':
    g=Game(sys.argv[1]); g.type('FRODO')
    for c in sys.argv[2:] or ['LOOK','OPEN DOOR','EAST','WAIT']: measure(g,c)
