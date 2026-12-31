"""Start a game of Chaos in which the computer plays every wizard. Shared by mind.py and sight.py."""
import os,sys,random
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../tools'))
import spec
BOARD=0xE01F; W=16                          # 10 rows of 15 cells, stored 16 wide
def play(snapshot,rom,seed,players=4,level=4):
    """yields nothing: returns a machine at the start of a game; the length of the key presses is the only luck"""
    s=spec.Spec(snapshot,rom=rom); r=random.Random(seed); s.frames(110)
    def key(k,n=100): s.at(s.frame+1,k,6+r.randrange(8)); s.frames(n+r.randrange(20))
    key(str(players)); key(str(level))
    for i in range(players): key('abcdefgh'[i]); key('enter'); key('y'); key(str(i+1)); key(str(i+1),60)
    return s
def finish(s,limit=100000):
    end=[]
    for a in (0x8F04,0x8E9C): s.on(a,lambda s:end.append(1) or 'stop')      # a winner, or a draw
    while not end and s.frame<limit: s.frames(500)
