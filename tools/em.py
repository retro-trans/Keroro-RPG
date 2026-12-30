"""Drive a headless melonDS session (tools/play.sh) quickly: commands go in one batch over the session's command file.
em.py <session> cmd...   cmd = any play.py command, "Nx(a;b;c)", "ready", or
  "talk N [frames] [key]"  press A through dialogue; keeps one frame per finished text box
  "tut N frames A/X"       same, but compares only the battle tutorial box and presses each key
  "watch N frames"         let a movie run; keeps one frame per subtitle
Shots are tiled into <session>_sheet.png (5 per row, or KERO_COLS) and listed in <session>_last.json (for arc.py)."""
import sys,os,re,json,time
from PIL import Image,ImageChops
B=os.path.abspath(os.environ.get('KERO_RUNS','work/emulator/runs')); s=os.path.join(B,sys.argv[1]); shots=[]
REP=re.compile(r'^(\{|ok\b|error\b|Failed:)',re.M)
def out(o):
    try:
        with open(s+'/out.txt','rb') as f: f.seek(o); return f.read().decode('utf-8','replace').replace('\r\n','\n')
    except FileNotFoundError: return ''
def send(cmds):
    o=os.path.getsize(s+'/out.txt'); open(s+'/in.txt','a',encoding='utf-8',newline='\n').write(''.join(c+'\n' for c in cmds)); end=time.time()+100
    while True:
        t=out(o); n=len(REP.findall(t)); dead=os.path.exists(s+'/ended.txt')
        if (n>=len(cmds) and t.endswith('\n')) or dead: break
        if time.time()>end: print('TIMEOUT after',n,'of',len(cmds)); break
        time.sleep(.02)
    im=[m.strip() for m in re.findall(r'image (.*\.png)',t)]
    if 'error' in t.lower() or 'Failed' in t: print(t[-500:])
    elif not im and not all(c.startswith(('advance','press','touch','quit')) for c in cmds): print(t[-900:])
    return im
def mask(p): return Image.open(p).convert('L').point(lambda v:255 if v>225 else 0)
def talk(n,fr=60,key='A',box=None):
    """key '' = only watch (movies): compares the lower screen"""
    k=[]
    im=send([c for _ in range(n) for c in (f'advance {fr}','shot')+(tuple(f'press {q} 3' for q in key.split('/')) if key else ())])
    for p in im:
        m=mask(p)
        if not key: m=m.crop((0,192,256,384))
        if box: m=m.crop(box)
        c=m.histogram()[255]
        if k:
            q,mq,cq=k[-1]; both=ImageChops.multiply(m,mq).histogram()[255]
            if both>=.985*cq and (cq or not c): k[-1]=(p,m,c) if c>cq*1.004 or p==q else k[-1]; continue # same box, more text
        k.append((p,m,c))
    return [q[0] for q in k]
cmds=[]
def flush():
    global cmds
    if cmds: shots.extend(send(cmds)); cmds=[]
for c in sys.argv[2:]:
    m=re.match(r'(\d+)x\((.*)\)$',c)
    if c=='ready':
        t=time.time()
        while not re.search(r'^(ready\b|\{.*"ready": true)',out(0),re.M) and time.time()-t<90: time.sleep(.1)
        time.sleep(.5)
    elif c.startswith('watch'): flush(); a=c.split(); shots.extend(talk(int(a[1]),int(a[2]),''))
    elif c.startswith('tut'): flush(); a=c.split(); shots.extend(talk(int(a[1]),int(a[2]),a[3],(100,142,240,190)))
    elif c.startswith('talk'): flush(); a=c.split(); shots.extend(talk(int(a[1]),int(a[2]) if len(a)>2 else 60,a[3] if len(a)>3 else 'A',(100,142,240,186)))
    else: cmds+=m[2].split(';')*int(m[1]) if m else [c]
flush()
if shots:
    json.dump(shots,open(s+'_last.json','w')); im=[Image.open(p).convert('RGB') for p in shots]; n=min(int(os.environ.get('KERO_COLS',6)),len(im)); w,h=im[0].size
    if all(i.crop((0,192,256,384)).convert('L').getextrema()[1]<40 for i in im): im=[i.crop((0,0,256,192)) for i in im]; h=192
    S=Image.new('RGB',(n*(w+4),(len(im)+n-1)//n*(h+4)),(255,0,255))
    for k,i in enumerate(im): S.paste(i,(k%n*(w+4),k//n*(h+4)))
    S.save(s+'_sheet.png'); print(len(shots),'shots',S.size,os.path.basename(shots[-1]))
