"""Start Bionic Commandos from its snapshot. Usage of all scripts here: python3 <script>.py game.z80"""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../tools'))
from spec import Spec
def begin(path,frames=330,safe=True):
    """run to the start of stage 1. The snapshot was saved in interrupt mode 1, but the game needs its own mode 2."""
    s=Spec(path); s.regs(im=2); s.at(20,'enter',5); s.frames(frames)
    if safe: s.on(0xBF3F,lambda s:s.ret())        # enemies can't hurt the player
    return s
KEYS=dict(l='5',d='6',u='7',r='8',f='0')          # the game's first setting: cursor keys and 0
def press(s,keys,length,delay=0):
    for k in keys: s.at(s.frame+delay,KEYS[k],length)
