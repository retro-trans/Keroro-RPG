"""Render NCER cells: viewcell.py <out.png> <regex> [maxcells]"""
from gfx import *
r=rom(); it=[]; mx=int(sys.argv[3]) if len(sys.argv)>3 else 60
for i,n in r.names.items():
    if n.endswith('.NCER') and re.search(sys.argv[2],n):
        d=n[:-5]
        def near(e):
            if d+e in r.inv: return d+e
            dd,_,b=d.rpartition('/'); c=[m for m in r.inv if m.startswith(dd+'/') and m.endswith(e)]
            return max(c,key=lambda m:len(os.path.commonprefix([m,d]))) if c else None
        g=near('.NCGR') if d+'.NCGR' in r.inv else near('.NCBR') or near('.NCGR'); p=near('.NCLR')
        if not g or not p: print('no gfx',n); continue
        try: R,mp=cells(r.file(i)); c=Chr(r.get(g)); q=pal(r.get(p))
        except Exception as e: print(n,repr(e)); continue
        seen=set()
        for k,L in enumerate(R[:mx]):
            key=str([(a['t'],a['x'],a['y'],a['pal']) for a in L])
            if key in seen or not L: continue
            seen.add(key); im=cellimg(L,c,q,mp)
            if im: it.append(('%s#%d'%(n.split('/')[-1][:-5][-22:] if k==0 or True else '',k),im))
print(len(it),sheet(it,sys.argv[1],1600))
