# film 4, first shot: the frozen sparks and the frozen smoke of the photo are taken out ; real ones fly (speed, air, gravity, bounce) and a thin plume of smoke rises (small flow simulation)
#   python kivilcim.py  -> sets/f4_kivilcim_t.npy (photo without sparks), conf/kivilcim_duman.npy (smoke pictures, 60 per second)
from parts import *
import foto
C0=(512.,1394.)      # the burning plug at the end of the power strip, in pixels of the plate
CF=(563.,1386.)      # where the photo has its own flash
PL='f4_kivilcim'; DUM='/opt/ad/conf/kivilcim_duman.npy'; SP=2.; GX,GY=300,600      # smoke grid: 1 cell = 2 plate pixels ; its foot is at C0
# ---------- the photo without sparks and smoke
def temiz():
    a=np.clip(np.load(f'/opt/ad/sets/{PL}.npy').astype('f4'),0,1); h,w=a.shape[:2]; K=lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n)); op=lambda q,n: np.stack([cv2.morphologyEx(q[:,:,c],cv2.MORPH_OPEN,K(n)) for c in range(3)],2)
    pol=lambda *P: cv2.fillPoly(np.zeros((h,w),'u1'),[np.array(p,'i4') for p in P],1); Y,X=np.mgrid[0:h,0:w]; g=np.random.default_rng(4).normal(0,1,(h,w)).astype('f4'); g=gb(g,.8)[:,:,None]*.013
    zone=pol([[425,1390],[425,1225],[470,1165],[700,1150],[800,1200],[830,1420],[830,1470],[760,1500],[700,1560],[560,1560],[545,1500],[545,1440],[500,1400]]); d=((a-gb(op(a,29),3)).max(2)>.05)&(zone>0)      # sparks: thin and brighter than what is behind them
    m=cv2.dilate(d.astype('u1'),K(13)); m|=((((X-CF[0])/150.)**2+((Y-CF[1]+30)/120.)**2<1)&(zone>0)&(Y<1428)).astype('u1'); m|=((((X-CF[0]-50)/120.)**2+((Y-1440)/70.)**2<1)&(zone>0)&(Y>=1428)).astype('u1')
    up=(Y<1428); r=a.copy(); lo=lambda q: cv2.resize(q,(w//2,h//2),interpolation=cv2.INTER_AREA)
    m|=((((X-555)/70.)**2+((Y-1265)/75.)**2<1)).astype('u1')      # the foot of the wisp
    near=(np.hypot(X-CF[0],Y-CF[1])<230)&(gb(luma(a),3)>.42)      # the white of the flash itself must not run into the filling
    y0,y1,x0,x1=1080,1600,380,880
    for part in (up,~up):      # behind the plug and on the table separately, so that the edge of the table stays sharp
        q=a.copy(); q[~part]=0; mk=((m>0)|~part|(near&up)).astype('u1'); t=(np.clip(q[y0:y1,x0:x1],0,1)*255).astype('u1')
        t=cv2.inpaint(t,mk[y0:y1,x0:x1],9,cv2.INPAINT_TELEA).astype('f4')/255; f=np.zeros_like(a); f[y0:y1,x0:x1]=gb(t,7)
        e=gb(((m>0)&part).astype('f4'),1.6)[:,:,None]*part[:,:,None]; r=r*(1-e)+(f+g)*e
    # the wisp: over the shelves only its thin lines go, on the bare wall every line is drawn through from left to right, over the lower jars the picture gets a little softer
    y0,y1,x0,x1=690,1012,405,640; q=r[y0:y1,x0:x1]; o=op(q,13); e=gb(np.clip(((q-o).max(2)-.012)*40,0,1),1.4)*np.clip(np.minimum(X[y0:y1,x0:x1]-x0,x1-X[y0:y1,x0:x1])/20,0,1); r[y0:y1,x0:x1]=q*(1-e[:,:,None])+(gb(o,1.6)+g[y0:y1,x0:x1])*e[:,:,None]
    y0,y1,x0,x1=1012,1330,430,690; L=gb(r,3)[y0:y1,x0-8:x0].mean(1); R=gb(r,3)[y0:y1,x1:x1+8].mean(1); u=np.linspace(0,1,x1-x0,dtype='f4')[None,:,None]; f=gb(L[:,None]*(1-u)+R[:,None]*u,3); q=gb(op(r[y0:y1,x0:x1],19),4); v=np.clip((np.arange(y0,y1,dtype='f4')-1105)/30,0,1)[:,None,None]; q=f*(1-v)+q*v+g[y0:y1,x0:x1]
    xx=np.arange(x0,x1,dtype='f4'); yy=np.arange(y0,y1,dtype='f4'); e=np.clip(np.minimum(xx-x0,x1-xx)/45,0,1)[None]*np.clip(np.minimum((yy-y0)/6,(y1-yy)/40),0,1)[:,None]; r[y0:y1,x0:x1]=r[y0:y1,x0:x1]*(1-e[:,:,None])+q*e[:,:,None]
    np.save(f'/opt/ad/sets/{PL}_t.npy',np.clip(r,0,1).astype('f2'))
# ---------- smoke: flow without divergence, lifted by its own warmth, with a little extra swirl
def duman(sec=2.9,warm=4.,seed=3):
    from scipy.fft import dctn,idctn
    r=np.random.default_rng(seed); h,w=GY,GX; U=np.zeros((h,w),'f4'); V=U.copy(); D=U.copy(); T=U.copy(); X,Y=np.meshgrid(np.arange(w,dtype='f4'),np.arange(h,dtype='f4')); dt=1/60
    ey=2*np.cos(np.pi*np.arange(h)/h)-2; ex=2*np.cos(np.pi*np.arange(w)/w)-2; E=(ey[:,None]+ex[None]).astype('f4'); E[0,0]=1
    mv=lambda q,x,y,b=cv2.BORDER_REPLICATE: cv2.remap(q,x,y,cv2.INTER_CUBIC,borderMode=b,borderValue=0); edge=np.clip(np.minimum(np.minimum(X,w-1-X)/22,Y/60),0,1); out=[]; n0=int(warm*60); wob=lambda t,k: math.sin(t*2.1+k)+.7*math.sin(t*3.7+1.7*k)+.5*math.sin(t*6.9+2.3*k)
    for i in range(n0+int(sec*60)+2):
        t=i*dt; x=X-U*dt; y=Y-V*dt; x2=X-mv(U,(X+x)/2,(Y+y)/2)*dt; y2=Y-mv(V,(X+x)/2,(Y+y)/2)*dt; U,V,D,T=mv(U,x2,y2),mv(V,x2,y2),np.clip(mv(D,x2,y2,cv2.BORDER_CONSTANT),0,2),np.clip(mv(T,x2,y2,cv2.BORDER_CONSTANT),0,2)
        px=w*.5+2.2*wob(t,.4); py=h-26.; g=np.exp(-((X-px)**2/(2*3.4**2)+(Y-py)**2/(2*5.**2))); D=np.clip(D+g*dt*(22+5*wob(t,2.)),0,1.8); T=np.clip(T+g*dt*30,0,1.6); T*=math.exp(-dt*.75); D*=math.exp(-dt*.10)
        V-=T*dt*430; U+=g*wob(t*2.3,5.)*dt*420; U+=gb(r.normal(0,1,(h,w)).astype('f4'),9)*T*dt*2600
        cz=cv2.Sobel(V,cv2.CV_32F,1,0,ksize=3)/8-cv2.Sobel(U,cv2.CV_32F,0,1,ksize=3)/8; a=np.abs(cz); gx=cv2.Sobel(a,cv2.CV_32F,1,0,ksize=3); gy=cv2.Sobel(a,cv2.CV_32F,0,1,ksize=3); n=np.sqrt(gx*gx+gy*gy)+1e-3; U+=gy/n*cz*dt*2.5; V-=gx/n*cz*dt*2.5; D=D*.94+gb(D,1.)*.06; T=T*.9+gb(T,1.5)*.1
        U*=edge*.35+.65; V*=edge*.10+.90; dv=np.zeros((h,w),'f4'); dv[:,1:-1]+=(U[:,2:]-U[:,:-2])/2; dv[1:-1]+=(V[2:]-V[:-2])/2; p=idctn(dctn(dv,2,workers=1)/E,2,workers=1).astype('f4'); U[:,1:-1]-=(p[:,2:]-p[:,:-2])/2; V[1:-1]-=(p[2:]-p[:-2])/2
        if i>=n0: out.append((np.clip(D*edge,0,1)*255).astype('u1'))
    np.save(DUM,np.stack(out))
# ---------- sparks: every spark is followed 480 times a second
SPK=((.42,.5),(.62,.35),(1.18,1.),(1.38,.6),(1.95,.9),(2.15,.5))
_k={}
def yol(sec=2.9,seed=8):
    if 'y' in _k: return _k['y']
    r=np.random.default_rng(seed); hz=480; t0=-.7; B=list(np.arange(t0,sec,1/190.)+r.uniform(0,.006,int(np.ceil((sec-t0)*190)))); [B.extend(t+r.exponential(.020,int(130*a))) for t,a in SPK]; B=np.array(B); n=len(B)
    an=np.where(r.random(n)<.72,r.normal(-55,36,n),r.uniform(-200,40,n))*math.pi/180; sp=r.lognormal(7.15,.42,n).clip(500,3000); p=np.stack([C0[0]+r.normal(4,5,n),C0[1]+r.normal(0,4,n)],1); v=np.stack([np.cos(an)*sp,np.sin(an)*sp],1); life=r.uniform(.22,.72,n); sz=r.uniform(.5,1.15,n); gnd=1436+r.random(n)*112; dr=r.uniform(1.5,3.4,n); N=int((sec-t0)*hz); P=np.full((N,n,2),np.nan,'f4'); Q=np.zeros((N,n),'f4')
    for i in range(N):
        t=t0+i/hz; on=(t>=B)&(t<B+life); a=(t-B)/life; dt=1/hz; v[on]*=np.exp(-dr[on]*dt)[:,None]; v[on,1]+=2900*dt; p[on]+=v[on]*dt
        hit=on&(p[:,1]>gnd)&(p[:,0]>512)&(v[:,1]>0); v[hit,1]*=-r.uniform(.22,.48,hit.sum()); v[hit,0]*=.62; p[hit,1]=gnd[hit]; bx=on&(p[:,0]<424)&(p[:,1]<1400)&(v[:,0]<0); v[bx,0]*=-.3
        P[i][on]=p[on]; Q[i][on]=(np.clip(1-a[on],0,1)**.8)*sz[on]
    _k['y']=(t0,hz,P,Q); return _k['y']
def titre(t):      # the light of the burning plug, never quite steady
    return .78+.12*math.sin(t*41.)+.09*math.sin(t*67+1.)+.06*math.sin(t*23+2.)
def fx_kivilcim(o,t,T,v):
    """sparks, the glowing plug and its light on everything around it"""
    L=min(1.2,lightning(t,[(a,b) for a,b in SPK])); f=titre(t); x0,y0=v.pt(*C0); xi,yi=int(min(max(x0,2),W-3)),int(min(max(y0,2),H-3)); z=v.z; sx=(C0[0]-v.X[yi,xi])*z; sy=(C0[1]-v.Y[yi,xi])*z; X0,Y0=x0+sx,y0+sy      # with the shift of the depth camera at the plug
    w=np.exp(-(((XX-X0)**2+(YY-Y0)**2)/(2*300**2)))[:,:,None]; o=o*(1-w*.42*(1-f)*1.6)*(1+.30*L*w+.10*L)+w*(L*.16+f*.05)*np.array((1.,.55,.20),'f4')
    q=np.exp(-(((XX-X0)**2+(YY-Y0)**2)/(2*(17+7*f+6*L)**2)))[:,:,None]; o=o+q*(.95+.45*f)*np.array((1.,.95,.84),'f4')+np.exp(-(((XX-X0)**2+(YY-Y0)**2)/(2*74**2)))[:,:,None]*(.20*f+.20*L)*np.array((1.,.66,.30),'f4')
    t0,hz,P,Q=yol(); i1=int((t-t0)*hz); i0=max(0,i1-15); p=P[i0:i1+1]; qh=Q[i0:i1+1]; S=np.zeros((H,W,3),'f4')      # open shutter: from the last picture to this one, without a gap
    ok=np.isfinite(p[:-1,:,0])&np.isfinite(p[1:,:,0]); a=p[:-1][ok]; b=p[1:][ok]; h=qh[1:][ok]
    if len(a):
        m=12; u=(np.arange(m,dtype='f4')+.5)/m; pt=a[:,None]*(1-u[None,:,None])+b[:,None]*u[None,:,None]; ln=np.hypot(*(b-a).T)*z; en=np.repeat(h*np.maximum(ln,1.2)/m*.95,m); hh=np.repeat(np.clip(h,0,1),m); pt=pt.reshape(-1,2); x=(pt[:,0]-v.cx)*z+W/2+sx; y=(pt[:,1]-v.cy)*z+H/2+sy
        col=np.stack([np.ones_like(hh),.20+.56*hh,.03+.55*hh**2.2],1)*en[:,None]; xi=np.floor(x).astype(int); yi=np.floor(y).astype(int); fx=x-xi; fy=y-yi; g=(xi>=0)&(xi<W-1)&(yi>=0)&(yi<H-1); xi,yi,fx,fy,col=xi[g],yi[g],fx[g],fy[g],col[g]
        for dx,dy,ww in ((0,0,(1-fx)*(1-fy)),(1,0,fx*(1-fy)),(0,1,(1-fx)*fy),(1,1,fx*fy)):
            k=(yi+dy)*W+xi+dx
            for c in range(3): S[:,:,c]+=np.bincount(k,ww*col[:,c],H*W).reshape(H,W).astype('f4')
        S=gb(S,1.05)*1.5; S=S+gb(S,4.5)*.55+cv2.resize(gb(cv2.resize(S,(W//4,H//4),interpolation=cv2.INTER_AREA),5.5),(W,H))*.9
    return 1-(1-np.clip(o,0,1))*np.exp(-S*1.9)
_c={}
def fx_dumanciz(o,t,T,v,amt=.62):
    """the plume of smoke, lit by the sparks from below"""
    a=_k.setdefault('d',np.load(DUM,mmap_mode='r')); i=min(len(a)-1,max(0,int(round(t*60)))); d=a[i].astype('f4')/255; X=(v.X-(C0[0]-GX*SP/2))/SP; Y=(v.Y-(C0[1]-(GY-26)*SP))/SP; d=cv2.remap(d,X.astype('f4'),Y.astype('f4'),cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT,borderValue=0); d=np.clip(d,0,1); A=(1-np.exp(-d*1.5))*amt
    u=np.clip((C0[1]-v.Y)/620,0,1)[:,:,None]; L=min(1.2,lightning(t,[(a_,b_) for a_,b_ in SPK])); c=(np.array((.95,.58,.33),'f4')*(1-u)**2+np.array((.40,.36,.36),'f4')*(1-(1-u)**2))*(.62+.20*titre(t)+.30*L*(1-u)); A=A*np.clip(1.25-u[:,:,0]*.9,0,1); return o*(1-A[:,:,None])+c*A[:,:,None]
if __name__=='__main__':
    t_=__import__('time').time(); temiz(); 'hizli' in sys.argv or duman(); print('%.0f s'%(__import__('time').time()-t_))
