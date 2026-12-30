"""sheets.py <session>…  stack the latest contact sheets into sessions/z.png"""
import sys,os
from PIL import Image
R=os.environ['KERO_RUNS']; a=[Image.open('%s/%s_sheet.png'%(R,n)) for n in sys.argv[1:]]
i=Image.new('RGB',(max(x.width for x in a),sum(x.height+8 for x in a)),(255,255,0)); y=0
for x in a: i.paste(x,(0,y)); y+=x.height+8
i.save(R+'/z.png')
