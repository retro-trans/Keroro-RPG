"""Write *.en.json copies without Japanese script, the only ones that may be committed (AGENTS.md).
py -3.11 tools/strip_jp.py      msgs/opts get the row number instead of the Japanese text"""
from common import *
J=re.compile('[\u3041-\u3096\u30a1-\u30fa\u4e00-\u9fff]')
n=0; left=[]
for k in('msgs','opts','data'):
    out=[]
    for i,x in enumerate(load(TR+'/%s.json'%k)):
        if x.get('en'): out.append({'id':x.get('id',i),'en':x['en']}); n+=1
        if x.get('en') and J.search(x['en']): left.append((k,i,x['en'][:40]))
    save(TR+'/%s.en.json'%k,out)
print('stripped',n,'rows; Japanese inside English text:',left)
