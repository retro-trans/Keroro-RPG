"""List Shift-JIS strings in ARM9/overlays -> work/source/ovl_strings.txt"""
import re,glob,os
pat=re.compile(rb'(?:[\x20-\x7e\n]|[\xa1-\xdf]|[\x81-\x9f\xe0-\xef][\x40-\x7e\x80-\xfc]){4,}\x00')
out=open('work/source/ovl_strings.txt','w',encoding='utf8')
for f in sorted(glob.glob('work/source/rom/*.bin')):
    if 'arm7' in f or f.endswith('arm9.bin'): continue
    b=open(f,'rb').read(); n=0
    print('##',os.path.basename(f),len(b),file=out)
    for m in pat.finditer(b):
        try: s=m.group()[:-1].decode('cp932')
        except: continue
        if re.search('[\u3040-\u30ff\u4e00-\u9fff]{2,}',s): print(hex(m.start()),repr(s),file=out); n+=1
    print(os.path.basename(f),n)
