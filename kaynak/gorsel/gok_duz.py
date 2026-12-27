"""sky without steps: patches of slightly different colour (from earlier repairs) are levelled out, the grain stays, everything that is not sky stays:  gok_duz.py in.png out.png lowest_row"""
import sys,cv2,numpy as np
f,o,y1=sys.argv[1],sys.argv[2],int(sys.argv[3]); a=cv2.imread(f).astype('f4'); H,W=a.shape[:2]; q=a[:y1]; h=y1; Y,X=np.mgrid[0:h,0:W].astype('f4'); u,v=X/W*2-1,Y/h*2-1
B=np.stack([u**i*v**j for i in range(4) for j in range(5) if i+j<5],-1); ok=np.ones((h,W),bool); ok[int(h*.62):]=False
for n in range(12):
    idx=np.where(ok.ravel())[0]; idx=idx[::max(1,len(idx)//40000)]; K=np.linalg.lstsq(B.reshape(-1,B.shape[-1])[idx],q.reshape(-1,3)[idx],rcond=None)[0]; d=np.abs(q-(B@K).astype('f4')).max(2); ok=d<(26 if n<4 else 16 if n<8 else 13)
m=ok.astype('u1'); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5),'u1')); n_,l,st,_=cv2.connectedComponentsWithStats(m); m=np.isin(l,[i for i in range(1,n_) if st[i,4]>400]).astype('u1'); e=cv2.erode(m,np.ones((3,3),'u1')).astype('f4')
def bl(z,s): 
    k=8 if s>20 else 1; w=e; 
    if k>1: z=cv2.resize(z*w[:,:,None],(W//k,h//k),interpolation=cv2.INTER_AREA); w=cv2.resize(w,(W//k,h//k),interpolation=cv2.INTER_AREA); return cv2.resize(cv2.GaussianBlur(z,(0,0),s/k)/np.maximum(cv2.GaussianBlur(w,(0,0),s/k),1e-3)[:,:,None],(W,h),interpolation=cv2.INTER_CUBIC)
    return cv2.GaussianBlur(z*w[:,:,None],(0,0),s)/np.maximum(cv2.GaussianBlur(w,(0,0),s),1e-3)[:,:,None]
P=(B@K).astype('f4'); D=q-P; far=bl(D,70.); near=bl(D,3.5); s=cv2.GaussianBlur(e,(0,0),1.2)[:,:,None]*(e[:,:,None]); b=a.copy(); b[:h]=q+(far-near)*s; print('sky %.0f %%'%(100*e.mean()),'largest change',np.abs(b-a).max().round(1),'typical',np.abs((far-near)*s)[e>0].mean().round(2)); cv2.imwrite(o,np.clip(b+.5,0,255).astype('u1'))
