import numpy as np,cv2,os
_h={}
def load(n):
    if n not in _h:
        p=f'/opt/ad/dl/h/{n}/environment_4k.hdr'; p=p if os.path.exists(p) else f'/opt/ad/hdri/{n}/environment_4k.hdr'; a=cv2.imread(p,cv2.IMREAD_ANYDEPTH|cv2.IMREAD_COLOR); _h[n]=a[:,:,::-1].astype('f4')
    return _h[n]
def persp(n,yaw,pitch,vfov,w,h):
    e=load(n); H,W=e.shape[:2]; f=h/2/np.tan(np.radians(vfov)/2); y,x=np.mgrid[0:h,0:w].astype('f4'); d=np.stack([(x-w/2)/f,-(y-h/2)/f,np.ones_like(x)],2); d/=np.linalg.norm(d,axis=2,keepdims=True); p=np.radians(pitch); c,s=np.cos(p),np.sin(p); Y=d[:,:,1]*c+d[:,:,2]*s; Z=-d[:,:,1]*s+d[:,:,2]*c; X=d[:,:,0]; lon=np.arctan2(X,Z)+np.radians(yaw); lat=np.arcsin(np.clip(Y,-1,1)); u=((lon/(2*np.pi)+.5)%1)*W; v=(.5-lat/np.pi)*H
    ee=np.hstack([e,e[:,:8]]); return cv2.remap(ee,u.astype('f4'),v.astype('f4'),cv2.INTER_LINEAR)
