"""Find label defects: text-coloured pixels of the original left just outside a redraw box, and letters cut by the box.
py -3.11 tools/leftpix.py [regex]"""
import io,contextlib
from images import *
import images,fontbuild
r=rom(); GF_=fontbuild.build(r.get('_Data/Font/Font.NFTR')); rep=[]; od=images.draw
def draw(P,S,t):
    x0,y0,x1,y1=S['box'] if 'box' in S else (0,0,P.w,P.h); x1=min(x1,P.w) if x1>0 else P.w+x1; y1=min(y1,P.h) if y1>0 else P.h+y1
    pre={(x,y):P.get(x,y) for y in range(max(0,y0-4),min(P.h,y1+4)) for x in range(max(0,x0-4),min(P.w,x1+4))}
    f=io.StringIO()
    with contextlib.redirect_stdout(f): od(P,S,t)
    # ink colours = colours that vanished or shrank inside the box
    c0={};c1={}
    for (x,y),v in pre.items():
        if x0<=x<x1 and y0<=y<y1: c0[v]=c0.get(v,0)+1; q=P.get(x,y); c1[q]=c1.get(q,0)+1
    fill=S.get('fill'); ins=[v for v in c0 if any(pre[k]==v for k in pre if x0<=k[0]<x1 and y0<=k[1]<y1)]
    if len(c0)<2: return
    lum=lambda v:sum(P.rgb(v)); hi=max(c0,key=lum) if S.get('light',1) else min(c0,key=lum)
    # outside pixels touching (8-way) an original ink pixel inside the box, same colour, still there
    left=[k for k,v in pre.items() if not(x0<=k[0]<x1 and y0<=k[1]<y1) and v==hi and P.get(*k)==v and any(pre.get((k[0]+a,k[1]+b))==hi and x0<=k[0]+a<x1 and y0<=k[1]+b<y1 for a in(-1,0,1) for b in(-1,0,1))]
    m=f.getvalue().strip().replace('\n',' / ')
    if left or m: rep.append((S['f'].split('/')[-1],S.get('c'),str(t)[:20],S.get('box'),'left %d at %s'%(len(left),left[:4]) if left else '',m[:150]))
images.draw=draw; out={}; images.apply(r,out,GF_,sys.argv[1] if len(sys.argv)>1 else '.')
seen={}
for x in rep: seen.setdefault((x[2],str(x[3]),x[4],x[5].replace(x[0],'')),[]).append((x[0],x[1]))
print(len(rep),'labels,',len(seen),'kinds')
for k,v in seen.items(): print(k[0],k[1],k[2],'|',k[3],'|',len(v),v[0],v[-1][0])
