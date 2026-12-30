"""Redraw the Japanese lettering of the title logo (.TEX textures) and the guide's BR gauge picture.
All title pieces share the coordinates of title.TEX; rogo_mozi holds the first word at (-8,-32), sub_title the subtitle at (0,-80).
logo.py <out.png>  previews."""
from gfx import *; from PIL import ImageFont,ImageDraw,ImageFilter
D='_Data/Title/tex/'; W=r'C:\Windows\Fonts\\'
class T:
    def __init__(s,r,out,n):
        s.n=n; s.b=bytearray(out.get(n) or r.get(n)); s.w,s.h=u16(s.b,0),u16(s.b,2); s.f=s.b[6]; s.o=u32(s.b,12); po=u32(s.b,16)
        s.p=[tuple((v>>k&31)*255//31 for k in(0,5,10)) for v in (u16(s.b,o) for o in range(po,len(s.b)-1,2))]
    def __getitem__(s,k): return s.b[s.o+k[1]*s.w+k[0]]
    def __setitem__(s,k,v):
        if 0<=k[0]<s.w and 0<=k[1]<s.h: s.b[s.o+k[1]*s.w+k[0]]=v
    def near(s,c,n=None): return min(range(1 if s.f==4 else 0,min(n or 999,len(s.p))),key=lambda i:sum((a-b)**2 for a,b in zip(c,s.p[i])))
def mask(t,font,size,w,h,ss=4):
    """anti-aliased text mask scaled to w x h"""
    F=ImageFont.truetype(W+font,size*ss); im=Image.new('L',(size*ss*len(t)*2,size*ss*2)); ImageDraw.Draw(im).text((size,size),t,fill=255,font=F); return im.crop(im.getbbox()).resize((w,h),Image.LANCZOS)
def place(m,x,y,w=256,h=128): i=Image.new('L',(w,h)); i.paste(m,(x,y)); return i
def dil(m,n):
    for _ in range(n): m=m.filter(ImageFilter.MaxFilter(3))
    return m
def apply(r,out):
    t=T(r,out,D+'title.TEX'); X0,X1,Y0,Y1=33,121,52,86
    # vertical gradient of the original lettering: brightest-saturated pixel of each row of the "R"
    grad=[]
    for y in range(Y0,Y1):
        c=[t.p[t[x,y]] for x in range(134,150) if t[x,y]]; grad.append(max(c,key=lambda q:q[0]-q[2]+q[1]*.2) if c else grad[-1])
    lines=['KERORO']; m=place(mask('KERORO','BERNHC.TTF',30,X1-X0-4,Y1-Y0-4),X0+2,Y0+2); core=m.load(); d1=dil(m,1).load(); d2=dil(m,2).load()
    def colour(x,y):
        a=core[x,y]
        if a>150: return grad[min(len(grad)-1,max(0,y-Y0))]
        if a>60 or d1[x,y]>128: return (74,24,8)
        if d2[x,y]>150: return (197,172,148)
    for y in range(30,Y1+5):
        for x in range(24,X1+2):
            star=x>=117 and y>=70 and t.p[t[x,y]][0]>150 and x>=119
            if y>=53 or x<68:
                if x<122 and not star: t[x,y]=0
            c=colour(x,y)
            if c and not star and x<=X1+1: t[x,y]=t.near(c)
    # subtitle
    sub=[('KNIGHTS, WARRIORS &',88,9),('LEGENDARY PIRATES',97,9)]; sm=Image.new('L',(256,128))
    F=ImageFont.truetype(W+'verdanab.ttf',9)
    for s,y,h in sub:
        q=Image.new('1',(256,16)); d=ImageDraw.Draw(q); d.fontmode='1'; d.text((4,1),s,fill=1,font=F); q=q.crop(q.getbbox()); sm.paste(q.convert('L'),(127-q.width//2,y))
    sp=sm.load(); blue=lambda y:(24,57+(y-88)*4,140+(y-88)*4); st=T(r,out,D+'sub_title.TEX')
    for y in range(87,112):
        for x in range(48,206):
            if y>=88 or t.p[t[x,y]][2]>t.p[t[x,y]][0]: t[x,y]=t.near(blue(y)) if sp[x,y] else 0
    for y in range(32):
        for x in range(256): st[x,y]=(7<<5|st.near(blue(y+80),32)) if 0<=y+80<128 and sp[x,y+80] else 0
    mz=T(r,out,D+'rogo_mozi.TEX')
    for y in range(0,59):
        for x in range(0,128):
            mz[x,y]=0; c=colour(x+8,y+32)
            if c and y>16: mz[x,y]=mz.near(c)
    # white plate and black rim behind the lettering
    wm=dil(m,3).point(lambda v:255*(v>100)); w=wm.load(); sh=wm.filter(ImageFilter.GaussianBlur(2)).load() # soft shadow: A5I3 pixels, colour 0
    for n,wh,bl in (('rogo_back_siro',0xf8,None),('rogo_back_kuro',None,0xf8),('title_back',0xfe,0xf8)):
        p=T(r,out,D+n+'.TEX')
        for y in range(24,96):
            for x in range(20,126):
                if n=='title_back' and (x>=84 and y<54 or y>=87 and x>=46): continue
                if x<120: p[x,y]=0
                if wh and (w[x,y]>100 or n=='title_back' and 82<=y and 54<=x): p[x,y]=wh
                elif bl and w[x,y]>100: p[x,y]=bl
                elif bl and p[x,y]==0: p[x,y]=min(31,sh[x,y]*24//255)<<3
        out[p.n]=bytes(p.b)
    for p in (t,st,mz): out[p.n]=bytes(p.b)
    g=T(r,out,'_Data/GuideBook/tex/GUIDE_BR.TEX'); col=[g[151,y] for y in range(14,38)]
    navy=g[148,20]; bodyrows=[g.p[v] for v in col]
    F=ImageFont.truetype(W+'arialbd.ttf',22); q=Image.new('1',(120,40)); d=ImageDraw.Draw(q); d.fontmode='1'; d.text((4,2),'Gauge',fill=1,font=F); q=q.crop(q.getbbox()); gm=Image.new('L',(256,64)); gm.paste(q.convert('L'),(180-q.width//2,43)); a=gm.load(); e=dil(gm,1).load()
    for y in range(39,64):
        for x in range(145,224):
            v=0
            if a[x,y]: v=col[min(20,2+(y-43))]
            elif e[x,y]: v=navy
            g[x,y]=v
    out[g.n]=bytes(g.b)
if __name__=='__main__':
    r=rom(); o={}; apply(r,o); im=Image.new('RGB',(1320,900),(90,140,90)); y=0; x=0
    for n in ('title','title_back','rogo_mozi','rogo_back_siro','rogo_back_kuro','sub_title','GUIDE_BR'):
        k=next(q for q in o if q.endswith('/'+n+'.TEX')); i=tex(o[k]); z=3 if n=='title' else 2; i=i.resize((i.width*z,i.height*z),0)
        if x+i.width>1320: x=0; y+=300 if y else 390
        im.paste(i,(x,y)); x+=i.width+6
    im.save(sys.argv[1])
