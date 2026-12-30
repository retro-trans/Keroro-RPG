"""Nitro 2D graphics decoder: NCLR palettes, NCGR/NCBR tiles, NSCR screens, NCER cells -> PIL images."""
from common import *
from PIL import Image
def blocks(b):
    p=u16(b,12); 
    for _ in range(u16(b,14)): yield b[p:p+4][::-1].decode('latin1'),p; p+=u32(b,p+4)
def pal(b):
    for t,p in blocks(b):
        if t=='PLTT':
            n=u32(b,p+0x10); o=p+8+u32(b,p+0x14); c=[u16(b,o+2*i) for i in range(min(n,len(b)-o)//2)]
            return [((x&31)*255//31,(x>>5&31)*255//31,(x>>10&31)*255//31) for x in c]
class Chr:
    def __init__(s,b):
        for t,p in blocks(b):
            if t=='CHAR': s.h,s.w=u16(b,p+8),u16(b,p+10); s.bpp=u32(b,p+12); s.map=u32(b,p+16); s.linear=u32(b,p+20)&0xff; s.n=u32(b,p+24); s.off=p+8+u32(b,p+28); s.d=b[s.off:s.off+s.n]
        s.b8=s.bpp==4; s.shift={0x10:0,0x100010:1,0x200010:2,0x300010:3}.get(s.map,0)
    def tile(s,i):
        z=64 if s.b8 else 32; c=s.d[i*z:i*z+z]
        if len(c)<z: return [0]*64
        return list(c) if s.b8 else [v for x in c for v in(x&15,x>>4)]
    def px(s,x,y):   # linear bitmap
        W=s.w*8; i=y*W+x
        if s.b8: return s.d[i] if i<len(s.d) else 0
        c=s.d[i//2] if i//2<len(s.d) else 0; return c>>4 if i&1 else c&15
def scr(b,c,p):
    for t,q in blocks(b):
        if t=='SCRN':
            W,H=u16(b,q+8),u16(b,q+10); mode=u16(b,q+12); fmt=u16(b,q+14); o=q+20; im=Image.new('RGB',(W,H),(255,0,255)); P=im.load(); n=u32(b,q+16)
            for i in range(W*H//64):
                if W>256: # 2 screens of 32x32
                    s,j=divmod(i,1024); tx,ty=j%32+32*(s%2),j//32+32*(s//2)
                else: tx,ty=i%(W//8),i//(W//8)
                if fmt==1: 
                    if i>=n: break
                    v=b[o+i]; e=v
                else:
                    if 2*i>=n: break
                    e=u16(b,o+2*i)
                T=c.tile(e&1023); pb=0 if c.b8 else (e>>12)*16
                if c.b8 and len(p)>256: pb=(e>>12)*256
                for k,v in enumerate(T):
                    x,y=k%8,k//8
                    if e&1024: x=7-x
                    if e&2048: y=7-y
                    if v and tx*8+x<W and ty*8+y<H: P[tx*8+x,ty*8+y]=p[pb+v] if pb+v<len(p) else (255,255,0)
            return im
OS=[[(8,8),(16,16),(32,32),(64,64)],[(16,8),(32,8),(32,16),(64,32)],[(8,16),(8,32),(16,32),(32,64)]]
def cells(b):
    for t,q in blocks(b):
        if t=='CEBK':
            n=u16(b,q+8); attr=u16(b,q+10); o=q+8+u32(b,q+12); mp=u32(b,q+16); z=16 if attr&1 else 8; oam=o+n*z; R=[]
            for i in range(n):
                k,_,p=struct_('<HHI',b,o+i*z); L=[]
                for j in range(k):
                    a0,a1,a2=struct_('<HHH',b,oam+p+6*j); y=a0&255; y-=256*(y>127); x=a1&511; x-=512*(x>255)
                    L.append(dict(x=x,y=y,w=OS[a0>>14][a1>>14][0],h=OS[a0>>14][a1>>14][1],t=a2&1023,pal=a2>>12,hf=not a0&256 and a1>>12&1,vf=not a0&256 and a1>>13&1,b8=a0>>13&1,o=oam+p+6*j,pri=a2>>10&3))
                R.append(L)
            return R,mp
def struct_(f,b,o):
    import struct; return struct.unpack_from(f,b,o)
def oam_px(c,mp,a):
    """pixel getter list for one OAM -> 2D list of colour indexes"""
    W,H=a['w'],a['h']; bnd=32<<(mp&3) if (mp&0xff)<4 else 32; out=[[0]*W for _ in range(H)]
    if mp==4: bnd=128 # 2D bitmap
    base=a['t']*bnd
    if c.linear:   # NCBR: every OBJ (1D mapping) or the whole sheet (2D mapping) is a linear bitmap
        b8=c.b8; two=c.w!=0xffff and mp==4
        for y in range(H):
            for x in range(W):
                if two: sx=(a['t']%32)*8; v=c.px(sx+x,(a['t']//32)*8+y) if not b8 else c.px((a['t']%32//2)*8+x,(a['t']//32)*8+y)
                elif b8: k=base+y*W+x; v=c.d[k] if k<len(c.d) else 0
                else: k=base*2+y*W+x; v=(c.d[k//2]>>(4*(k&1))&15) if k//2<len(c.d) else 0
                out[y][x]=v
        return out
    for ty in range(H//8):
        for tx in range(W//8):
            z=64 if a['b8'] else 32
            if c.w!=0xffff and c.map==0: i=base//32+(ty*c.w+tx)*(z//32)
            else: i=base//32+(ty*(W//8)+tx)*(z//32)
            d=c.d[i*32:i*32+z]
            if len(d)<z: continue
            T=list(d) if z==64 else [v for x in d for v in(x&15,x>>4)]
            for k,v in enumerate(T): out[ty*8+k//8][tx*8+k%8]=v
    return out
def cellimg(L,c,p,mp,bg=(255,0,255)):
    if not L: return None
    x0=min(a['x'] for a in L);y0=min(a['y'] for a in L);x1=max(a['x']+a['w'] for a in L);y1=max(a['y']+a['h'] for a in L)
    im=Image.new('RGB',(x1-x0,y1-y0),bg); P=im.load()
    for a in reversed(L):
        g=oam_px(c,mp,a); pb=a['pal']*16
        for y in range(a['h']):
            for x in range(a['w']):
                v=g[a['h']-1-y if a['vf'] else y][a['w']-1-x if a['hf'] else x]
                if v and pb+v<len(p): P[a['x']-x0+x,a['y']-y0+y]=p[pb+v]
    return im
def tiles(c,p,w=32,pb=0):
    if c.linear and c.w!=0xffff:
        im=Image.new('RGB',(c.w*8,c.h*8)); im.putdata([ (p[pb+v] if pb+v<len(p) else (255,255,0)) if (v:=c.px(x,y)) else (255,0,255) for y in range(c.h*8) for x in range(c.w*8)]); return im
    n=len(c.d)//(64 if c.b8 else 32); im=Image.new('RGB',(w*8,(n+w-1)//w*8),(255,0,255)); P=im.load()
    for i in range(n):
        for k,v in enumerate(c.tile(i)):
            if v: P[i%w*8+k%8,i//w*8+k//8]=p[pb+v] if pb+v<len(p) else (255,255,0)
    return im
def sheet(items,out,W=1500,bg=(60,60,60)):
    from PIL import ImageDraw
    x=y=h=0; pos=[]
    for n,i in items:
        w=max(i.width,6*len(n)); 
        if x+w>W: x=0;y+=h+14;h=0
        pos.append((x,y)); x+=w+4; h=max(h,i.height)
    S=Image.new('RGB',(W,y+h+14),bg); D=ImageDraw.Draw(S)
    for (n,i),(x,y) in zip(items,pos): D.text((x,y),n,fill=(255,255,0)); S.paste(i,(x,y+11))
    S.save(out); return S.size

def tex(b):
    """.TEX (GX texture): u16 w,h; u8 s,t,fmt,color0; u16 texel size/8.., palette after texels"""
    W,H=u16(b,0),u16(b,2); f=b[6]; po=u32(b,16); d=b[20:po+20] if u32(b,12)==20 else b[u32(b,12):]; pl=[u16(b,o) for o in range(po,len(b)-1,2)]
    d=b[u32(b,12):po]; C=[((x&31)*255//31,(x>>5&31)*255//31,(x>>10&31)*255//31) for x in pl]; im=Image.new('RGB',(W,H),(255,0,255)); P=im.load()
    for y in range(H):
        for x in range(W):
            i=y*W+x
            if f==4: v=d[i]; a=v or not b[7]
            elif f==3: v=d[i//2]>>(4*(i&1))&15; a=v or not b[7]
            elif f==2: v=d[i//4]>>(2*(i&3))&3; a=v or not b[7]
            elif f==6: v=d[i]&7; a=d[i]>>3
            elif f==1: v=d[i]&31; a=d[i]>>5
            else: return None
            if a and v<len(C): P[x,y]=C[v]
    return im
