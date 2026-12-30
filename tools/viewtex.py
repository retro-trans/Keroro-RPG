"""Render .TEX textures: viewtex.py <out.png> <regex>"""
from gfx import *
r=rom(); it=[(n.split('/')[-1][:-4],tex(r.get(n))) for n in r.inv if n.endswith('.TEX') and re.search(sys.argv[2],n)]
print(sheet([(n,i) for n,i in it if i],sys.argv[1],1600))
