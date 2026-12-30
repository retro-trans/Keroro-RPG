"""Build the English ROM.  py -3.11 tools/build.py [version]"""
from common import *; import struct,time
from ndsfs import NDSRom; from armpatch import Prog,hooks; import fontbuild; from textenc import Enc,VAR
from scriptvm import VM; from scriptfile import split_archive,join_archive; from extract_scripts import parse,msg_parts,opt_fields,TEXTOPS
from extract_data import NAMES,INFO,S as SYS,movie,tutorial
from ndsrom import blz_decompress
# pixel width, max lines per surface (measured in game; see docs/text_format.md)
LIM={'msg':(220,3),'choice':(216,1),'select':(216,1),'shop':(216,1),'telop':(216,1),'chara':(82,1),'movie':(224,4),'info0':(212,4),'exinfo':(97,2),'info200':(150,1),'info236':(100,9),'info120':(150,1),
     'tutorial':(210,2),'guidetitle':(130,1),'guide':(226,8),'cardname':(96,1),'cardset':(200,1),'cardtext':(212,1),'cardeff':(110,1),'cardmsg':(214,3),'place':(120,1)}
class Tr:
    """translations: msgs.json (unique speaker+text), opts.json (option text), data.json; overrides by id win"""
    def __init__(s):
        s.err=[]; s.used=0; s.miss={}
        g=lambda n:load('%s/%s.json'%(TR,n)) if os.path.exists('%s/%s.json'%(TR,n)) else []
        s.id={}; s.msg={}; s.opt={}; s.dat={}
        for x in g('msgs'):
            if x.get('en'): s.msg[(x['sp'],x['jp'])]=x['en']
        for x in g('msgs_by_id'): s.id[x['id']]=x['en']
        for x in g('opts'):
            if x.get('en'): s.opt[x['jp']]=x['en']
        for x in g('data'):
            if x.get('en'): s.id[x['id']]=x['en']; s.dat.setdefault((x['k'],x['jp']),x['en'])
    def data(s,row):
        e=s.id.get(row['id']) or s.dat.get((row['k'],row['jp']))
        if e is None: s.miss[row['k']]=s.miss.get(row['k'],0)+1
        else: s.used+=1
        return e
    def bad(s,id,why,t): s.err.append((id,why,t))
    def fit(s,E,k,id,en,varw=72):
        w,n=LIM[k]; L=E.wrap(en,w,varw)
        for l in L:
            if E.width(l,varw)>w: s.bad(id,'%dpx>%d'%(E.width(l,varw),w),l)
        if len(L)>n: s.bad(id,'%d lines>%d'%(len(L),n),en)
        return L[:n]
def opts_cmd(op,d,f,s,e,T,E,id):
    of=opt_fields(op,d,f); tr=[T.opt.get(dec_msg(d[a:a+z])) for a,z in of]
    if any(t is None for t in tr): return None
    if op==0x68:
        a,z=of[0]; b=E.norm(tr[0]).encode('cp932'); return d[s:a-2]+struct.pack('<H',len(b))+b
    head=d[s:of[0][0]-1]; o=bytearray(head)
    for t in tr: T.fit(E,'choice',id,t); b=E.norm(t).encode('cp932'); o+=bytes([len(b)])+b
    return bytes(o)+b'\0'     # no furigana entries
# first global number of each item table (ranges from the program at 0x20519a8)
ITEMS=[(730,'RecipeData#%d'),(630,'CodeNameData#%d'),(570,'MaterialData#%d'),(420,'Card#%d.2'),(340,'EventItemData#%d'),(240,'GuardianData#%d'),(70,'WeaponData#%d'),(0,'ItemData#%d')]
def insw(E,T,m):
    """real pixel width of the names a message inserts: {placeholder number: width}"""
    ids=[]
    if m['A']: ids=['SkillData%02d#%d'%tuple(a) for a in m['A']]
    else: ids=[next(k%(v-b) for b,k in ITEMS if v>=b) for v in m['B']]
    o={}
    for i,k in enumerate(ids):
        en=T.id.get(k)
        if en:
            try: c=E.pack(en,8)
            except ValueError: continue
            o[i+1]=sum(E.f.width(g)[2] for g in c)+(E.width(' Card') if k.startswith('Card#') else 0) # the game adds " Card"
    return o
def scripts(r,out,E,T,names):
    vm=VM(); n=miss=0
    for nm in r.inv:
        if not(nm.startswith('_Data/Field/Script/') and nm.endswith('.dat')): continue
        raw=r.get(nm); arc=split_archive(raw); items=[]; ch=False
        for sn,d in (arc or [('',raw)]):
            base=nm[19:].replace('/Event.dat','')+(('/'+sn) if sn else ''); c,ok=parse(vm,d); o=bytearray(); p=0
            for i,(op,s,f,e) in enumerate(c):
                if op not in TEXTOPS: continue
                id='%s#%d'%(base,i)
                if op==0x21:
                    m=msg_parts(d,f); jp=dec_msg(m['text']); en=T.id.get(id) or T.msg.get((names[m['sp']],jp))
                    if en is None:
                        miss+=1; jp and T.bad(id,'untranslated',jp); continue
                    if sorted(VAR.findall(en))!=sorted(VAR.findall(jp)) or VAR.findall(en)!=sorted(VAR.findall(en)): T.bad(id,'placeholders',en)
                    t=E.msg(T.fit(E,'msg',id,en,insw(E,T,m) if '{v' in en else 72))
                    if len(t)>250: T.bad(id,'%d bytes'%len(t),en)
                    new=bytes([0x21,0,len(m['A'])])+b''.join(bytes(a) for a in m['A'])+bytes([len(m['B'])])+b''.join(struct.pack('<H',x) for x in m['B'])+bytes([m['sp']])+struct.pack('<H',len(t))+t
                else:
                    new=opts_cmd(op,d,f,s,e,T,E,id)
                    if new is None: miss+=1; T.bad(id,'untranslated option',str([dec_msg(d[a:a+z]) for a,z in opt_fields(op,d,f)])); continue
                o+=d[p:s]+new; p=e; n+=1; ch=True
            items.append((sn,bytes(o)+d[p:]))
        if ch: out[nm]=join_archive(items) if arc else items[0][1]
    return n,miss
def data(r,out,E,T,P):
    rows={}; 
    for x in load(SRC+'/data.json'): rows.setdefault(x['f'],[]).append(x)
    for fn,R in rows.items():
        k0=R[0]['k']
        if k0=='exe':
            for x in R:
                en=T.data(x)
                if en is None: continue
                b=E.norm(en).encode('cp932')+b'\0'; ov=None if fn=='arm9' else int(fn[2:]); room=len(x['jp'].encode('cp932'))+1; room=(room+3)&~3
                if len(b)<=room: P.put(ov,x['o'],b.ljust(room,b'\0'),why='str')
                else:
                    a=P.addstr(b)
                    for q in x['ctx'].split(','): m,h=q.split(':'); P.put(None if m=='arm9' else int(m[2:]),int(h,16),struct.pack('<I',a),struct.pack('<I',x['o']),'strptr')
            continue
        b=bytearray(r.get(fn))
        if k0 in('name','info0','info200','info236','info120','cardname','cardset','cardtext','cardeff'):
            for x in R:
                en=T.data(x)
                if en is None: continue
                if x['k']=='cardname': # second copy as glyph numbers, shown when a script inserts the card's name; length at +54 of the record
                    try:
                        try: c=E.pack(en,8)
                        except ValueError: c=E.pack(re.sub(r' (\d)$',r'\1',en),8)
                        o=x['o']+20; b[o:o+32]=struct.pack('<%dH'%len(c),*c).ljust(32,b'\0'); b[o+32]=len(c)
                    except ValueError as ex: T.bad(x['id'],str(ex),en)
                if x['id'].endswith('.120') and x['k']=='info120' and T.id.get(re.sub(r'Info(\d*)#(\d+)\.120',r'Data\1#\2',x['id']))==en: # same, skills
                    b[x['o']:x['o']+x['n']]=bytes(x['n']); continue
                if k0!='name' and x['id'].endswith('.200') and x['k']=='info200': # second name (kanji form): the game hides an empty one
                    mn=T.id.get(re.sub(r'Info#(\d+)\.200',r'Data#\1',x['id']))
                    if mn==en or x['id'].startswith('StrategyInfo'): b[x['o']:x['o']+x['n']]=bytes(x['n']); continue
                if x['enc']=='gi':
                    try: c=E.pack(en,x['n'])
                    except ValueError as ex: T.bad(x['id'],str(ex),en); continue
                    o=x['o']; b[o:o+2*x['n']]=struct.pack('<%dH'%len(c),*c).ljust(2*x['n'],b'\0')
                    if 'Enemy' in fn: struct.pack_into('<H',b,o-4,len(c))
                    else:
                        t=fn[len(SYS):-4]; lo=NAMES[t][3]
                        if '@2' in x['id']: lo=34
                        if lo is not None: b[o+lo]=(b[o+lo]&0xf0|len(c)) if t.startswith('SkillData') else len(c)
                else:
                    s='\n'.join(T.fit(E,'exinfo' if x['id'].startswith('GuardianExSkillInfo') and x['k']=='info0' else x['k'],x['id'],en)).encode('cp932')
                    if len(s)>=x['n']: T.bad(x['id'],'%d bytes>=%d'%(len(s),x['n']),en); s=s[:x['n']-1]
                    b[x['o']:x['o']+x['n']]=s.ljust(x['n'],b'\0')
        elif k0=='movie':
            o=bytearray(); p=0; it=movie(b)
            for x,(q,nm,to,tl) in zip(R,it):
                en=T.data(x)
                if en is None: continue
                L=T.fit(E,'movie',x['id'],en); t='\n'.join(L).encode('cp932'); sp=E.norm(T.dat.get(('moviename',nm),nm)).encode('cp932')
                o+=b[p:q]+bytes([len(L),len(sp)])+sp+struct.pack('<H',len(t))+t; p=to+tl
            b=o+b[p:]
        elif k0=='tutorial':
            o=bytearray([b[0]])
            for x,(h,L,Rb) in zip(R,tutorial(b)):
                en=T.data(x)
                if en is not None: # proportional since the overlay 1 hook in armpatch.py; key hints use a 132 px window
                    W=E.wrap(en,130 if h[3]==1 else 214)
                    if len(W)>2: T.bad(x['id'],'tutorial %d lines>2'%len(W),en)
                    L=[[E.f.enc[int.from_bytes(c.encode('cp932'),'big')][0] for c in E.norm(l)] for l in W[:2]]; Rb=[]
                o+=h+bytes([len(L)])+b''.join(bytes([len(l)])+struct.pack('<%dH'%len(l),*l) for l in L)+bytes([len(Rb)])+b''.join(Rb)
            b=o
        elif k0 in('guidetitle','guide'):
            n=u32(b,0); tt={x['id']:x for x in R}; hd=bytearray(b[:4+40*n]); pg=bytearray(); sl=bytearray(); np=sum(u16(b,6+40*i) for i in range(n)); base=4+40*n+8*np
            for i in range(n):
                e=4+40*i; x=tt['Guide#%d'%i]; en=T.data(x)
                if en: hd[e+4:e+36]=T.fit(E,'guidetitle',x['id'],en)[0].encode('cp932').ljust(32,b'\0')[:32]
                po=u32(b,e+36); struct.pack_into('<I',hd,e+36,4+40*n+len(pg))
                for p in range(u16(b,e+2)):
                    nl,lo=u32(b,po+8*p),u32(b,po+8*p+4); slots=[bytes(b[lo+132*q:lo+132*q+132]) for q in range(nl)]; x=tt.get('Guide#%d.%d'%(i,p)); en=T.data(x) if x else None
                    if en:
                        r0=int(x['ctx'].split('|')[0]); L=T.fit(E,'guide',x['id'],en); 
                        if r0+len(L)>8: 
                            r0=min(r0,max(0,8-len(L))) if not any(u16(s,2)==0 for s in slots) else r0
                            if r0+len(L)>8: T.bad(x['id'],'%d rows'%(r0+len(L)),en)
                        slots=[s for s in slots if u16(s,2)==0]
                        for q,l in enumerate(L):
                            if l: 
                                c=l.encode('cp932')
                                if len(c)>127: T.bad(x['id'],'%d bytes row'%len(c),l)
                                slots.append(struct.pack('<HH',r0+q,1)+c[:127].ljust(128,b'\0'))
                    pg+=struct.pack('<II',len(slots),base+len(sl)); sl+=b''.join(slots)
            b=hd+pg+sl
        elif k0=='cardmsg':
            n=u32(b,0); hd=bytearray(b[:4+8*n]); bd=bytearray()
            for i,x in enumerate(R):
                o=u32(b,8+8*i); en=T.data(x); s='\n'.join(T.fit(E,'cardmsg',x['id'],en)).encode('cp932') if en else x['jp'].encode('cp932')
                s+=b'\0'; s=s.ljust((len(s)+3)&~3,b'\0'); struct.pack_into('<I',hd,8+8*i,len(hd)+len(bd)); bd+=b[o:o+4]+s
            b=hd+bd
        elif k0=='place':
            o=bytearray(b[:4])
            for x in R:
                en=T.data(x); s=T.fit(E,'place',x['id'],en)[0].encode('cp932') if en else x['jp'].encode('cp932'); o+=struct.pack('<H',len(s))+s
            b=o
        out[fn]=bytes(b)
def enemyskills(r,out,E,T):
    """EnemyData: 248 records of 0x284 bytes from +8, each with ten 36-byte moves from +272: name of 8 glyph numbers, its length in the byte at name-5"""
    fn='_Data/Battle/Enemy/EnemyData.dat'; b=bytearray(out.get(fn) or r.get(fn)); from nftr import Font; F=Font(r.get('_Data/Font/Font.NFTR')); inv={g:c for c,(g,_) in F.enc.items()}
    M={re.sub('[\u3000・]','',x['jp']):x['en'] for x in load(TR+'/data.json') if x['id'].startswith(('SkillData','SupportData'))}; M.update(load(TR+'/parts/enemyskills.json')); n=0
    for k in range(248):
        for j in range(10):
            o=8+0x284*k+272+36*j; g=[u16(b,o+2*i) for i in range(8)]; g=g[:g.index(0)] if 0 in g else g
            if not g: continue
            jp=''.join(inv[x].to_bytes(2,'big').decode('cp932') for x in g); assert b[o-5]==len(g),(k,j,jp)
            en=M.get(jp.replace('・',''))
            if en is None: T.bad('EnemySkill#%d.%d'%(k,j),'untranslated',jp); continue
            c=E.pack(en,8); b[o:o+16]=struct.pack('<%dH'%len(c),*c).ljust(16,b'\0'); b[o-5]=len(c); n+=1
    out[fn]=bytes(b); print('enemy moves',n)
def charanames(r,out,E,T,names):
    fn='_Data/Field/System/CharaNameData/CharaName.dat'; b=r.get(fn); o=bytearray(b[:2])
    for i,nm in enumerate(names):
        en=T.dat.get(('chara',nm)); s=(T.fit(E,'chara','CharaName#%d'%i,en)[0] if en else nm).encode('cp932')
        if len(s)>24: T.bad('CharaName#%d'%i,'%d bytes>24'%len(s),en); s=s[:24]
        o+=bytes([len(s)])+s
    out[fn]=bytes(o)
def main(ver):
    t0=time.time(); r=rom(); N=NDSRom(r.d); F=fontbuild.build(r.get('_Data/Font/Font.NFTR')); T=Tr(); names=load(SRC+'/charaname.json')
    kan=sorted(g for c,(g,_) in F.enc.items() if c>=0x989f); spare=kan[:18]; E=Enc(F,kan[18:][::-1]); out={}
    ov={}
    for o in r.overlays9():
        b=r.file(o[6]); ov[o[0]]=blz_decompress(b) if o[7]>>24&1 else b
    P=Prog(r.d[r.arm9_off:r.arm9_off+r.arm9_size],ov); hooks(P,F,spare)
    print('script commands %d, untranslated %d'%scripts(r,out,E,T,names)); data(r,out,E,T,P); enemyskills(r,out,E,T); charanames(r,out,E,T,names); print('data rows',T.used,'untranslated',T.miss,'packed cells',len(E.cells))
    try:
        import images
    except ImportError: images=None
    if images: images.apply(r,out,F)
    import logo; logo.apply(r,out)
    import artwork; artwork.apply(r,out)
    import mapart; mapart.apply(r,out)
    out['_Data/Font/Font.NFTR']=bytes(F.b)
    for k,v in out.items():
        if v!=r.get(k): N.replace(r.inv[k],v)
    for i,o in enumerate(r.overlays9()):
        N.replace(o[6],bytes(P.o[o[0]])); struct.pack_into('<I',N.ovt9,32*i+28,0)
    from ndsfs import crc16; s='Keroro RPG\nKnights, Warriors & Legendary Pirates\nNamco Bandai Games'.encode('utf-16le')
    def banner(b):
        B=bytearray(b)
        for i in range(6): B[0x240+256*i:0x340+256*i]=s+bytes(256-len(s))
        struct.pack_into('<H',B,2,crc16(bytes(B[0x20:0x840]))); return bytes(B)
    N.banner=banner(N.banner); q='_Data/Banner/Banner.bnr'; N.replace(r.inv[q],banner(r.get(q)))
    a=P.finish(); os.makedirs('work/output',exist_ok=True); outp='work/output/Keroro_RPG_EN_v%s.nds'%ver; N.save(outp,a)
    save('work/output/build_errors.json',T.err); print('errors',len(T.err),'arm9',hex(len(a)),'itcm used',len(P.extra),outp,'%.1fs'%(time.time()-t0))
    for e in T.err[:12]: print('  ',e)
if __name__=='__main__': main(sys.argv[1] if len(sys.argv)>1 else '0.1.0')
