# in-between pictures: RIFE v4 (MIT, weights from the PyPI package vsrife 2.0.0) as an OpenVINO graph. Gives the motion between two pictures for any moment;
# the pictures themselves are moved with a bicubic filter in full resolution, so nothing gets softer.
import sys,os,zipfile,pickle,collections; sys.path.insert(0,'/opt/ad/src')
import numpy as np,cv2,openvino as ov
from openvino import opset13 as O
M_='/opt/models/kaynak/rife40.pkl'; F=np.float32; DT={'FloatStorage':'<f4','HalfStorage':'<f2','LongStorage':'<i8'}
def weights(p=M_):
    Z=zipfile.ZipFile(p); pk=[n for n in Z.namelist() if n.endswith('data.pkl')][0]; root=pk[:-8]
    class St:
        def __init__(s,n): s.n=n
    def rebuild(st,off,size,stride,*a):
        n=int(np.prod(size)) if size else 1; e=1; ok=True
        for d,t in zip(size[::-1],stride[::-1]): ok&=(t==e or d==1); e*=d
        assert ok,'only plain tensors'; return st[off:off+n].reshape(size)
    class U(pickle.Unpickler):
        def find_class(s,m,n):
            if (m,n)==('collections','OrderedDict'): return collections.OrderedDict
            if (m,n)==('torch._utils','_rebuild_tensor_v2'): return rebuild
            if m=='torch' and n in DT: return St(n)
            raise pickle.UnpicklingError(f'blocked {m}.{n}')
        def persistent_load(s,p): _,t,key,_,_=p; return np.frombuffer(Z.read(root+'data/'+key),DT[t.n])
    import io; return {k.replace('module.',''):v for k,v in U(io.BytesIO(Z.read(pk))).load().items()}
C=lambda v: O.constant(np.asarray(v,F)); I=lambda v: O.constant(np.asarray(v,np.int64))
def graph(H,W,scales=(8,4,2,1),ens=True):
    w=weights(); a=O.parameter([1,3,H,W],F,name='a'); b=O.parameter([1,3,H,W],F,name='b'); t=O.parameter([1],F,name='t'); T=O.broadcast(O.reshape(t,I([1,1,1,1]),False),I([1,1,H,W]))
    def cv(x,n,s=1): y=O.convolution(x,C(w[n+'.0.weight']),[s,s],[1,1],[1,1],[1,1]); y=O.add(y,C(w[n+'.0.bias'].reshape(1,-1,1,1))); return O.prelu(y,C(w[n+'.1.weight'].reshape(1,-1,1,1)))
    rs=lambda x,s: x if s==1 else O.interpolate(x,C([s,s]),'linear_onnx','scales',[0,0],[0,0],'half_pixel','round_prefer_floor',False,-.75,I([2,3]))
    def block(i,x,flow,s):
        n=f'block{i}.'; x=rs(x,1/s)
        if flow is not None: x=O.concat([x,O.multiply(rs(flow,1/s),C(1/s))],1)
        f=cv(cv(x,n+'conv0.0',2),n+'conv0.1',2); y=f
        for j in range(8): y=cv(y,n+f'convblock.{j}')
        y=O.add(y,f); y=O.convolution_backprop_data(y,C(w[n+'lastconv.weight']),[2,2],I([y.output(0).shape[2]*2,y.output(0).shape[3]*2]),[1,1],[1,1],[1,1]); y=O.add(y,C(w[n+'lastconv.bias'].reshape(1,-1,1,1))); y=rs(y,2*s); fl,m=O.variadic_split(y,I(1),I([4,1])).outputs(); return O.multiply(fl,C(2.*s)),m
    gx,gy=np.meshgrid(np.linspace(-1,1,W),np.linspace(-1,1,H)); base=C(np.stack([gx,gy],-1)[None]); k=C(np.array([2/(W-1),2/(H-1)]).reshape(1,2,1,1))
    warp=lambda im,f: O.grid_sample(im,O.add(base,O.transpose(O.multiply(f,k),I([0,2,3,1]))),{'align_corners':True,'mode':'bilinear','padding_mode':'border'})
    sw=lambda f: O.concat(O.variadic_split(f,I(1),I([2,2])).outputs()[::-1],1); T1=O.subtract(C(1.),T); av=lambda p,q: O.multiply(O.add(p,q),C(.5)); fl=m=None; wa,wb=a,b
    for i,s in enumerate(scales):
        if fl is None: f0,m0=block(i,O.concat([a,b,T],1),None,s)
        else: f0,m0=block(i,O.concat([wa,wb,T,m],1),fl,s)
        if ens:
            f1,m1=block(i,O.concat([b,a,T1],1),None,s) if fl is None else block(i,O.concat([wb,wa,T1,O.negative(m)],1),sw(fl),s); f0=av(f0,sw(f1)); m0=av(m0,O.negative(m1))
        fl=f0 if fl is None else O.add(fl,f0); m=m0 if m is None else O.add(m,m0); p,q=O.variadic_split(fl,I(1),I([2,2])).outputs(); wa,wb=warp(a,p),warp(b,q)
    return ov.Model([O.concat([fl,O.sigmoid(m)],1)],[a,b,t],'rife')
_r={}
def net(H,W,scales,th):
    k=(H,W,scales,th)
    if k not in _r: _r.clear(); _r[k]=ov.Core().compile_model(graph(H,W,scales),'CPU',{'INFERENCE_PRECISION_HINT':'f32','INFERENCE_NUM_THREADS':th,'PERFORMANCE_HINT':'LATENCY'}).create_infer_request()
    return _r[k]
def motion(A,B,t,size=None,scales=(8,4,2,1),th=4):
    """A,B: rgb 0..1 ; -> flow from the new moment to A, to B (pixels of the picture) and the weight of A"""
    h,w=A.shape[:2]; k=1. if size is None else size/max(h,w); hh,ww=round(h*k),round(w*k); q=lambda a: a if (hh,ww)==(h,w) else cv2.resize(a,(ww,hh),interpolation=cv2.INTER_AREA); P=32*max(scales)//2; H_,W_=-(-hh//P)*P,-(-ww//P)*P
    g=lambda a: cv2.copyMakeBorder(q(a),0,H_-hh,0,W_-ww,cv2.BORDER_REPLICATE).transpose(2,0,1)[None].astype('f4'); r=net(H_,W_,tuple(scales),th); r.infer(dict(a=g(A),b=g(B),t=np.array([t],'f4'))); o=r.get_output_tensor(0).data[0,:,:hh,:ww].transpose(1,2,0).copy()
    if (hh,ww)!=(h,w): o=cv2.resize(o,(w,h),interpolation=cv2.INTER_LINEAR); o[:,:,:4]*=w/ww
    return o[:,:,:2],o[:,:,2:4],o[:,:,4:]
IZ=None      # a list here collects (how strong, x, y) of the strongest double image of every in-between picture
def between(A,B,t,**k):
    if t<.01: return A
    if t>.99: return B
    fa,fb,m=motion(A,B,t,**k); h,w=A.shape[:2]; X,Y=np.meshgrid(np.arange(w,dtype='f4'),np.arange(h,dtype='f4')); g=lambda a,f: cv2.remap(a,X+f[:,:,0],Y+f[:,:,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); ga,gb=g(A,fa),g(B,fb)
    if IZ is not None: d=cv2.resize(np.abs(ga-gb).max(2)*(4*m*(1-m)).reshape(h,w),(w//4,h//4),interpolation=cv2.INTER_AREA); d=cv2.GaussianBlur(d,(0,0),2.5); q=int(d.argmax()); IZ.append((float(d.flat[q]),q%(w//4)*4,q//(w//4)*4))      # where the two pictures disagree about the same thing: it would be seen twice
    return np.clip(ga*m+gb*(1-m),0,1)
def retime(V,src,dst,t=None,**k):
    """clip uint8 [n,h,w,3] at src pictures a second -> dst pictures a second.   t: moment of every picture, counted in pictures, if they are not evenly spaced (the model leaves one out every second)"""
    n=len(V); t=np.arange(n,dtype='f8') if t is None else np.asarray(t,'f8'); N=int(t[-1]/src*dst+1e-6)+1; o=np.empty((N,)+V.shape[1:],'u1')
    for i in range(N):
        q=i*src/dst; j=min(int(np.searchsorted(t,q+1e-6,'right'))-1,n-1); f=0. if j==n-1 else (q-t[j])/(t[j+1]-t[j])
        if f<.01 or j==n-1: o[i]=V[j]; continue
        o[i]=(between(V[j].astype('f4')/255,V[j+1].astype('f4')/255,f,**k)*255+.5).astype('u1')
    return o
