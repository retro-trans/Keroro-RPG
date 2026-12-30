"""Unpack ROM to work/source/rom (local only)."""
import os,glob,sys,json
sys.path.insert(0,os.path.dirname(__file__)); from ndsrom import *
root=os.path.join(os.path.dirname(__file__),'..'); r=Rom(glob.glob(os.path.join(root,'*.nds'))[0]); out=os.path.join(root,'work/source/rom'); os.makedirs(out,exist_ok=True)
print(r.title,r.code,'used',hex(r.used),'arm9',hex(r.arm9_off),hex(r.arm9_ram),hex(r.arm9_size),'entry',hex(r.arm9_entry),'files',len(r.fat),'ovl',r.ovt9_size//32)
a9=r.d[r.arm9_off:r.arm9_off+r.arm9_size]; open(out+'/arm9.bin','wb').write(a9)
from armpatch import MP,RAM
open(out+'/arm9_dec.bin','wb').write(blz_decompress(a9[:u32(a9,MP+0x14)-RAM]))
open(out+'/arm7.bin','wb').write(r.d[r.arm7_off:r.arm7_off+r.arm7_size])
for o in r.overlays9():
    b=r.file(o[6]); c=o[7]>>24&1; b=blz_decompress(b) if c else b
    print('ovl',[hex(x) for x in o],len(b)); open(out+'/ovl_%03d.bin'%o[0],'wb').write(b)
for i,n in sorted(r.names.items()):
    p=out+'/fs/'+n; os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'wb').write(r.file(i))
json.dump(r.names,open(out+'/names.json','w'),indent=0)
