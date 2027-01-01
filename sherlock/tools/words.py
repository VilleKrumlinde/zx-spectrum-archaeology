"""Count what the packed dictionary and messages of Sherlock hold. Prints numbers and three sample words, no game text.
python3 words.py game.z80 spec48.rom"""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../tools'))
from spec import Spec
BASE,INDEX,SHORT,MESSAGES,VERBS,ENDS=0x5DBF,0x5D80,0x67B7,0x67F7,0x8259,0xA85C
def memory(path,rom):
    """the letter index is only filled in when the game starts"""
    s=Spec(path,rom=rom); s.at(222,'space',8); s.at(300,'enter',6); s.on(0xA064,lambda s:'stop'); s.frames(600); return s.mem()
def le(m,a): return m[a]|m[a+1]<<8
def dictionary(m):
    """number of a word -> (word, kind, number of its synonym)"""
    first={le(m,INDEX+2*i):chr(96+i) for i in range(31)}; first.pop(0,None); a=BASE+min(first); words={}; letter=prev=''
    while a<SHORT:
        number=a-BASE
        if number in first: letter,prev=first[number],''
        kind,h=m[a],m[a+1]; a+=2; same=None
        if h&128: same=le(m,a); a+=2
        n=h&15; v=int.from_bytes(m[a:a+12],'big'); a+=(5*n+7)//8
        prev=prev[:h>>4&7]+''.join(chr(96+(v>>(91-5*i)&31)) for i in range(n)); words[number]=(letter+prev,kind,same)
    return words
def messages(m,words):
    ends=[m[ENDS+4*i:ENDS+4*i+4].rstrip(b'\0') for i in range(16)]; a=MESSAGES; n=letters=0
    while a<VERBS:
        c=m[a]
        if c&128:                                            # two bytes: 12 bits word number, 3 bits what to do with it
            r=(c<<8|m[a+1])&0xFFF; f=c>>4&7; a+=2; n+=1
            if r: letters+=len(words[r][0])+1+(len(ends[words[r][1]&15]) if words[r][1]&8==0 and f!=5 else 0)
        elif c>=0x60: letters+=len(words[le(m,SHORT+2*(c-0x60))&0xFFF][0])+1; a+=1; n+=1
        elif c>=0x40: letters+=(c&31)+2; a+=1+(5*((c&31)+1)+7)//8; n+=1     # a word spelled out here
        else: letters+=c>=0x20; a+=1+(2 if c in(2,11) else c==10)          # a sign, or a command with its argument
    return n,letters
if __name__=='__main__':
    if len(sys.argv)<3: sys.exit(__doc__)
    m=memory(*sys.argv[1:3]); w=dictionary(m); n,l=messages(m,w)
    print(len(w),'words,',sum(len(x[0]) for x in w.values()),'letters, in',SHORT-BASE-min(w),'bytes;',sum(1 for x in w.values() if x[2]),'point to a synonym')
    print('messages:',VERBS-MESSAGES,'bytes,',n,'words, about',l,'letters when written out without the optional parts')
    print('sample:',', '.join(x[0] for x in list(w.values())[2:5]))
