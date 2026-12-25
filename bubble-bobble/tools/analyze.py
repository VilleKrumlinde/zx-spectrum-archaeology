"""Static decoding of level layouts and air currents, straight from the snapshot.
Mirrors the game's own decoders at $848C (layout) and $7C43 (currents).
usage: analyze.py snapshot.z80"""
import sys
from z80snap import load

def layouts(m):
    """list of (addr, mirrored, size, 22x28 bool rows)"""
    out, p = [], 0x61A8
    for n in range(81):
        # $8529: one 'mirrored' bit per level, MSB first, table at $8543
        mir = bool(m[0x8543 + (n >> 3)] >> (7 - (n & 7)) & 1)
        w, size = (14, 39) if mir else (28, 77)
        bits = int.from_bytes(m[p:p + size], "big"); nb = size * 8
        rows = []
        for y in range(22):
            r = [bits >> (nb - 1 - (y * w + x)) & 1 for x in range(w)]
            rows.append(r + r[::-1] if mir else r)
        out.append((p, mir, size, rows)); p += size
    return out

def currents(m):
    """list of (level, addr, size, alias) records; record 0 is unused by the game"""
    out, p, n = [], 0x79AF, 0
    while n <= 81:
        b = m[p]
        if b >> 4 == 15: out.append((n, p, 2, m[p + 1])); p += 2
        else:
            size = m[0x7C23 + (b & 15)]; out.append((n, p, size, None)); p += size
        n += 1
    return out

def logic_map(m, lev, L=None):
    """24x32 bytes, as the game builds them at $F800: bits 7-6 air current
    (0 up, 1 right, 2 down, 3 left), bit 5 solid. Bits 4-0 (bubble id) are zero."""
    rows = (L or layouts(m))[lev - 1][3]
    solid = [[1] * 32 for _ in range(24)]
    for y, r in enumerate(rows): solid[y + 2] = [1, 1] + r + [1, 1]
    # $81C3: the two hidden rows above the screen get the four standard openings
    top = [1] * 9 + [0] * 4 + [1] * 6 + [0] * 4 + [1] * 9
    solid[0], solid[1] = top[:], top[:]
    d = [[0] * 32 for _ in range(24)]
    def rect(x, y, w, h, v):
        for j in range(y, y + h):
            for i in range(x, x + w):
                if j < 24 and i < 32: d[j][i] = v
    rect(0, 0, 16, 24, 0); rect(0, 0, 16, 3, 2); rect(0, 2, 2, 21, 1)   # $7C57 defaults
    p = {c[0]: c for c in currents(m)}; c = p[lev]
    while c[3] is not None: c = p[c[3]]
    a = c[1]; exits, n = m[a] >> 4, (m[a] & 15) + 1
    r = a + 1 + (n + 1) // 2                     # header, n nibbles (y high, direction), n x 2 bytes
    for k in range(n):
        nib = m[a + 1 + k // 2] >> (0 if k & 1 else 4)
        rect(m[r] & 15, (nib >> 2 & 3) << 3 | m[r + 1] & 7, m[r] >> 4, m[r + 1] >> 3, nib & 3)
        r += 2
    for y in range(24):                          # $7D50 mirror, flipping left/right
        for x in range(16):
            v = d[y][x]; d[y][31 - x] = v ^ 2 if v & 1 else v
    pat = m[0x7E1A + exits]                      # 2 bits per opening: currents in the four wall gaps
    for k, (x, y, h) in enumerate(((9, 0, 3), (19, 0, 3), (9, 23, 1), (19, 23, 1))):
        v = pat >> (6 - 2 * k) & 3
        if v != 1: rect(x, y, 4, h, v)
    return [[d[y][x] << 6 | solid[y][x] << 5 for x in range(32)] for y in range(24)]

if __name__ == "__main__":
    _, m = load(sys.argv[1])
    L = layouts(m)
    mir = sum(1 for l in L if l[1])
    print(f"layouts: {len(L)} levels, {mir} mirrored, ${L[0][0]:04X}-${L[-1][0]+L[-1][2]:04X}, "
          f"{sum(l[2] for l in L)} bytes (1 byte/cell would be {len(L)*22*28})")
    C = currents(m)
    C = C[1:]; al = [c for c in C if c[3] is not None]
    print(f"currents: {len(C)} records, {len(al)} aliases, {sum(c[2] for c in C)} bytes, "
          f"aliases {[(c[0], c[3]) for c in al]}")
    for n in (1, 2, 3):
        print("level", n, "mirrored" if L[n - 1][1] else "full", hex(L[n - 1][0]))
        for r in L[n - 1][3]: print("  ##" + "".join("#" if b else "." for b in r) + "##")
