# Does the camera of a finished film ever change its speed or direction within one moment?  The common movement of the whole picture is measured from picture to picture ; cuts, fades and the shaking of a crash are named too, so look at the seconds that are listed.
#   kayma.py film.mp4 [film.mp4 ...]
import sys,os,cv2,numpy as np
cv2.setNumThreads(1)
def yol(mp4):
    c=cv2.VideoCapture(mp4); M=[]; old=None; F=None
    while True:
        ok,g=c.read()
        if not ok: break
        g=cv2.cvtColor(cv2.resize(g,(540,960),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY); n=None
        if old is not None:
            p=cv2.goodFeaturesToTrack(old,500,.004,9)
            if p is not None and len(p)>30:
                q,st,_=cv2.calcOpticalFlowPyrLK(old,g,p,None,winSize=(21,21),maxLevel=3); k=st[:,0]==1; r,s=cv2.calcOpticalFlowPyrLK(g,old,q,None,winSize=(21,21),maxLevel=3)[:2]; k&=(s[:,0]==1)&(np.linalg.norm(r-p,axis=2)[:,0]<.3)
                if k.sum()>30:
                    A,i=cv2.estimateAffinePartial2D(p[k],q[k],method=cv2.RANSAC,ransacReprojThreshold=.35)
                    if A is not None and i.mean()>.35: n=A
            M.append(n)
        old=g
    return M
def ara(M,esik=30.):
    P=np.array([[270,480,1],[60,120,1],[480,120,1],[60,840,1],[480,840,1]],'f4'); V=np.array([(P@A.T-P[:,:2])*120 if A is not None else np.full((5,2),np.nan) for A in M])      # px/s of the finished picture
    w=4; O=[]
    for t in range(w,len(V)-w):
        a,b=V[t-w:t],V[t:t+w]
        if np.isnan(a).any() or np.isnan(b).any(): continue
        O.append((float(np.linalg.norm(np.median(b,0)-np.median(a,0),axis=1).max()),(t+1)/60))
    O.sort(reverse=True); E=[]
    for d,t in O:
        if d<esik: break
        if all(abs(t-x)>.25 for _,x in E): E.append((d,t))
    return O,E
if __name__=='__main__':
    for f in sys.argv[1:]:
        M=yol(f); O,E=ara(M); print(f"{os.path.basename(f):22s} measured {len(O)*100//max(1,len(M))} % ; change of speed over 30 px/s: "+(', '.join(f'{t:.2f} s ({d:.0f})' for d,t in sorted(E,key=lambda x:x[1])) or 'none'),flush=True)
