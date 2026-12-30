"""Free-form art redraws that the label spec (images.json) cannot express:
the KeroCard Battle logo and the TV news caption of the opening.  artwork.py <out.png> previews."""
from images import *; from logo import mask,dil,place
def inpaint(P,box,hit,grow=1):
    """replace the pixels selected by hit(rgb) (grown by some px) with the nearest untouched pixel of the same row or column"""
    x0,y0,x1,y1=box; core={(x,y) for y in range(y0,y1) for x in range(x0,x1) if hit(P.rgb(P.get(x,y)))}
    bad={(x+a,y+b) for x,y in core for a in range(-grow,grow+1) for b in range(-grow,grow+1)}; new={}
    for x,y in bad:
        for d in range(1,40):
            c=[(x+a,y+b) for a,b in ((0,-d),(0,d),(-d,0),(d,0)) if (x+a,y+b) not in bad and 0<=x+a<P.w and 0<=y+b<P.h]
            if c: new[x,y]=P.get(*c[(x+y)%len(c)]); break
    for k,v in new.items(): P.set(*k,v)
def near(P,cols,c): return min(cols,key=lambda v:sum((a-b)**2 for a,b in zip(P.rgb(v),c)))
def caption(P,lines,right,y,lh,fn):
    cols={P.get(x,yy) for x in range(P.w) for yy in range(P.h)}; hi=near(P,cols,(255,255,255)); lo=near(P,cols,(56,64,72))
    for i,t in enumerate(lines):
        q,w,_=bits(t,fn); q={(right-w+a,y+i*lh+b) for a,b in q}
        for a,b in {(a+i,b+j) for a,b in q for i in(-1,0,1) for j in(-1,0,1)}-q: P.set(a,b,lo)
        for a,b in q: P.set(a,b,hi)
def cardlogo(P):
    warm=lambda c:c[0]>200 and c[2]<90 and c[1]>60; allc={P.get(x,y) for x in range(56,206) for y in range(44,92)}
    row={}
    for y in range(46,90):
        cc={}
        for x in range(122,204):
            v=P.get(x,y)
            if warm(P.rgb(v)): cc[v]=cc.get(v,0)+1
        if cc: row[y]=max(cc,key=cc.get)
    ys=sorted(row); blue=near(P,allc,(0,150,240)); navy=near(P,allc,(8,40,110)); purple=near(P,allc,(66,16,110)); white=near(P,allc,(255,255,255))
    left=[P.get(60,y) if y not in range(51,82) else P.get(58,y) for y in range(P.h)]; right=[P.get(208,y) for y in range(P.h)]
    for y in range(47,87):
        for x in range(59,117): P.set(x,y,left[y])
    for y in range(44,92):
        for x in range(122,207): P.set(x,y,right[y])
    def word(t,f,x,y,w,h,n,sh):
        m=place(mask(t,f,24,w,h),x,y); a=m.load(); o=dil(m,n).load(); k=dil(m,n+1).load()
        for b in range(y-6,y+h+8):
            for c in range(x-6,x+w+8):
                if a[c,b]>120: v=row[ys[min(len(ys)-1,(b-y)*len(ys)//h)]]
                elif o[c,b]>120: v=blue
                elif k[c,b]>120: v=navy
                elif sh and k[c-2,b-2]>120: v=purple
                else: continue
                P.set(c,b,v)
    word('KERO','verdanab.ttf',62,51,51,12,1,0); word('CARD','verdanab.ttf',62,68,51,12,1,0); word('BATTLE','impact.ttf',127,52,72,30,2,1)
def shout(P,box,words):
    """card monsters' shouts: white letters, green edge, black drop shadow (same look as battle effect 938)"""
    O,WH,GR,BK=(0,0),(0,255),(0,253),(0,5)
    for y in range(box[1],box[3]):
        for x in range(box[0],box[2]): P.set(x,y,O)
    for s,x,y,w,h in words:
        m=place(mask(s,'impact.ttf',30,w,h),x,y); a=m.load(); o=dil(m,2).load(); hit=lambda q,c,b:0<=c<256 and 0<=b<128 and q[c,b]>120
        for b in range(P.h):
            for c in range(P.w):
                v=WH if hit(a,c,b) else GR if hit(o,c,b) else BK if hit(o,c-2,b-2) else None
                if v: P.set(c,b,v)
CARD='_Data/CardGame/Card/'; SH=((20,(36,0,72,40),[('AH',39,12,26,20)]),(43,(0,0,134,64),[('AH',11,4,24,20),('GYAAH!!',18,30,108,28)]))
TV='_Data/ScriptMovie/Sprite/ScriptMovie_00_'
def apply(r,out):
    e=Ed(r,out,'_Data/CardGame/obj/CG_MO_TITLE'); cardlogo(Pix(e,1)); e.save(out)
    e=Ed(r,out,TV+'03'); P=Pix(e,0); inpaint(P,(177,167,250,189),lambda c:min(c)>190); caption(P,['Mystery monsters attack','Oku-Tokyo City!!'],247,165,12,'t11'); e.save(out)
    e=Ed(r,out,TV+'04'); P=Pix(e,0); inpaint(P,(233,95,256,109),lambda c:min(c)>205); e.save(out)
    for n,b,w in SH: e=Ed(r,out,CARD+str(n)); shout(Pix(e,0),b,w); e.save(out)
    return out
if __name__=='__main__':
    r=rom(); o=apply(r,{}); it=[]
    for f,k,box in (('_Data/CardGame/obj/CG_MO_TITLE',1,None),(TV+'03',0,(100,120,256,192)),(TV+'04',0,(180,60,256,130)),(CARD+'20',0,None),(CARD+'43',0,None)):
        for src in ({},o):
            e=Ed(r,src,f); P=Pix(e,k); im=Image.new('RGB',(P.w,P.h))
            for y in range(P.h):
                for x in range(P.w): im.putpixel((x,y),P.rgb(P.get(x,y)))
            if box: im=im.crop(box)
            it.append((f[-14:]+(' new' if src else ''),im.resize((im.width*3,im.height*3),0)))
    print(sheet(it,sys.argv[1],1560))
