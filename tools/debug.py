"""Text inspection for the English build.
  debug.py find "<regex>"      English or Japanese text -> row, speaker, scenes (record IDs)
  debug.py show <scene>        every record of one script in order, e.g. show Twn_08/Idx_03/826.dat
  debug.py preview <row>[,..]  make work/output/test/preview.nds: New Game jumps straight to those rows
  debug.py check <rom>         read a built ROM back: compare every record with the translation, list Japanese left,
                               bad placeholders, lines over the width or line limit
Row numbers are those of work/translation/en/slices/*.txt."""
from common import *; import sys,re,os,subprocess,collections
from scriptvm import VM; from extract_scripts import parse,msg_parts,opt_fields,subs,TEXTOPS
from nftr import Font; from textenc import Enc
KANA=re.compile(r'[\u3041-\u3096\u30a1-\u30fa\u4e00-\u9fff]')
P='_Data/Field/Script/'
def nl(t): return re.sub(r'\s+',' ',t.replace('\u3000',' ').replace('/',' ')).strip()
def scenes():
    d=collections.defaultdict(list)
    for x in load(SRC+'/scripts.json'):
        if x['k']=='msg': d[nl(x['jp'])].append(x['id'])
    return d
def plain(b):
    """script bytes -> text with {vN}/{xNN}; voice marks 13/14 dropped"""
    o='';i=0
    while i<len(b):
        c=b[i]
        if c==0x1b:
            n=b[i+1]
            if n==0x12: o+='{v%d}'%b[i+3]; i+=4; continue
            if n not in(0x13,0x14): o+='{x%02x}'%n
            i+=2; continue
        if c>=0x81 and not 0xa0<=c<0xe0: o+=b[i:i+2].decode('cp932','replace'); i+=2; continue
        if c==0: break
        o+=bytes([c]).decode('cp932','replace'); i+=1
    return o
def records(r):
    vm=VM()
    for nm in sorted(r.inv):
        if not(nm.startswith(P) and nm.endswith('.dat')): continue
        for sn,d in subs(r.get(nm)):
            base=nm[len(P):].replace('/Event.dat','')+(('/'+sn) if sn else ''); c,ok=parse(vm,d)
            if not ok: yield base,'irregular',None,d; continue
            for i,(op,s,f,e) in enumerate(c):
                if op==0x21: yield '%s#%d'%(base,i),'msg',None,msg_parts(d,f)['text']
                elif op in TEXTOPS:
                    for j,(a,z) in enumerate(opt_fields(op,d,f)): yield '%s#%d'%(base,i),TEXTOPS[op],j,d[a:a+z]
def openrom(p):
    r=Rom(p); r.inv={n:i for i,n in r.names.items()}; r.get=lambda n:r.file(r.inv[n]); return r
def namew(enc,TT,build,x):
    """plain letter widths of the names a message inserts (packed cells are never wider than this plus 1 px a cell)"""
    ids=['SkillData%02d#%d'%tuple(a) for a in x['A']] or [next(k%(v-b) for b,k in build.ITEMS if v>=b) for v in x['B']]
    return [enc.width(TT.id.get(k,''))+(enc.width(' Card') if k.startswith('Card#') else 0) if TT.id.get(k) else 100 for k in ids]
def check(p):
    import build; r=openrom(p); enc=Enc(Font(r.get('_Data/Font/Font.NFTR'))); TT=build.Tr()
    real=lambda x:{i+1:w for i,w in enumerate(namew(enc,TT,build,x))}
    src={x['id']:x for x in load(SRC+'/scripts.json')}
    M={(x['sp'],x['jp']):x['en'] for x in load(TR+'/msgs.json')}; O={x['jp']:x['en'] for x in load(TR+'/opts.json')}
    n=collections.Counter(); bad=collections.defaultdict(list)
    for id,k,j,b in records(r):
        if k=='irregular': bad['irregular script'].append(id); continue
        t=plain(b); n[k]+=1; x=src.get(id)
        if not x: bad['no source record'].append(id); continue
        jp=x['jp'] if k=='msg' else x['opts'][j]; en=M.get((x['sp'],jp)) if k=='msg' else O.get(jp)
        if KANA.search(t): bad['japanese left'].append((id,t[:40]))
        if en is None: 
            if jp.strip(): bad['no translation'].append((id,jp[:30]))
            continue
        if nl(enc.norm(t))!=nl(enc.norm(en)): bad['differs from translation'].append((id,t[:60],en[:60]))
        if re.findall(r'\{v\d\}',t)!=re.findall(r'\{v\d\}',jp) or sorted(re.findall(r'\{x..\}',t))!=sorted(re.findall(r'\{x..\}',jp)): bad['placeholders'].append((id,t[:60]))
        L=t.split('\n'); lim=(220,3) if k=='msg' else (216,1)
        if len(L)>lim[1] or max(enc.width(l,real(x) if '{v' in t else 72) for l in L)>lim[0]: bad['too wide or too many lines'].append((id,t[:80]))
        if k=='msg' and len(b)>250: bad['too many bytes'].append(id)
    print('records read back:',dict(n),'of',len(src))
    for k,v in bad.items(): print('%-28s %d'%(k,len(v))); [print('    ',x) for x in v[:12]]
    return bad
if __name__=='__main__':
    a=sys.argv[1:]
    if len(a)<2: sys.exit(__doc__)
    if a[0]=='check': check(a[1])
    elif a[0]=='find':
        from rows import J,E; S=scenes(); k=0
        for n in sorted(E):
            if re.search(a[1],E[n],re.I) or re.search(a[1],nl(J[n][1])):
                print(n,J[n][0],'|',E[n],'|',' '.join(S.get(nl(J[n][1]),[])[:4])); k+=1
                if k==60: print('... more'); break
    elif a[0]=='show':
        from rows import J,E; T={(J[n][0],nl(J[n][1])):n for n in J}
        for x in load(SRC+'/scripts.json'):
            if x['id'].split('#')[0]==a[1]:
                if x['k']=='msg': n=T.get((x['sp'],nl(x['jp']))); print(x['id'].split('#')[1],n,x['sp'],'|',E.get(n))
                else: print(x['id'].split('#')[1],x['k'],x['opts'])
    elif a[0]=='preview':
        os.makedirs('work/output/test',exist_ok=True); import glob
        rom_=max((f for f in glob.glob('work/output/*.nds')),key=os.path.getmtime)
        subprocess.run([sys.executable,'tools/testrom.py',rom_,'work/output/test/preview.nds','2e 12 3','2f','say '+a[1]],check=True)
