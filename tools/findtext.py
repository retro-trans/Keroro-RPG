"""Inventory: which ROM files hold SJIS text or u16 glyph-index text (kana runs)."""
from common import *
from nftr import Font
import collections
r=rom(); f=Font(r.get('_Data/Font/Font.NFTR'))
kana=set(f.enc[c][0] for c in f.enc if 0x829f<=c<=0x8396)
lo,hi=min(kana),max(kana)
sj=re.compile(rb'(?:\x82[\x9f-\xf1]|\x83[\x40-\x96]|\x81[\x41\x42\x5b\x63\x49\x48]){4,}')
gi=re.compile(b'(?:[%s-%s]%s){4,}'%(re.escape(bytes([lo&255])),re.escape(bytes([255])),re.escape(bytes([lo>>8])))) if lo>>8!=hi>>8 else re.compile(b'(?:[%s-%s]%s){4,}'%(re.escape(bytes([lo&255])),re.escape(bytes([hi&255])),re.escape(bytes([lo>>8]))))
print('kana glyphs',hex(lo),hex(hi))
S=collections.defaultdict(lambda:[0,0,0,''])
for i,n in r.names.items():
    if re.search(r'\.(NC..|NA..|NS..|NFTR|TEX|sdat|NMAR|NMCR|NCER|nsb..|srl)$',n,re.I): continue
    b=r.file(i); a=len(sj.findall(b)); g=len(gi.findall(b))
    if a or g:
        k=re.sub(r'\d+','#',n); s=S[k]; s[0]+=1; s[1]+=a; s[2]+=g; s[3]=n
for k,s in sorted(S.items()): print(s[0],'sj',s[1],'gi',s[2],k)
