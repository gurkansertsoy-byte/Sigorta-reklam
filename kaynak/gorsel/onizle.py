# early look at a part of a finished clip while the clip model still has the memory: only a piece of the encoded clip is decoded.   ./tek.sh … onizle.py name cx0 cy0 cx1 cy1 [pictures/8]    (cells of 32 pixels) -> /opt/ad/out/on_<name>.npy
import sys,os; open('/proc/self/oom_score_adj','w').write('1000'); sys.path.insert(0,'/opt/ad/src'); from lrun import *
n=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2:6]); z=np.load(CL+n+'_z.npy'); print(n,z.shape); z=z[:,:,:int(sys.argv[6])+1 if len(sys.argv)>6 else None,y0:y1,x0:x1]; t=time.time()
m=ov.Core().compile_model(vdec(*z.shape[2:]),'CPU',CFG()); KEEP.clear(); gc.collect(); v=unpatch(m([z])[0]); np.save(f'/opt/ad/out/on_{n}.npy',(v*255+.5).astype('u1')); print('ONIZLE',n,v.shape,'%.0fs'%(time.time()-t),flush=True)
