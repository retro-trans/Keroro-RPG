import os,sys,glob,json,re
ROOT=os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); sys.path.insert(0,os.path.join(ROOT,'tools')); os.chdir(ROOT)
from ndsrom import Rom,u16,u32
SRC='work/source/text'; TR='work/translation/en'
def rom():
    p=glob.glob(os.path.join(glob.escape(ROOT),'*(Japan).nds'))[0]; r=Rom(p); r.inv={n:i for i,n in r.names.items()}; r.get=lambda n:r.file(r.inv[n]); return r
def load(p): return json.load(open(p,encoding='utf-8'))
def save(p,o):
    os.makedirs(os.path.dirname(p),exist_ok=True)
    with open(p,'w',encoding='utf-8',newline='\n') as f: json.dump(o,f,ensure_ascii=False,indent=1)
# message text <-> readable form. {vN}=runtime insert (1b12 1bNN). Furigana anchors (1b11 1bNN) and voice-blip marks (1b13/1b14) are dropped.
def dec_msg(b):
    o='';i=0
    while i<len(b):
        c=b[i]
        if c==0x1b:
            k=b[i+1] if i+1<len(b) else 0
            if k==0x12: o+='{v%d}'%b[i+3]; i+=4
            elif k==0x11: i+=4
            elif k in(0x13,0x14): i+=2
            else: o+='{x%02x}'%k; i+=2
            continue
        n=2 if 0x81<=c<=0x9f or 0xe0<=c<=0xfc else 1
        o+=b[i:i+n].decode('cp932','replace'); i+=n
    return o
