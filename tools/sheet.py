"""Montage of screenshots: py -3.11 tools/sheet.py <outdir> <out.png> 1 2 3 ... (max 6 per row)"""
import sys
from PIL import Image
d,out=sys.argv[1:3]; n=[int(x) for x in sys.argv[3:]]
im=[Image.open('%s/shot-%04d.png'%(d,i)).convert('RGB') for i in n]
c=min(5,len(im)); r=(len(im)+c-1)//c
s=Image.new('RGB',(c*260,r*388),(255,0,255))
for k,i in enumerate(im): s.paste(i,(k%c*260,k//c*388))
s.save(out)
