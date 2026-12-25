"""Convert .scr files (or a contact sheet of many) to PNG with no dependencies."""
import sys, struct, zlib
def png(path, w, h, rgb):
    raw = b"".join(b"\0" + rgb[y * w * 3:(y + 1) * w * 3] for y in range(h))
    ch = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    open(path, "wb").write(b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) +
                           ch(b"IDAT", zlib.compress(raw, 9)) + ch(b"IEND", b""))
def col(c, br):
    v = 255 if br else 205
    return (v if c & 2 else 0, v if c & 4 else 0, v if c & 1 else 0)
def render(s):
    out = bytearray(256 * 192 * 3)
    for y in range(192):
        o = (y & 0xC0) << 5 | (y & 7) << 8 | (y & 0x38) << 2
        for x in range(32):
            at = s[0x1800 + (y >> 3) * 32 + x]; b = s[o + x]
            ink, pap = col(at & 7, at & 64), col(at >> 3 & 7, at & 64)
            for k in range(8):
                p = (y * 256 + x * 8 + k) * 3
                out[p:p + 3] = bytes(ink if b & 128 >> k else pap)
    return out
if __name__ == "__main__":
    files, cols = sys.argv[2:], 4
    if len(files) == 1:
        png(sys.argv[1], 256, 192, render(open(files[0], "rb").read())); sys.exit()
    rows = (len(files) + cols - 1) // cols
    W, H = cols * 260, rows * 196; big = bytearray(b"\x80" * (W * H * 3))
    for i, f in enumerate(files):
        im = render(open(f, "rb").read()); ox, oy = i % cols * 260, i // cols * 196
        for y in range(192):
            q = ((oy + y) * W + ox) * 3; big[q:q + 768] = im[y * 768:(y + 1) * 768]
    png(sys.argv[1], W, H, big)
