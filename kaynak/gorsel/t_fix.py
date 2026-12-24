# try repairs on one picture: t_fix.py plate x0 x1 y0 y1 scale '<json list of repair lists>' -> out/c.jpg (first tile: untouched)
import sys,json,cv2,numpy as np; sys.path.insert(0,'/opt/ad/src')
import prep
n=sys.argv[1]; x0,x1,y0,y1=map(float,sys.argv[2:6]); s=int(sys.argv[6]); D=[v for v in vars(prep).values() if isinstance(v,dict) and 'f2_cam' in v][0]
def cut(q):
    if q: D[n]=q
    else: D.pop(n,None)
    a=(prep.load(n)*255).astype('u1')[:,:,::-1]; h,w=a.shape[:2]; return cv2.resize(a[int(y0*h):int(y1*h),int(x0*w):int(x1*w)],None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC)
R=[cut(q) for q in [None]+json.loads(sys.argv[7])]; c=2 if len(R)<5 else 3
while len(R)%c: R.append(np.zeros_like(R[0]))
cv2.imwrite('/opt/ad/out/c.jpg',np.vstack([np.hstack(R[i:i+c]) for i in range(0,len(R),c)]),[1,92])
