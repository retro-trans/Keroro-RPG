"""Redraw Japanese text in graphics.  Spec: work/ui/images.json, a list of
 {"f":"<path without extension>", "g":"<other gfx path>"?, "c":[cells]|"scr", "box":[x0,y0,x1,y1], "clean":x|"row"|index, "t":"English"| {cell:text}, "font":"b10|t11|g|...", "fill":i?, "edge":i?, "al":"c|l|r", "dy":0}
 box is relative to the cell/screen image; clean = column whose pixels are the background of each row.
 images.py preview <out.png> [regex]  shows before/after."""
from gfx import *; from PIL import ImageFont,ImageDraw; import struct
SPEC='work/ui/images.json'; W=r'C:\Windows\Fonts\\'
FN={'b':'verdanab.ttf','t':'tahoma.ttf','tb':'tahomabd.ttf','a':'arialbd.ttf','n':'ARIALN.TTF','nb':'ARIALNB.TTF','v':'verdana.ttf','i':'impact.ttf','s':'micross.ttf','tr':'trebucbd.ttf'}
_f={}
def font(n):
    m=re.match(r'([a-z]+)(\d+)$',n)
    if n not in _f: _f[n]=ImageFont.truetype(W+FN[m[1]],int(m[2]))
    return _f[n]
GF=None
PX=dict(A='010101111101101',B='110101110101110',D='110101101101110',E='111100110100111',I='111010010010111',L='100100100100111',N='110101101101101',O='010101101101010',S='011100010001110',T='111010010010010',U='101101101101011')
PX={k:[v[i:i+3] for i in range(0,15,3)] for k,v in PX.items()}; PX['M']=['10001','11011','10101','10001','10001']; PX['N']=['1001','1101','1011','1001','1001']; PX[' ']=['0']*5; PX['H']=['101','101','111','101','101']
def bits(t,fn,sp=0):
    """text -> set of (x,y), width, height (1-bit); font 'g' = game font"""
    if fn=='px': # 5-pixel capitals for very small plates
        s=set(); x=0
        for ch in t: s|={(x+q,y) for y in range(5) for q,v in enumerate(PX[ch][y]) if v=='1'}; x+=len(PX[ch][0])+1
    elif fn=='g':
        s=set(); x=0
        for ch in t:
            if ch=='©': # not in the game font: a circle with a small C
                art=['..#####..','.#.....#.','#..###..#','#.#...#.#','#.#.....#','#.#...#.#','#..###..#','.#.....#.','..#####..']
                G=GF.glyph(GF.enc[ord('H')][0]); bot=max(y for y in range(len(G)) if any(G[y]))
                s|={(x+q,bot-8+y) for y in range(9) for q in range(9) if art[y][q]=='#'}; x+=11; continue
            k=GF.enc[int.from_bytes(ch.encode('cp932'),'big')][0]; G=GF.glyph(k); w=GF.width(k)
            for y in range(len(G)):
                for q in range(w[1]):
                    if G[y][q]: s.add((x+w[0]+q,y))
            x+=w[2]+sp
    else:
        F=font(fn); s=set(); x=0
        for ch in t:
            im=Image.new('1',(80,60)); d=ImageDraw.Draw(im); d.fontmode='1'; d.text((10,5),ch,fill=1,font=F); P=im.load()
            s|={(x+a-10,b-5) for a in range(80) for b in range(60) if P[a,b]}; x+=round(F.getlength(ch))+sp
    if not s: return s,0,0
    x0=min(a for a,_ in s); y0=min(b for _,b in s); s={(a-x0,b-y0) for a,b in s}
    return s,max(a for a,_ in s)+1,max(b for _,b in s)+1
class Pix:
    """index access to one cell or screen; get/set by image coordinate"""
    def __init__(s,ed,cell=None):
        s.ed=ed; s.m={}
        if cell is not None:
            L=ed.R[cell]; s.x0=min(a['x'] for a in L); s.y0=min(a['y'] for a in L); s.w=max(a['x']+a['w'] for a in L)-s.x0; s.h=max(a['y']+a['h'] for a in L)-s.y0
            for a in reversed(L):
                for y in range(a['h']):
                    for x in range(a['w']): s.m[a['x']-s.x0+x,a['y']-s.y0+y]=ed.oaddr(a,a['w']-1-x if a['hf'] else x,a['h']-1-y if a['vf'] else y)+(a['pal'],)
    def get(s,x,y):
        # a value is (palette row, index); equal colours of different rows are the same value, index 0 is (0,0)
        k=s.m.get((x,y)); i=s.ed.rd(k) if k else 0
        if i==0: return 0,0
        p=0 if s.ed.c.b8 else k[2]; cn=s.__dict__.setdefault('canon',{}); 
        if (p,i) not in cn:
            c=s.rgb((p,i)); cn[p,i]=next((o for o in cn.values() if o[0]!=p and s.rgb(o)==c),(p,i))
        return cn[p,i]
    def rgb(s,v): return tuple(s.ed.p[min(len(s.ed.p)-1,v[0]*16+v[1])])
    def set(s,x,y,v):
        k=s.m.get((x,y))
        if not k: return
        p=0 if s.ed.c.b8 else k[2]
        if v[1]==0: i=0
        elif v[0]==p: i=v[1]
        else:
            c=s.rgb(v); i=min(range(1,16),key=lambda q:sum((a-b)**2 for a,b in zip(c,s.rgb((p,q)))))
        s.ed.wr(k,i)
    def pal(s,x,y): k=s.m.get((x,y)); return k[2] if k else 0
class Sheet(Pix):
    """a whole linear 4-bit NCBR sheet (no NCER); the palette row is given by the label ("pal")"""
    def __init__(s,ed,p):
        s.ed=ed; s.w=ed.c.w*8; s.h=ed.c.h*8; s.x0=s.y0=0; s.m={(x,y):((y*s.w+x)//2,x&1,p) for y in range(s.h) for x in range(s.w)}
class Ed:
    def __init__(s,r,out,f,g=None,p=None):
        s.r,s.f=r,f; ex=lambda e: next((x for x in ((g or f)+e,f+e) if x in r.inv),None)
        def near(e):
            dd=f.rpartition('/')[0]; c=[m for m in r.inv if m.startswith(dd+'/') and m.endswith(e)]
            return max(c,key=lambda m:len(os.path.commonprefix([m,f]))) if c else None
        s.gn=ex('.NCGR') or ex('.NCBR') or near('.NCGR'); s.pn=p or ex('.NCLR') or near('.NCLR'); get=lambda n: bytearray(out.get(n) or r.get(n))
        s.b=get(s.gn); s.c=Chr(bytes(s.b)); s.d=bytearray(s.c.d); s.p=pal(r.get(s.pn)); s.touch={}
        if f+'.NCER' in r.inv: s.R,s.mp=cells(r.get(f+'.NCER'))
        if f+'.NSCR' in r.inv: s.sb=get(f+'.NSCR')
    def oaddr(s,a,x,y):
        c=s.c; bnd=32<<(s.mp&3) if (s.mp&0xff)<4 else 32
        if s.mp==4: bnd=128
        base=a['t']*bnd
        if c.linear:
            if c.w!=0xffff and s.mp==4:
                if c.b8: i=((a['t']//32)*8+y)*c.w*8+(a['t']%32//2)*8+x; return i,None
                i=((a['t']//32)*8+y)*c.w*8+(a['t']%32)*8+x; return i//2,i&1
            if c.b8: return base+y*a['w']+x,None
            k=base*2+y*a['w']+x; return k//2,k&1
        z=64 if a['b8'] else 32; tx,ty=x//8,y//8; q=y%8*8+x%8
        i=base//32+((ty*c.w+tx) if c.w!=0xffff and c.map==0 else (ty*(a['w']//8)+tx))*(z//32)
        return (i*32+q,None) if z==64 else (i*32+q//2,q&1)
    def rd(s,k):
        i,n=k[:2]
        if i>=len(s.d): return 0
        return s.d[i] if n is None else s.d[i]>>(4*n)&15
    def wr(s,k,v):
        i,n=k[:2]
        if i>=len(s.d): return
        s.touch.setdefault((i,n),set()).add(v)
        s.d[i]=v if n is None else s.d[i]&(0xf0 if n==0 else 0x0f)|v<<(4*n)
    def screen(s):
        """give every used map cell its own tile when shared, so text can be redrawn"""
        b=s.sb
        for t,q in blocks(b):
            if t=='SCRN': W0,H=u16(b,q+8),u16(b,q+10); fmt=u16(b,q+14); o=q+20; n=u32(b,q+16)
        s.map=(W0,H,o,n); assert fmt!=1
        P=Pix(s); P.w,P.h=W0,H; z=64 if s.c.b8 else 32; s.z=z; s.where={}
        for i in range(W0*H//64):
            if W0>256: a,j=divmod(i,1024); tx,ty=j%32+32*(a%2),j//32+32*(a//2)
            else: tx,ty=i%(W0//8),i//(W0//8)
            if 2*i>=n: break
            s.where[tx,ty]=o+2*i; e=u16(s.sb,o+2*i); t=e&1023
            for y in range(8):
                for x in range(8):
                    q=(7-y if e&2048 else y)*8+(7-x if e&1024 else x); P.m[tx*8+x,ty*8+y]=(t*z+q,None,e>>12) if z==64 else (t*32+q//2,q&1,e>>12)
        P.scr=True; return P
    def tiles_used(s):
        u={}
        for n in s.r.inv:
            if n.endswith('.NSCR') and n.rpartition('/')[0]==s.f.rpartition('/')[0]:
                pass
        for k in s.where.values(): e=u16(s.sb,k)&1023; u[e]=u.get(e,0)+1
        return u
    def own(s,x0,y0,x1,y1,P,keep):
        """make tiles under the box private; keep=set of tile numbers other screens use"""
        u=s.tiles_used(); N=len(s.d)//s.z; free=[t for t in range(1,N) if t not in u and t not in keep]
        for ty in range(y0//8,(y1+7)//8):
            for tx in range(x0//8,(x1+7)//8):
                k=s.where.get((tx,ty)); 
                if k is None: continue
                e=u16(s.sb,k); t=e&1023
                if u[t]>1 or t in keep:
                    if free: nt=free.pop(0)
                    else: nt=len(s.d)//s.z; s.d+=bytes(s.z); s.grown=getattr(s,'grown',0)+1
                    if nt>1023: raise ValueError('out of tiles '+s.f)
                    s.d[nt*s.z:nt*s.z+s.z]=s.d[t*s.z:t*s.z+s.z]; u[t]-=1; u[nt]=1; struct.pack_into('<H',s.sb,k,e&~1023|nt); t=nt; e=u16(s.sb,k)
                for y in range(8):
                    for x in range(8):
                        q=(7-y if e&2048 else y)*8+(7-x if e&1024 else x)
                        P.m[tx*8+x,ty*8+y]=(t*s.z+q,None,e>>12) if s.z==64 else (t*32+q//2,q&1,e>>12)
    def save(s,out):
        b=s.b; o=s.c.off
        if len(s.d)!=s.c.n: # grown
            ex=len(s.d)-s.c.n; b=bytearray(b[:o]+s.d+b[o+s.c.n:])
            for t,p in blocks(bytes(s.b)):
                if t=='CHAR': struct.pack_into('<I',b,p+4,u32(b,p+4)+ex); struct.pack_into('<I',b,p+24,len(s.d)); 
                if t=='CHAR' and s.c.h!=0xffff: struct.pack_into('<H',b,p+8,(len(s.d)//s.z+31)//32)
            struct.pack_into('<I',b,8,len(b))
        else: b[o:o+s.c.n]=s.d
        out[s.gn]=bytes(b)
        if hasattr(s,'map'): out[s.f+'.NSCR']=bytes(s.sb)
def draw(P,S,t):
    x0,y0,x1,y1=S['box'] if 'box' in S else (0,0,P.w,P.h); x1=min(x1,P.w) if x1>0 else P.w+x1; y1=min(y1,P.h) if y1>0 else P.h+y1; cl=S.get('clean','auto')
    if cl=='auto': # background column = the most common column of pixels
        cc={}
        for x in range(max(0,x0),min(P.w,x1)): cc.setdefault(tuple(P.get(x,y) for y in range(y0,y1)),[]).append(x)
        fr={}; lm=lambda v: sum(P.rgb(v))
        for c,xs in cc.items():
            for v in c: fr[v]=fr.get(v,0)+len(xs)
        big=[v for v in fr if fr[v]>=.04*sum(fr.values())]; hi=max(big,key=lm); lo=min(big,key=lm)
        if not S.get('light',1): hi,lo=lo,hi
        cl=min(cc,key=lambda c:(2*c.count(hi)+c.count(lo),-len(cc[c]))); cl=cc[cl][0]
        if S.get('dbg'): print('auto column',cl,max(len(v) for v in cc.values()))
    old={(x,y):P.get(x,y) for y in range(y0,y1) for x in range(x0,x1)}; bg={}
    for y in range(y0,y1):
        for x in range(x0,x1): bg[x,y]=(P.get(50,88 if y==88 else 86) if cl=='grid' and (y==88 or x%16!=7 and y%16!=8) else P.get(55,86) if cl=='grid' else P.get(x0-int(cl[1:])+(x-x0)%int(cl[1:]),y) if isinstance(cl,str) and cl[0]=='p' else P.get(cl,y) if isinstance(cl,int) else P.get(x,int(cl[1:])) if isinstance(cl,str) and cl[0]=='r' else P.get(*cl) if len(cl)==2 else (0,0))
    txt={k for k in old if old[k]!=bg[k]}
    if S.get('dbg'): print(S['f'],S['box'],{v:sum(old[k]==v for k in txt) for v in {old[k] for k in txt}})
    edge=S.get('edge'); fill=S.get('fill'); at=lambda v: P.get(*v) if isinstance(v,list) else v; edge=at(edge); fill=at(fill)
    if fill=='white': fill=max(((0,i) for i in range(1,16)),key=lambda v:sum(P.rgb(v)))
    if fill is None:
        cnt={}; 
        for (x,y) in txt: 
            inner=all((x+a,y+b) in txt for a,b in((1,0),(-1,0),(0,1),(0,-1))); v=old[x,y]; c=cnt.setdefault(v,[0,0]); c[0]+=1; c[1]+=inner
        if not cnt: raise ValueError('no text found %s %s'%(S['f'],S.get('c')))
        lum=lambda v: sum(P.rgb(v))
        fill=max((v for v in cnt if cnt[v][0]>=.12*len(txt)),key=lum) if S.get('light',1) else min(cnt,key=lum)
        S['_cols']=cnt
    if edge is None and S.get('outline'): edge=max((v for v in S['_cols'] if v!=fill),key=lambda v:S['_cols'][v][0])
    if 'repal' in S: # tile-aligned box: give all its tiles one palette row
        for ty in range(y0//8,y1//8):
            for tx in range(x0//8,x1//8):
                k=P.ed.where[tx,ty]; struct.pack_into('<H',P.ed.sb,k,u16(P.ed.sb,k)&0xfff|S['repal']<<12)
                for y in range(ty*8,ty*8+8):
                    for x in range(tx*8,tx*8+8): P.m[x,y]=P.m[x,y][:2]+(S['repal'],)
    for k,v in bg.items(): P.set(*k,v)
    if 'rot' in S or S.get('big'): # free-standing art lettering, optionally rotated
        im=Image.new('L',(400,300)); d=ImageDraw.Draw(im); d.fontmode='1'; d.multiline_text((60,60),t,fill=255,font=font(S['font']),align='center',spacing=S.get('gap',0)); im=im.rotate(S.get('rot',0),Image.BICUBIC,center=(130,100)); q=im.load()
        ss={(a,b) for a in range(400) for b in range(300) if q[a,b]>127}; ax=min(a for a,_ in ss); bx=max(a for a,_ in ss); ay=min(b for _,b in ss); by=max(b for _,b in ss); n=S.get('ew',1 if edge else 0)
        if bx-ax+1+2*n>x1-x0 or by-ay+1+2*n>y1-y0: print('TOO BIG',S['f'],S.get('c'),repr(t),bx-ax+1+2*n,by-ay+1+2*n,'>',x1-x0,y1-y0)
        ox=x0+(x1-x0-(bx-ax+1))//2-ax; oy=y0+(y1-y0-(by-ay+1))//2-ay; ss={(a+ox,b+oy) for a,b in ss}
        if edge:
            for a,b in ss:
                for da in range(-n,n+1):
                    for db in range(-n,n+1):
                        if da*da+db*db<=n*n+1 and (a+da,b+db) in bg: P.set(a+da,b+db,edge)
        for a,b in ss:
            if (a,b) in bg: P.set(a,b,at(S['rows'][min(len(S['rows'])-1,(b-min(y for _,y in ss))*len(S['rows'])//(by-ay+1))]) if 'rows' in S else fill)
        return
    if not t: return
    lines=t.split('\n'); fn=S.get('font','g'); L=[bits(l,fn,S.get('sp',0)) for l in lines]; vy=S.get('vy',y1); lh=S.get('lh',max(h for _,_,h in L)+2); pad=1 if edge is not None else 0
    H=lh*(len(L)-1)+L[0][2]; yy=y0+(vy-y0-H)//2+S.get('dy',0)
    # baseline: centre on cap height so descenders do not shift the label
    if 'cap' in S or len(L)==1: ch=bits('H',fn)[2]; top=min((b for _,b in bits(lines[0]+'H',fn)[0]),default=0); yy=y0+(vy-y0-(lh*(len(L)-1)+ch))//2+S.get('dy',0)
    for i,(s,w,h) in enumerate(L):
        al=S.get('al','c'); xx={'c':x0+(x1-x0-w)//2,'l':x0+pad,'r':x1-w-pad}[al]+S.get('dx',0)
        if w+2*pad>x1-x0: print('TOO WIDE',S['f'],S.get('c'),repr(lines[i]),w+2*pad,'>',x1-x0)
        off=0
        if lines[i]: # vertical offset of this line relative to a capital letter
            a,_,_=bits(lines[i]+'H',fn); hs,_,_=bits('H',fn); off=min(b for _,b in a)-0; 
        ref=bits('H'+lines[i],fn)[0]; hx=bits('H',fn)[1]; tp=min(b for a,b in ref if a<hx); base=yy+i*lh-tp
        ln={(a,b) for a,b in ref}; adv=round(font(fn).getlength('H')) if fn not in('g','px') else GF.width(GF.enc[ord('H')][0])[2] if fn=='g' else 4
        ss=[(a,b) for a,b in ref if a>=hx]; mx=min(a for a,b in ss)
        q={(a-mx+xx,b+base) for a,b in ss}
        if edge is not None:
            for a,b in q:
                for da in(-1,0,1):
                    for db in(-1,0,1):
                        if x0<=a+da<x1 and y0<=b+db<y1: P.set(a+da,b+db,edge)
        if S.get('shadow') is not None:
            for a,b in q:
                if (a+1,b+1) in bg: P.set(a+1,b+1,S['shadow'])
        ext=S.get('ext',0); bg.update({(a,b):None for a,b in q if y1<=b<y1+ext and (a,b) in P.m}); lost=sum((a,b) not in bg for a,b in q)
        if lost: print('CLIPPED',S['f'],S.get('c'),repr(lines[i]),lost,'px')
        for a,b in q:
            if (a,b) in bg: P.set(a,b,fill)
def apply(r,out,F,only=None,log=None):
    global GF; GF=F
    if not os.path.exists(SPEC): return
    import hashlib,pickle; rd=lambda p: open(p,'rb').read(); here=os.path.dirname(os.path.abspath(__file__)); C='work/source/images.cache'
    key=hashlib.sha1(rd(SPEC)+rd(os.path.join(here,'images.py'))+rd(os.path.join(here,'fontbuild.py'))+rd(os.path.join(here,'gfx.py'))).hexdigest()
    if only is None and log is None and os.path.exists(C): # the redraw takes ~40 s: reuse it while spec and code are unchanged
        k,d=pickle.loads(rd(C))
        if k==key: out.update(d); return
    before=dict(out); eds={}
    for S in load(SPEC):
        if only and not re.search(only,S['f']): continue
        for f in (S['f'] if isinstance(S['f'],list) else [S['f']]):
            S1=dict(S,f=f); k=(f,S.get('g')); e=eds.get(k)
            if e is None: e=eds[k]=Ed(r,out,f,S.get('g'),S.get('p')); e.first=True
            t=S['t']
            if S.get('c')=='scr':
                if not hasattr(e,'P'):
                    e.P=e.screen(); e.keep=set()
                    for n in S.get('share',[]): 
                        x=Ed(r,out,n,S.get('g')); x.screen(); e.keep|={u16(x.sb,q)&1023 for q in x.where.values()}
                x0,y0,x1,y1=S['box']; e.own(x0,y0,x1,y1,e.P,e.keep)
                if isinstance(S.get('clean'),int): e.own(S['clean'],y0,S['clean']+1,y1,e.P,e.keep)
                draw(e.P,S1,t)
            elif S.get('c')=='sheet': draw(Sheet(e,S['pal']),S1,t)
            else:
                for c,tt in (t.items() if isinstance(t,dict) else [(c,t) for c in S['c']]): draw(Pix(e,int(c)),dict(S1,c=c),tt)
            e.save(out)
            if log is not None: log.append((f,S.get('c'),e))
    if only is None and log is None: pickle.dump((key,{k:v for k,v in out.items() if before.get(k) is not v}),open(C,'wb'))
if __name__=='__main__':
    import fontbuild
    r=rom(); out={}; log=[]; F=fontbuild.build(r.get('_Data/Font/Font.NFTR')); apply(r,out,F,sys.argv[3] if len(sys.argv)>3 else None,log); it=[]; done=set()
    for f,c,e in log:
        if f in done: continue
        done.add(f)
        if hasattr(e,'map'):
            '-a' in sys.argv or it.append((f.split('/')[-1],scr(r.get(f+'.NSCR'),Chr(r.get(e.gn)),e.p))); it.append((('grown %d '%e.grown if hasattr(e,'grown') else '')+f[-20:],scr(out[f+'.NSCR'],Chr(out[e.gn]),e.p)))
        else:
            for S in load(SPEC):
                if f in (S['f'] if isinstance(S['f'],list) else [S['f']]):
                    for k in (S['t'] if isinstance(S['t'],dict) else S['c']):
                        k=int(k); it.append(('%s#%d'%(f[-7:],k),cellimg(e.R[k],Chr(r.get(e.gn)),e.p,e.mp))); it.append(('',cellimg(e.R[k],Chr(out[e.gn]),e.p,e.mp)))
    print(sheet(it,sys.argv[2],1560 if '-a' in sys.argv else 900))
