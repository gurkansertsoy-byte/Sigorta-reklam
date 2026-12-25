# small clip from the video model + the big photo it started from -> sharp clip 1188x2112
# Every picture of the clip is enlarged (Real-ESRGAN); where the motion can be followed back to the first picture, the fine detail of the photo is carried along.
import sys,os; sys.path[:0]=['/opt/ad/src','/opt/ad/comp']
import numpy as np,cv2,time,json
import sr
CL='/opt/ad/clip/'; W,H=1188,2112
gb=lambda a,s: cv2.GaussianBlur(a,(0,0),s)
gr=lambda a: (np.clip(a@np.array((.299,.587,.114),'f4'),0,1)*255).astype('u1')
def dis(): d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); d.setFinestScale(0); return d
def grid(h,w): return np.meshgrid(np.arange(w,dtype='f4'),np.arange(h,dtype='f4'))
def pack(path,L):
    """finished pictures as JPEG 97 without colour subsampling, one file (a raw clip would need ten times the space): count, offsets, data"""
    L=[cv2.imencode('.jpg',a[:,:,::-1],[cv2.IMWRITE_JPEG_QUALITY,97,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])[1].reshape(-1) if a.ndim==3 else a for a in L]
    n=len(L); q=np.concatenate([[0],np.cumsum([len(a) for a in L])]).astype('<i8'); np.save(path+'.tmp.npy',np.concatenate([np.array([n],'<i8').view('u1'),q.view('u1')]+L)); os.replace(path+'.tmp.npy',path)
def photo(k,w,h,y0=-1.):
    """the photo cut exactly like the first picture of the clip, at plate size -> cut, whole photo, first row of the cut"""
    P=np.load(f'/opt/ad/sets/{k}.npy').astype('f4'); r0=0; S=P
    if y0>=0: r0=round(y0*P.shape[0]); S=P[r0:r0+round(P.shape[1]*h/w)]
    sh,sw=S.shape[:2]; oh,ow=(sh,sw) if y0>=0 else (H,W); s=max(w/sw,h/sh); rw,rh=max(w,round(sw*s)),max(h,round(sh*s)); x0=(rw-w)//2; y0_=(rh-h)//2; X,Y=grid(oh,ow); X=((X+.5)*w/ow+x0)*sw/rw-.5; Y=((Y+.5)*h/oh+y0_)*sh/rh-.5; return cv2.remap(S,X,Y,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),P,r0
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
def drift(F,M,w,h,band=.24):
    """slow camera movement of the clip, measured on the still background near the upper edge -> for every picture the matrix picture i -> photo"""
    B=[]; y1=int(h*band); X,Y=grid(y1,w); st=6
    for f,m in zip(F,M):
        a=np.stack([X,Y],2)[::st,::st].reshape(-1,2); d=f[:y1][::st,::st].reshape(-1,2); ok=m[:y1][::st,::st].reshape(-1)>.45; q=None
        if ok.sum()>40: q,_=cv2.estimateAffinePartial2D(a[ok],(a+d)[ok],method=cv2.RANSAC,ransacReprojThreshold=.7)
        B.append(q if q is not None and abs(q[0,0]-1)<.25 else (B[-1] if B else np.float64([[1,0,0],[0,1,0]])))
    B=np.stack(B); k=np.exp(-.5*(np.arange(-4,5)/1.6)**2); k/=k.sum(); P=np.concatenate([B[:1].repeat(4,0),B,B[-1:].repeat(4,0)]); return np.stack([(P[i:i+9]*k[:,None,None]).sum(0) for i in range(len(B))])
KEEP=dict(f11_sahil=(.865,0,1.,.345),f11_vapur=(.0,.38,.30,.455))      # places that always stay the photo (fractions of the plate)
WALL=dict(f1_berber=((0,0,.100,.64),(.790,0,1.,1.)))      # the same for clips of the whole plate: the photo follows the slow camera movement of the clip
def hd(name,plate,sig=2.6,th=4,idx=None,log=True,y0=None):
    if y0 is None: y0=json.load(open(CL+name+'.json'))['y0'] if os.path.exists(CL+name+'.json') else -1.
    V=np.load(CL+name+'.npy').astype('f4')/255; n,h,w=V.shape[:3]; S,P,r0=photo(plate,w,h,y0); V=match(V,cv2.resize(S,(w,h),interpolation=cv2.INTER_AREA)); t=time.time(); F,M=track(V); t1=time.time(); hp=S-gb(S,sig); RH,RW=S.shape[:2]; X,Y=grid(RH,RW); idx=range(n) if idx is None else idx; o=[]; kx,ky=RW/w,RH/h
    if y0>=0:
        B=drift(F,M,w,h); R=np.ones(RH,'f4'); e=int(RH*.09); r=np.clip(np.arange(e)/e,0,1); R[:e]=r*r*(3-2*r)
        if r0+RH<H-4: R[-e:]=np.minimum(R[-e:],R[:e][::-1])
        R=R[:,None,None]; g0=None
        if plate in KEEP: kx0,ky0,kx1,ky1=KEEP[plate]; q=np.zeros((RH,RW),'f4'); q[max(0,int(ky0*H)-r0):max(0,int(ky1*H)-r0),int(kx0*RW):int(kx1*RW)+1]=1; R=R*(1-gb(q,14))[:,:,None]
    WL=None
    if y0<0 and plate in WALL:
        B=drift(F,M,w,h); WL=np.zeros((RH,RW),'f4')
        for x0_,y0_,x1_,y1_ in WALL[plate]: WL[int(y0_*RH):int(y1_*RH)+1,int(x0_*RW):int(x1_*RW)+1]=1
        WL=gb(cv2.copyMakeBorder(WL,60,60,60,60,cv2.BORDER_REPLICATE),9)[60:-60,60:-60]
    for j,i in enumerate(idx):
        u=sr.up(V[i],RW,RH,th=th); lo=gb(u,sig); f=cv2.resize(F[i],(RW,RH),interpolation=cv2.INTER_CUBIC); m=np.clip(gb(cv2.resize(M[i],(RW,RH),interpolation=cv2.INTER_LINEAR),3),0,1)[:,:,None]; d=cv2.remap(hp,X+f[:,:,0]*kx,Y+f[:,:,1]*ky,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); a=np.clip(lo+d*m+(u-lo)*(1-m)*1.15,0,1)
        if y0>=0:
            b=B[i].copy(); q=np.float64([[b[0,0],b[0,1]*kx/ky,b[0,2]*kx],[b[1,0]*ky/kx,b[1,1],b[1,2]*ky]]); q[0,2]-=q[0,1]*r0; q[1,2]+=r0-q[1,1]*r0         # small region coordinates -> whole plate
            bg=cv2.warpAffine(P,q,(W,H),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT_101); z=slice(r0+e//4,r0+e); g=np.clip((a[e//4:e].reshape(-1,3).mean(0)+.02)/(bg[z].reshape(-1,3).mean(0)+.02),.8,1.25); g0=g if g0 is None else g0*.6+g*.4; out=np.clip(bg*g0,0,1); out[r0:r0+RH]=out[r0:r0+RH]*(1-R)+a*R; a=out
        if WL is not None:
            b=B[i].copy(); q=np.float64([[b[0,0],b[0,1]*kx/ky,b[0,2]*kx],[b[1,0]*ky/kx,b[1,1],b[1,2]*ky]]); FL=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP; bg=cv2.warpAffine(S,q,(RW,RH),flags=FL,borderMode=cv2.BORDER_REFLECT_101); mw=np.clip(cv2.warpAffine(WL,q,(RW,RH),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE),0,1)[:,:,None]
            g=np.clip(((a*mw).reshape(-1,3).sum(0)/mw.sum()+.02)/((bg*mw).reshape(-1,3).sum(0)/mw.sum()+.02),.85,1.18); g0=g if j==0 else g0*.7+g*.3; a=a*(1-mw)+np.clip(bg*g0,0,1)*mw
        o.append(cv2.imencode('.jpg',(np.clip(a,0,1)*255+.5).astype('u1')[:,:,::-1],[cv2.IMWRITE_JPEG_QUALITY,97,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])[1].reshape(-1))
    pack(CL+name+'_hd.npy',o)
    if log: print('HD',name,'motion tracked for %.0f %% of the picture'%(100*M.mean()),'track %.1fs, pictures %.1fs'%(t1-t,time.time()-t1),('camera moved %.1f px'%np.abs(B[:,:,2]).max()) if y0>=0 or WL is not None else '',flush=True)
if __name__=='__main__':
    for a in sys.argv[1:]: hd(a,a.rsplit('_',1)[0])
    print('HDDONE')
