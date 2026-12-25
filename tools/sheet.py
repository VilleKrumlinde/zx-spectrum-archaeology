import png
from spec import *
def sheet(path,mems,cols=3):
    n=len(mems);rows=(n+cols-1)//cols;W=cols*260;H=rows*196;im=[(60,60,60)]*(W*H)
    for i,m in enumerate(mems):
        p=png.screen(m);ox=i%cols*260;oy=i//cols*196
        for y in range(192): im[(oy+y)*W+ox:(oy+y)*W+ox+256]=p[y*256:y*256+256]
    png.write(path,W,H,im)
def shot(s): return bytes(16384)+bytes(s.ram[5])
