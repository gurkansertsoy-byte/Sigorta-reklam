# film 14: one building in one view, from the empty plot to the finished house. Everything stands still like on a tripod ; what is not built yet shows the empty plot (an edit of the same photo), so every storey appears exactly where it stands.
# outlines measured on f14_iskelet_12.png (720 x 1280) ; the camera stands lower than the first slab: the top of a slab is never seen, only its edge and its underside. A storey that is missing can therefore simply be cut off along the edge of the slab below.
import sys; sys.path.insert(0,'/opt/ad/comp')
from foto import *
K,D=1.65,248
UST={5:((137.3,431.5),(376.9,248.9),(596.3,382.4)),4:((136.3,526.6),(371.9,384.6),(597.3,499.1)),3:((134.7,630.6),(372.3,524.),(598.7,613.3)),2:((133.3,743.),(372.,675.1),(599.7,730.1)),1:((130.,854.1),(366.8,830.7),(602.7,851.3)),0:((130.,941.),(370.,941.),(602.7,941.))}
ALT={5:((137.3,444.8),(374.5,266.5),(596.3,397.)),4:((136.3,539.6),(372.,401.8),(597.3,514.2)),3:((134.7,643.3),(372.4,541.4),(598.7,626.9)),2:((133.3,755.5),(373.4,692.7),(600.7,743.7)),1:((130.,867.6),(366.4,847.4),(602.7,865.3))}
SOL_,SAG_=((137.3,431.5),(130.,854.),(130.5,941.)),((596.8,382.),(602.9,851.),(602.5,941.))
XA,XB=196,1012      # the building between these columns of the plate
def hat(L,x): return np.interp(np.asarray(x,'f8'),[p[0]*K for p in L],[p[1]*K+D for p in L])
_x=np.arange(CW); UY={k:hat(L,_x).astype('f4') for k,L in UST.items()}; AY={k:hat(L,_x).astype('f4') for k,L in ALT.items()}
def dik(L,y): return np.interp(np.asarray(y,'f8'),[p[1]*K+D for p in L],[p[0]*K for p in L])
def yum(u): u=np.clip(u,0,1); return u*u*(3-2*u)
def pol(P,s=.8): m=np.zeros((CH,CW),'f4'); [cv2.fillPoly(m,[np.round(np.array([[x*K,y*K+D] for x,y in p],'f8')*16).astype('i4')],1.,cv2.LINE_AA,4) for p in P]; return gb(m,s) if s else m
# where the sky is seen: above the roofs of the neighbours, and through the open storeys on the right
GOK={'a':[[(-2,-160),(722,-160),(722,522.5),(627.5,556.5),(626.5,559.5),(598,571.),(596,380),(377,247),(137,430),(136,569.),(-2,525.)],[(497,447),(574,447),(574,488),(497,452)],[(524,528),(576,524),(576,596),(524,574)]],
     'b':[[(-2,-160),(722,-160),(722,522.5),(627.5,556.5),(626.5,560.),(498,609.),(498,660),(420,668),(352,690),(330,660),(230,602),(150,574),(136,569.),(-2,525.)]]}
def matte(a,bolge,lo=.035,hi=.17):
    """how much sky is in a pixel (0..1) and the picture without it. The sky of the photo is one even gradient: everything that differs from it is not sky"""
    m=pol(bolge,0.); h=1400; q=a[:h]; ok=(m[:h]>.99)&(np.arange(h)[:,None]>30); Y,X=np.mgrid[0:h,0:CW].astype('f4'); u,v=X/594.-1,Y/650.-1; B=np.stack([np.ones_like(u),u,v,u*v,u*u,v*v,v**3,u*u*v,v**4],-1); r=np.random.default_rng(1)
    for i in range(8): yy,xx=np.where(ok); s=r.choice(len(yy),min(30000,len(yy)),False); c=np.linalg.lstsq(B[yy[s],xx[s]],q[yy[s],xx[s]],rcond=None)[0]; P=(B@c).astype('f4'); d=np.sqrt(((q-P)**2).sum(2)); ok=(m[:h]>.99)&(d<(.10 if i<3 else .055))
    d=gb(d,.6); al=np.clip(1-(d-lo)/(hi-lo),0,1)*np.clip(gb((m[:h]>.5).astype('f4'),1.)*2,0,1); A=np.zeros((CH,CW,1),'f4'); A[:h,:,0]=al; F=np.array(a,'f4'); F[:h]=np.clip(q-P*al[:,:,None],0,1); return F,A      # F: already multiplied with 1-alpha
_L={}
def kat(n):
    """layer: picture without its sky (premultiplied) and share of sky"""
    if n not in _L:
        p=f'/opt/ad/conf/f14_{n}_m.npz'; f=f'/opt/ad/sets/f14_{n}.npy'
        if not os.path.exists(p) or os.path.getmtime(p)<max(os.path.getmtime(f),os.path.getmtime(__file__)): F,A=matte(np.load(f).astype('f4'),GOK.get(n,GOK['a'])); np.savez(p[:-4]+'.tmp.npz',F=F.astype('f2'),A=A.astype('f2')); os.replace(p[:-4]+'.tmp.npz',p)
        z=np.load(p); _L[n]=(z['F'].astype('f4'),z['A'].astype('f4'))
    return _L[n]
# ---------- the sky: clouds that race past (clip of the picture model), laid behind everything
class Gok:
    """n: clip (60 pictures a second) of nothing but sky, seen up to 49 degrees ; hiz: how fast it runs, t0: where it begins"""
    def __init__(s,n,hiz=1.,t0=0.,h=1242,yedek=None):
        f=f'/opt/ad/clip/{n}_60.npy'; s.v=np.load(f,mmap_mode='r') if os.path.exists(f) else None; s.h,s.hiz,s.t0=h,hiz,t0
        if s.v is None: a=cv2.imread(f'/opt/ad/img/{yedek or n}_11.png'); s.a=(a[:,:,::-1].astype('f4')/255 if a is not None else np.full((8,8,3),(.45,.62,.85),'f4'))
    def __call__(s,t):
        if s.v is None: h,w=s.a.shape[:2]; k=1.25*CW/w; M=np.array([[1/k,0,20+t*30.],[0,1/k,30]],'f4'); q=cv2.warpAffine(s.a,M,(CW,s.h),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT_101)
        else:
            i=min(max(0.,(s.t0+t)*60*s.hiz),len(s.v)-1.001); j=int(i); f=i-j; q=s.v[j].astype('f4')*(1-f)+s.v[j+1].astype('f4')*f if f>.01 else s.v[j].astype('f4'); q=np.clip(q/255.,0,1) if s.v.dtype==np.uint8 else q; q=cv2.resize(q,(CW,s.h),interpolation=cv2.INTER_CUBIC)
        o=np.empty((CH,CW,3),'f4'); o[:s.h]=np.clip(q,0,1); o[s.h:]=o[s.h-1]; return o
def vinc(ad,t):
    """picture of the crane (premultiplied colour, cover)"""
    f=f'/opt/ad/out/vinc_{ad}/{ad}_{max(0,int(round(t*60))):04d}.png'; a=cv2.imread(f,-1)
    if a is None: return None
    a=a.astype('f4')/(65535. if a.dtype==np.uint16 else 255.); a=cv2.resize(a,(CW,CH),interpolation=cv2.INTER_CUBIC) if a.shape[1]!=CW else a; al=np.clip(a[:,:,3:],0,1); return np.clip(a[:,:,2::-1],0,1)*al,al
def ust(o,g): return o if g is None else o*(1-g[1])+g[0]
# ---------- the storeys
KOLON={5:((137,166),(254,274.5),(352,384.5),(472,496.5),(571,594)),4:((136,170),(253,274.5),(351,383.5),(472,497),(573,596)),3:((134,172),(252,274),(351,383.5),(473,498),(574,598)),2:((133,175),(251,274),(351,383),(474,499),(575,599)),1:((131,178),(250,273),(350,383),(475,500),(576,601))}
class Kat:
    def __init__(s,k):
        s.k=k; s.y0=int(min(UY[k][XA:XB].min(),AY[k][XA:XB].min()))-34; s.y1=int(UY[k-1][XA:XB].max())+4; s.b=np.s_[s.y0:s.y1,XA:XB]; Y,X=np.mgrid[s.y0:s.y1,XA:XB].astype('f4'); s.Y,s.X=Y,X; x=np.arange(XA,XB); u,al,o=UY[k][x],AY[k][x],UY[k-1][x]
        ke=lambda d: np.clip(d+.5,0,1); s.alt=ke(o[None]-Y) if k>1 else np.ones_like(Y); s.dis=ke(X-dik(SOL_,Y)+1.)*ke(dik(SAG_,Y)+1.-X); s.ust=ke(Y-u[None]+1.); s.u,s.al,s.o=u,al,o; s.kol=np.zeros_like(Y); s.ks=np.zeros_like(Y)
        for j,(a,b) in enumerate(KOLON[k]): m=ke(X-a*K)*ke(b*K-X); s.kol=np.maximum(s.kol,m); s.ks[m>0]=j
        xc=372*K; s.sira=np.where(x<xc,(xc-x)/(xc-XA),(x-xc)/(XB-xc)); s.sira=(np.floor(s.sira*8)+.35*np.mod(s.sira*8,1))/8.
    def kolon(s,u):
        """the columns grow out of the slab below ; every one a moment after the other"""
        w=np.clip(u*1.35-.35*np.array([.6,.2,0.,.35,.8])[s.ks.astype(int)],0,1); w=1-(1-w)**2; h=s.o[None]-w*(s.o-s.al+2)[None]; return s.kol*np.clip(s.Y-h+.5,0,1)*s.alt*(w>0)
    def doseme(s,u):
        """slab, underside and everything between the columns, panel by panel from the corner to both ends ; every panel comes down a hand's breadth"""
        p=np.clip((u*1.22-s.sira)/.22,0,1); p=1-(1-p)**2; return s.dis*s.ust*s.alt*np.minimum(1,p*1.6)[None],-15.*(1-p)
class Bina:
    """state(t) -> for every storey: columns, slab, formwork taken away (0..1 each)"""
    def __init__(s,yap='c',cip='a'): s.kat={k:Kat(k) for k in range(1,6)}; s.yap,s.cip=yap,cip; s.filiz={}
    def demir(s,k):
        """the steel bars that stand out of the roof, set down on slab k"""
        if k not in s.filiz: F,A=kat('a'); y0=int(UY[k][XA:XB].min())-130; y1=int(UY[k][XA:XB].max())+2; X,Y=np.meshgrid(np.arange(XA,XB,dtype='f4'),np.arange(y0,y1,dtype='f4')); d=(UY[5]-UY[k])[XA:XB][None]; m=np.clip(UY[k][XA:XB][None]-1.-Y,0,1)*(Y>UY[k][XA:XB][None]-125); m=m[:,:,None]; q=lambda z: cv2.remap(z,X,Y+d,cv2.INTER_LINEAR); s.filiz[k]=((y0,y1),q(F)*m,1-(1-q(A)[:,:,None])*m)
        return s.filiz[k]
    def ciz(s,o,arka,durum):
        """o: the picture so far (neighbours, plot), arka: only what is behind the open storeys (sky, crane)"""
        Fa,Aa=kat(s.cip); Fc,Ac=kat(s.yap)
        for k in range(1,6):
            c,d,e=durum[k]; t=s.kat[k]; b=t.b
            if c<=0: break
            m1=t.kolon(c); m2,dy=t.doseme(d) if d>0 else (np.zeros_like(m1),None); m1=m1*(1-m2); q=o[b]
            if d>0 and np.abs(dy).max()>.05: X=t.X; Y=(t.Y-dy[None]).astype('f4'); f=cv2.remap(Fc,X,Y,cv2.INTER_LINEAR); a=cv2.remap(Ac,X,Y,cv2.INTER_LINEAR)[:,:,None]
            else: f,a=Fc[b],Ac[b]
            if e>0:      # the formwork goes, from the left to the right
                w=np.clip((e*1.3-(np.arange(XA,XB)-XA)/(XB-XA))/.3,0,1)[None,:,None]; w=w*w*(3-2*w); f=f*(1-w)+Fa[b]*w; a=a*(1-w)+Aa[b]*w
            if m1.max()>0: m=m1[:,:,None]; q=q*(1-m)+(Fc[b]*(1-min(e,1))+Fa[b]*min(e,1)+arka[b]*Aa[b])*m
            if d>0: m=m2[:,:,None]; q=q*(1-m)+(f+arka[b]*a)*m
            o[b]=q
            if d>.6 and k<5 or d>=1: (y0,y1),f,a=s.demir(k); g=yum((d-.6)/.4) if k<5 else 1.; q=o[y0:y1,XA:XB]; o[y0:y1,XA:XB]=q*(1-g)+(q*a+f)*g      # the bars for the next storey ; its columns are drawn over them
        return o
CIT_=None
def cit():
    """the fence and everything in front of it: always the photo"""
    global CIT_
    if CIT_ is None: Y=np.arange(CH,dtype='f4'); CIT_=np.clip(Y-(938.5*K+D),0,1)[:,None,None]
    return CIT_
def bulut_golge(t,hiz=430.,guc=.30,seed=5):
    """shadows of the clouds that pass over the houses and the street"""
    n=mask(('bg',seed),lambda: cv2.GaussianBlur(cv2.resize(noise2(seed,420,CH,3600,2),(900,CH//4),interpolation=cv2.INTER_AREA),(0,0),13)); X,Y=np.meshgrid(np.arange(0,CW,4,dtype='f4'),np.arange(0,CH,4,dtype='f4')); q=cv2.remap(n,((X*.7+1700-t*hiz)/4).astype('f4'),((Y*.6+60)/4).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101); return 1-guc*yum((cv2.resize(q,(CW,CH),interpolation=cv2.INTER_LINEAR)-.46)/.24)
def kameram(ciz,k=(1.0,1.05),dx=(0,0),dy=(0,0),hand=0.,fx=(),seed=1,ez=None):
    """camera on a tripod in front of a scene that is put together for every picture"""
    def fn(t,T):
        u=t/T; u=ez(min(1,u)) if ez else u; kk=max(PAY,k[0])*(max(PAY,k[1])/max(PAY,k[0]))**u; sx,sy,_=shake(t+seed*7.3,2.6*hand,seed,.42) if hand else (0,0,0); cx=yumusak(CX+dx[0]+(dx[1]-dx[0])*u+sx,W/2/(kk*K0),CW); cy=yumusak(CY+dy[0]+(dy[1]-dy[0])*u+sy,H/2/(kk*K0),CH); v=V(None,cx,cy,kk); o=np.clip(v.get(ciz(t).astype('f4')),0,1)
        for f in fx: o=f(o,t,T,v)
        return np.ascontiguousarray(o.astype('f4'))
    return fn
# ---------- 0-2.5: five storeys in two seconds
def durum14(t,b0=.02,adim=.4167,sok=2.10):
    q={}
    for k in range(1,6):
        a=b0+(k-1)*adim; c=np.clip((t-a)/.15,0,1); d=np.clip((t-a-.10)/.20,0,1); e=np.clip((t-(a+adim*1.55))/.20,0,1) if k<4 else np.clip((t-sok-(k-4)*.10)/.18,0,1); q[k]=(float(c),float(d),float(e))
    return q
def yukselen(gok='m_gok14',vin='gun',**kw):
    S={}
    def ciz(t):
        if not S: S['g']=Gok(gok); S['b']=Bina('c' if os.path.exists('/opt/ad/sets/f14_c.npy') else 'a')
        g=S['g'](t); v=vinc(vin,t); arka=ust(g,v); Fb,Ab=kat('b'); o=ust(Fb+g*Ab,v); o=S['b'].ciz(o,arka,durum14(t)); Fa,Aa=kat('a'); c=cit(); o=o*(1-c)+(Fa+arka*Aa)*c; L=bulut_golge(t)[:,:,None]; L=L+(1-L)*Ab; return o*L
    return kameram(ciz,**kw)
