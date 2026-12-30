"""Find a Shift-JIS string in ROM .dat files: grepjp.py <text> [maxfiles] [ctx]   (text may contain ^xx hex escapes)"""
import glob,sys,re,os
sys.path.insert(0,os.path.dirname(__file__)); from ndsrom import Rom
if __name__=='__main__':
    k=re.sub(rb'\^([0-9a-f]{2})',lambda m:bytes([int(m[1],16)]),sys.argv[1].encode('cp932')); mx=int(sys.argv[2]) if len(sys.argv)>2 else 3; cx=int(sys.argv[3]) if len(sys.argv)>3 else 96
    r=Rom(glob.glob('*.nds')[0]); n=0
    for i,nm in r.names.items():
        if not nm.endswith('.dat'): continue
        b=r.file(i); p=b.find(k)
        if p<0: continue
        n+=1
        if n>mx: continue
        print(nm,len(b),hex(p))
        for o in range(max(0,p-cx)&~15,p+cx,16):
            x=b[o:o+16]; print('%04x'%o,x.hex(' ').ljust(48),x.decode('cp932','replace').replace('\x1b','^').replace('\n','/').translate({c:'.' for c in range(32)}))
    print(n,'files')
