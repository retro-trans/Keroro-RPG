"""Field script container + command parser (pure Python fast path with emulator-verified layouts)."""
import struct
def split_archive(b):
    """Event.dat -> [(name,data)] or None if single script"""
    n=struct.unpack_from('<I',b,0)[0]
    if not 0<n<200 or len(b)<4+4*n: return None
    off=struct.unpack_from('<%dI'%n,b,4); p=4+4*n; names=[]
    try:
        for _ in range(n):
            l=b[p]; names.append(b[p+1:p+1+l].decode('ascii')); p+=1+l
    except (UnicodeDecodeError,IndexError): return None
    if p!=off[0] or list(off)!=sorted(off): return None
    return [(names[i],b[off[i]:off[i+1] if i+1<n else len(b)]) for i in range(n)]
def join_archive(items):
    n=len(items); nm=b''.join(bytes([len(a)])+a.encode('ascii') for a,_ in items); p=4+4*n+len(nm); off=[]
    for _,d in items: off.append(p); p+=len(d)
    return struct.pack('<I',n)+struct.pack('<%dI'%n,*off)+nm+b''.join(d for _,d in items)
