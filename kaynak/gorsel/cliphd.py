# small clip from the video model + the big photo it started from -> sharp clip 1188x2112
# Every picture of the clip is enlarged (Real-ESRGAN); where the motion can be followed back to the first picture, the fine detail of the photo is carried along.
import sys,os; sys.path[:0]=['/opt/ad/src','/opt/ad/comp']
import numpy as np,cv2,time
import sr
CL='/opt/ad/clip/'; W,H=1188,2112
gb=lambda a,s: cv2.GaussianBlur(a,(0,0),s)
gr=lambda a: (np.clip(a@np.array((.299,.587,.114),'f4'),0,1)*255).astype('u1')
def dis(): d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); d.setFinestScale(0); return d
def grid(h,w): return np.meshgrid(np.arange(w,dtype='f4'),np.arange(h,dtype='f4'))
def photo(k,w,h):
    """the photo cut exactly like the first picture of the clip, at plate size"""
    S=np.load(f'/opt/ad/sets/{k}.npy').astype('f4'); sh,sw=S.shape[:2]; s=max(w/sw,h/sh); rw,rh=round(sw*s),round(sh*s); x0=(rw-w)//2; y0=(rh-h)//2; X,Y=grid(H,W); X=((X+.5)*w/W+x0)*sw/rw-.5; Y=((Y+.5)*h/H+y0)*sh/rh-.5; return cv2.remap(S,X,Y,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def track(V,D=None):
    """for every picture: where each pixel was in the first picture, and how far that can be trusted"""
    D=D or dis(); n,h,w=V.shape[:3]; X,Y=grid(h,w); g0=gr(V[0]); F=[np.zeros((h,w,2),'f4')]; M=[np.ones((h,w),'f4')]; prev=F[0]
    for i in range(1,n):
        gi=gr(V[i]); f=D.calc(gi,g0,prev.copy()); b=D.calc(g0,gi,None); prev=f; bx=cv2.remap(b,X+f[:,:,0],Y+f[:,:,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); fb=np.linalg.norm(f+bx,axis=2); wv=cv2.remap(V[0],X+f[:,:,0],Y+f[:,:,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); e=gb(np.abs(wv-V[i]).max(2),1.6)
        gx=cv2.Sobel(f,cv2.CV_32F,1,0,ksize=3)/8; gy=cv2.Sobel(f,cv2.CV_32F,0,1,ksize=3)/8; st=gb(np.sqrt((gx**2).sum(2)+(gy**2).sum(2)),1.5)      # stretching of the picture
        m=np.exp(-(e/.055)**2)*np.exp(-(np.maximum(fb-.5,0)/1.2)**2)*np.exp(-(st/.35)**2); F.append(f); M.append(m.astype('f4'))
    M=np.stack(M); k=np.minimum(np.minimum(M,np.concatenate([M[:1],M[:-1]])),np.concatenate([M[1:],M[-1:]])); M=(k+np.concatenate([k[:1],k[:-1]])+np.concatenate([k[1:],k[-1:]]))/3; return np.stack(F),M
def match(V,ref):
    """colours of the clip follow the photo: one gain and offset per channel, measured on the first picture"""
    a=V[0].reshape(-1,3); b=ref.reshape(-1,3); g=np.clip(b.std(0)/(a.std(0)+1e-6),.85,1.18); return np.clip((V-a.mean(0))*g+b.mean(0),0,1).astype('f4')
def hd(name,plate,sig=2.6,th=4,idx=None,log=True):
    V=np.load(CL+name+'.npy').astype('f4')/255; n,h,w=V.shape[:3]; S=photo(plate,w,h); V=match(V,cv2.resize(S,(w,h),interpolation=cv2.INTER_AREA)); t=time.time(); F,M=track(V); t1=time.time(); hp=S-gb(S,sig); X,Y=grid(H,W); idx=range(n) if idx is None else idx; o=np.lib.format.open_memmap(CL+name+'_hd.tmp.npy','w+','u1',(len(idx),H,W,3)); kx,ky=W/w,H/h
    for j,i in enumerate(idx):
        u=sr.up(V[i],W,H,th=th); lo=gb(u,sig); f=cv2.resize(F[i],(W,H),interpolation=cv2.INTER_CUBIC); m=np.clip(gb(cv2.resize(M[i],(W,H),interpolation=cv2.INTER_LINEAR),3),0,1)[:,:,None]; d=cv2.remap(hp,X+f[:,:,0]*kx,Y+f[:,:,1]*ky,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); o[j]=(np.clip(lo+d*m+(u-lo)*(1-m)*1.15,0,1)*255+.5).astype('u1')
    o.flush(); os.replace(CL+name+'_hd.tmp.npy',CL+name+'_hd.npy')
    if log: print('HD',name,'motion tracked for %.0f %% of the picture'%(100*M.mean()),'track %.1fs, pictures %.1fs'%(t1-t,time.time()-t1),flush=True)
if __name__=='__main__':
    for a in sys.argv[1:]: hd(a,a.rsplit('_',1)[0])
    print('HDDONE')
