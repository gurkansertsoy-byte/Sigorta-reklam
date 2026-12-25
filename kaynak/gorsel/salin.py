"""a clip whose first part is good: play it forwards and back again (things that sway).   salin.py <clip> <last good picture> <new clip>"""
import sys,numpy as np; sys.path.insert(0,'/opt/ad/src'); import cliphd as C
a,l,b=sys.argv[1],int(sys.argv[2]),sys.argv[3]; d=np.load(C.CL+a+'_hd.npy',mmap_mode='r'); n=int(np.frombuffer(d[:8].tobytes(),'<i8')[0]); q=np.frombuffer(d[8:8+8*(n+1)].tobytes(),'<i8'); o=8+8*(n+1)
I=list(range(l+1))+list(range(l-1,1,-1)); C.pack(C.CL+b+'_hd.npy',[np.array(d[o+q[i]:o+q[i+1]]) for i in I]); print(b,len(I),'pictures',I)
