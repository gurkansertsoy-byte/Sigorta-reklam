# a vehicle on the open road, filmed from a car that drives beside it: the vehicle is the photo itself and stays in its place, sharp to the last screw; road, lane lines, verge, guard rail and hills stream past in the photo's own perspective, the wheels turn.
# nothing is guessed by a model from picture to picture, so nothing can slide, melt or change its shape. One class per photo works like the washing line of film 10: put(a,i) draws picture i (60 a second) into the plate a.
import sys; sys.path.insert(0,'/opt/ad/comp')
import numpy as np,cv2,math
CW_,CH_=1188,2112
gb=lambda a,s: cv2.GaussianBlur(a,(0,0),s) if s>0 else a
def poli(P,soft=1.2,h=CH_,w=CW_):
    m=np.zeros((h,w),'f4'); [cv2.fillPoly(m,[np.round(np.array(p,'f8')*16).astype('i4')],1.,cv2.LINE_AA,4) for p in (P if isinstance(P[0][0],(tuple,list)) else [P])]; return gb(m,soft)
def dolgu(a,m,s):
    """smooth fill: the wanted places (m=1) blurred with s pixels, the others are taken over by their neighbours"""
    m=m.astype('f4'); h,w=m.shape; o=None; kl=lambda q,n: cv2.resize(q,(w//n,h//n),interpolation=cv2.INTER_AREA) if n>1 else q
    for k,n in((40,16),(12,8),(5,4),(2.4,2),(1.,1)):      # from coarse to fine: where the fine blur knows nothing the coarse one stays
        q=gb(kl(m,n),s*k/n); v=gb(kl(a*m[:,:,None],n),s*k/n)/np.maximum(q,1e-4)[:,:,None]; c=np.clip(q*4-.15,0,1)
        if n>1: v=cv2.resize(v,(w,h),interpolation=cv2.INTER_CUBIC); c=cv2.resize(c,(w,h),interpolation=cv2.INTER_LINEAR)
        o=v if o is None else o+(v-o)*c[:,:,None]
    return o
class Zemin:
    """the plane of the road. f: focal length, h: height of the camera in metres, xv,yh: where the lane lines meet (plate pixels), cx: middle of the lens.   along: metres along the road (grows towards the vanishing point), across: metres to the right of it"""
    def __init__(s,f,h,xv,yh,cx=594.): s.f,s.h,s.xv,s.yh,s.cx=f,h,xv,yh,cx; a=math.atan2(xv-cx,f); s.c,s.s=math.cos(a),math.sin(a)
    def yer(s,u,v,dh=0.):
        Z=s.f*(s.h-dh)/np.maximum(v-s.yh,.5); X=(u-s.cx)/s.f*Z; return X*s.s+Z*s.c,X*s.c-Z*s.s
    def res(s,al,ac,dh=0.): X=al*s.s+ac*s.c; Z=al*s.c-ac*s.s; return s.cx+s.f*X/Z,s.yh+s.f*(s.h-dh)/Z
def cizgi(z,w,on,per):
    """share of a dashed line under a window of length w around z (exact, so that nothing flickers in the distance)"""
    C=lambda x: np.floor(x/per)*on+np.minimum(np.mod(x,per),on); return (C(z+w/2)-C(z-w/2))/w
def doku(seed,n=(2048,512),olc=(1.,2.,5.),g=(1.,.7,.5),uz=1.):
    """seamless grain, first axis along the road ; uz: stretched along the road"""
    r=np.random.default_rng(seed); o=np.zeros(n,'f4'); fy=np.fft.fftfreq(n[0])[:,None]; fx=np.fft.rfftfreq(n[1])[None]
    for s,a in zip(olc,g): q=np.fft.irfft2(np.fft.rfft2(r.normal(size=n))*np.exp(-2*(np.pi*s)**2*((fy*uz)**2+fx**2)),n); o+=a*(q/q.std()).astype('f4')
    return o/o.std()
class Akis:
    """road that streams by.   m: soft mask of the asphalt, h: Zemin, v: metres a second, serit: lane lines (across, width, None or (length,period,shift)), renk: colour of the paint"""
    def __init__(s,a,m,z,v=22.,serit=(),renk=(.80,.80,.78),gren=.022,obtu=.9,out=None,leke=.010,parlak=1.12):
        ys,xs=np.where(m>.003); s.y0,s.y1,s.x0,s.x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1; k=np.s_[s.y0:s.y1,s.x0:s.x1]; s.m=m[k][:,:,None]; s.v=v; s.z=z; s.serit=serit; U,V=np.meshgrid(np.arange(s.x0,s.x1,dtype='f4'),np.arange(s.y0,s.y1,dtype='f4')); s.al,s.ac=[q.astype('f4') for q in z.yer(U,V)]
        d=lambda q,i: np.abs(np.gradient(q,axis=i)); s.fa=np.maximum(np.hypot(d(s.al,0),d(s.al,1)),1e-3); s.fc=np.maximum(np.hypot(d(s.ac,0),d(s.ac,1)),1e-3); s.sh=v/60*obtu      # size of a pixel on the road ; way during the open shutter
        s.ta=doku(5); s.tb=doku(9,(1024,256),(3.,8.),(1.,1.),2.); s.gr,s.le,s.par=gren,leke,parlak; s.renk=np.array(renk,'f4'); s.base=(out if out is not None else a)[k]; s.isik=None
    def _tex(s,t,al,ac,mm):
        """t: seamless picture, mm: metres per pixel ; blurred along the road by the open shutter"""
        n,w=t.shape; L=max(1,int(round(s.sh/mm))); q=cv2.blur(np.vstack([t[-L:],t,t[:L]]),(1,L))[L:-L] if L>1 else t; Y=np.mod(al/mm,n).astype('f4'); X=np.mod(ac/mm,w).astype('f4'); q=np.pad(q,((0,2),(0,2)),mode='wrap'); return cv2.remap(q,X,Y,cv2.INTER_LINEAR)
    def ciz(s,t):
        al=s.al-s.v*t; w=np.hypot(s.fa,s.sh); k=np.clip(.030/np.maximum(s.fc,.004),0,1)*np.clip(.5/np.maximum(s.fa,.05),0,1); g=1+s.gr*k*s._tex(s.ta,al,s.ac,.012)*2.2+s.le*np.clip(1.5/np.maximum(s.fa,.1),0,1)*s._tex(s.tb,al,s.ac,.06); o=s.base*g[:,:,None]
        for ac,wd,d in s.serit:
            e=np.clip((wd/2-np.abs(s.ac-ac))/s.fc+.5,0,1)*np.minimum(1,wd/s.fc); e=e*(cizgi(al+d[2],w,d[0],d[1]) if d else 1.); e=e[:,:,None]*(.90+.06*s._tex(s.tb,al,s.ac,.03)[:,:,None]*k[:,:,None]); lum=np.clip(s.base.mean(2,keepdims=True)/s.ref,.12,s.par) if getattr(s,'ref',0) else 1.; o=o*(1-e)+s.renk*lum*e
        return o
    def put(s,a,t):
        q=a[s.y0:s.y1,s.x0:s.x1]; q[:]=q*(1-s.m)+s.ciz(t)*s.m
class Teker:
    """a wheel: only the rim is taken round, the tyre keeps its light. c: middle, rx,ry: half width and half height of the rim (plate pixels), yon: where the lane lines meet"""
    def __init__(s,a,c,rx,ry,xv,yh,R=.50,v=22.,yon=1,soft=.10,dis=1.0,kal=5):
        s.c=c; p=np.array([rx,rx*(yh-c[1])/(xv-c[0])]); q=np.array([0.,-ry]); M=np.linalg.inv(np.stack([p,q],1)); B=int(max(rx,ry)*1.35)+3; s.x0,s.y0=int(c[0])-B,int(c[1])-B; U,V=np.meshgrid(np.arange(2*B+1)+s.x0,np.arange(2*B+1)+s.y0); d=np.stack([U-c[0],V-c[1]],-1)@M.T; r=np.hypot(d[...,0],d[...,1]); s.n=2*B+1
        s.m=(np.clip((dis-r)/soft,0,1)**1.)[:,:,None].astype('f4'); s.r=r; s.th=np.arctan2(d[...,1],d[...,0]); s.p,s.q=p,q; s.w=yon*v/R; N=720; ra=np.linspace(0,1.05,96); th=np.arange(N)/N*2*np.pi; X=(c[0]+ra[:,None]*(np.cos(th)*p[0]+np.sin(th)*q[0])).astype('f4'); Y=(c[1]+ra[:,None]*(np.cos(th)*p[1]+np.sin(th)*q[1])).astype('f4'); s.pol=cv2.remap(a,X,Y,cv2.INTER_CUBIC); s.N=N
        # light, shade and the depth of the rim stay where they are (the slow part around the circle, up to `kal` waves), only the pattern of holes and bolts goes round
        q=np.fft.rfft(s.pol,axis=1); w=np.clip((np.arange(q.shape[1])-kal)/2.,0,1)[None,:,None]; s.sab=np.fft.irfft(q*(1-w),N,axis=1).astype('f4'); s.des=np.fft.irfft(q*w,N,axis=1).astype('f4')
    def put(s,a,t,obtu=.55):
        N=s.N; L=max(1,int(abs(s.w)/60*obtu/(2*np.pi)*N)); d=cv2.blur(np.hstack([s.des]*3),(L,1))[:,N:2*N]; k=s.w*t/(2*np.pi)*N; X=np.mod(s.th/(2*np.pi)*N-k,N).astype('f4'); Y=(s.r/1.05*95).astype('f4'); d=np.hstack([d,d[:,:2]]); g=cv2.remap(d,X,Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); X0=np.mod(s.th/(2*np.pi)*N,N).astype('f4'); b=cv2.remap(np.hstack([s.sab,s.sab[:,:2]]),X0,Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        y0,x0=max(0,s.y0),max(0,s.x0); q=a[y0:s.y0+s.n,x0:s.x0+s.n]; oy,ox=y0-s.y0,x0-s.x0; h,w=q.shape[:2]; m=s.m[oy:oy+h,ox:ox+w]; q[:]=q*(1-m)+np.clip(g+b,0,1)[oy:oy+h,ox:ox+w]*m
class Jant:
    """a deep lorry rim seen at an angle: the disc with its ring of holes lies further in than the bright edge. The edge and its light stay, only the ring of holes goes round.   c,rx,ry: the disc, ag: (middle, half width, half height) of the opening it is seen through, n: holes, rd,dr: radius of the ring and of a hole (disc = 1), yon: where the lane lines meet"""
    def __init__(s,a,c,rx,ry,ag,xv,yh,n=10,rd=.76,dr=.115,gob=.46,v=22.,R=.5,koyu=.20):
        el=lambda q,x,y,U,V: np.stack([U-q[0],V-q[1]],-1)@np.linalg.inv(np.stack([[x,x*(yh-q[1])/(xv-q[0])],[0.,-y]],1)).T; B=int(max(rx,ry))+4; s.x0,s.y0=int(c[0])-B,int(c[1])-B; s.n=2*B+1; U,V=np.meshgrid(np.arange(s.n)+s.x0,np.arange(s.n)+s.y0); d=el(c,rx,ry,U,V); r=np.hypot(d[...,0],d[...,1]); th=np.arctan2(d[...,1],d[...,0]); o=np.hypot(*np.moveaxis(el(ag[0],ag[1],ag[2],U,V),-1,0))
        px=1./min(rx,ry); s.m=(np.clip((1.-r)/(2.2*px)+.5,0,1)*np.clip((1.-o)/(2.2/min(ag[1],ag[2]))+.5,0,1)).astype('f4'); u=np.zeros((s.n,s.n,3),'f4'); y0,x0=max(0,s.y0),max(0,s.x0); q=a[y0:s.y0+s.n,x0:s.x0+s.n]; oy,ox=y0-s.y0,x0-s.x0; u[oy:oy+q.shape[0],ox:ox+q.shape[1]]=q; ok=(s.m>.95)&(V<a.shape[0]-1)
        # the disc without its holes: for every radius the colour of its plain places, a little lighter where the photo is lighter
        l=u.mean(2); K=np.linspace(0,1.,26); P=np.zeros((26,3)); W=np.zeros(26)
        for i,k in enumerate(K):
            e=ok&(np.abs(r-k)<.05)
            if e.sum()<12: continue
            z=l[e]; g=z>=np.percentile(z,50 if k>gob else 30); P[i]=u[e][g].mean(0); W[i]=1
        i=np.where(W>0)[0]; P=np.stack([np.interp(K,K[i],P[i,j]) for j in range(3)],1); P=cv2.GaussianBlur(P.astype('f4'),(0,0),sigmaX=.01,sigmaY=1.1,borderType=cv2.BORDER_REPLICATE); b=np.stack([np.interp(r,K,P[:,j]) for j in range(3)],-1); e=ok&(r>gob)&(l>b.mean(2)*.6); A=np.stack([np.ones(e.sum()),np.cos(th[e]),np.sin(th[e])],1); w=np.linalg.lstsq(A,l[e]/b.mean(2)[e],rcond=None)[0]; s.b=(b*np.clip(w[0]+w[1]*np.cos(th)+w[2]*np.sin(th),.6,1.5)[:,:,None]).astype('f4')
        s.r,s.th=r,th; s.N=n; s.rd,s.dr=rd,dr; s.w=v/R; s.ko=koyu
    def put(s,a,t,obtu=.55):
        p=2*math.pi/s.N; k=720; f=np.arange(k)/k*p; L=max(1,int(round(s.w/60*obtu/p*k))); h=np.zeros_like(s.r)
        # share of the open shutter in which a hole stands over the place: the hole is round, so its width depends on the distance from the middle of the ring
        g=np.sqrt(np.clip(s.dr**2-(s.r-s.rd)**2,0,None))/s.rd; x=np.mod(s.th-s.w*t+p/2,p)-p/2; e=.05
        for j in range(-2,3): y=x+j*p; lo,hi=np.maximum(-g,y),np.minimum(g,y+s.w/60*obtu); h+=np.clip(hi-lo,0,None)
        h=np.clip(h/(s.w/60*obtu),0,1); h=gb(h.astype('f4'),.8)[:,:,None]; o=s.b*(1-h)+s.b*s.ko*h; y0,x0=max(0,s.y0),max(0,s.x0); q=a[y0:s.y0+s.n,x0:s.x0+s.n]; oy,ox=y0-s.y0,x0-s.x0; H,W=q.shape[:2]; m=s.m[oy:oy+H,ox:ox+W,None]; q[:]=q*(1-m)+o[oy:oy+H,ox:ox+W]*m
class Sabit:
    """an even colour in its place, such as the beam of a guard rail, which looks the same all along the road"""
    def __init__(s,m,renk): ys,xs=np.where(m>.003); s.y0,s.y1,s.x0,s.x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1; s.m=m[s.y0:s.y1,s.x0:s.x1][:,:,None]; s.r=np.array(renk,'f4')
    def put(s,a,t): q=a[s.y0:s.y1,s.x0:s.x1]; q[:]=q*(1-s.m)+s.r*s.m
class Direk:
    """posts of the guard rail (every `ara` metres on an upright plane beside the road) that run past ; m: where they are seen (below the beam), ac: across of the rail"""
    def __init__(s,m,z,ac,v=22.,en=.13,ara=4.,renk=(.42,.43,.42),guc=.9,obtu=.55,faz=0.):
        ys,xs=np.where(m>.003); s.y0,s.y1,s.x0,s.x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1; s.m=m[s.y0:s.y1,s.x0:s.x1]; u=(np.arange(s.x0,s.x1)-z.cx)/z.f; Z=ac/np.where(np.abs(u*z.c-z.s)<1e-3,-1e-3,u*z.c-z.s); s.al=(u*Z*z.s+Z*z.c).astype('f8'); s.w=np.hypot(np.maximum(np.abs(np.gradient(s.al)),1e-3),v/60*obtu); s.v,s.en,s.ara,s.r,s.g,s.faz=v,en,ara,np.array(renk,'f4'),guc,faz
    def put(s,a,t):
        e=(cizgi(s.al-s.v*t+s.faz,s.w,s.en,s.ara)*s.g)[None,:].astype('f4')*s.m; e=e[:,:,None]; q=a[s.y0:s.y1,s.x0:s.x1]; q[:]=q*(1-e)+s.r*e
class Titre:
    """the body moves a little on its springs, the wheels stay on the road ; m: 0 at the wheels, 1 at the body"""
    def __init__(s,m,gen=1.1,faz=0.): ys,xs=np.where(m>.003); s.y0,s.y1,s.x0,s.x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1; s.m=m[s.y0:s.y1,s.x0:s.x1].astype('f4'); s.g=gen; s.f=faz; s.Y,s.X=[q.astype('f4') for q in np.mgrid[s.y0:s.y1,s.x0:s.x1]]
    def put(s,a,t):
        p=2*math.pi; d=s.g*(.55*math.sin(p*1.25*t+s.f)+.30*math.sin(p*2.9*t+1.3*s.f+.7)+.15*math.sin(p*6.7*t+2.1)); e=s.g*.35*math.sin(p*.8*t+s.f+1.); a[s.y0:s.y1,s.x0:s.x1]=cv2.remap(np.ascontiguousarray(a),s.X-e*s.m,s.Y-d*s.m,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
class Cam:
    """sky and landscape that glide over a pane of glass ; yon: way of the reflection in pixels a second"""
    def __init__(s,m,yon=(-420.,160.),guc=.045,renk=(1.,.97,.90),seed=3,ol=(26.,60.)): ys,xs=np.where(m>.003); s.y0,s.y1,s.x0,s.x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1; s.m=m[s.y0:s.y1,s.x0:s.x1][:,:,None]; s.t=doku(seed,(1024,1024),ol,(1.,.8),2.); s.yon,s.g,s.r=yon,guc,np.array(renk,'f4')
    def put(s,a,t):
        Y,X=np.mgrid[s.y0:s.y1,s.x0:s.x1].astype('f4'); n=cv2.remap(np.pad(s.t,((0,2),(0,2)),mode='wrap'),np.mod(X-s.yon[0]*t,1024),np.mod(Y-s.yon[1]*t,1024),cv2.INTER_LINEAR)[:,:,None]; q=a[s.y0:s.y1,s.x0:s.x1]; q[:]=q+s.m*s.g*np.clip(n+.4,0,2.5)*s.r*(1-.5*q)
class Manzara:
    """hills far behind the vehicle: everything lies Z0 metres away, gets smaller towards the vanishing point while the camera drives on, or slides past when it looks to the side.   P,al: wide picture and its outline against the sky (plate pixels; its corner (0,0) lies at `kose` when t=0), gok: the sky alone, m: where the landscape is seen"""
    def __init__(s,m,P,al,gok,z,kose,Z0=600.,v=22.):
        ys,xs=np.where(m>.003); s.y0,s.y1,s.x0,s.x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1; k=np.s_[s.y0:s.y1,s.x0:s.x1]; s.m=m[k][:,:,None]; s.g=gok[k]; s.P=np.dstack([P*al[:,:,None],al]).astype('f4'); s.z,s.k,s.Z,s.vz,s.vx=z,kose,Z0,v*z.c,v*z.s*z.f; s.Y,s.X=[q.astype('f4') for q in np.mgrid[s.y0:s.y1,s.x0:s.x1]]
    def put(s,a,t):
        q=(s.Z+s.vz*t)/s.Z; z=s.z; o=cv2.remap(s.P,(z.cx+(s.X-z.cx)*q-s.vx*t/s.Z-s.k[0]).astype('f4'),(z.yh+(s.Y-z.yh)*q-s.k[1]).astype('f4'),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); al=np.clip(o[:,:,3:],0,1); o=s.g*(1-al)+o[:,:,:3]; r=a[s.y0:s.y1,s.x0:s.x1]; r[:]=r*(1-s.m)+o*s.m
class Arka:
    """the landscape behind the vehicle on a layer of its own, a little out of focus (sig) ; m: where it is seen, gok: the sky carried on behind everything, P: hills, fields, trees, made for the whole width"""
    def __init__(s,m,gok,P,sig=3.): ys,xs=np.where(m>.003); s.y0,s.y1,s.x0,s.x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1; s.m=m[s.y0:s.y1,s.x0:s.x1][:,:,None]; s.g=gok; s.P=P; s.s=sig
    def put(s,a,t):
        b=s.g.copy(); [p.put(b,t) for p in s.P]; B=int(4*s.s)+1; y0,y1=max(0,s.y0-B),min(CH_,s.y1+B); b=gb(b[y0:y1],s.s)[s.y0-y0:s.y1-y0,s.x0:s.x1]; q=a[s.y0:s.y1,s.x0:s.x1]; q[:]=q*(1-s.m)+b*s.m
def gokyuzu(a,ok,y1,y2,kis=None,us=((0,0),(1,0),(2,0),(0,1),(1,1)),esik=.055):
    """the photo's own sky carried on behind hills and vehicle.   ok: where the sky is surely seen, y1,y2: rows that are worked out, kis: from this row on the colour stays, us: powers of (row, column) of the soft gradient"""
    h,w=y2-y1,a.shape[1]; q=a[y1:y2]; Y,X=np.mgrid[y1:y2,0:w].astype('f8')/1000.; Y=np.minimum(Y,kis/1000.) if kis else Y; o=ok[y1:y2]>.5; yy,xx=np.where(o); i=np.random.default_rng(1).choice(len(yy),min(60000,len(yy)),False); M=lambda y,x: np.stack([y**p*x**r for p,r in us],-1); A=M(Y[yy[i],xx[i]],X[yy[i],xx[i]])
    G=(M(Y,X)@np.stack([np.linalg.lstsq(A,q[yy[i],xx[i],c],rcond=None)[0] for c in range(3)],1)).astype('f4'); k=(o&(np.abs(gb(q,1.)-G).max(2)<esik)).astype('u1'); k=cv2.erode(cv2.morphologyEx(k,cv2.MORPH_OPEN,np.ones((9,9),'u1')),np.ones((7,7),'u1')).astype('f4'); v=np.clip(gb(k,8)*2.2-.2,0,1)[:,:,None]; s=a.copy(); s[y1:y2]=np.clip(dolgu(q,k,8.)*v+G*(1-v),0,1); s[y2:]=s[y2-1:y2]; return s
class Cali:
    """bushes and grass close behind the guard rail, on an upright plane beside the road ; they rush past, blurred by the open shutter.   ac: across, yuk: (height of the top edge above the road, how much it goes up and down), renk: dark and light colour, taban: brightness at the foot"""
    def __init__(s,m,z,ac,v=22.,renk=((.05,.075,.03),(.20,.26,.10)),yuk=(1.6,.5),obtu=.55,seed=21,taban=.7,mm=.02):
        ys,xs=np.where(m>.003); s.y0,s.y1,s.x0,s.x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1; s.m=m[s.y0:s.y1,s.x0:s.x1][:,:,None]; u=(np.arange(s.x0,s.x1)-z.cx)/z.f; w=u*z.c-z.s; Z=ac/np.where(np.abs(w)<1e-3,-1e-3,w); al=u*Z*z.s+Z*z.c; s.al=np.repeat(al[None],s.y1-s.y0,0).astype('f4'); s.h=(z.h-(np.arange(s.y0,s.y1)[:,None]-z.yh)/z.f*Z[None]).astype('f4'); s.v,s.mm=v,mm
        L=max(1,int(round(v/60*obtu/mm))); n=(4096,512); f=lambda q: cv2.blur(np.vstack([q[-L:],q,q[:L]]),(1,L))[L:-L] if L>1 else q; t=doku(seed,n,(2.,6.,18.),(.7,1.,.9)); s.t=np.pad(f(t),((0,2),(0,2)),mode='wrap'); r=np.random.default_rng(seed+1); q=np.fft.irfft(np.fft.rfft(r.normal(size=n[0]))*np.exp(-2*(np.pi*24*np.fft.rfftfreq(n[0]))**2),n[0]); q2=np.fft.irfft(np.fft.rfft(r.normal(size=n[0]))*np.exp(-2*(np.pi*5*np.fft.rfftfreq(n[0]))**2),n[0]); q=q/q.std()+.35*q2/q2.std(); s.H=np.pad(f((yuk[0]+yuk[1]*q).astype('f4')[:,None])[:,0],(0,2),mode='wrap'); s.r=np.array(renk,'f4'); s.px=float(np.median(np.abs(Z))/z.f); s.tb=taban; s.yk=yuk[0]
    def put(s,a,t):
        n=4096; q=np.mod((s.al-s.v*t)/s.mm,n).astype('f4'); x=np.mod(s.h/s.mm,512).astype('f4'); g=cv2.remap(s.t,x,q,cv2.INTER_LINEAR); H=cv2.remap(s.H[:,None],np.zeros_like(q),q,cv2.INTER_LINEAR); al=np.clip((H-s.h)/(s.px*3.)+.5,0,1)[:,:,None]; b=np.clip(.42+.30*g,0,1.3)*(s.tb+(1-s.tb)*np.clip(s.h/s.yk,0,1)); o=s.r[0]+(s.r[1]-s.r[0])*b[:,:,None]; r=a[s.y0:s.y1,s.x0:s.x1]; e=s.m*al; r[:]=r*(1-e)+o*e
class Odak:
    """one part of the vehicle after the other stands in the light while everything else is a little darker.   M: soft masks, T: when each one begins, son: when all is bright again, ust: rows between which the darkening begins (the sky behind the words stays as it is)"""
    def __init__(s,M,T,son,guc=.40,ust=(900,1150),gec=.28): s.M=[m.astype('f4') for m in M]; s.T,s.son,s.g,s.gec=T,son,guc,gec; y=np.arange(M[0].shape[0]); u=np.clip((y-ust[0])/(ust[1]-ust[0]),0,1); s.u=np.maximum((u*u*(3-2*u)).astype('f4')[:,None],np.clip(sum(s.M),0,1)); s.y0=int(np.where(s.u.max(1)>.003)[0].min())
    def put(s,a,t):
        e=lambda x: (lambda c: c*c*(3-2*c))(min(1.,max(0.,x))); on=e((t-s.T[0])/s.gec)*(1-e((t-s.son)/(1.6*s.gec)))
        if on<=0: return
        W=[e((t-b)/s.gec)*(1-(e((t-n)/s.gec) if n is not None else 0)) for b,n in zip(s.T,s.T[1:]+[None])]; m=sum(q*w for q,w in zip(s.M,W) if w>0); d=(1-s.g*on*(1-np.clip(m,0,1))*s.u)[s.y0:,:,None].astype('f4'); q=a[s.y0:]; q[:]=q*d
class Sahne:
    """a scene: its parts one after the other"""
    def __init__(s,*P): s.P=P
    def put(s,a,i): [p.put(a,i/60) for p in s.P]
