"""Dialogue slices for translators.
  slices.py make           -> work/source/slices/NNN.txt (80 rows, scene order; '=' marks text already given earlier)
  slices.py merge          -> read work/translation/en/slices/NNN.txt ('n|English', '/' = line break, '\\/' = slash) -> msgs.json, opts.json
"""
from common import *
import re
OUT='work/source/slices'; IN=TR+'/slices'
def rows():
    S=load(SRC+'/scripts.json'); N=load(SRC+'/charaname.json'); seen={}; o=[]
    for r in S:
        if r['k']=='msg':
            sp=N[r['sp']] if isinstance(r['sp'],int) else r['sp']; k=('m',sp,r['jp'])
            if k not in seen: seen[k]=len(seen); o.append(dict(t='m',id=r['id'],sp=sp,jp=r['jp']))
        else:
            for j in r['opts']:
                k=('o',j)
                if j and k not in seen: seen[k]=len(seen); o.append(dict(t='o',id=r['id'],sp='CHOICE' if r['k']!='shop' else 'SHOP',jp=j))
    return o
if __name__=='__main__':
    R=rows()
    if sys.argv[1]=='make':
        os.makedirs(OUT,exist_ok=True); os.makedirs(IN,exist_ok=True); n=int(sys.argv[2]) if len(sys.argv)>2 else 80
        for k in range(0,len(R),n):
            L=[]; cur=''; sp=''
            for i,r in enumerate(R[k:k+n]):
                sc=r['id'].split('#')[0]
                if sc!=cur: L.append('# '+sc); cur=sc; sp=''
                L.append('%d%s|%s'%(k+i,' '+r['sp'] if r['sp']!=sp else '',r['jp'].replace('\n','/').replace('　',' '))); sp=r['sp']
            open('%s/%03d.txt'%(OUT,k//n),'w',encoding='utf-8').write('\n'.join(L)+'\n')
        print(len(R),'rows',(len(R)+n-1)//n,'slices')
    elif sys.argv[1]=='check':
        import fontbuild; from textenc import Enc
        E=Enc(fontbuild.build(rom().get('_Data/Font/Font.NFTR'))); bad=0
        for n in sys.argv[2:]:
            want=[int(l.split('|')[0].split(' ')[0]) for l in open('%s/%s.txt'%(OUT,n),encoding='utf-8') if l[0]!='#' and l.strip()]; have=[]
            for l in open('%s/%s.txt'%(IN,n),encoding='utf-8'):
                l=l.rstrip('\n')
                if not l or l[0]=='#': continue
                a,e=l.split('|',1); i=int(a); r=R[i]; have.append(i); e=e.replace('\\/','\0').replace('/','\n').replace('\0','/'); p=[]
                T=lambda t:re.findall(r'\{\w+\}',t)
                if sorted(T(e))!=sorted(T(r['jp'])): p.append('tokens %s want %s'%(T(e),T(r['jp'])))
                v=[x for x in T(e) if x[1]=='v']
                if v!=sorted(v): p.append('placeholder order')
                try:
                    c=re.sub(r'\{x\w+\}','',e); W=(220,3) if r['t']=='m' else (216,1); L=E.wrap(c,W[0])
                    if len(L)>W[1]: p.append('%d lines, max %d'%(len(L),W[1]))
                    if max(E.width(x) for x in L)>W[0]: p.append('word too wide')
                    if r['t']=='m' and len(E.msg(L))>246: p.append('too many bytes')
                except (KeyError,UnicodeEncodeError) as x: p.append('bad character %s'%x)
                if re.search(r'[\u3040-\u30ff\u4e00-\u9fff]',e): p.append('Japanese left')
                if not e.strip(): p.append('empty')
                if p: bad+=1; print(n,i,'; '.join(p),'|',e.replace('\n','/'))
            if have!=want: bad+=1; print(n,'rows missing',[x for x in want if x not in have][:20],'extra or out of order',[x for x in have if x not in want][:20])
        print('problems',bad)
    else:
        M=[];O=[];got=set()
        for f in sorted(os.listdir(IN)):
            for l in open(IN+'/'+f,encoding='utf-8'):
                l=l.rstrip('\n')
                if not l or l[0]=='#': continue
                a,e=l.split('|',1); i=int(a); r=R[i]; e=e.replace('\\/','\0').replace('/','\n').replace('\0','/')
                if i in got: print('dup',i,f)
                got.add(i); j=sorted(re.findall(r'\{\w+\}',r['jp'])); q=sorted(re.findall(r'\{\w+\}',e))
                if j!=q: print('TOKENS',i,j,q)
                (M if r['t']=='m' else O).append(dict(sp=r['sp'],jp=r['jp'],en=e) if r['t']=='m' else dict(jp=r['jp'],en=e))
        save(TR+'/msgs.json',M); save(TR+'/opts.json',O); print(len(got),'of',len(R),'rows;',', first gaps',[i for i in range(len(R)) if i not in got][:5])
