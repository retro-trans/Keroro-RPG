"""Disassembler over ARM9 + one overlay.
py -3.11 tools/disarm.py <bin> <addr> [len] [arm|thumb]     bin: arm9 or overlay number
py -3.11 tools/disarm.py xref <addr>        literal/BL references in all code
py -3.11 tools/disarm.py mode              count BL targets to guess ARM/Thumb"""
import sys,struct,re
from capstone import *
OV=0x2181ce0
def load(n):
    if n=='arm9': return 0x2000000,open('work/source/rom/arm9_dec.bin','rb').read()
    return OV,open('work/source/rom/ovl_%03d.bin'%int(n),'rb').read()
ALL=['arm9']+[str(i) for i in range(8)]
def dis(n,a,l,mode):
    b0,b=load(n); md=Cs(CS_ARCH_ARM,CS_MODE_THUMB if mode=='thumb' else CS_MODE_ARM); md.skipdata=True
    for i in md.disasm(b[a-b0:a-b0+l],a):
        x=''
        m=re.search(r'\[pc, #(0x[0-9a-f]+|\d+)\]',i.op_str)
        if m:
            t=(i.address+(4 if mode=='thumb' else 8)&~3)+int(m.group(1),0)
            if 0<=t-b0<len(b)-3: x=' ; =0x%x'%struct.unpack_from('<I',b,t-b0)[0]
        print('%08x %-8s %-6s %s%s'%(i.address,i.bytes.hex(),i.mnemonic,i.op_str,x))
def xref(t):
    for n in ALL:
        b0,b=load(n)
        for o in range(0,len(b)-3,4):
            w=struct.unpack_from('<I',b,o)[0]; a=b0+o
            if w==t: print(n,hex(a),'lit')
            if w>>25&7==5:
                d=(w&0xffffff); d-=(d&0x800000)*2; tt=a+8+d*4
                if w>>28==15: tt+=(w>>24&1)*2
                if tt==t: print(n,hex(a),'BL' if w>>24&1 else 'B')
        for o in range(0,len(b)-3,2):
            h,l=struct.unpack_from('<HH',b,o)
            if h>>11==0x1e and l>>11 in(0x1f,0x1d):
                d=(h&0x7ff)<<12|(l&0x7ff)<<1; d-=(d&0x400000)*2
                tt=b0+o+4+d
                if l>>11==0x1d: tt&=~3
                if tt==t: print(n,hex(b0+o),'tBL')
if __name__=='__main__':
    if sys.argv[1]=='xref': xref(int(sys.argv[2],0))
    else: dis(sys.argv[1],int(sys.argv[2],0),int(sys.argv[3],0) if len(sys.argv)>3 else 0x100,sys.argv[4] if len(sys.argv)>4 else 'arm')
