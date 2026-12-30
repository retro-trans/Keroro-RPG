"""Derive script opcode layouts by emulating the game's own command parsers (overlay 0).
Library: VM().parse(data, off) -> (opcode, name, [(offset,size)...], end)"""
import sys,struct,os
sys.path.insert(0,os.path.dirname(__file__))
from unicorn import *
from unicorn.arm_const import *
from disarm import load
F_FACT=0x21a2fdc; F_NEW=0x201a1d8; F_NEWA=0x201a200; F_DEL=0x201a240; F_DEL2=0x201a228; F_READ=0x20195e4; HEAP=0x3000000; STK=0x3f00000; RET=0x3ff0000
class VM:
    def __init__(s):
        u=s.u=Uc(UC_ARCH_ARM,UC_MODE_ARM); u.mem_map(0x2000000,0x400000); u.mem_map(HEAP,0x1000000)
        a,b=load('arm9'); u.mem_write(a,b); a,b=load('0'); u.mem_write(a,b); s.ovb,s.ov=a,b
        u.hook_add(UC_HOOK_CODE,s.h_new,begin=F_NEW,end=F_NEW); u.hook_add(UC_HOOK_CODE,s.h_new,begin=F_NEWA,end=F_NEWA)
        for f in (F_DEL,F_DEL2): u.hook_add(UC_HOOK_CODE,lambda u,a,z,d:s.ret(0),begin=f,end=f)
        u.hook_add(UC_HOOK_CODE,s.h_read,begin=F_READ,end=F_READ)
        s.vt={}; s.heap=HEAP+0x1000
        for op in range(0xec):
            try: o=s.call(F_FACT,0,op)
            except UcError: o=0
            if o: s.vt[op]=(o,struct.unpack('<I',u.mem_read(o,4))[0])
        s.names={op:s.rtti(v) for op,(o,v) in s.vt.items()}
    def rd(s,a): return struct.unpack('<I',s.u.mem_read(a,4))[0]
    def rtti(s,v):
        try:
            t=s.rd(v-4); n=s.rd(t+4); return bytes(s.u.mem_read(n,64)).split(b'\0')[0].decode('ascii')
        except Exception: return '?'
    def ret(s,v):
        s.u.reg_write(UC_ARM_REG_R0,v); s.u.reg_write(UC_ARM_REG_PC,s.u.reg_read(UC_ARM_REG_LR))
    def h_new(s,u,a,sz,ud):
        n=u.reg_read(UC_ARM_REG_R0); p=s.heap; s.heap+=(n+31)&~15; s.ret(p)
    def h_read(s,u,a,sz,ud):
        d,n=u.reg_read(UC_ARM_REG_R1),u.reg_read(UC_ARM_REG_R2); b=s.data[s.pos:s.pos+n]
        if len(b)<n: raise_eof(s)
        if n: u.mem_write(d,b)
        s.fields.append((s.pos,n)); s.pos+=n; s.ret(n)
    def call(s,f,*a):
        u=s.u; u.reg_write(UC_ARM_REG_SP,STK); u.reg_write(UC_ARM_REG_LR,RET)
        for r,v in zip((UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2),a): u.reg_write(r,v)
        u.emu_start(f,RET,count=200000)
        if u.reg_read(UC_ARM_REG_PC)!=RET: raise RuntimeError('no return pc=%x'%u.reg_read(UC_ARM_REG_PC))
        return u.reg_read(UC_ARM_REG_R0)
    def parse(s,data,off):
        op=data[off]
        if op not in s.vt: return None
        s.data=data; s.pos=off+1; s.fields=[]; s.eof=False; s.heap=max(s.heap,HEAP+0x100000) if s.heap<HEAP+0x800000 else HEAP+0x100000
        o,v=s.vt[op]; s.call(s.rd(v+8),o)
        return op,s.names[op],list(s.fields),s.pos,s.eof
def raise_eof(s): s.eof=True; s.data=s.data+bytes(0x10000)
if __name__=='__main__':
    vm=VM()
    for op in sorted(vm.vt):
        r=vm.parse(bytes([op])+bytes([1])*3000,0); print('%02x %-44s'%(op,r[1]),[n for _,n in r[2]][:14],len(r[2]))
