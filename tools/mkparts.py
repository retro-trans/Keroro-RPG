"""Merge translation parts (work/translation/en/parts) into data.json / opts.json. Pipe lists follow table order."""
from common import *
P=TR+'/parts/'; D=load(SRC+'/data.json'); by={}
for r in D: by.setdefault(r['id'].split('#')[0],[]).append(r)
out={}; names=load(SRC+'/charaname.json')
for fn in sorted(os.listdir(P)):
    if not fn.endswith('.txt'): continue
    cur=None
    for l in open(P+fn,encoding='utf-8').read().split('\n'):
        if l.startswith('## '): cur=l[3:].strip(); continue
        if not l.strip() or not cur: continue
        v=l.split('|')
        if cur=='CharaName':
            assert len(v)==len(names),(cur,len(v),len(names))
            for i,(a,b) in enumerate(zip(names,v)): 
                if a: out['CharaName#%d'%i]=dict(id='CharaName#%d'%i,k='chara',jp=a,en=b)
            continue
        assert len(v)==len(by[cur]),(cur,len(v),len(by[cur]))
        for r,e in zip(by[cur],v): out[r['id']]=dict(id=r['id'],k=r['k'],jp=r['jp'],en=e)
J={r['id']:r for r in D}
for fn in sorted(os.listdir(P)):
    if fn=='enemyskills.json': continue   # read by build.py
    if fn.endswith('.json'):
        for k,e in load(P+fn).items():
            if k.startswith('moviename:'): out[k]=dict(id=k,k='moviename',jp=k[10:],en=e); continue
            r=J[k]; out[k]=dict(id=k,k=r['k'],jp=r['jp'],en=e)
for fn in sorted(os.listdir(P)):
    if fn.endswith('.kv'):   # '## prefix#%s.suffix' then 'n|text', '/' = line break (r'\/' keeps a slash)
        cur=None
        for l in open(P+fn,encoding='utf-8').read().split('\n'):
            if l.startswith('## '): cur=l[3:].strip()
            elif l.strip():
                a,e=l.split('|',1); k=cur%a; r=J[k]; e=e.replace('\\/','\0').replace('/','\n').replace('\0','/')
                out[k]=dict(id=k,k=r['k'],jp=r['jp'],en=e)
save(TR+'/data.json',list(out.values())); print(len(out),'data rows; missing by kind:',end=' ')
have={(x['k'],x['jp']) for x in out.values()}; import collections
print(dict(collections.Counter(r['k'] for r in D if r['id'] not in out and (r['k'],r['jp']) not in have)))
