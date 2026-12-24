# perspective crops out of the 4k sky photographs
import numpy as np,cv2,os
def hdr(n): return cv2.imread(f'/opt/ad/hdri/{n}/environment_4k.hdr',cv2.IMREAD_UNCHANGED)[:,:,::-1].astype('f4')
def persp(h,yaw,pitch,hfov,w,hh,roll=0.):
    H,W=h.shape[:2]; f=w/2/np.tan(np.radians(hfov)/2); x,y=np.meshgrid(np.arange(w)-w/2+.5,-(np.arange(hh)-hh/2+.5)); d=np.stack([x,y,np.full_like(x,f)],-1).astype('f8'); d/=np.linalg.norm(d,axis=2,keepdims=True)
    r=np.radians(roll); d=np.stack([d[:,:,0]*np.cos(r)-d[:,:,1]*np.sin(r),d[:,:,0]*np.sin(r)+d[:,:,1]*np.cos(r),d[:,:,2]],-1); p=np.radians(pitch); Y=d[:,:,1]*np.cos(p)+d[:,:,2]*np.sin(p); Z=-d[:,:,1]*np.sin(p)+d[:,:,2]*np.cos(p); X=d[:,:,0]
    lon=(np.degrees(np.arctan2(X,Z))+yaw)%360; lat=np.degrees(np.arcsin(np.clip(Y,-1,1))); u=(lon/360*W)%W; v=(90-lat)/180*H-.5; b=np.concatenate([h,h[:,:64]],1); return cv2.remap(b,u.astype('f4'),v.astype('f4'),cv2.INTER_CUBIC)
