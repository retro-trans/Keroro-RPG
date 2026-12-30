"""ARM9/overlay patching: uncompressed ARM9, extra code+strings in spare ITCM, VWF hooks."""
import struct
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
from ndsrom import blz_decompress
RAM=0x2000000; OVB=0x2181ce0; ITCM=0x1ff8000; MP=0xba0; AL=0x2068580
_ks=Ks(KS_ARCH_ARM,KS_MODE_ARM)
def asm(src,addr):
    b,_=_ks.asm(src,addr); return bytes(b)
class Prog:
    def __init__(s,arm9raw,ovls):
        end=struct.unpack_from('<I',arm9raw,MP+0x14)[0]-RAM
        s.a=bytearray(blz_decompress(arm9raw[:end])); s.o={k:bytearray(v) for k,v in ovls.items()}
        s.itsize=struct.unpack_from('<3I',s.a,AL-RAM)[1]; s.extra=bytearray(); s.xbase=ITCM+s.itsize; s.log=[]; s.strs={}
    def _loc(s,ov,addr): return (s.a,addr-RAM) if ov is None else (s.o[ov],addr-OVB)
    def rd(s,ov,addr,n): b,o=s._loc(ov,addr); return bytes(b[o:o+n])
    def put(s,ov,addr,new,old=None,why=''):
        b,o=s._loc(ov,addr)
        if old is not None: assert bytes(b[o:o+len(old)])==old,'%s %x: %s != %s'%(why,addr,bytes(b[o:o+len(old)]).hex(),old.hex())
        assert 0<=o and o+len(new)<=len(b); b[o:o+len(new)]=new; s.log.append((ov,addr,len(new),why))
    def code(s,ov,addr,src,old_src=None,why=''): s.put(ov,addr,asm(src,addr),asm(old_src,addr) if old_src else None,why)
    def add(s,data,al=4):
        while len(s.extra)%al: s.extra.append(0)
        p=s.xbase+len(s.extra); s.extra+=data; assert s.itsize+len(s.extra)<=0x7f00,'ITCM full'; return p
    def addstr(s,b):
        if b not in s.strs: s.strs[b]=s.add(b)
        return s.strs[b]
    def addcode(s,src):
        while len(s.extra)%4: s.extra.append(0)
        p=s.xbase+len(s.extra); return s.add(asm(src,p))
    def finish(s):
        """Insert extra bytes after the ITCM autoload image; fix the autoload list and module params."""
        while len(s.extra)%32: s.extra.append(0)
        n=len(s.extra); src=struct.unpack_from('<I',s.a,MP+8)[0]-RAM; cut=src+s.itsize
        a=bytearray(s.a[:cut]+s.extra+s.a[cut:]); ls=AL-RAM+n
        struct.pack_into('<I',a,ls+4,s.itsize+n)
        struct.pack_into('<2I',a,MP,AL+n,AL+n+(0x2068598-AL)); struct.pack_into('<I',a,MP+0x14,0)
        return bytes(a)
def hooks(p,font=None,spare=()):
    """Proportional typewriter text + 3-line dialogue."""
    h=p.addcode('''
        push {r2-r7,lr}
        sub sp,sp,#4
        ldrb r0,[sp,#0x54]
        bl 0x20181b4
        ldr r4,[r0,#4]
        ldr r6,[r0,#8]
        ldr r7,[r0,#0xc]
        ldr r5,[sp,#0x50]
        ldr r2,[r8,#0x560]
        add r2,r5,r2
        mov r3,r2
    back:
        cmp r3,r5
        bls start
        ldrb r0,[r3,#-1]
        cmp r0,#0xa
        subne r3,r3,#1
        bne back
    start:
        mov r5,#0
        str r2,[sp]
    next:
        ldr r0,[sp]
        cmp r3,r0
        bhs done
        ldrb r1,[r3],#1
        cmp r1,#0x1b
        addeq r3,r3,#1
        beq next
        cmp r1,#0x20
        blo next
        cmp r1,#0x81
        blo one
        cmp r1,#0xa0
        blo two
        cmp r1,#0xe0
        blo one
    two:
        ldrb r0,[r3],#1
        orr r1,r0,r1,lsl #8
    one:
        push {r3,r12}
        mov r0,r4
        bl 0x202f18c
        mov r1,r0
        mov r0,r4
        bl 0x202f1d4
        ldrsb r0,[r0,#2]
        pop {r3,r12}
        add r5,r5,r0
        add r5,r5,r6
        b next
    done:
        mov r0,r5
        add r1,r7,#11
        add sp,sp,#4
        pop {r2-r7,pc}
    ''')
    p.code(None,0x2024740,'bl 0x%x; add r7,r7,r0; mov r0,r0'%h,'mov r0,#6; mov r1,#0x15; mla r7,r3,r0,r7','vwf typewriter x')
    for a in (0x21b8f9c,0x21b906c): p.code(0,a,'mov r1,#3','mov r1,#0xa','dialogue line pitch 14')
    for a in (0x21b8fac,0x21b907c): p.code(0,a,'mov r2,#0x8f','mov r2,#0x96','dialogue first line y')
    p.code(0,0x21b7d34,'mov r0,#0xf','movne r0,#0x15','upload rows of every dialogue line')
    # card battle log typewriter: advance one-byte letters by their real width instead of 6 px
    h=p.addcode("""
        push {r0-r3,r12,lr}
        ldr r0,[r5]
        ldrb r0,[r0]
        bl 0x20181b4
        mov r4,#6
        cmp r0,#0
        beq out
        ldr r4,[r0,#4]
        mov r0,r4
        ldrb r1,[sp,#32]
        bl 0x202f18c
        mov r1,r0
        mov r0,r4
        bl 0x202f1d4
        ldrsb r4,[r0,#2]
    out:
        pop {r0-r3,r12,pc}
    """)
    p.code(None,0x20366ec,'bl 0x%x'%h,'mov r4,#6','card log letter width')
    # battle tutorial window (overlay 1): x = sum of the previous letters' widths instead of index*12
    h=p.addcode("""
        push {r4,r5,r8,lr}
        ldr r5,[sl,#0x10]
        ldr r5,[r5,r7,lsl #2]
        push {r6,r7}
        mov r7,#0
    next:
        subs r6,r6,#1
        blo done
        ldrh r1,[r5],#2
        mov r0,sb
        bl 0x202f1d4
        ldrsb r0,[r0,#2]
        add r7,r7,r0
        b next
    done:
        mov r0,r7
        pop {r6,r7}
        pop {r4,r5,r8,pc}
    """)
    p.code(1,0x21c24ac,'bl 0x%x; mov r0,r0'%h,'mov r0,#0xc; mul r0,r6,r0','tutorial letter x')
    # enemy names at the start of a battle (overlay 1): right-aligned at x=0x65 by real letter widths instead of 12 px cells
    h=p.addcode("""
        push {r4,r5,r6,r7,r8,lr}
        add r4,r4,#0x400
        add r5,sp,#0x40
        add r5,r5,r8,lsl #1
        sub r6,r6,r8
        mov r7,#0
    next:
        subs r6,r6,#1
        blo done
        ldrh r1,[r5],#2
        mov r0,r4
        bl 0x202f1d4
        ldrsb r0,[r0,#2]
        add r7,r7,r0
        b next
    done:
        rsb r0,r7,#0x65
        pop {r4,r5,r6,r7,r8,pc}
    """)
    p.code(1,0x21b1970,'bl 0x%x; mov r0,r0; mov r0,r0; mov r0,r0'%h,'sub r1,r8,r6; mov r0,#0xc; mul r0,r1,r0; add r0,r0,#0x65','enemy name letter x')
    p.code(1,0x21b19ec,'add r1,r1,#0x11','add r1,r1,#3','bar behind enemy names: counts are ~12 px narrower than the 24 px originals')
    p.put(1,0x21c78a8,b'x1\0',b'\x81\x7e','count of one enemy (the other counts are in exe.json)')
    if spare:
        # names inserted in dialogue: reserve exactly the name's pixel width (blank 2-byte codes, 0..17 px wide)
        tab=bytearray()
        for w,g in enumerate(spare):
            font.set_glyph(g,[],0,0,w); c=font.dec[g]; tab+=b'%s'+bytes([c>>8,c&255,0,0,0,0])
        t=p.add(bytes(tab))
        h=p.addcode("""
            push {r2,r3,r4,r5,r12,lr}
            ldrb r0,[r7,#0x550]
            add r1,r7,#0x374
            mov r2,#0x30
            mla r1,r0,r2,r1
            add r1,r1,r9,lsl #1
            ldrh r5,[r1]
            mov r0,#1
            bl 0x20181b4
            ldr r0,[r0,#4]
            mov r1,r5
            bl 0x202f1d4
            ldrsb r0,[r0,#2]
            cmp r0,#17
            movgt r0,#17
            ldr r1,lit
            add r1,r1,r0,lsl #3
            mov r0,r8
            pop {r2,r3,r4,r5,r12,pc}
        lit: .word 0x%x
        """%t)
        p.code(None,0x2024b00,'bl 0x%x; mov r2,r8; mov r0,r8'%h,'mov r0,r8; mov r1,r5; mov r2,r8','inserted name width')
