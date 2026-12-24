import numpy as np,cv2,onnxruntime as ort
_S=None
def _sess(th=4):
    global _S
    if _S is None:
        o=ort.SessionOptions(); o.intra_op_num_threads=th; o.log_severity_level=3; _S=[ort.InferenceSession(f'/opt/ad/rife/b{i}.onnx',o,providers=['CPUExecutionProvider']) for i in range(4)]
    return _S
def rs(a,w,h): # hwc bilinear, align_corners False without antialias (torch behaviour)
    r=cv2.resize(a,(w,h),interpolation=cv2.INTER_LINEAR); return r if r.ndim==3 else r[:,:,None]
def warp(img,fl,G=[None]):
    h,w=fl.shape[:2]
    if G[0] is None or G[0][0].shape!=(h,w): G[0]=np.meshgrid(np.arange(w,dtype='f4'),np.arange(h,dtype='f4'))
    return cv2.remap(img,G[0][0]+fl[:,:,0],G[0][1]+fl[:,:,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def flow(a,b,t,scale=1,th=4):
    """a,b: HxWx3 float display-referred RGB 0..1. returns flow(H,W,4) and blend mask"""
    S=_sess(th); H,W=a.shape[:2]; ph=(-H)%64; pw=(-W)%64; A=cv2.copyMakeBorder(a,0,ph,0,pw,cv2.BORDER_REPLICATE).astype('f4'); B=cv2.copyMakeBorder(b,0,ph,0,pw,cv2.BORDER_REPLICATE).astype('f4'); h,w=A.shape[:2]
    ts=np.full((h,w,1),t,'f4'); fl=None; m=None; wa,wb=A,B
    for i,sc in enumerate((8*scale,4*scale,2*scale,1*scale)):
        x=np.concatenate([wa,wb,ts]+([m] if m is not None else []),2); sw,sh=int(w/sc),int(h/sc)
        if sc!=1: x=np.concatenate([rs(x[:,:,k:k+4],sw,sh) for k in range(0,x.shape[2],4)],2)
        if fl is not None: x=np.concatenate([x,(rs(fl,sw,sh) if sc!=1 else fl)/sc],2)
        o=S[i].run(None,{'in':x.transpose(2,0,1)[None].astype('f4')})[0][0].transpose(1,2,0); o=np.concatenate([rs(o[:,:,:4],w,h),rs(o[:,:,4:5],w,h)],2); f=o[:,:,:4]*sc*2; mm=o[:,:,4:5]
        fl=f if fl is None else fl+f; m=mm if m is None else m+mm; wa=warp(A,fl[:,:,:2]); wb=warp(B,fl[:,:,2:4])
    return fl[:H,:W],(1/(1+np.exp(-m)))[:H,:W]
def interp(A,B,a,b,t,fs=.5,scale=1,th=4):
    """A,B: list of full res float images (passes) ; a,b: display-referred guide images"""
    H,W=a.shape[:2]; sa=cv2.resize(a,None,fx=fs,fy=fs,interpolation=cv2.INTER_AREA); sb=cv2.resize(b,None,fx=fs,fy=fs,interpolation=cv2.INTER_AREA)
    fl,m=flow(sa,sb,t,scale,th); fl=cv2.resize(fl,(W,H),interpolation=cv2.INTER_CUBIC)/fs; m=cv2.resize(m,(W,H),interpolation=cv2.INTER_LINEAR)[:,:,None]
    # content that enters or leaves at the picture edge exists in one key only: take it from that key instead of a smeared border
    ca,cb=inside(fl[:,:,:2]),inside(fl[:,:,2:4]); wa,wb=m*(ca+1e-3),(1-m)*(cb+1e-3); m=wa/np.maximum(wa+wb,1e-6)
    return [warp2(x,fl[:,:,:2])*m+warp2(y,fl[:,:,2:4])*(1-m) for x,y in zip(A,B)]
def inside(fl,soft=48.):
    h,w=fl.shape[:2]; X,Y=np.meshgrid(np.arange(w,dtype='f4'),np.arange(h,dtype='f4')); X=X+fl[:,:,0]; Y=Y+fl[:,:,1]; d=np.minimum(np.minimum(X,w-1-X),np.minimum(Y,h-1-Y)); return np.clip((d-3)/soft,0,1)[:,:,None].astype('f4')
def warp2(img,fl):
    h,w=fl.shape[:2]; X,Y=np.meshgrid(np.arange(w,dtype='f4'),np.arange(h,dtype='f4')); return cv2.remap(img,X+fl[:,:,0],Y+fl[:,:,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
