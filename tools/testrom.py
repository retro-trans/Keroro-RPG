"""Make a TEST ROM where entering the Hinata house runs commands of your choice (jump to a map, shop, card game, staff roll...).
py -3.11 tools/testrom.py <in.nds> <out.nds> CMD [CMD...]      load a save made on the world map (work/source/saves/world1.sav)
 CMD = "<opcode hex> n n n ..."             numbers fill the command's fields in order (see tools/dumpscript.py)
     | "@<script path>|<sub>|<first>|<last>"  copy raw commands first..last of a script in the input ROM (labels/jumps excluded)
     | "say <n,n,...>"                        copy message commands number n of work/source/text/scripts.json (index in the list)
 In game: load, walk up to the house, press A.  Test ROMs are for checking only and are never released."""
from common import *; import sys,struct
from ndsfs import NDSRom; from scriptvm import VM; from scriptfile import split_archive,join_archive; from extract_scripts import parse
from ndsrom import Rom
MAP='_Data/Field/Script/Twn_00/Idx_00/Event.dat'; SUB='900.dat'
def asm(vm,s):
    v=s.split(); op=int(v[0],16); v=[int(x,0) for x in v[1:]]
    f=vm.parse(bytes([op]+([v[0]&255] if v else []))+bytes(400),0)[2]; assert len(f)==len(v),('fields',s,[n for _,n in f])
    return bytes([op])+b''.join((x&(1<<8*n)-1).to_bytes(n,'little') for (q,n),x in zip(f,v))
def main():
    src,out=sys.argv[1:3]; r=Rom(src) if isinstance(Rom,type) else rom(); N=NDSRom.load(src); vm=VM(); C=[]
    arc=split_archive(N.get(MAP)); d=dict(arc)
    ids=None
    for a in sys.argv[3:]:
        if a[0]=='@':
            f,sub,x,y=a[1:].split('|'); b=dict(split_archive(N.get('_Data/Field/Script/'+f)))[sub] if sub else N.get('_Data/Field/Script/'+f); c,ok=parse(vm,b)
            C+=[b[q[1]:q[3]] for q in c[int(x):int(y)+1] if q[0] not in(0,1,2,3,6)]
        elif a.startswith('say '):
            ids=ids or load('work/source/text/scripts.json')
            for k in a[4:].split(','):
                p,_,i=ids[int(k)]['id'].rpartition('#'); m=re.match(r'(.*?/Idx_\d+)/(.*)',p); fn='_Data/Field/Script/'+((m[1]+'/Event.dat') if m else p); b=N.get(fn); ar=split_archive(b)
                b=dict(ar)[m[2] if m else ''] if ar else b; c,ok=parse(vm,b); q=c[int(i)]; C+=[b[q[1]:q[3]],b'\x22',b'\x05']
        else: C.append(asm(vm,a))
    s=struct.pack('<H',len(C))+b''.join(C); c,ok=parse(vm,s); assert ok,'bad script'
    items=[(n,s if n==SUB else b) for n,b in arc]; N.replace(MAP,join_archive(items)); N.save(out); print(out,len(C),'commands')
if __name__=='__main__': main()
