"""load all dialogue rows: J[n]=(speaker,jp), E[n]=en, F[n]=slice file"""
import glob,re
J={};E={};F={}
for f in sorted(glob.glob('work/source/slices/*.txt')):
    sp=''
    for l in open(f,encoding='utf-8'):
        if l[0]=='#': sp=''
        m=re.match(r'(\d+)( [^|]*)?\|(.*)',l.rstrip('\n'))
        if m: sp=(m[2].strip() if m[2] is not None else sp); J[int(m[1])]=(sp,m[3])
for f in sorted(glob.glob('work/translation/en/slices/*.txt')):
    for l in open(f,encoding='utf-8'):
        m=re.match(r'(\d+)\|(.*)',l.rstrip('\n'))
        if m: E[int(m[1])]=m[2]; F[int(m[1])]=f
def fix(ch):
    """ch: {row: new english} written back to the slice files"""
    by={}
    for k,v in ch.items(): by.setdefault(F[k],{})[k]=v
    for f,d in by.items():
        L=open(f,encoding='utf-8').read().split('\n')
        for i,l in enumerate(L):
            m=re.match(r'(\d+)\|',l)
            if m and int(m[1]) in d: L[i]=m[1]+'|'+d[int(m[1])]
        open(f,'w',encoding='utf-8',newline='\n').write('\n'.join(L))
    print('fixed',len(ch))
