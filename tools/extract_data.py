"""Extract every non-script text source into work/source/text/data.json.
Row: {id, k(kind), f(file), o(offset), n(max bytes incl. terminator, 0 = relocatable), enc 'sj'|'gi', jp, ctx}"""
from common import *
from nftr import Font
S='_Data/System/'
# name tables: file -> (record size, header, name cells, length-byte offset)
NAMES={'CodeNameData/CodeNameData':(40,2,8,23),'EventItemData/EventItemData':(28,2,8,23),'GuardianData/GuardianData':(44,2,8,23),'GuardianExSkillData/GuardianExSkillData':(24,2,8,20),
 'ItemData/ItemData':(36,2,8,23),'MaterialData/MaterialData':(24,2,8,23),'RecipeData/RecipeData':(52,2,8,23),'SupportData/SupportData':(28,2,8,22),'WeaponData/WeaponData':(32,2,8,23),'StrategyData/StrategyData':(48,2,16,32),'StrategyData/StrategyData@2':(36,244,16,34)}
for i in range(5): NAMES['SkillData/SkillData%02d'%i]=(38,8,8,35)
INFO={'CodeNameData/CodeNameInfo':(236,(0,200)),'EventItemData/EventItemInfo':(236,(0,200)),'ItemData/ItemInfo':(236,(0,200)),'MaterialData/MaterialInfo':(236,(0,200)),'RecipeData/RecipeInfo':(236,(0,200)),
 'SupportData/SupportInfo':(236,(0,200)),'WeaponData/WeaponInfo':(236,(0,200)),'StrategyData/StrategyInfo':(236,(0,200)),'GuardianData/GuardianInfo':(492,(0,200,236)),'GuardianExSkillData/GuardianExSkillInfo':(120,(0,))}
for i in range(5): INFO['SkillData/SkillInfo%02d'%i]=(156,(0,120))
def z(b,o,n): return bytes(b[o:o+n]).split(b'\0')[0]
def sj(b): return b.decode('cp932')
def movie(b):
    """-> list of (offset of the line-count byte, name, text offset, text length)"""
    p=0;out=[]
    while p<len(b)-6:
        if b[p]==0xdc and 0<b[p+1]<6 and 0<b[p+2]<24:
            q=p+3+b[p+2]; l=u16(b,q)
            if 0<l<200 and b[q+2+l:q+4+l]==b'\x52\0':
                out.append((p+1,sj(b[p+3:q]),q+2,l)); p=q+2+l; continue
        p+=1
    return out
def tutorial(b):
    p=1; R=[]
    for _ in range(b[0]):
        h=b[p:p+8]; n=b[p+8]; p+=9; L=[]
        for _ in range(n): c=b[p]; L.append([u16(b,p+1+2*i) for i in range(c)]); p+=1+2*c
        m=b[p]; p+=1; Rb=[]
        for _ in range(m): c=b[p+2]; Rb.append(b[p:p+3+2*c]); p+=3+2*c
        R.append((h,L,Rb))
    assert p==len(b),(p,len(b)); return R
def exe_strings():
    """Null-terminated SJIS strings referenced by a 32-bit pointer. -> {(mod,addr):(text,[ref (mod,off)])}"""
    mods={'arm9':(open('work/source/rom/arm9_dec.bin','rb').read(),0x2000000)}
    for i in range(8): mods['ov%d'%i]=(open('work/source/rom/ovl_%03d.bin'%i,'rb').read(),0x2181ce0)
    ok=re.compile('[\\x20-\\x7e\\n\u3000-\u303f\u3041-\u30ff\u4e00-\u9fff\uff01-\uff9f×○●…△□◎☆★→←↑↓℃±‘’“”]+$')
    out={}
    for m,(d,base) in mods.items():
        for o in range(0,len(d)-3,4):
            a=u32(d,o)
            for m2 in ([m,'arm9'] if m!='arm9' else ['arm9']):
                e,b2=mods[m2]
                if b2<=a<b2+len(e) :
                    s=z(e,a-b2,300)
                    if len(s)<2 or not any(c>=0x81 for c in s): break
                    try: t=sj(s)
                    except UnicodeDecodeError: break
                    if re.search('[ｦ-ﾟ]',t) and not re.search('[ｦ-ﾟ]{2}',t): break # code, not text
                    if not ok.match(t) or (len(t)<2 and t not in '技魔') : break
                    if a>b2 and e[a-b2-1]!=0 and (len(t)<3 or len(re.findall('[ぁ-んァ-ヶｦ-ﾟ]',t))<2 and not re.search('[！？]$',t)): break
                    if not re.search(r'[ぁ-んァ-ヶｦ-ﾟ]',t) and (len(t)<2 or len(s)%4==0 and e[a-b2+len(s)]!=0): break
                    out.setdefault((m2,a),(t,[]))[1].append((m,o+(0x2000000 if m=='arm9' else 0x2181ce0))); break
    return out
def main():
    r=rom(); f=Font(r.get('_Data/Font/Font.NFTR')); rows=[]
    def gi(v): return ''.join(f.char(x) for x in v)
    def add(id,k,fl,o,n,enc,jp,ctx=''): 
        if jp: rows.append(dict(id=id,k=k,f=fl,o=o,n=n,enc=enc,jp=jp,ctx=ctx))
    for t,(sz,h,c,lo) in NAMES.items():
        fn=S+t.split('@')[0]+'.dat'; b=r.get(fn)
        for i in range(5 if t=='StrategyData/StrategyData' else 25 if t.startswith('SkillData') else (len(b)-h)//sz):
            o=h+i*sz; v=[u16(b,o+2*j) for j in range(c)]
            if lo is not None: assert (b[o+lo]&15 if 'SkillData/' in t and 'Ex' not in t else b[o+lo])==len([x for x in v if x]),(t,i,b[o+lo],gi(v))
            while v and v[-1]==0: v.pop()
            add('%s#%d'%(t.split('/')[1],i),'name',fn,o,c,'gi',gi(v))
    fn='_Data/Battle/Enemy/EnemyData.dat'; b=r.get(fn)
    for i in range(248):
        o=2+644*i+6 if i else 8; n=u16(b,o-4) if False else None
        o=2+644*i; ln=u16(b,o+2); v=[u16(b,o+6+2*j) for j in range(8)]; assert ln==len([x for x in v if x]),(i,ln,gi(v))
        add('EnemyData#%d'%i,'name',fn,o+6,8,'gi',gi(v[:ln]))
    for t,(sz,fs) in INFO.items():
        fn=S+t+'.dat'; b=r.get(fn)
        for i in range(len(b)//sz):
            for j,x in enumerate(fs):
                n=(list(fs)+[sz])[j+1]-x; add('%s#%d.%d'%(t.split('/')[1],i,x),'info%d'%x,fn,i*sz+x,n,'sj',sj(z(b,i*sz+x,n)))
    fn='_Data/ScriptMovie/Script/000.dat'; b=r.get(fn)
    for i,(p,nm,o,l) in enumerate(movie(b)): add('Movie#%d'%i,'movie',fn,o,0,'sj',sj(b[o:o+l]),nm)
    for k in(1,2,3):
        fn='_Data/Battle/Tutorial/%02d.dat'%k; b=r.get(fn)
        for i,(h,L,Rb) in enumerate(tutorial(b)): add('Tutorial%d#%d'%(k,i),'tutorial',fn,i,0,'gi','\n'.join(gi(l) for l in L),h.hex())
    fn='_Data/GuideBook/dat/GuideData.dat'; b=r.get(fn)
    for i in range(u32(b,0)):
        e=4+40*i; t=sj(z(b,e+4,32)); add('Guide#%d'%i,'guidetitle',fn,e+4,32,'sj',t); po=u32(b,e+36)
        for p in range(u16(b,e+2)):
            nl,lo=u32(b,po+8*p),u32(b,po+8*p+4); L={}; im=[]
            for q in range(nl):
                x=lo+132*q
                if u16(b,x+2): L[u16(b,x)]=sj(z(b,x+4,128))
                else: im.append(b[x:x+132].split(b'\0\0\0\0')[0].hex())
            k=sorted(L); add('Guide#%d.%d'%(i,p),'guide',fn,po+8*p,0,'sj','\n'.join(L.get(q,'') for q in range(k[0],k[-1]+1)) if k else '','%d|%s|%s'%(k[0] if k else 0,t,','.join(im)))
    fn='_Data/CardGame/dat/CardData.dat'; b=r.get(fn)
    for i in range(147):
        e=4+216*i; nm=sj(z(b,e+2,17))
        for x,n,k in((2,17,'cardname'),(84,37,'cardset'),(121,37,'cardtext'),(158,37,'cardtext')): add('Card#%d.%d'%(i,x),k,fn,e+x,n,'sj',sj(z(b,e+x,n)),nm)
    e=4+147*216
    for m in re.finditer(rb'[\x81-\xfcA-Z][^\0]+',b[e:]):
        try: add('CardEff#%d'%(m.start()//25),'cardeff',fn,e+m.start(),20,'sj',sj(m[0]))
        except UnicodeDecodeError: pass
    fn='_Data/CardGame/dat/CardMessageList.dat'; b=r.get(fn)
    for i in range(u32(b,0)):
        ty,o=u32(b,4+8*i),u32(b,8+8*i); add('CardMsg#%d'%i,'cardmsg',fn,o,0,'sj',sj(z(b,o+4,400)),'%d %x'%(ty,u32(b,o)))
    for t in('TownID','DungeonID','EventID'):
        fn='_Data/Field/System/MapID/%s.dat'%t; b=r.get(fn); p=4
        for i in range(u32(b,0)): n=u16(b,p); add('%s#%d'%(t,i),'place',fn,p,0,'sj',sj(b[p+2:p+2+n])); p+=2+n
        assert p==len(b),(t,p,len(b))
    for (m,a),(t,refs) in sorted(exe_strings().items()): add('%s:%x'%(m,a),'exe',m,a,0,'sj',t,','.join('%s:%x'%x for x in refs))
    save(SRC+'/data.json',rows)
    import collections; C=collections.Counter(x['k'] for x in rows); print(dict(C),len(rows),'chars',sum(len(x['jp']) for x in rows))
if __name__=='__main__': main()
