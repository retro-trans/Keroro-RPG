"""Scan a built ROM for Japanese kana outside the scripts: Shift-JIS text and glyph-number text.
py -3.11 tools/leftjp.py <rom>"""
from debug import *; from ndsfs import NDSRom
def runs(b,ok,n):
    for s in (0,1):
        k=0
        for i in range(s,len(b)-1,2):
            if ok(b[i]|b[i+1]<<8): k+=1
            else:
                if k>=n: yield i-2*k,k
                k=0
r=openrom(sys.argv[1]); o=rom(); F=Font(o.get('_Data/Font/Font.NFTR')); inv={g:c for c,(g,_) in F.enc.items()}
kana={F.enc[c][0] for c in F.enc if 0x829f<=c<=0x82f1 or 0x8340<=c<=0x8396}
sj=re.compile(rb'(?:\x82[\x9f-\xf1]|\x83[\x40-\x96]){3,}')
N=NDSRom.load(sys.argv[1]); L=[(n,r.get(n)) for n in sorted(r.inv) if not n.startswith(P) and n.lower().endswith(('.dat','.bin','.txt','.tbl'))]
for n,b in L:
    a=[x.decode('cp932') for x in sj.findall(b)]
    g=[(i,''.join(inv[b[i+2*j]|b[i+2*j+1]<<8].to_bytes(2,'big').decode('cp932') for j in range(k))) for i,k in runs(b,kana.__contains__,3)]
    if a or g: print(n,'sjis',len(a),a[:3],'glyph',len(g),[(hex(i),t) for i,t in g[:4]])
