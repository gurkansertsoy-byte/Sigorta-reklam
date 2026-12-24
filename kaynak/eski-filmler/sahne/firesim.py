# firesim.py out_dir frames [scale] : own gas/combustion solver (numba + FFT), writes the flame's temperature and soot as float16 per frame
import sys,os,time,math,numpy as np,numba as nb,scipy.fft as sf
out=sys.argv[1]; NF=int(sys.argv[2]); sc=float(sys.argv[3]) if len(sys.argv)>3 else 1.; os.makedirs(out,exist_ok=True); nb.set_num_threads(3)
NX,NY,NZ=int(224*sc)//2*2,int(56*sc)//2*2,int(128*sc)//2*2; h=1./NZ; rng=np.random.default_rng(5); f4='f4'   # x wide, y depth, z up ; box height =1
@nb.njit(parallel=True,fastmath=True,cache=True)
def adv(fs,u,v,w,k,out_):
    n,nx,ny,nz=fs.shape
    for i in nb.prange(nx):
        for j in range(ny):
            for l in range(nz):
                x=i-k*u[i,j,l]; y=j-k*v[i,j,l]; z=l-k*w[i,j,l]
                # one midpoint correction
                xm=min(max(.5*(i+x),0.),nx-1.001); ym=min(max(.5*(j+y),0.),ny-1.001); zm=min(max(.5*(l+z),0.),nz-1.001); a=int(xm); b=int(ym); c=int(zm)
                x=i-k*u[a,b,c]; y=j-k*v[a,b,c]; z=l-k*w[a,b,c]
                x=x%nx; y=min(max(y,0.),ny-1.001); z=min(max(z,0.),nz-1.001)
                a=int(x); b=int(y); c=int(z); fx=x-a; fy=y-b; fz=z-c; a%=nx; a1=(a+1)%nx
                for q in range(n):
                    g=fs[q]
                    out_[q,i,j,l]=((g[a,b,c]*(1-fz)+g[a,b,c+1]*fz)*(1-fy)+(g[a,b+1,c]*(1-fz)+g[a,b+1,c+1]*fz)*fy)*(1-fx)+((g[a1,b,c]*(1-fz)+g[a1,b,c+1]*fz)*(1-fy)+(g[a1,b+1,c]*(1-fz)+g[a1,b+1,c+1]*fz)*fy)*fx
@nb.njit(parallel=True,fastmath=True,cache=True)
def corr(fs,f1,f0,o):
    n,nx,ny,nz=fs.shape
    for i in nb.prange(nx):
        a=(i-1)%nx; b=(i+1)%nx
        for j in range(ny):
            j0=max(j-1,0); j1=min(j+1,ny-1)
            for l in range(nz):
                l0=max(l-1,0); l1=min(l+1,nz-1)
                for q in range(n):
                    c=f1[q,i,j,l]; g=f1[q]; lo=min(c,g[a,j,l],g[b,j,l],g[i,j0,l],g[i,j1,l],g[i,j,l0],g[i,j,l1]); hi=max(c,g[a,j,l],g[b,j,l],g[i,j0,l],g[i,j1,l],g[i,j,l0],g[i,j,l1]); m=.0*(hi-lo)
                    o[q,i,j,l]=min(max(c+.5*(fs[q,i,j,l]-f0[q,i,j,l]),lo-m),hi+m)
def grad(p): return (np.roll(p,-1,0)-np.roll(p,1,0))*.5,np.gradient(p,axis=1),np.gradient(p,axis=2)
kx=2*np.pi*np.fft.rfftfreq(NX)[:,None,None]; 
# x periodic (rfft), y Neumann (dct), z: floor Neumann, top open -> dct with damping layer
ly=np.arange(NY)*np.pi/NY; lz=(np.arange(NZ)+.5)*np.pi/NZ; lam=(2-2*np.cos(kx))+(2-2*np.cos(ly))[None,:,None]+(2-2*np.cos(lz))[None,None,:]; lam[lam==0]=1; lam=lam.astype(f4)
def project(u,v,w,div_src):
    d=(np.roll(u,-1,0)-u); d[:,:-1]+=v[:,1:]-v[:,:-1]; d[:,-1]-=v[:,-1]; d[:,:,:-1]+=w[:,:,1:]-w[:,:,:-1]; d-=div_src
    P=sf.rfft(d,axis=0,workers=3); P=sf.dct(P.real,2,axis=1,workers=3)+1j*sf.dct(P.imag,2,axis=1,workers=3); P=sf.dct(P.real,4,axis=2,workers=3)+1j*sf.dct(P.imag,4,axis=2,workers=3)
    P=-P/lam; P=sf.idct(P.real,4,axis=2,workers=3)+1j*sf.idct(P.imag,4,axis=2,workers=3); P=sf.idct(P.real,2,axis=1,workers=3)+1j*sf.idct(P.imag,2,axis=1,workers=3); p=sf.irfft(P,NX,axis=0,workers=3).astype(f4)
    u-=p-np.roll(p,1,0); v[:,1:]-=p[:,1:]-p[:,:-1]; v[:,0]=0; w[:,:,1:]-=p[:,:,1:]-p[:,:,:-1]; w[:,:,0]=0; return u,v,w
S=np.zeros((6,NX,NY,NZ),f4); B=np.zeros_like(S); C=np.zeros_like(S); D=np.zeros_like(S)   # u v w T fuel soot
X,Y=np.meshgrid(np.arange(NX)/NZ,np.arange(NY)/NZ,indexing='ij'); X=X.astype(f4); Y=Y.astype(f4); Lx=NX/NZ
SUB=2; dt=1/24/SUB; ph=rng.uniform(0,6.28,(14,)); src=[(rng.uniform(0,Lx),rng.uniform(.12,.32),rng.uniform(.030,.075),rng.uniform(.75,1.35)) for _ in range(23)]
def burner(t):
    f=np.zeros((NX,NY),f4)
    for i,(x,y,r,a) in enumerate(src):
        x=x+.05*math.sin(t*2.1+ph[i%14]); dx=np.abs(X-x); dx=np.minimum(dx,Lx-dx); q=.55+.45*math.sin(t*(3.1+.6*i%2.3)+ph[(i+3)%14])+.35*math.sin(t*(7.7+i*.31)+ph[(i+7)%14]); f=np.maximum(f,a*max(.05,q*1.1-.06)*np.clip(1.25-np.sqrt(dx*dx+(Y-y)**2)/r,0,1))
    return f*(.75+.5*sf.idctn(np.pad(rng.standard_normal((NX//8,NY//8)),((0,NX-NX//8),(0,NY-NY//8))),norm='ortho').astype(f4)*7)
t0=time.time(); t=0; PRE=int(os.environ.get('PRE','44'))
for fr in range(-PRE,NF):
    for _ in range(SUB):
        t+=dt; u,v,w,T,F,K=S; b=np.clip(burner(t),0,2)[:,:,None]; zc=(np.arange(NZ)/NZ).astype(f4); mk=np.exp(-(zc/.035)**2)[None,None,:]; F[:]=np.maximum(F,b*mk*1.15); T[:]=np.maximum(T,np.minimum(b,1)*mk*.9)
        # burn: fuel turns into heat where it is hot enough, expansion pushes gas outwards
        burn=np.minimum(F,dt*(3.0+6.5*np.clip(T,0,1.2))*(T>.10)*(.35+F)); F-=burn; T+=burn*2.6; K+=burn*.32; T-=dt*(.72+1.2*T+1.9*np.clip(T,0,3)**2.6); np.clip(T,0,3,T); K*=1-dt*.55
        w+=dt*(8.6*T-.35*K)
        # vorticity confinement keeps the small curls alive
        gx=[np.gradient(a) if False else grad(a) for a in(u,v,w)]; ox=gx[2][1]-gx[1][2]; oy=gx[0][2]-gx[2][0]; oz=gx[1][0]-gx[0][1]; m=np.sqrt(ox*ox+oy*oy+oz*oz); nx_,ny_,nz_=grad(m); r=1/(np.sqrt(nx_**2+ny_**2+nz_**2)+1e-5); nx_*=r; ny_*=r; nz_*=r; e=dt*float(os.environ.get('VC','4.0'))
        u+=e*(ny_*oz-nz_*oy); v+=e*(nz_*ox-nx_*oz); w+=e*(nx_*oy-ny_*ox)
        dm=1-dt*(.5+9*np.clip((zc-.86)/.14,0,1)); u*=dm; v*=dm; w*=np.maximum(dm,1-dt*2)
        u,v,w=project(u,v,w,burn*1.15); U=(u.copy(),v.copy(),w.copy()); adv(S,*U,np.float32(dt*NZ),B); adv(B,*U,np.float32(-dt*NZ),C); corr(S,B,C,D); S,D=D,S; np.maximum(S[3:],0,S[3:])
    if fr>=0: np.save(f'{out}/f_{fr:04d}.npy',np.stack([S[3],S[5],burn*48]).astype('f2'))
    if fr in(-PRE,-PRE+2,0): print('frame',fr,'%.1fs'%(time.time()-t0),'Tmax %.2f wmax %.2f'%(S[3].max(),S[2].max()),flush=True)
print('SIM OK',S.shape,NF,'%.0fs'%(time.time()-t0))
