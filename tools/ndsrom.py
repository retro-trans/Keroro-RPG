"""Minimal NDS ROM reader/writer (no dependencies)."""
import struct,sys
sys.stdout.reconfigure(encoding="utf-8")
def u16(b,o): return struct.unpack_from('<H',b,o)[0]
def u32(b,o): return struct.unpack_from('<I',b,o)[0]
class Rom:
    def __init__(s,path):
        s.d=open(path,'rb').read(); d=s.d
        s.title=d[0:12].rstrip(b'\0'); s.code=d[12:16]
        s.arm9_off,s.arm9_entry,s.arm9_ram,s.arm9_size=struct.unpack_from('<4I',d,0x20)
        s.arm7_off,s.arm7_entry,s.arm7_ram,s.arm7_size=struct.unpack_from('<4I',d,0x30)
        s.fnt_off,s.fnt_size,s.fat_off,s.fat_size=struct.unpack_from('<4I',d,0x40)
        s.ovt9_off,s.ovt9_size,s.ovt7_off,s.ovt7_size=struct.unpack_from('<4I',d,0x50)
        s.banner=u32(d,0x68); s.used=u32(d,0x80); s.hdr=u32(d,0x84)
        s.fat=[struct.unpack_from('<2I',d,s.fat_off+8*i) for i in range(s.fat_size//8)]
        s.names={}; s._dir(0xF000,'')
    def _dir(s,did,path):
        d=s.d; o=s.fnt_off+8*(did&0xFFF); sub,first=struct.unpack_from('<IH',d,o)
        p=s.fnt_off+sub; fid=first
        while d[p]:
            n=d[p]&0x7f; isd=d[p]&0x80; nm=d[p+1:p+1+n].decode('cp932'); p+=1+n
            if isd: s._dir(u16(d,p),path+nm+'/'); p+=2
            else: s.names[fid]=path+nm; fid+=1
    def file(s,i):
        a,b=s.fat[i]; return s.d[a:b]
    def overlays9(s):
        return [struct.unpack_from('<8I',s.d,s.ovt9_off+32*i) for i in range(s.ovt9_size//32)]
def blz_decompress(data):
    """Backward LZ (BLZ) used for ARM9/overlays."""
    d=bytearray(data); inc=u32(d,len(d)-4)
    if inc==0: return bytes(d[:-4])
    hdr=d[len(d)-5]; enc=u32(d,len(d)-8)&0xFFFFFF
    end=len(d); src=end-hdr; stop=end-enc; d+=bytes(inc); dst=len(d)
    while src>stop:
        src-=1; f=d[src]
        for _ in range(8):
            if src<=stop: break
            if f&0x80:
                src-=2; v=d[src]|d[src+1]<<8; n=(v>>12)+3; disp=(v&0xFFF)+3
                for _ in range(n): dst-=1; d[dst]=d[dst+disp]
            else: src-=1; dst-=1; d[dst]=d[src]
            f=(f<<1)&0xFF
    return bytes(d)
