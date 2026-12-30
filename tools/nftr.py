"""NFTR font reader/writer helpers (1bpp SJIS font)."""
import struct
class Font:
    def __init__(s,b):
        s.b=bytearray(b); p=16; s.maps=[]; s.enc={}
        while p<len(b):
            m=b[p:p+4]; z=struct.unpack_from('<I',b,p+4)[0]
            if m==b'FNIF': s.finf=p
            if m==b'PLGC': s.cglp=p; s.cw,s.ch,s.cz=struct.unpack_from('<BBH',b,p+8); s.base,s.maxw,s.bpp=b[p+12],b[p+13],b[p+14]; s.gl=p+16; s.n=(z-16)//s.cz
            if m==b'HDWC': s.cwdh=p; s.w=p+16; s.first,s.last=struct.unpack_from('<HH',b,p+8)
            if m==b'PAMC':
                f,l,t,_,nx=struct.unpack_from('<4HI',b,p+8)
                if t==0:
                    g=struct.unpack_from('<H',b,p+20)[0]
                    for c in range(f,l+1): s.enc[c]=(g+c-f,None)
                elif t==1:
                    for c in range(f,l+1):
                        o=p+20+2*(c-f); g=struct.unpack_from('<H',b,o)[0]
                        if g!=0xffff: s.enc[c]=(g,o)
                elif t==2:
                    n=struct.unpack_from('<H',b,p+20)[0]
                    for i in range(n):
                        c,g=struct.unpack_from('<HH',b,p+22+4*i); s.enc[c]=(g,p+24+4*i)
            p+=z
        s.dec={}
        for c,(g,_) in sorted(s.enc.items(),reverse=True): s.dec[g]=c
    def glyph(s,i):
        x=int.from_bytes(s.b[s.gl+i*s.cz:s.gl+(i+1)*s.cz],'big'); t=s.cz*8
        return [[x>>(t-1-(y*s.cw+k))&1 for k in range(s.cw)] for y in range(s.ch)]
    def set_glyph(s,i,rows,left,width,adv):
        x=0; t=s.cz*8
        for y in range(s.ch):
            for k in range(s.cw):
                if y<len(rows) and k<len(rows[y]) and rows[y][k]: x|=1<<(t-1-(y*s.cw+k))
        s.b[s.gl+i*s.cz:s.gl+(i+1)*s.cz]=x.to_bytes(s.cz,'big'); s.b[s.w+3*i:s.w+3*i+3]=struct.pack('<bBb',left,width,adv)
    def width(s,i): return struct.unpack_from('<bBb',s.b,s.w+3*i)
    def char(s,g):
        c=s.dec.get(g); 
        if c is None: return '\ufffd'
        return (bytes([c]) if c<256 else bytes([c>>8,c&255])).decode('cp932','replace')
