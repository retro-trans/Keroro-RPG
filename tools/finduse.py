"""List BL callers of addr with N instructions of context after: finduse.py <addr> <n> [ov]"""
import sys; sys.path.insert(0,'tools')
from disarm import *
import io,contextlib
t=int(sys.argv[1],0); n=int(sys.argv[2])
for ov in ALL:
    if len(sys.argv)>3 and ov!=sys.argv[3]: continue
    b0,b=load(ov)
    for o in range(0,len(b)-3,4):
        w=struct.unpack_from('<I',b,o)[0]
        if w>>24==0xeb:
            d=w&0xffffff; d-=(d&0x800000)*2
            if b0+o+8+4*d==t: print('--',ov); dis(ov,b0+o,4*n,'arm')
