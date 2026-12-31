"""Drive the Spectrum core from Python.  s=Spec('game.z80'); s.frames(100); s.png('x.png')
Keys: s.at(frame,'q',length) schedules a key; 'enter','space','caps','sym', or joystick 'J:rldu f'."""
import ctypes as ct,os,sys,collections,re
from snap import load
from z80dis import dis
import png
HERE=os.path.dirname(os.path.abspath(__file__))
N='af bc de hl af_ bc_ de_ hl_ ix iy sp pc i r iff im halt'.split()
class W(ct.Structure): _fields_=[('t',ct.c_longlong),('frame',ct.c_int),('pc',ct.c_ushort),('a',ct.c_ushort),('v',ct.c_ubyte),('old',ct.c_ubyte),('bank',ct.c_ubyte),('pad',ct.c_ubyte)]
ROW=['^zxcv','asdfg','qwert','12345','09876','poiuy','\nlkjh',' ~mnb']; NAMES={'enter':'\n','space':' ','caps':'^','sym':'~'}
_n=0
class Spec:
    def __init__(s,path,contend=False,rom=None):
        global _n; import shutil,tempfile
        if not os.path.exists(HERE+'/libspec.so') or os.path.getmtime(HERE+'/libspec.so')<os.path.getmtime(HERE+'/spec.c'):
            tmp=f'{HERE}/libspec.{os.getpid()}.so'      # build aside, then swap in: safe when several scripts start at once
            assert os.system(f'cc -O2 -w -shared -fPIC -o "{tmp}" "{HERE}/spec.c"')==0; os.replace(tmp,HERE+'/libspec.so')
        # a private copy of the library per instance keeps machines independent
        f=tempfile.mktemp('.so'); shutil.copy(HERE+'/libspec.so',f); s.l=l=ct.CDLL(f); os.unlink(f)
        l.now.restype=ct.c_longlong; l.run.argtypes=[ct.c_longlong,ct.c_int]
        g=lambda t,n:t.in_dll(l,n)
        s.ram=g((ct.c_ubyte*16384)*8,'ram'); s.rom=g(ct.c_ubyte*16384,'romimg'); s.keys=g(ct.c_ubyte*8,'keys'); s.joy=g(ct.c_ubyte,'joy')
        s.prof=g(ct.c_uint*65536,'prof'); s.proft=g(ct.c_ulonglong*65536,'proft'); s.bp=g(ct.c_ubyte*65536,'bp'); s.wmap=g(ct.c_ubyte*65536,'wmap')
        s.wl=g(W*(1<<21),'wlog'); s.nw=g(ct.c_int,'nw_'); s.ol=g(W*(1<<18),'olog'); s.no=g(ct.c_int,'no_'); s.logout=g(ct.c_int,'logout')
        s.hist=g(ct.c_ushort*256,'hist'); s.hi=g(ct.c_ubyte,'hi_'); s.frame_=g(ct.c_int,'frames'); s.haltT=g(ct.c_longlong,'haltT'); g(ct.c_int,'contend').value=contend
        R,P,h,p7=load(path); is128=bool(h and not h[2]); l.init(is128)
        for k,v in P.items(): ct.memmove(s.ram[k],bytes(v).ljust(16384,b'\0'),16384)
        if is128: l.setpage(p7 or 0)
        ct.memset(s.rom,255,16384); s.rom[0]=0xF3; s.rom[1]=0xAF   # some games build jumps out of these two
        s.real=bool(rom)
        if rom: ct.memmove(s.rom,open(rom,'rb').read(16384),16384)      # your own copy of the 48K ROM: nothing is skipped then
        R['halt']=0; s.regs(**{k:R[k] for k in N}); s.ev=[]; s.hook={}; s.calls=collections.Counter()
    def regs(s,**k):
        a=(ct.c_int*17)(); s.l.getregs(a); d=dict(zip(N,a))
        if k: d.update(k); s.l.setregs((ct.c_int*17)(*[d[n] for n in N]))
        return d
    def peek(s,a): return s.l.peek(a&65535)
    def word(s,a): return s.peek(a)|s.peek(a+1)<<8
    def poke(s,a,*v):
        for i,x in enumerate(v): s.l.poke(a+i,x)
    def mem(s): return (bytes(s.rom) if s.real else bytes(16384))+bytes(s.l.peek(a) for a in range(0x4000,0x10000))
    def bank(s,n): return bytes(s.ram[n])
    @property
    def frame(s): return s.frame_.value
    def ret(s):
        r=s.regs(); s.regs(pc=s.word(r['sp']),sp=r['sp']+2&65535)
    def at(s,f,k,n=4): s.ev.append((f,f+n,k))
    def _keys(s):
        for i in range(8): s.keys[i]=0
        s.joy.value=0; f=s.frame
        for a,b,k in s.ev:
            if a<=f<b:
                if k[:2]=='J:': s.joy.value|=sum({'r':1,'l':2,'d':4,'u':8,'f':16}.get(c,0) for c in k[2:]); continue
                c=NAMES.get(k,k)
                for r in range(8):
                    if c in ROW[r]: s.keys[r]|=1<<ROW[r].index(c)
    def on(s,a,fn): s.hook[a]=fn; s.bp[a]=1
    def off(s,a): s.hook.pop(a,None); s.bp[a]=0
    def frames(s,n,each=None):
        """run n TV frames. hooks fire at their address; ROM calls are counted and returned from."""
        end=s.frame+n; s._keys()
        while s.frame<end:
            c=s.l.run(1<<40,1)
            if c==3:
                s._keys()
                if each: each(s)
            elif c==1:
                if s.hook[s.regs()['pc']](s)=='stop': return
            elif c==2:
                r=s.regs(); s.calls[r['pc'],s.word(r['sp'])]+=1
                if r['pc']==0x38: s.regs(iff=1); s.l.addT(900)   # the ROM's own interrupt routine takes about this long
                if r['pc']==0x22B0: s.pixel_add(r)
                s.ret()
    def pixel_add(s,r):
        """stand-in for the ROM's 'which screen byte holds pixel C,A' service"""
        y=r['af']>>8; x=r['bc']&255
        s.regs(hl=0x4000|(y&0xC0)<<5|(y&7)<<8|(y&0x38)<<2|x>>3, af=(x&7)<<8|(0x40 if x&7==0 else 0), bc=y<<8|x)
    def watch(s,a,b,on=1):
        for i in range(a,b): s.wmap[i]=on
    def writes(s): w=s.wl[:s.nw.value]; s.nw.value=0; return w
    def png(s,f,scale=1,bank=None):
        m=bytes(16384)+(s.bank(bank) if bank is not None else bytes(s.ram[5])); png.write(f,256,192,png.screen(m),scale)
    def trail(s,n=40): i=s.hi.value; return [s.hist[(i-n+k)&255] for k in range(n)]
    def dis(s,a,b):
        m=s.mem(); o=[]
        while a<b: t,n=dis(m,a); o.append('%04X  %-10s %s'%(a,m[a:a+n].hex(),t)); a+=n
        return '\n'.join(o)
    def top(s,n=30,bucket=1):
        c=collections.Counter()
        for i in range(65536):
            if s.proft[i]: c[i//bucket*bucket]+=s.proft[i]
        t=sum(c.values()); return [(f'{a:04X}',round(100*v/t,1)) for a,v in c.most_common(n)]
