import sys,glob,os,json; sys.path.insert(0,'/opt/ad/comp')
import numpy as np,cv2
from concurrent.futures import ProcessPoolExecutor
ST=int(sys.argv[1])
def one(p):
    m=np.load(p,mmap_mode='r'); s=[]
    for i in range(0,m.shape[0],ST):
        g=np.asarray(m[i,200:1700,:,1][::2,::2],'f4'); g=np.log1p(np.maximum(g,0)*8); g=cv2.GaussianBlur(g,(0,0),.8); L=cv2.Laplacian(g,cv2.CV_32F); s.append(float(np.sqrt((np.sort((L**2).ravel())[-len(L.ravel())//50:]).mean())))
    s=np.array(s); k=np.array([s[max(0,i-5):i+6].max() for i in range(len(s))]); r=s/k; bad=[(i,round(float(r[i]),2)) for i in np.argsort(r)[:4]]
    return os.path.basename(p)[:-4],len(s),round(float(np.median(r)),2),bad
P=[f'/opt/ad/conf/{n}.npy' for n in sys.argv[2:]]; ST=int(sys.argv[1])
with ProcessPoolExecutor(4) as ex:
    for r in ex.map(one,P): print(*r,flush=True)
