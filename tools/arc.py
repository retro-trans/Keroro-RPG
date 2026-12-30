"""Archive shots of the last em.py call into the playtest gallery.
arc.py <session> <stage> "<shot no>|<screen>|<route>[|note]" ...   env: KERO_RUNS (=<run>/sessions), KERO_BUILD
bug captures: "<no>|<screen>|<route>|<note>|<bug id>|<before/failed/verified>" """
import sys,os,json,subprocess
B=os.path.abspath(os.environ['KERO_RUNS']); G=os.path.expanduser(r'~\.claude\skills\playtest-retro-trans-game\scripts\gallery.py')
L=json.load(open(os.path.join(B,sys.argv[1]+'_last.json')))
for a in sys.argv[3:]:
    p=(a.split('|')+['']*6)[:6]; c=[sys.executable,G,os.path.dirname(B),'add',L[int(p[0])-1],'--stage',sys.argv[2],'--screen',p[1],'--build',os.environ.get('KERO_BUILD','v0.1.1-cddf6934'),'--route',p[2]]
    if p[3]: c+=['--note',p[3]]
    if p[4]: c+=['--bug',p[4],'--result',p[5]]
    r=subprocess.run(c,capture_output=True,text=True); print((r.stdout+r.stderr).strip()[-160:])
