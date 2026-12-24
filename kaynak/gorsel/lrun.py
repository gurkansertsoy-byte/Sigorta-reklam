# photo -> short clip.  lrun.py enc|dit|dec : three separate passes so that the big parts are never in memory together
# jobs: /opt/ad/lq.txt  "plate WxHxFRAMES seed [steps]" ; motion prompts: src/hareket.py
import sys,os,gc,time,json; sys.path.insert(0,'/opt/ad/src'); from ltx import *; import cv2
Q='/opt/ad/lq.txt'; CL='/opt/ad/clip/'; os.makedirs(CL,exist_ok=True)
def jobs():
    r=[]
    for l in open(Q):
        a=l.split()
        if a: W,H,T=map(int,a[1].split('x')); r.append((a[0],W,H,T,int(a[2]),int(a[3]) if len(a)>3 else 8))
    return r
def tag(j): return f'{j[0]}_{j[4]}'
def sig(n):
    """8 = the schedule the model was distilled for; shorter runs leave out steps from its nearly flat beginning"""
    return {8:SIG,6:(1.,.9875,.975,.909375,.725,.421875,0.),5:(1.,.975,.909375,.725,.421875,0.),4:(1.,.95,.85,.5,0.)}[n]
def still(k,W,H):
    f='/opt/ad/sets/%s.npy'%k; im=np.load(f).astype('f4') if os.path.exists(f) else cv2.imread('/opt/ad/img/%s_11.png'%k)[:,:,::-1].astype('f4')/255
    h,w=im.shape[:2]; s=max(W/w,H/h); im=cv2.resize(im,(round(w*s),round(h*s)),interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC); y=(im.shape[0]-H)//2; x=(im.shape[1]-W)//2; return np.ascontiguousarray(np.clip(im[y:y+H,x:x+W],0,1))
def enc(c):
    m={}
    for j in jobs():
        k,W,H=j[:3]; o=CL+k+f'_{W}x{H}_z0.npy'
        if os.path.exists(o): continue
        if (H,W) not in m: m.clear(); gc.collect(); m[(H,W)]=c.compile_model(venc(H//4,W//4,1),'CPU',CFG()); KEEP.clear(); gc.collect()
        t=time.time(); z=m[(H,W)]([patch(h264(still(k,W,H))[None])])[0]; np.save(o,z.astype('f4')); print('enc',k,z.shape,'std %.2f'%z.std(),'%.1fs'%(time.time()-t),flush=True)
class Dit:
    def __init__(s,c):
        s.r=[]; t=time.time(); s.m=Mods()
        for k in range(PARTS): m=c.read_model(OVD+f'p{k}.xml'); s.r.append(c.compile_model(m,'CPU',CFG()).create_infer_request()); del m; gc.collect(); print('part',k,'%.0fs'%(time.time()-t),flush=True)
    def v(s,x,idx,sg,ctx,cs):
        q=s.m(sg); b=dict(idx=idx,tm=q['tm'],pm=q['pm'],ctx=ctx,cos=cs[0],sin=cs[1]); h=x
        for k,r in enumerate(s.r):
            r.infer({**b,('x' if k==0 else 'h'):h,**({'em':q['em']} if k==PARTS-1 else {})}); h=r.get_output_tensor(0)
        return h.data
    def __call__(s,z0,ctx,T,seed,steps,log=True):
        """z0: clean latent of the first frame [1,128,1,h,w]"""
        _,_,_,h,w=z0.shape; n=T*h*w; n0=h*w; x=np.random.default_rng(seed).normal(size=(1,n,128)).astype('f4'); x[0,:n0]=z0.reshape(128,-1).T; idx=np.r_[np.zeros(n0,'i8'),np.ones(n-n0,'i8')]; cs=pos(T,h,w); sg=sig(steps)
        for a,b in zip(sg,sg[1:]):
            t=time.time(); v=s.v(x,idx,a,ctx,cs); x[:,n0:]+=(b-a)*v[:,n0:]
            if log: print('  sigma %.3f %.1fs  v std %.3f'%(a,time.time()-t,v[:,n0:].std()),flush=True)
        return x[0].T.reshape(1,128,T,h,w)
def dit_(c):
    D_=Dit(c); idle=0
    while True:
        J=[j for j in jobs() if not os.path.exists(CL+tag(j)+'_z.npy') and os.path.exists(CL+j[0]+f'_{j[1]}x{j[2]}_z0.npy') and os.path.exists(f'/opt/ad/cond/ltx_{j[0]}.npy')]
        if not J:
            if os.path.exists('/opt/ad/lstop'): break
            time.sleep(3); continue
        j=J[0]; k,W,H,N_,s,st=j; t=time.time(); z=D_(np.load(CL+k+f'_{W}x{H}_z0.npy'),np.load(f'/opt/ad/cond/ltx_{k}.npy').astype('f4')[None],(N_-1)//8+1,s,st); np.save(CL+tag(j)+'_z.npy',z); print('DIT',tag(j),'%.0fs'%(time.time()-t),flush=True)
def dec(c):
    m={}
    for j in sorted(jobs(),key=lambda j:j[1:4]):
        o=CL+tag(j)+'.npy'; f=CL+tag(j)+'_z.npy'
        if os.path.exists(o) or not os.path.exists(f): continue
        z=np.load(f); q=z.shape[2:]
        if q not in m: m.clear(); gc.collect(); m[q]=c.compile_model(vdec(*q),'CPU',CFG()); KEEP.clear(); gc.collect()
        t=time.time(); v=unpatch(m[q]([z])[0]); np.save(o,(v*255+.5).astype('u1')); print('dec',tag(j),v.shape,'%.0fs'%(time.time()-t),flush=True)
def sheet(names,n=6,w=200):
    R=[]
    for a in names: v=np.load(CL+a+'.npy'); R.append(np.hstack([cv2.resize(v[i],(w,int(w*v.shape[1]/v.shape[2])),interpolation=cv2.INTER_AREA) for i in np.linspace(0,len(v)-1,n).round().astype(int)]))
    cv2.imwrite('/opt/ad/out/clips.png',np.vstack(R)[:,:,::-1])
if __name__=='__main__':
    c=ov.Core()
    if sys.argv[1]=='sheet': sheet(sys.argv[2:])
    else: dict(enc=enc,dit=dit_,dec=dec)[sys.argv[1]](c); print(sys.argv[1].upper()+'DONE',flush=True)
