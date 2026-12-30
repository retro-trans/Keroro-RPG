"""Field map tiles with Japanese: puzzle floor letters (I RO HA NI HO HE TO), inn and general store signs.
py -3.11 tools/mapart.py <out.png>     before/after preview.   Called by build.py."""
from gfx import *
from PIL import ImageDraw,ImageFont
G={'I':('###','.#.','.#.','.#.','.#.','.#.','###'),'N':('#..#','##.#','##.#','#.##','#.##','#..#','#..#'),
   'T':('#####','..#..','..#..','..#..','..#..','..#..','..#..'),'O':('.##.','#..#','#..#','#..#','#..#','#..#','.##.'),'R':('###.','#..#','#..#','###.','#.#.','#..#','#..#')}
FLASK=('..###..','..#.#..','..#.#..','.#...#.','.#####.','#######','.#####.')
def word(t):
    o=['']*7
    for c in t:
        for y in range(7): o[y]+=('.' if o[y] else '')+G[c][y]
    return o
def fill(P,W,lum,box,ok,hole=lambda x,y:False):
    """replace letter pixels in box with the nearest board pixel"""
    x0,y0,x1,y1=box; pts=[(x,y) for y in range(y0,y1) for x in range(x0,x1) if not hole(x,y)]; good=[q for q in pts if ok(lum[P[q[1]*W+q[0]]])]; src={q:P[q[1]*W+q[0]] for q in good}
    for x,y in pts:
        if (x,y) not in src: a,b=min(good,key=lambda q:(q[0]-x)**2+4*(q[1]-y)**2); P[y*W+x]=src[a,b]
def stamp(P,W,bits,x,y,ink,slope=0):
    for j,l in enumerate(bits):
        for i,c in enumerate(l):
            if c=='#': P[(y+j+round(i*slope))*W+x+i]=ink
def chips(r):
    """-> {file: new bytes}"""
    out={}; S='_Data/Field/ChipData/'
    def edit(n,f):
        fn=next(k for k in r.inv if k.lower()==(S+'chip_%03d.ncbr'%n).lower()); b=bytearray(r.get(fn)); c=Chr(bytes(b)); p=pal(r.get(fn[:-4]+'NCLR'))
        P=bytearray(c.d); f(P,[sum(q)/32 for q in p]+[0]*(256-len(p))); b[c.off:c.off+c.n]=P; out[fn]=bytes(b)
    def dark(P,lum,box,W=128): # ink colour: the usual dark tone of the old letter
        v=sorted((lum[P[y*W+x]],P[y*W+x]) for y in range(box[1],box[3]) for x in range(box[0],box[2])); return v[len(v)//25][1]
    def floor(P,lum):
        T=[(16,16,'I'),(48,16,'RO'),(16,48,'HA'),(48,48,'NI'),(96,0,'HO'),(96,32,'HE'),(96,64,'TO')]; Q=bytes(P); F=ImageFont.truetype('C:/Windows/Fonts/georgiab.ttf',15)
        ink=dark(P,lum,(20,20,44,44))
        for x,y,t in T:
            for j in range(4,28):
                for i in range(4,28): P[(y+j)*128+x+i]=max((Q[(b+j)*128+a+i] for a,b,_ in T),key=lambda v:lum[v])
            v=sorted(lum[P[(y+j)*128+x+i]] for j in range(4,28) for i in range(4,28)); k=v[int(len(v)*.3)]; fill(P,128,lum,(x+4,y+4,x+28,y+28),lambda q:q>=k,lambda a,b:a-x in(15,16))
            im=Image.new('L',(32,32)); d=ImageDraw.Draw(im); a=d.textbbox((0,0),t,font=F); d.text((16-(a[0]+a[2])/2,16-(a[1]+a[3])/2),t,font=F,fill=255)
            for j in range(32):
                for i in range(32):
                    if im.getpixel((i,j))>115: P[(y+j)*128+x+i]=ink
    def sign(cx,cy,ox=None,oy=None,tilt=0):
        """centre of the inn board and of the ring on the store board"""
        def f(P,lum):
            b=(cx-7,cy-6,cx+8,cy+6); I=dark(P,lum,b); far=lambda x,y,X,Y,r:(x-X)**2+(y-Y)**2>r*r
            def clean(b,hole):
                v=sorted(lum[P[y*128+x]] for y in range(b[1],b[3]) for x in range(b[0],b[2]) if not hole(x,y)); t=v[int(len(v)*.6)]; fill(P,128,lum,b,lambda q:q>=t,hole)
            clean(b,lambda x,y:abs(y-cy-(x-cx)*tilt)>5.5); stamp(P,128,word('INN'),cx-6,cy-3-round(6*tilt),I,tilt)
            if ox: clean((ox-5,oy-5,ox+6,oy+6),lambda x,y:far(x,y,ox,oy,5.1)); stamp(P,128,FLASK,ox-3,oy-3,I)
        return f
    def badge(P,lum):
        cx,cy=111.5,135; inside=lambda x,y:(x-cx)**2+(y-cy)**2<7.4**2; bg=P[128*132+102]; W_=max(set(P[129*128+107:129*128+116]),key=lambda v:lum[v])
        for y in range(126,144):
            for x in range(102,122):
                if inside(x,y): P[y*128+x]=P[y*128+100] if lum[P[y*128+100]]<8 else bg
        stamp(P,128,[l[1]+l[3:] for l in word('INN')],106,132,W_)
    edit(35,floor); edit(39,sign(16,241,49,241)); edit(43,sign(15,240,50,241,.22)); edit(94,sign(15,80,48,80)); edit(151,sign(15,80)); edit(183,sign(15,113,48,113)); edit(241,badge)
    return out
def treasuremap(r):
    fn='_Data/Password/TreasureMap/TreasureMap_173.NCGR'; b=bytearray(r.get(fn)); W=136; P=bytearray(W*96)
    pos=lambda x,y:(48+(y//8*17+x//8)*32+(y%8*8+x%8)//2,4*(x&1))
    for y in range(96):
        for x in range(W): o,s=pos(x,y); P[y*W+x]=b[o]>>s&15
    for k,t in enumerate(('I','TO','RO','TO','TO')):
        x=17+16*k; box=(x,78,x+13,91); v=sorted(P[yy*W+xx] for yy in range(78,91) for xx in range(x,x+13)); fill(P,W,list(range(16)),box,lambda q:q>=v[int(len(v)*.6)])
        g=word(t); stamp(P,W,g,x+6-len(g[0])//2,81,v[len(v)//20])
    for y in range(96):
        for x in range(W): o,s=pos(x,y); b[o]=b[o]&~(15<<s)|P[y*W+x]<<s
    return {fn:bytes(b)}
def apply(r,out):
    e=chips(r); e.update(treasuremap(r)); out.update(e); print('map art',len(e),'files')
if __name__=='__main__':
    r=rom(); e=chips(r); T={35:(0,0,128,112),39:(0,224,64,256),43:(0,224,64,256),94:(0,60,64,92),151:(0,60,64,92),183:(0,92,64,124),241:(96,120,128,148)}
    O=Image.new('RGB',(1300,1150)); y=0; x=0; h=0
    for fn,b in sorted(e.items()):
        n=int(re.search(r'(\d+)\.NCBR',fn)[1]); p=pal(r.get(fn[:-4]+'NCLR'))
        for q in (r.get(fn),b):
            im=Image.new('RGB',(128,256)); im.putdata([p[v] if v<len(p) else (0,0,0) for v in Chr(q).d[:32768]]); im=im.crop(T[n]); im=im.resize((im.width*4,im.height*4),0)
            if x+im.width>1300: x=0; y+=h+6; h=0
            O.paste(im,(x,y)); x+=im.width+6; h=max(h,im.height)
    x=0; y+=h+6
    for b in (r.get('_Data/Password/TreasureMap/TreasureMap_173.NCGR'),list(treasuremap(r).values())[0]):
        im=Image.new('L',(136,96)); [im.putpixel((t%17*8+k%8,t//17*8+k//8),(b[48+t*32+k//2]>>(4*(k&1))&15)*17) for t in range(204) for k in range(64)]; im=im.crop((8,68,104,96)).resize((576,168),0); O.paste(im,(x,y)); x+=582
    O.crop((0,0,1300,min(1150,y+174))).save(sys.argv[1]); print(y)
