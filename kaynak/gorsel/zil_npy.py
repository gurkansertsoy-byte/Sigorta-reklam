# bell-panel slices -> one float16 plate per light pass
import sys,glob,os; sys.path.insert(0,'/opt/ad/comp')
os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
import cv2,numpy as np,exr
SL=(-2.00,-4.80,-7.60,-10.40,-13.34)      # top to bottom
for p in sys.argv[1:] or 'abc':
    A=[]
    for z in SL:
        f='/opt/ad/out/zil/%s_%.2f.exr'%(p,z)
        if not os.path.exists(f): print('missing',f); A=None; break
        A.append(exr.read(f))
    if A: a=np.vstack(A); print(p,a.shape,[x.shape[0] for x in A],a.min(),a.max()); np.save(f'/opt/ad/conf/zil_{p}.npy',np.clip(a,0,60).astype('f2'))
