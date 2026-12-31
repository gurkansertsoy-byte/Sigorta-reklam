# film 14, the excavator. The arm of the photo f14_kazici_y was cut into its rigid parts (gorsel/kazici14.py); here every part turns in its own joint like on the real machine: the boom on the body, the stick on the boom,
# the bucket on the stick, and the rods follow (two linked quadrilaterals, the cylinders slide). Steel stays steel, nothing melts. The bucket's open side always faces the cab: it closes towards the cab, comes up full of earth, some of it runs over the edge.
from foto import *
PW=1188; S=PW/1088.; UST=880
n_=lambda x,y: np.array((S*(x+.5)-.5,S*(y+.5)-.5+UST),'f8')      # photo pixel -> plate
# joints: foot of the boom, boom-stick, top of the stick (upper cylinder), top of the bucket cylinder, rocker, link, upper joint, bucket, link on the bucket, hidden pin of the thin rod, foot of the lifting cylinder, its bolt on the boom, mouth of the upper barrel, mouth of the bucket cylinder's barrel
P0,F,H1,K_,D_,C_,E_,A_,B_,S_,Q_,J_,W1,U1=(n_(*p) for p in ((333.,530.),(743.,130.8),(712.,83.),(839.5,161.7),(927.9,364.),(1007.6,356.),(965.4,311.9),(929.,404.5),(999.3,398.6),(906.,332.),(369.,549.),(423.5,262.),(657.,115.5),(917.,267.)))
YATAK=[n_(*p) for p in ((866.,613.),(881.,619.),(900.,626.),(918.,619.),(933.,624.))]      # the teeth: over them the earth runs
_mk={}
def parca():
    if not _mk:
        z=np.load(SETS14+'f14_kazici_p.npz'); USED.add('f14_kazici_p')
        for n in z.files:
            if n[-4:]!='_yer': _mk[n]=(z[n],z[n+'_yer'].astype('f8'))
    return _mk
SETS14='/opt/ad/sets/'
def don(m,a): c,s=math.cos(a),math.sin(a); return np.array([[c,-s,m[0]-c*m[0]+s*m[1]],[s,c,m[1]-s*m[0]-c*m[1]],[0,0,1.]])      # turn by a (radian, clockwise on the screen) around m
def tasi(p,q,a,b):
    """rigid move that brings p to a and the direction p->q to a->b"""
    w=math.atan2(*(b-a)[::-1])-math.atan2(*(q-p)[::-1]); M=don(p,w); M[:2,2]+=a-p; return M
def uzat(p,q,a,b):
    """like tasi, but the piece is made longer along p->q (a polished rod that comes out of its barrel)"""
    k=np.hypot(*(b-a))/np.hypot(*(q-p)); u=(q-p)/np.hypot(*(q-p)); Z=np.eye(3); Z[:2,:2]+=(k-1)*np.outer(u,u); Z[:2,2]=p-Z[:2,:2]@p; w=math.atan2(*(b-a)[::-1])-math.atan2(*(q-p)[::-1]); M=don(p,w); M[:2,2]+=a-p; return M@Z
def uy(M,p): return (M@np.array((p[0],p[1],1.)))[:2]
def cember(p,r,q,s,y):
    d=np.hypot(*(q-p)); a=(r*r-s*s+d*d)/(2*d); h=math.sqrt(max(0.,r*r-a*a)); u=(q-p)/d; m=p+a*u; n=np.array((-u[1],u[0]))*h; return min((m+n,m-n),key=lambda z: np.hypot(*(z-y)))
uz=lambda p,q: float(np.hypot(*(p-q)))
def yum(u): u=min(1.,max(0.,u)); return u*u*u*(u*(6*u-15)+10)
def aci(t):
    """boom (up), stick (towards the cab), bucket (closing) in degrees at second t"""
    tit=math.exp(-max(0,t-.3)/1.1)*math.sin(t*37)*.10+.03*math.sin(t*23); return -3.6+7.0*yum((t-.45)/3.5),-1.6+4.2*yum((t+.25)/2.1)+tit*.4,-4.+68.*yum((t+.05)/3.25)+tit
def durum(t):
    """where every part is at second t: name -> 3x3 matrix on the plate"""
    al,be,th=(math.radians(z) for z in aci(t)); b=don(P0,-al); s=b@don(F,be); k=don(A_,th); B2=uy(k,B_); c,e=C_,E_
    for i in range(1,9): B_i=uy(don(A_,th*i/8),B_); c=cember(D_,uz(C_,D_),B_i,uz(C_,B_),c); e=cember(S_,uz(E_,S_),c,uz(E_,C_),e)      # small steps, so that the joints stay on their side
    kd=tasi(K_,E_,K_,e); u2=uy(kd,U1); J2=uy(b,J_)
    return dict(bom=b,pim3=b,sap=s,kepce=s@k,kulise=s@tasi(D_,C_,D_,c),bag2=s@tasi(C_,B_,c,B2),bag1=s@tasi(E_,C_,e,c),cubuk=s@tasi(S_,E_,S_,e),silindir=s@kd,rod=s@uzat(U1,E_,u2,e),rod2=uzat(W1,H1,uy(b,W1),uy(s,H1)),sil3=tasi(Q_,J_,Q_,J2),govde=np.eye(3))
def koy(o,q,yer,M,k=None):
    """lays the part q (colour times opacity) over the plate o"""
    h,w=q.shape[:2]; T=M@np.array([[1,0,yer[0]],[0,1,yer[1]],[0,0,1.]]); c=np.array([uy(T,p) for p in ((0,0),(w,0),(0,h),(w,h))]); x0,y0=np.floor(c.min(0)).astype(int)-1; x1,y1=np.ceil(c.max(0)).astype(int)+2; x0,y0=max(0,x0),max(0,y0); x1,y1=min(o.shape[1],x1),min(o.shape[0],y1)
    if x1<=x0 or y1<=y0: return
    g=np.array([[1,0,-x0],[0,1,-y0],[0,0,1.]])@T; r=cv2.warpAffine(q,g[:2],(x1-x0,y1-y0),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0)); a=np.clip(r[:,:,3:],0,1); z=o[y0:y1,x0:x1]
    if k is not None: a=a*k[y0:y1,x0:x1,None]; r=r[:,:,:3]*k[y0:y1,x0:x1,None]
    z[:]=z*(1-a)+np.clip(r[:,:,:3],0,1)
SIRA=('rod2','rod','silindir','cubuk','bag1','bag2','sap','kulise','bom','sil3','pim3','govde')
def dolum(t): return 1.06*yum((t-.10)/1.25)      # how full the bucket is
def kol(o,t):
    p=parca(); M=durum(t)
    for n in SIRA: koy(o,*p[n],M[n])
    koy(o,*p['kepce'],M['kepce']); g=dolum(t)
    if g>.02: q,yer=p['dolu']; u=q[:,:,3]; a=np.clip((g-u)/.07+.5,0,1)*q[:,:,4]; koy(o,np.dstack([q[:,:,:3]*a[:,:,None],a]).astype('f4'),yer,M['kepce'])
    return M
# ---------- the heap: its front lies before the teeth, so the bucket really comes out of the earth ; under the bucket a soft shadow
def yig():
    if 'yig' not in _mk:
        y=np.load(SETS14+'f14_kazici_yig.npy').astype('f4'); r=np.random.default_rng(8); n=lambda s: (lambda q: q/q.std())(cv2.GaussianBlur(r.normal(0,1,PW).astype('f4')[None],(0,0),s)[0]); on=y+np.interp(np.arange(PW),(760,900,1040,1130),(6,30,36,10))+n(9.)*3.+n(3.2)*1.3; _mk['yig']=(y,on)
    return _mk['yig']
Y0,Y1=UST+590,UST+905      # rows with earth in them
def on_yigin(o,z,M):
    y,on=yig(); R=np.arange(Y0,Y1,dtype='f4')[:,None]; r=o[Y0:Y1]; a=np.clip((R-on[None])/1.6+.5,0,1)*(on[None]<UST+860); dip=max(uy(M['kepce'],n_(*q))[1] for q in ((950.,614.),(985.,609.),(900.,626.),(934.,624.))); m=uy(M['kepce'],n_(965.,560.)); x=m[0]+22; ara=float(np.interp(x,np.arange(PW),y))+8-dip; g=.46*math.exp(-max(0.,ara)/60.)      # height of the bucket above the heap
    e=z[Y0:Y1].astype('f4'); X=np.arange(PW,dtype='f4')[None]; s=np.exp(-((X-x)/118.)**2-((R-y[None]-20)/34.)**2)*np.clip((R-y[None])/4.,0,1)*g; a=a[:,:,None]; r[:]=r*(1-a)+e*a; r[:]=r*(1-s[:,:,None]*np.where(a>0,1.,.0))
# ---------- the earth that runs over the teeth: crumbs, clods, a little dust. 125 plate pixels are one metre
AG=1230.
def _yap2():
    r=np.random.default_rng(14); n=9000; k=np.concatenate([r.normal(.62,.16,int(n*.20)),r.normal(1.06,.15,int(n*.26)),r.normal(1.86,.17,int(n*.24)),r.normal(2.55,.14,int(n*.08))]); t0=np.concatenate([k,r.uniform(.35,3.9,n-len(k))]); u=np.clip(.52+.30*np.sin(t0*7.3+1.)+r.normal(0,.20,n),0,1); D=dict(t0=t0,u=u,vx=r.normal(-9,17,n),vy=r.normal(14,16,n),h=r.uniform(.60,1.40,n),r=np.exp(r.normal(-.45,.50,n)),d=r.uniform(0,1,n))
    m=150; g=np.concatenate([r.normal(.70,.15,m//4),r.normal(1.08,.13,m//3),r.normal(1.90,.16,m//4)]); T=np.concatenate([g,r.uniform(.4,3.6,m-len(g))]); K=dict(t0=T,u=np.clip(r.normal(.5,.28,m),0,1),vx=r.normal(-8,14,m),vy=r.normal(10,12,m),b=np.clip(np.exp(r.normal(.62,.40,m)),1.2,4.4),w=r.uniform(-7,7,m),a=r.uniform(0,6.28,m),c=r.integers(0,14,m),d=r.uniform(0,1,m)); S14=[]
    for c in range(14):      # clods: lumpy outline, light from the left
        q=np.linspace(0,2*np.pi,48,endpoint=False); e=1+sum(r.normal(0,.13/f)*np.cos(f*q+r.uniform(0,6.28)) for f in (2,3,4,5,7)); y,x=np.mgrid[-32:32,-32:32].astype('f4')/22.; w=np.interp(np.arctan2(y,x)%(2*np.pi),q,e,period=2*np.pi); m_=np.clip((w-np.hypot(x,y))*9,0,1); no=gb(r.normal(0,1,(64,64)).astype('f4'),2.2); no/=no.std(); l=np.clip(.86-.34*x-.30*y+no*.16,.40,1.5); S14.append((m_.astype('f4'),l.astype('f4')))
    Z=np.arange(-6,264)/60.; Y=np.array([[uy(M,p) for p in YATAK] for M in (durum(z)['kepce'] for z in Z)]); H_=np.gradient(Y,1/60.,axis=0); return D,K,S14,Y,H_      # way and speed of the teeth
RENK=np.array((.42,.255,.145),'f4')
def cik(u,z):
    """place and speed of the edge of the bucket at second z (arrays)"""
    Y,H_=_mk['top'][3:]; j=u*(len(YATAK)-1); i=np.minimum(j.astype(int),len(YATAK)-2); f=(j-i)[:,None]; k=np.clip(np.round((z+.1)*60).astype(int),0,len(Y)-1); return Y[k,i]*(1-f)+Y[k,i+1]*f,H_[k,i]*(1-f)+H_[k,i+1]*f
def yere(x,d): y,_=yig(); return np.maximum(np.where(x>880,np.interp(x,np.arange(PW),y),1604+(886-x)*.66).clip(None,1698)+3+d*30,0)      # where a crumb comes down: on the heap or on the ground beside it
def toprak(o,t):
    if 'top' not in _mk: _mk['top']=_yap2()
    D,K,S14=_mk['top'][:3]; h0,h1,x0=UST+380,UST+905,640; A=np.zeros((h1-h0,PW-x0),'f4'); L=np.zeros_like(A)
    q=t-D['t0']; sec=np.where((q>=0)&(q<1.0))[0]
    if len(sec):
        q=q[sec]; p,v=cik(D['u'][sec],D['t0'][sec]); vx,vy=v[:,0]*.75+D['vx'][sec],v[:,1]*.75+D['vy'][sec]; x=p[:,0]+vx*q; y=p[:,1]+vy*q+.5*AG*q*q; ok=y<yere(x,D['d'][sec]); hz=vy+AG*q
        for i in np.where(ok)[0]:
            l=max(1.,hz[i]/60*.5); r_=D['r'][sec[i]]; a_=(int((x[i]-x0)*8),int((y[i]-h0-l/2)*8)); b_=(int((x[i]-x0-vx[i]/120)*8),int((y[i]-h0+l/2)*8)); cv2.line(A,a_,b_,min(1.,.62*r_+.12),1 if r_<1.25 else 2,cv2.LINE_AA,3); cv2.line(L,a_,b_,float(D['h'][sec[i]]),2,cv2.LINE_AA,3)
    r=o[h0:h1,x0:]; tz=np.clip(gb(A,24)*1.1,0,.17)[:,:,None]; r[:]=r*(1-tz)+np.array((.72,.58,.44),'f4')*tz; a=np.clip(gb(A,.5)*1.12,0,1)[:,:,None]; r[:]=r*(1-a)+RENK*np.clip(L,.5,1.4)[:,:,None]*a
    q=t-K['t0']; sec=np.where((q>=0)&(q<1.0))[0]
    if not len(sec): return
    p,v=cik(K['u'][sec],K['t0'][sec]); q=q[sec]; X_=p[:,0]+(v[:,0]*.75+K['vx'][sec])*q; hz=v[:,1]*.75+K['vy'][sec]+AG*q; Y_=p[:,1]+(v[:,1]*.75+K['vy'][sec])*q+.5*AG*q*q; ok=Y_<yere(X_,K['d'][sec])
    for i in np.where(ok)[0]:
        n=sec[i]; b=K['b'][n]; m,l=S14[K['c'][n]]; z=b/22.; w=int(b*1.6)+3; hh=w+int(hz[i]/60*.5/2)+2; X=int(X_[i]); Y=int(Y_[i])
        if X-w<0 or X+w+1>=PW or Y-hh<h0 or Y+hh+1>=h1: continue
        an=K['a'][n]+K['w'][n]*q[i]; c,s=math.cos(an)/z,math.sin(an)/z; M=np.array([[c,s,32-c*(X_[i]-X+w)-s*(Y_[i]-Y+hh)],[-s,c,32+s*(X_[i]-X+w)-c*(Y_[i]-Y+hh)]],'f4'); f=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP; m2,l2=(gb(k,max(.3,.45/z)) for k in (m,l*m)); mm=cv2.warpAffine(m2,M,(2*w+1,2*hh+1),flags=f); ll=cv2.warpAffine(l2,M,(2*w+1,2*hh+1),flags=f); u=max(1,int(hz[i]/60*.5))
        if u>1: mm=cv2.blur(mm,(1,u)); ll=cv2.blur(ll,(1,u))
        e=o[Y-hh:Y+hh+1,X-w:X+w+1]; e[:]=e*(1-mm[:,:,None])+RENK*ll[:,:,None]
def makine(k=(1.0,1.05),dx=(0,0),dy=(0,0),fx=(),hand=.5,seed=3):
    """the shot: the plate without an arm, the moving arm, the heap in front of the teeth, falling earth"""
    def fn(t,T):
        z=sset('f14_kazici_z'); USED.add('f14_kazici_yig'); a=np.array(z,'f4'); M=kol(a,t); on_yigin(a,z,M); toprak(a,t); u=t/T; kk=max(PAY,k[0])*(k[1]/k[0])**u; sx,sy,_=shake(t+seed*7.3,2.6*hand,seed,.42); q=kk*K0; h=a.shape[0]
        cx=yumusak(CX+dx[0]+(dx[1]-dx[0])*u+sx,W/2/q,CW); cy=yumusak(h/2+dy[0]+(dy[1]-dy[0])*u+sy,H/2/q,h); v=V(None,cx,cy,kk); o=np.clip(v.get(a),0,1)
        for g in fx: o=g(o,t,T,v)
        return np.ascontiguousarray(o.astype('f4'))
    return fn
