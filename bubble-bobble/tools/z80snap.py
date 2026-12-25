"""Load a version-1 .z80 snapshot (48K ZX Spectrum) into a 64K bytearray."""
import sys

def load(path):
    d = open(path, "rb").read()
    h = d[:30]
    w = lambda i: h[i] | h[i + 1] << 8
    if w(6) == 0:
        raise SystemExit("only version 1 (48K) .z80 snapshots are supported")
    flags = 1 if h[12] == 255 else h[12]
    regs = dict(a=h[0], f=h[1], bc=w(2), hl=w(4), pc=w(6), sp=w(8), i=h[10],
                r=(h[11] & 127) | (flags & 1) << 7, border=flags >> 1 & 7,
                de=w(13), bc_=w(15), de_=w(17), hl_=w(19), a_=h[21], f_=h[22],
                iy=w(23), ix=w(25), iff1=h[27], iff2=h[28], im=h[29] & 3)
    body, out, i = d[30:], bytearray(), 0
    if flags & 0x20:
        while len(out) < 0xC000 and i < len(body):
            if body[i] == 0xED and i + 3 < len(body) and body[i + 1] == 0xED:
                out += bytes([body[i + 3]]) * body[i + 2]
                i += 4
            else:
                out.append(body[i])
                i += 1
    else:
        out += body[:0xC000]
    assert len(out) == 0xC000, len(out)
    return regs, bytearray(0x4000) + out

if __name__ == "__main__":
    regs, mem = load(sys.argv[1])
    for k, v in regs.items():
        print(f"{k:5} {v:04X}")
    if len(sys.argv) > 2:
        open(sys.argv[2], "wb").write(mem)
