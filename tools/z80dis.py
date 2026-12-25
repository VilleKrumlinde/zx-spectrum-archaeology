#!/usr/bin/env python3
"""Small Z80 disassembler. usage: z80dis.py mem.bin START END"""
import sys
R=['B','C','D','E','H','L','(HL)','A']; RP=['BC','DE','HL','SP']; RP2=['BC','DE','HL','AF']
CC=['NZ','Z','NC','C','PO','PE','P','M']; ALU=['ADD A,','ADC A,','SUB ','SBC A,','AND ','XOR ','OR ','CP ']
ROT=['RLC','RRC','RL','RR','SLA','SRA','SLL','SRL']
def dis(m,pc):
    s=pc; ix=None
    def b():
        nonlocal pc; v=m[pc&65535]; pc+=1; return v
    def w(): l=b(); return l|b()<<8
    def rel(): d=b(); d-=256*(d>127); return '$%04X'%((pc+d)&65535)
    op=b()
    while op in(0xDD,0xFD): ix='IX' if op==0xDD else 'IY'; op=b()
    disp=''
    def hl(): return ix or 'HL'
    def idx():
        d=b(); d-=256*(d>127); return '(%s%s$%02X)'%(ix,'-' if d<0 else '+',abs(d))
    def r(n,mem=False):
        if n==6: return idx() if ix else '(HL)'
        if ix and not mem and n in(4,5): return ix+'HL'[n-4]
        return R[n]
    def rp(n): return hl() if n==2 else RP[n]
    x,y,z=op>>6,op>>3&7,op&7
    if op==0xCB:
        if ix: t=idx()
        op=b(); x,y,z=op>>6,op>>3&7,op&7
        o=t+('' if z==6 else ','+R[z]) if ix else R[z]
        t='%s %s'%(ROT[y],o) if x==0 else '%s %d,%s'%(['','BIT','RES','SET'][x],y,o)
    elif op==0xED:
        op=b(); x,y,z=op>>6,op>>3&7,op&7; t='DB $ED,$%02X'%op
        if x==1:
            if z==0: t='IN %s,(C)'%R[y]
            elif z==1: t='OUT (C),%s'%R[y]
            elif z==2: t='%s HL,%s'%('ADC' if y&1 else 'SBC',RP[y>>1])
            elif z==3: n=w(); t='LD %s,($%04X)'%(RP[y>>1],n) if y&1 else 'LD ($%04X),%s'%(n,RP[y>>1])
            elif z==4: t='NEG'
            elif z==5: t='RETI' if y==1 else 'RETN'
            elif z==6: t='IM %s'%'00120012'[y]
            else: t=['LD I,A','LD R,A','LD A,I','LD A,R','RRD','RLD','NOP','NOP'][y]
        elif x==2 and z<4 and y>3: t=[['LDI','CPI','INI','OUTI'],['LDD','CPD','IND','OUTD'],['LDIR','CPIR','INIR','OTIR'],['LDDR','CPDR','INDR','OTDR']][y-4][z]
    elif x==0:
        if z==0: t='NOP' if y==0 else "EX AF,AF'" if y==1 else ('DJNZ ' if y==2 else 'JR ' if y==3 else 'JR %s,'%CC[y-4])+rel()
        elif z==1: t='ADD %s,%s'%(hl(),rp(y>>1)) if y&1 else 'LD %s,$%04X'%(rp(y>>1),w())
        elif z==2:
            t=['LD (BC),A','LD A,(BC)','LD (DE),A','LD A,(DE)'][y] if y<4 else None
            if y>3: n='($%04X)'%w(); t=['LD %s,%s'%(n,hl()),'LD %s,%s'%(hl(),n),'LD %s,A'%n,'LD A,%s'%n][y-4]
        elif z==3: t=('DEC ' if y&1 else 'INC ')+rp(y>>1)
        elif z==4: t='INC '+r(y)
        elif z==5: t='DEC '+r(y)
        elif z==6: o=r(y); t='LD %s,$%02X'%(o,b())
        else: t=['RLCA','RRCA','RLA','RRA','DAA','CPL','SCF','CCF'][y]
    elif x==1:
        if op==0x76: t='HALT'
        else: mm=6 in(y,z); d=r(y,mm); t='LD %s,%s'%(d,r(z,mm))
    elif x==2: t=ALU[y]+r(z)
    else:
        if z==0: t='RET '+CC[y]
        elif z==1: t=['RET','EXX','JP (%s)'%hl(),'LD SP,%s'%hl()][y>>1] if y&1 else 'POP '+(hl() if y>>1==2 else RP2[y>>1])
        elif z==2: t='JP %s,$%04X'%(CC[y],w())
        elif z==3:
            if y==0: t='JP $%04X'%w()
            elif y==2: t='OUT ($%02X),A'%b()
            elif y==3: t='IN A,($%02X)'%b()
            else: t=['','','','','EX (SP),%s'%hl(),'EX DE,HL','DI','EI'][y]
        elif z==4: t='CALL %s,$%04X'%(CC[y],w())
        elif z==5: t='CALL $%04X'%w() if y&1 else 'PUSH '+(hl() if y>>1==2 else RP2[y>>1])
        elif z==6: t=ALU[y]+'$%02X'%b()
        else: t='RST $%02X'%(y*8)
    return t,pc-s
def listing(m,a,e):
    while a<e:
        t,n=dis(m,a); print('%04X  %-12s %s'%(a,bytes(m[a:a+n]).hex(),t)); a+=n
if __name__=='__main__':
    m=open(sys.argv[1],'rb').read(); listing(m,int(sys.argv[2],16),int(sys.argv[3],16))
