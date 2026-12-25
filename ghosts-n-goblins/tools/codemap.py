#!/usr/bin/env python3
"""Recursive-descent code map with callers. usage: codemap.py mem.bin entry[,entry..]"""
import sys,re,collections
from z80dis import dis
def walk(m,entries):
    seen={}; refs=collections.defaultdict(set); todo=list(entries)
    while todo:
        a=todo.pop()
        while 0x4000<=a<65536 and a not in seen:
            t,n=dis(m,a); seen[a]=(t,n); g=re.match(r'(CALL|JP|JR|DJNZ)\b.*\$([0-9A-F]{4})$',t)
            if g: d=int(g[2],16); refs[d].add((g[1],a)); todo.append(d)
            if re.match(r'(JP|JR) \$|JP \(|RET$|RETI|RETN',t): break
            a+=n
    return seen,refs
if __name__=='__main__':
    m=open(sys.argv[1],'rb').read(); seen,refs=walk(m,[int(x,16) for x in sys.argv[2].split(',')])
    last=None
    for a in sorted(seen):
        if last is not None and a!=last: print('')
        if a in refs: print('; ---- $%04X  from %s'%(a,' '.join('%s@%04X'%r for r in sorted(refs[a])[:12])))
        t,n=seen[a]; print('%04X  %-10s %s'%(a,bytes(m[a:a+n]).hex(),t)); last=a+n
