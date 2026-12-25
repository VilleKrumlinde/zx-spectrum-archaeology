"""Minimal PNG writer + ZX screen renderer (no dependencies)."""
import zlib,struct
def write(path,w,h,rgb,scale=1):
    raw=bytearray()
    for y in range(h):
        row=bytearray()
        for x in range(w): row+=bytes(rgb[y*w+x])*scale
        raw+=(b'\0'+bytes(row))*scale
    def ch(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
    open(path,'wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w*scale,h*scale,8,2,0,0,0))+ch(b'IDAT',zlib.compress(bytes(raw)))+ch(b'IEND',b''))
def screen(m,base=0x4000,attrs=True):
    o=[]
    for y in range(192):
        for x in range(256):
            a=base+((y&0xC0)<<5|(y&7)<<8|(y&0x38)<<2|x>>3); at=m[base+0x1800+(y>>3)*32+(x>>3)] if attrs else 7
            c=at&7 if m[a]>>(7-(x&7))&1 else at>>3&7; v=255 if at&64 else 205
            o.append(((c>>1&1)*v,(c>>2&1)*v,(c&1)*v))
    return o
