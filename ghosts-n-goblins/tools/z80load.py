#!/usr/bin/env python3
"""Unpack a 48K .z80 v1 snapshot into a flat 64K memory image (+ registers as JSON)."""
import sys, json, struct
def load(path):
    d = open(path, 'rb').read()
    a, f, bc, hl, pc, sp, i, r, fl = struct.unpack('<BBHHHHBBB', d[:13])
    assert pc != 0, 'only v1 snapshots supported'
    if fl == 255: fl = 1
    de, bc_, de_, hl_ = struct.unpack('<HHHH', d[13:21])
    a_, f_ = d[21], d[22]; iy, ix = struct.unpack('<HH', d[23:27])
    regs = dict(af=a<<8|f, bc=bc, de=de, hl=hl, af_=a_<<8|f_, bc_=bc_, de_=de_, hl_=hl_,
                ix=ix, iy=iy, sp=sp, pc=pc, i=i, r=(r&127)|((fl&1)<<7), iff=d[27], im=d[29]&3, border=(fl>>1)&7)
    body = d[30:]; out = bytearray(); p = 0
    if fl & 0x20:
        while p < len(body) and len(out) < 49152:
            if body[p] == 0xED and p+1 < len(body) and body[p+1] == 0xED:
                out += bytes([body[p+3]]) * body[p+2]; p += 4
            else: out.append(body[p]); p += 1
    else: out += body[:49152]
    assert len(out) == 49152, len(out)
    return bytes(16384) + bytes(out), regs
if __name__ == '__main__':
    mem, regs = load(sys.argv[1]); open(sys.argv[2], 'wb').write(mem)
    json.dump(regs, open(sys.argv[2] + '.json', 'w'))
    print({k: hex(v) for k, v in regs.items()})
