"""Play games in which the player only waits, and list who dies. Finds games that freeze. The dice also read the screen, so results depend on every detail of the setup.
python3 idle.py game.z80 [games] [turns]"""
import os,random,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../tools'))
from spec import Spec
def play(path,seed,turns,line='WAIT\r'):
    s=Spec(path); r=random.Random(1); st={'turn':0,'q':'','dead':[]}
    for i in range(2,16384): s.rom[i]=r.randrange(256)        # the dice read the ROM; random bytes stand in for it
    def key(s):                                               # the game waits for a key
        if not st['q']:
            st['turn']+=1
            if st['turn']>turns: return 'stop'
            st['q']=line
        s.regs(af=ord(st['q'][0])<<8); st['q']=st['q'][1:]; s.ret()
    s.on(0x7249,key); s.on(0x6c6d,lambda s:s.regs(pc=0x6c76)); s.on(0x6c7c,lambda s:s.regs(af=0))     # title screen, no pictures
    s.on(0x6ca9,lambda s:s.regs(af=seed<<8)); s.on(0x86df,lambda s:s.regs(pc=0x86f0))                   # start of the dice, no pauses
    s.on(0x876b,lambda s:s.ret())                                                                          # no scrolling
    s.on(0x977f,lambda s:st['dead'].append((st['turn'],s.peek(0xb6ea),s.regs()['af']>>8)))
    s.on(0x90df,lambda s:'stop'); last=0
    while st['turn']<=turns:
        s.frames(3000)
        if st['turn']==last: return st,s,True
        last=st['turn']
    return st,s,False
if __name__=='__main__':
    path=sys.argv[1]; games=int(sys.argv[2]) if len(sys.argv)>2 else 16; turns=int(sys.argv[3]) if len(sys.argv)>3 else 200; frozen=died=0
    for g in range(games):
        st,s,f=play(path,g,turns); died+=bool(st['dead']); frozen+=f; who=s.peek(0xb6ea)
        print(f'game {g:3}:',', '.join(f'turn {t} {a:02X} kills {v:02X}' for t,a,v in st['dead']) or 'nobody died',f'  FROZEN in turn {st["turn"]}, character {who:02X}' if f else '')
    print(f'{games} games of {turns} turns: somebody died in {died}, {frozen} froze')
