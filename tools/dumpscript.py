"""Disassemble a field script.  py -3.11 tools/dumpscript.py <path regex> [sub regex] [-n maxcommands] ; -g <opcode name regex> greps commands over all scripts"""
from common import *; import sys
from scriptvm import VM; from scriptfile import split_archive; from extract_scripts import parse
def subs(r,f):
    b=r.get(f)
    try: return split_archive(b) or [('single',b)]
    except Exception: return []
def show(vm,d,c): 
    o,p,F,e=c; v=[]
    for q,n in F: v.append(d[q:q+n].decode('cp932','replace') if n>4 else str(int.from_bytes(d[q:q+n],'little')))
    return '%02x %-22s %s'%(o,vm.names[o].lstrip('0123456789')[7:],' '.join(v))
if __name__=='__main__':
    r=rom(); vm=VM(); g=sys.argv.index('-g') if '-g' in sys.argv else 0
    fs=[f for f in sorted(r.inv) if '/Field/Script/' in f and (g or re.search(sys.argv[1],f))]
    for f in fs:
        for s in subs(r,f):
            nm,d=s[0],s[-1]
            if not g and len(sys.argv)>2 and sys.argv[2]!='-n' and not re.search(sys.argv[2],str(nm)): continue
            c,ok=parse(vm,d)
            if g:
                for x in c:
                    t=show(vm,d,x)
                    if re.search(sys.argv[g+1],t): print(f[20:],nm,t[:170])
            else:
                print('##',f,nm,len(c),ok); m=int(sys.argv[sys.argv.index('-n')+1]) if '-n' in sys.argv else 60
                for x in c[:m]: print('  ',show(vm,d,x)[:190])
