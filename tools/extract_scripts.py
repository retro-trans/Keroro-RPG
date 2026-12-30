"""Extract field-script text -> work/source/text/scripts.json (local, Japanese)."""
from common import *; from scriptvm import VM; from scriptfile import split_archive
import struct,collections
TEXTOPS={0x21:'msg',0x36:'choice',0xb3:'select',0x6a:'shop',0x68:'telop'}
def subs(b): return split_archive(b) or [('',b)]
def parse(vm,d):
    """-> list of (op,start,fields,end), ok flag"""
    n=struct.unpack_from('<H',d,0)[0]; p=2; c=[]
    try:
        for _ in range(n):
            q=vm.parse(d,p)
            if q is None or q[4]: return c,False
            c.append((q[0],p,q[2],q[3])); p=q[3]
    except Exception: return c,False
    return c,p==len(d)
def msg_parts(d,f):
    k=d[f[0][0]]; g=f[1+k:]; na=d[g[0][0]]; A=[(d[g[1+2*i][0]],d[g[2+2*i][0]]) for i in range(na)]; g=g[1+2*na:]
    nb=d[g[0][0]]; B=[u16(d,g[1+i][0]) for i in range(nb)]; g=g[1+nb:]
    return dict(ruby=k,A=A,B=B,sp=d[g[0][0]],text=d[g[2][0]:g[2][0]+g[2][1]] if len(g)>2 else b'')
def opt_fields(op,d,f):
    """(offset,length) of the option strings of a choice/select/shop/telop command"""
    if op==0x68: return [f[-1]]
    n=d[f[0][0]]; h=1
    return [f[h+n+2*j+1] for j in range(n)]
if __name__=='__main__':
    r=rom(); vm=VM(); rows=[]; bad=[]; b=r.get('_Data/Field/System/CharaNameData/CharaName.dat')
    n=b[0]|b[1]<<8; p=2; names=[]
    while p<len(b): names.append(b[p+1:p+1+b[p]].decode('cp932')); p+=1+b[p]
    print(n,len(names)); save(SRC+'/charaname.json',names)
    for nm in sorted(r.inv):
        if not(nm.startswith('_Data/Field/Script/') and nm.endswith('.dat')): continue
        for sn,d in subs(r.get(nm)):
            c,ok=parse(vm,d); base=nm[19:].replace('/Event.dat','')+(('/'+sn) if sn else '')
            if not ok: bad.append(base)
            for i,(op,s,f,e) in enumerate(c):
                if op not in TEXTOPS: continue
                if op==0x21:
                    m=msg_parts(d,f); rows.append(dict(id='%s#%d'%(base,i),k='msg',sp=names[m['sp']] if m['sp']<len(names) else str(m['sp']),A=m['A'],B=m['B'],jp=dec_msg(m['text'])))
                else:
                    rows.append(dict(id='%s#%d'%(base,i),k=TEXTOPS[op],opts=[dec_msg(d[a:a+z]) for a,z in opt_fields(op,d,f)]))
    save(SRC+'/scripts.json',rows); print(len(rows),'rows; irregular:',bad)
    u=collections.Counter((x['sp'],x['jp']) for x in rows if x['k']=='msg'); print('unique msgs',len(u),'chars',sum(len(t) for _,t in u),'all chars',sum(len(t)*c for (_,t),c in u.items()))
    print(collections.Counter(x['k'] for x in rows)); print(u.most_common(6)); print(names)
