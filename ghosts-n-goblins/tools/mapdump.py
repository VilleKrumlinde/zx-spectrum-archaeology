#!/usr/bin/env python3
"""Decode the level maps. usage: mapdump.py mem.bin [-v]
A row is a stream of 4-byte commands [width in cells, opcode, arg, attribute]; the opcode is
literally the low byte of an entry in a table of JP instructions ($A000/$A100). The four bytes
before a row are pointers to the rows above and below it."""
import sys,collections
OPS={0x00:'empty+attr',0x03:'empty',0x06:'platform',0x09:'END',0x0C:'stamp',0x0F:'fill/diag',0x12:'fill',0x15:'trigger'}
def rows(m):
    w=lambda a:m[a]|m[a+1]<<8; found=set(); todo=[]
    for lv in range(3):
        p=w(0xF000+lv*2)
        # 12 visible rows; further rows are reached through the links
        for i in range(12): todo.append((lv,w(p+2*i)))
    lvl={}
    while todo:
        lv,r=todo.pop()
        if r in lvl or not 0xF028<=r<0xFFB8: continue
        lvl[r]=lv; todo+=[(lv,w(r-4)),(lv,w(r-2))]
    return lvl
def cmds(m,r,starts):
    nxt=min([s for s in starts if s>r]+[0xFFB8+4])-4; return [tuple(m[a:a+4]) for a in range(r,nxt-3,4)]
if __name__=='__main__':
    m=open(sys.argv[1],'rb').read(); w=lambda a:m[a]|m[a+1]<<8; lvl=rows(m); gc=gb=gcell=0; go=collections.Counter()
    for lv in range(3):
        rs=sorted(r for r in lvl if lvl[r]==lv); W=0; b=0; ops=collections.Counter(); print('map %d: %d rows'%(lv,len(rs)))
        for r in rs:
            c=cmds(m,r,lvl); x=sum(k[0] for k in c if not(k[0]>=0xDC)); W=max(W,x); b+=4*len(c)+4
            for k in c: ops[OPS.get(k[1],hex(k[1]))]+=1
            print('  %04X up %04X down %04X  %3d cmds %4d cells'%(r,w(r-4),w(r-2),len(c),x),' '.join('%d:%s:%02X:%02X'%(k[0],OPS.get(k[1],hex(k[1])),k[2],k[3]) for k in c) if '-v' in sys.argv else '')
        print('  %d bytes, up to %d cells wide = %.1f screens, %s'%(b,W,W/30,dict(ops))); go+=ops; gb+=b; gcell+=W*len(rs)
    print('total %d bytes, %d commands; bounding cells (8x16 px) %d'%(gb,sum(go.values()),gcell))
