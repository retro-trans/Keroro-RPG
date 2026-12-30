"""Compare a built ROM with the original: verify.py <rom> -> list of changed files, header/FAT sanity"""
from common import *
a=rom(); b=Rom(sys.argv[1]); assert a.names==b.names
ch=[a.names.get(i,'ovl/%d'%i) for i in range(len(a.fat)) if a.file(i)!=b.file(i)]
print(len(ch),'changed files'); print('\n'.join(ch[:40])); ends=sorted(b.fat); print('overlaps',sum(1 for x,y in zip(ends,ends[1:]) if x[1]>y[0]),'used',hex(b.used),'size',len(b.d))
