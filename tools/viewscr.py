"""Render every NSCR under the given folders: viewscr.py <out.png> <folder regex>"""
from gfx import *
r=rom(); it=[]
for i,n in r.names.items():
    if n.endswith('.NSCR') and re.search(sys.argv[2],n):
        d=n[:-5]; 
        def near(e):
            if d+e in r.inv: return d+e
            dd,_,b=d.rpartition('/'); c=[m for m in r.inv if m.startswith(dd+'/') and m.endswith(e)]
            return max(c,key=lambda m:len(os.path.commonprefix([m,d]))) if c else None
        g=near('.NCGR') or near('.NCBR'); p=near('.NCLR')
        if not g or not p: print('no gfx',n); continue
        try: im=scr(r.file(i),Chr(r.get(g)),pal(r.get(p)))
        except Exception as e: print(n,e); continue
        if im: it.append((n.split('/')[-1][:-5][-34:],im))
print(len(it),sheet(it,sys.argv[1],1600))
