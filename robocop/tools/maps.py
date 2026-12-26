"""Decode the stage maps and enemy lists of RoboCop (128K) from a snapshot.
usage: python3 maps.py snapshot.z80 [stage 0-8]     stage 3 (the photo search) has no map"""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../tools'))
from snap import load
HEAD={0:0x750D,1:0x7483,2:0x7AA6,4:0x7287,5:0x7122,6:0x7ADC,7:0x74EC,8:0x7462}
# three blocks of three stages: banks in order, first address, length
BLOCK=[((3,4),0xE040,0x46A8),((4,6),0xE740,0x5548),((6,7,1),0xFD40,0x46A8)]
ORDERS={0:'enemies',1:'enemies if on the upper floor',2:'enemies if on the lower floor',7:'lift',8:'lift',9:'block left',10:'allow left',
 11:'block right',12:'allow right',13:'the figure moves up and down',14:'the picture moves up and down',15:'wait until no enemy is left'}
def memory(banks,n):
    """the block as the game copies it to $AA58, with the tiles and maps moved on to $6700"""
    ids,start,size=BLOCK[n//3]
    raw=b''.join(bytes(banks[i]).ljust(16384,b'\0') for i in ids)[start-0xC000:][:size]
    m=bytearray(65536); m[0xAA58:0xAA58+size]=raw; m[0x6700:0x7FFF]=m[0xD800:0xD800+0x18FF]
    return m
def stage(m,n):
    h=HEAD[n]; w,rows=m[h+4],m[h+5]; a=h+6
    grid=[list(m[a+r*w:a+r*w+w]) for r in range(rows)]; a+=w*rows
    orders=[(c,r,grid[r][c]) for c in range(w) for r in range(rows) if grid[r][c]<16]; groups=[]
    for _ in [o for o in orders if o[2]<7]:
        g=[]
        while m[a]: g.append(tuple(m[a:a+4])); a+=4
        a+=1; groups.append(g)
    return grid,orders,groups
if __name__=='__main__':
    banks=load(sys.argv[1])[1]; one=len(sys.argv)>2
    for n in ([int(sys.argv[2])] if one else HEAD):
        if n not in HEAD: sys.exit('no map for this stage')
        grid,orders,groups=stage(memory(banks,n),n)
        print(f'stage {n}: {len(grid[0])} x {len(grid)} tiles, {len(groups)} groups, {sum(map(len,groups))} enemies')
        if one:
            for r in grid: print(' '.join(f'{v:02X}' for v in r))
            for c,r,v in orders: print(f'  column {c}, row {r}: {ORDERS.get(v,v)}')
            for i,g in enumerate(groups): print(f'  group {i+1}:',g)
