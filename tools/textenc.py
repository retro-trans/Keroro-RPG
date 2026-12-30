"""Measure, wrap and encode English text for the game's font."""
import re
SUB={'’':"'",'‘':"'",'“':'"','”':'"','–':'-','—':'--','…':'...','é':'e','É':'E','ñ':'n','\u00a0':' ','×':'x'}
VAR=re.compile(r'\{v(\d)\}')
CTL=re.compile(r'\{x([0-9a-f]{2})\}')
TAG=re.compile(r'<[a-z_0-9]+>')
TAGW={'<p>':85,'<e>':85,'<a>':85,'<d>':85,'<u>':85,'<l>':85,'<w>':85,'<red>':0,'<blue>':0,'<default>':0}
COLOURS=(1,3,6)
class Enc:
    def __init__(s,font,pool=()): s.f=font; s.pool=list(pool); s.cells={}
    def norm(s,t):
        for a,b in SUB.items(): t=t.replace(a,b)
        return t
    def cw(s,ch):
        b=ch.encode('cp932'); c=int.from_bytes(b,'big')
        if c not in s.f.enc: raise KeyError('no glyph for %r'%ch)
        return s.f.width(s.f.enc[c][0])[2]
    def width(s,t,varw=72):
        t=CTL.sub('',t); w=sum(TAGW.get(x,14) for x in TAG.findall(t)); t=TAG.sub('',t)
        for k,x in enumerate(VAR.split(t)):
            w+=(varw.get(int(x),100) if isinstance(varw,dict) else varw) if k&1 else sum(s.cw(c) for c in x)
        return w
    def wrap(s,t,maxw,varw=72):
        out=[]
        for para in s.norm(t).split('\n'):
            cur=''
            for w in para.split(' '):
                n=w if not cur else cur+' '+w
                if cur and s.width(n,varw)>maxw: out.append(cur); cur=w
                else: cur=n
            out.append(cur)
        return out
    def msg(s,lines):
        """bytes with voice-blip marks around spoken words; {vN} -> 1b12 1bNN, {xNN} -> 1bNN (colours etc.)"""
        o=b''; on=False; col=1 # col: active text colour; the game drops it at a line break
        def flush(txt):
            nonlocal o,on,col
            for tok in re.findall(r"\{x[0-9a-f]{2}\}|[A-Za-z0-9'][A-Za-z0-9' ,\-]*|\n|.",txt,re.S):
                if CTL.fullmatch(tok):
                    v=int(tok[2:4],16); o+=bytes([0x1b,v]); col=v if v in COLOURS else col; continue
                sp=tok[0].isalnum()
                if tok=='\n': o+=b'\n'+(bytes([0x1b,col]) if col!=1 else b''); continue
                if sp and not on: o+=b'\x1b\x13'; on=True
                if not sp and on and tok in '.!?~': o+=b'\x1b\x14'; on=False
                o+=tok.encode('cp932')
        for k,x in enumerate(VAR.split('\n'.join(lines))):
            if k&1: o+=b'\x1b\x12\x1b'+bytes([int(x)])
            elif x: flush(x)
        if on: o+=b'\x1b\x14'
        return o

    # ---- name tables: several narrow letters share one 11px glyph cell, so 8 cells hold about 16 letters
    def ncells(s,t):
        """cells that pack() would need"""
        n=0; cur=''; bw=lambda x: s.width(x.rstrip(' '))-1 if x.rstrip(' ') else 0
        for c in s.norm(t):
            if cur and bw(cur+c)>11: n+=1; cur=''
            cur+=c
        return n+bool(cur)
    def wrapcells(s,t,n):
        """word wrap for surfaces that draw one glyph cell every 12 px"""
        L=[]; cur=''
        for w in t.replace('\n',' ').split():
            if cur and s.ncells(cur+' '+w)>n: L.append(cur); cur=w
            else: cur=(cur+' '+w).strip()
        return L+[cur]
    def pack(s,t,ncell):
        """text -> list of glyph indexes (at most ncell) using glyph cells made on demand from s.pool"""
        t=s.norm(t); out=[]; cur=''
        def bw(x): # bitmap width without the trailing gap/spaces
            y=x.rstrip(' '); return s.width(y)-1 if y else 0
        def flush():
            if not cur: return
            if len(cur)==1 and cur!=' ': out.append(s.f.enc[int.from_bytes(cur.encode('cp932'),'big')][0]); return
            if cur not in s.cells:
                g=s.pool.pop(); rows=[[0]*11 for _ in range(11)]; x=0
                for c in cur:
                    k=s.f.enc[ord(c)][0]; G=s.f.glyph(k); w=s.f.width(k)
                    for yy in range(11):
                        for xx in range(w[1]):
                            if G[yy][xx] and x+xx<11: rows[yy][x+xx]=1
                    x+=w[2]
                s.f.set_glyph(g,rows,0,min(11,max(0,bw(cur))),x); s.cells[cur]=g
            out.append(s.cells[cur])
        for c in t:
            if cur and bw(cur+c)>11: flush(); cur=''
            cur+=c
        flush()
        if len(out)>ncell: raise ValueError('%d cells > %d'%(len(out),ncell))
        return out
