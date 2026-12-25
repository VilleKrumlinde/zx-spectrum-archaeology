"""Load .z80 v1/v2/v3: returns regs, {page: bytes16K}, hw mode, port 7ffd"""
import sys,json,struct
def rle(b,n=None):
    o=bytearray();p=0
    while p<len(b) and (n is None or len(o)<n):
        if b[p]==0xED and p+1<len(b) and b[p+1]==0xED: o+=bytes([b[p+3]])*b[p+2];p+=4
        else:o.append(b[p]);p+=1
    return bytes(o)
def load(path):
    d=open(path,'rb').read()
    a,f,bc,hl,pc,sp,i,r,fl=struct.unpack('<BBHHHHBBB',d[:13]); fl=1 if fl==255 else fl
    de,bc_,de_,hl_=struct.unpack('<HHHH',d[13:21]);iy,ix=struct.unpack('<HH',d[23:27])
    R=dict(af=a<<8|f,bc=bc,de=de,hl=hl,af_=d[21]<<8|d[22],bc_=bc_,de_=de_,hl_=hl_,ix=ix,iy=iy,sp=sp,pc=pc,i=i,r=(r&127)|((fl&1)<<7),iff=d[27],im=d[29]&3,border=fl>>1&7)
    if pc: 
        m=rle(d[30:],49152) if fl&32 else d[30:30+49152]
        return R,{5:m[:16384],2:m[16384:32768],0:m[32768:]},None,None
    n=struct.unpack('<H',d[30:32])[0];R['pc']=struct.unpack('<H',d[32:34])[0];hw=d[34];p7=d[35];p=32+n;P={}
    while p<len(d):
        l,pg=struct.unpack('<HB',d[p:p+3]);p+=3
        P[pg]=d[p:p+16384] if l==0xffff else rle(d[p:p+l],16384); p+=16384 if l==0xffff else l
    ver=2 if n==23 else 3; is48=hw in((0,1) if ver==2 else (0,1,3))
    if is48: P={{8:5,4:2,5:0}.get(k,k):v for k,v in P.items()}
    else: P={k-3:v for k,v in P.items()}
    return R,P,(ver,hw,is48),p7
if __name__=='__main__':
    R,P,h,p7=load(sys.argv[1]);print({k:hex(v) for k,v in R.items()});print('hw',h,'7ffd',p7,{k:(len(v),sum(1 for x in v if x)) for k,v in P.items()})
    top=P[(p7 or 0)&7] if h and not h[2] else P[0]
    m=bytes(16384)+P[5]+P[2]+top;open(sys.argv[2],'wb').write(m);json.dump(R,open(sys.argv[2]+'.json','w'))
    if h and not h[2]:
        for k,v in P.items(): open(sys.argv[2]+f'.p{k}','wb').write(v)
