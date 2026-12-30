# film 14: one building in one view, from the empty plot to the finished house. Everything stands still like on a tripod ; what is not built yet shows the empty plot (an edit of the same photo), so every storey appears exactly where it stands.
# outlines measured on f14_iskelet_12.png (720 x 1280) ; the camera stands lower than the first slab: the top of a slab is never seen, only its edge and its underside. A storey that is missing can therefore simply be cut off along the edge of the slab below.
import sys; sys.path.insert(0,'/opt/ad/comp')
from foto import *
EK=160; HH=CH+EK; K,D=1.65,248+EK      # 160 more rows of sky above the plates: the camera rises together with the building
UST={5:((137.3,431.5),(376.9,248.9),(596.3,382.4)),4:((136.3,526.6),(371.9,384.6),(597.3,499.1)),3:((134.7,630.6),(372.3,524.),(598.7,613.3)),2:((133.3,743.),(372.,675.1),(599.7,730.1)),1:((130.,854.1),(366.8,830.7),(602.7,851.3)),0:((130.,941.),(370.,941.),(602.7,941.))}
ALT={5:((137.3,444.8),(374.5,266.5),(596.3,397.)),4:((136.3,539.6),(372.,401.8),(597.3,514.2)),3:((134.7,643.3),(372.4,541.4),(598.7,626.9)),2:((133.3,755.5),(373.4,692.7),(600.7,743.7)),1:((130.,867.6),(366.4,847.4),(602.7,865.3))}
USTC={5:((137.3,431.5),(377.3,250.),(596.3,384.4)),4:((136.3,533.8),(150,526.5),(200,500.5),(245,473),(300,441),(350,406),(372,388.9),(597.3,503.4)),3:((134.7,637.2),(376.9,528.6),(598.7,613.8)),2:((133.3,749.8),(374.7,681.3),(599.7,733.4)),1:((130.,860.),(376.,836.7),(602.7,853.9)),0:((130.,941.),(602.7,941.))}      # the same edges while the storey is still in its formwork
SOL_,SAG_=((137.3,431.5),(130.,854.),(130.5,941.)),((596.8,382.),(602.9,851.),(602.5,941.))
XA,XB=196,1012      # the building between these columns of the plate
def hat(L,x): return np.interp(np.asarray(x,'f8'),[p[0]*K for p in L],[p[1]*K+D for p in L])
_x=np.arange(CW); UY={k:hat(L,_x).astype('f4') for k,L in UST.items()}; AY={k:hat(L,_x).astype('f4') for k,L in ALT.items()}; UC={k:hat(L,_x).astype('f4') for k,L in USTC.items()}
def dik(L,y): return np.interp(np.asarray(y,'f8'),[p[1]*K+D for p in L],[p[0]*K for p in L])
def yum(u): u=np.clip(u,0,1); return u*u*(3-2*u)
def pol(P,s=.8): m=np.zeros((HH,CW),'f4'); [cv2.fillPoly(m,[np.round(np.array([[x*K,y*K+D] for x,y in p],'f8')*16).astype('i4')],1.,cv2.LINE_AA,4) for p in P]; return gb(m,s) if s else m
# where the sky is seen: above the roofs of the neighbours, and through the open storeys on the right
GOK={'a':[[(-2,-260),(722,-260),(722,522.5),(627.5,556.5),(626.5,559.5),(598,571.),(596,380),(377,247),(137,430),(136,569.),(-2,525.)],[(497,447),(574,447),(574,488),(497,452)],[(524,528),(576,524),(576,596),(524,574)]],
     'b':[[(-2,-260),(722,-260),(722,522.5),(627.5,556.5),(626.5,560.),(498,609.),(498,660),(420,668),(352,690),(330,660),(230,602),(150,574),(136,569.),(-2,525.)]]}
def matte(a,bolge,lo=.035,hi=.17):
    """how much sky is in a pixel (0..1) and the picture without it. The sky of the photo is one even gradient: everything that differs from it is not sky"""
    m=pol(bolge,0.)[EK:]; h=1400; q=a[:h]; ok=(m[:h]>.99)&(np.arange(h)[:,None]>30); Y,X=np.mgrid[0:h,0:CW].astype('f4'); u,v=X/594.-1,Y/650.-1; B=np.stack([np.ones_like(u),u,v,u*v,u*u,v*v,v**3,u*u*v,v**4],-1); r=np.random.default_rng(1)
    for i in range(8): yy,xx=np.where(ok); s=r.choice(len(yy),min(30000,len(yy)),False); c=np.linalg.lstsq(B[yy[s],xx[s]],q[yy[s],xx[s]],rcond=None)[0]; P=(B@c).astype('f4'); d=np.sqrt(((q-P)**2).sum(2)); ok=(m[:h]>.99)&(d<(.10 if i<3 else .055))
    d=gb(d,.6); al=np.clip(1-(d-lo)/(hi-lo),0,1)*np.clip(gb((m[:h]>.5).astype('f4'),1.)*2,0,1); A=np.zeros((HH,CW,1),'f4'); A[:EK]=1; A[EK:EK+h,:,0]=al; F=np.zeros((HH,CW,3),'f4'); F[EK:]=a; F[EK:EK+h]=np.clip(q-P*al[:,:,None],0,1); return F,A      # F: already multiplied with 1-alpha
_L={}
def kat(n):
    """layer: picture without its sky (premultiplied) and share of sky"""
    if n=='g' and n not in _L: _L[n]=agacsiz()
    if n not in _L:
        p=f'/opt/ad/conf/f14_{n}_m.npz'; f=f'/opt/ad/sets/f14_{n}.npy'
        if not os.path.exists(p) or os.path.getmtime(p)<max(os.path.getmtime(f),os.path.getmtime(__file__)): F,A=matte(np.load(f).astype('f4'),GOK.get(n,GOK['a'])); np.savez(p[:-4]+'.tmp.npz',F=F.astype('f2'),A=A.astype('f2')); os.replace(p[:-4]+'.tmp.npz',p)
        z=np.load(p); _L[n]=(z['F'].astype('f4'),z['A'].astype('f4'))
    return _L[n]
def agacsiz():
    """the finished house without the young tree in front of its right-hand bay (while the storeys appear one after the other half a tree would hang on the wall). That bay of the third and second storey is the one of the fourth storey, set between their own slabs ; what one sees through it is the photo of the empty plot ; on the ground floor it is still the shell"""
    F,A=[q.copy() for q in kat('f')]; Fb,Ab=kat('b'); Fa,Aa=kat('a'); Y4,Y3=hat(UST[4],_x),hat(UST[3],_x); L4,R4=497.,596.
    for k in(3,2):
        L_,R_=KOLON[k][3][1],KOLON[k][4][1]; x0,x1=int(L_*K)-1,int(R_*K)+14; y0,y1=int(UY[k][x0:x1].min())-3,int(UY[k-1][x0:x1].max())+3; X,Y=np.meshgrid(np.arange(x0,x1,dtype='f4'),np.arange(y0,y1,dtype='f4')); xs=L4*K+(X[0]-L_*K)*(R4-L4)/(R_-L_); a,b=np.interp(xs,_x,Y4),np.interp(xs,_x,Y3); u,v=UY[k][x0:x1],UY[k-1][x0:x1]
        ys=a[None]+(Y-u[None])*((b-a)/(v-u))[None]; q=np.s_[y0:y1,x0:x1]; m=(ke(Y-u[None]+.5)*ke(v[None]+1.5-Y)*np.clip(X-x0,0,1))[:,:,None]; g=lambda z: cv2.remap(z,np.broadcast_to(xs[None],X.shape).astype('f4'),ys.astype('f4'),cv2.INTER_CUBIC); f,t=g(F),np.clip(g(A[:,:,0]),0,1)[:,:,None]
        d=ke((v[None]-14-Y)/6)[:,:,None]; f=f+t*(Fb[q]*d+(1-d)*np.array((.50,.64,.78),'f4')); t=t*d*Ab[q]
        r=int(R_*K)-x0; T=np.clip(g(A[:,:,0]),0,1)[:,r-14:]; e=np.array([r-14+np.argmax(z>.12) if (z>.12).any() else np.nan for z in T]); j=np.isfinite(e); c=np.polyfit(Y[j,0],e[j],1)
        for _ in range(3): i=np.abs(np.polyval(c,Y[:,0])-e)<2.5; c=np.polyfit(Y[i&j,0],e[i&j],1)
        o=ke(X-x0-np.polyval(c,Y[:,0]).astype('f4')[:,None]+1.6)[:,:,None]; f=f*(1-o)+Fb[q]*o; t=t*(1-o)+Ab[q]*o      # beside the outer column: the empty plot, no blue rim
        F[q]=F[q]*(1-m)+f*m; A[q]=A[q]*(1-m)+t*m
    x0,x1=int(500*K),int(601*K)+6; y0,y1=int(UY[1][x0:x1].min())-3,int(UY[0].max()); X,Y=np.meshgrid(np.arange(x0,x1,dtype='f4'),np.arange(y0,y1,dtype='f4')); u=UY[1][x0:x1][None]; q=np.s_[y0:y1,x0:x1]; g=lambda z: cv2.remap(z,(X-4*K).astype('f4'),(Y-u+np.interp(X[0]-4*K,_x,Y4)[None]).astype('f4'),cv2.INTER_CUBIC)
    m=ke(Y-u+.5)*ke(u+13.5*K-Y); m=m[:,:,None]; F[q]=F[q]*(1-m)+g(F)*m; A[q]=A[q]*(1-m); m=(ke(Y-u-13.5*K)*ke(X-519*K))[:,:,None]; F[q]=F[q]*(1-m)+Fa[q]*m; A[q]=A[q]*(1-m)+Aa[q]*m
    return F,A
# ---------- the sky: clouds that race past (clip of the picture model), laid behind everything
class Gok:
    """a photo of nothing but clouds, taken as a flat layer of cloud high above the street: the layer moves (geri: towards the viewer, yan: to the side ; parts of the height of the horizon a second), so what is overhead rushes past and what stands above the roofs hardly moves, like in a time-lapse film. kabar: how much the clouds swell and curl while they move"""
    UF=1919.      # row of the horizon
    def __init__(s,n,geri=.17,yan=.21,kabar=14.,t0=0.,h=1400+EK,pay=1.34,yedek=None):
        f=next((q for q in (f'/opt/ad/sets/{n}.npy',f'/opt/ad/img/{n}_11.png',f'/opt/ad/img/{yedek}_11.png') if os.path.exists(q)),None); a=np.load(f).astype('f4') if f and f.endswith('.npy') else cv2.imread(f)[:,:,::-1].astype('f4')/255 if f else np.full((64,64,3),(.45,.62,.85),'f4')
        s.a=np.ascontiguousarray(a.astype('f4')); s.geri,s.yan,s.kabar,s.t0,s.h=geri,yan,kabar,t0,h; s.k=a.shape[1]/(CW*pay); s.y0=(a.shape[0]/s.k-h)*.35; s.X,s.Y=np.meshgrid(np.arange(0,CW+4,4,dtype='f4'),np.arange(0,h+4,4,dtype='f4')); s.q=None if n.endswith('b') else 1
    def __call__(s,t):
        t=t+s.t0; d=(s.UF-s.Y)/s.UF; v=1/d+s.geri*t; Y=s.UF*(1-1/v); X=594+(s.X-594)/(d*v)-s.yan*t*s.UF/v*.5      # where this piece of the layer was at t=0
        h,w=s.X.shape; z=t*.35; i=int(z); f=yum(z-i); N=lambda q: noise2(q,34,h,w,3)-.42; G=lambda k: N(71+2*k)*(1-f)+N(73+2*k)*f; b=s.kabar/v; X=X+(G(i)*2*b).astype('f4'); Y=Y+((N(171+2*i)*(1-f)+N(173+2*i)*f)*2*b).astype('f4')
        mx=(X-594)*s.k+s.a.shape[1]/2; my=(Y+s.y0)*s.k; u=lambda q: cv2.resize(q.astype('f4'),(w*4,h*4),interpolation=cv2.INTER_LINEAR)[2:s.h+2,2:CW+2]
        q=cv2.remap(s.a,u(mx),u(my),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101); o=np.empty((HH,CW,3),'f4'); o[:s.h]=np.clip(q,0,1); o[s.h:]=o[s.h-1]; return o
def vinc(ad,t):
    """picture of the crane (premultiplied colour, cover)"""
    f=f'/opt/ad/out/vinc_{ad}/{ad}_{max(0,int(round(t*60))):04d}.png'; a=cv2.imread(f,-1)
    if a is None: return None
    a=a.astype('f4')/(65535. if a.dtype==np.uint16 else 255.); a=cv2.resize(a,(CW,HH),interpolation=cv2.INTER_CUBIC) if a.shape[1]!=CW else a; al=np.clip(a[:,:,3:],0,1); c=np.clip(a[:,:,2::-1],0,1); q=c.mean(2,keepdims=True); c=(q+(c-q)*.84)*np.array((.95,.93,.98),'f4')+.012; return c*al,al      # paint that has seen a few years
def ust(o,g): return o if g is None else o*(1-g[1])+g[0]
# ---------- the storeys
KOLON={5:((137,166),(254,274.5),(352,384.5),(472,496.5),(571,594)),4:((136,170),(253,274.5),(351,383.5),(472,497),(573,596)),3:((134,172),(252,274),(351,383.5),(473,498),(574,598)),2:((133,175),(251,274),(351,383),(474,499),(575,599)),1:((131,178),(250,273),(350,383),(475,500),(576,601))}
ke=lambda d: np.clip(d+.5,0,1)
class Kat:
    def __init__(s,k):
        s.k=k; s.y0=int(min(UY[k][XA:XB].min(),AY[k][XA:XB].min()))-34; s.y1=int(max(UY[k-1][XA:XB].max(),UC[k-1][XA:XB].max()))+4; s.b=np.s_[s.y0:s.y1,XA:XB]; Y,X=np.mgrid[s.y0:s.y1,XA:XB].astype('f4'); s.Y,s.X=Y,X; s.dis=ke(X-dik(SOL_,Y)+1.)*ke(dik(SAG_,Y)+1.-X); s.al=AY[k][XA:XB]; s.kol=np.zeros_like(Y); s.ks=np.zeros(Y.shape,int)
        for j,(a,b) in enumerate(KOLON[k]): m=ke(X-a*K)*ke(b*K-X); s.kol=np.maximum(s.kol,m); s.ks[m>0]=j
        x=np.arange(XA,XB); xc=372*K; s.sira=np.where(x<xc,(xc-x)/(xc-XA),(x-xc)/(XB-xc)); s.sira=(np.floor(s.sira*8)+.35*np.mod(s.sira*8,1))/8.
    def kolon(s,u,o):
        """the columns grow out of the slab below (its edge: o) ; every one a moment after the other"""
        w=np.clip(u*1.35-.35*np.array([.6,.2,0.,.35,.8])[s.ks],0,1); w=1-(1-w)**2; h=o[None]-w*(o-s.al+2)[None]; return s.kol*ke(s.Y-h)*ke(o[None]-s.Y)*(w>0)
    def doseme(s,u,ust,o):
        """slab, underside and everything between the columns, panel by panel from the corner to both ends ; every panel comes down a hand's breadth ; ust: upper edge of the slab"""
        p=np.clip((u*1.22-s.sira)/.22,0,1); p=1-(1-p)**2; return s.dis*ke(s.Y-ust[None]+.6)*ke(o[None]-s.Y)*np.minimum(1,p*1.6)[None],-15.*(1-p)
class Bina:
    """state(t) -> for every storey: columns, slab, formwork taken away (0..1 each)"""
    def __init__(s,yap='c',cip='a'): s.kat={k:Kat(k) for k in range(1,6)}; s.yap,s.cip=yap,cip; s.filiz={}
    def demir(s,k):
        """the steel bars that stand out of the roof, set down on slab k"""
        if k not in s.filiz: U=UC if k<5 else UY; F,A=kat('a'); y0=int(U[k][XA:XB].min())-130; y1=int(U[k][XA:XB].max())+2; X,Y=np.meshgrid(np.arange(XA,XB,dtype='f4'),np.arange(y0,y1,dtype='f4')); d=(UY[5]-U[k])[XA:XB][None]; m=np.clip(U[k][XA:XB][None]+(.5 if k<5 else -1.)-Y,0,1)*(Y>U[k][XA:XB][None]-125); m=m[:,:,None]; q=lambda z: cv2.remap(z,X,np.minimum(Y+d,UY[5][XA:XB][None]-1.5).astype('f4'),cv2.INTER_LINEAR); s.filiz[k]=((y0,y1),q(F)*m,1-(1-q(A)[:,:,None])*m)
        return s.filiz[k]
    def ciz(s,o,arka,durum,L):
        """o: the picture so far (neighbours, plot), arka: only what is behind the open storeys (sky, crane), L: light"""
        Fa,Aa=kat(s.cip); Fc,Ac=kat(s.yap); alt=UC[0][XA:XB]
        for k in range(1,6):
            c,d,e=durum[k]; t=s.kat[k]; b=t.b
            if c<=0: break
            w=np.clip((e*1.3-(np.arange(XA,XB)-XA)/(XB-XA))/.3,0,1).astype('f4'); w=w*w*(3-2*w); ust=UC[k][XA:XB]*(1-w)+UY[k][XA:XB]*w; w=w[None,:,None]      # the formwork goes, from the left to the right
            m1=t.kolon(c,alt); m2,dy=t.doseme(d,ust,alt) if d>0 else (np.zeros_like(m1),None); m1=m1*(1-m2); q=o[b]; l=L[b]
            if d>0 and np.abs(dy).max()>.05: X=t.X; Y=(t.Y-dy[None]).astype('f4'); f=cv2.remap(Fc,X,Y,cv2.INTER_LINEAR); a=cv2.remap(Ac,X,Y,cv2.INTER_LINEAR)[:,:,None]
            else: f,a=Fc[b],Ac[b]
            if e>0: f=f*(1-w)+Fa[b]*w; a=a*(1-w)+Aa[b]*w
            if m1.max()>0: m=m1[:,:,None]; q=q*(1-m)+(Fc[b]*l+arka[b]*Ac[b])*m
            if d>0: m=m2[:,:,None]; q=q*(1-m)+(f*l+arka[b]*a)*m
            o[b]=q; alt=ust
            if d>.6 and k<5 or d>=1: (y0,y1),f,a=s.demir(k); g=((yum((d-.6)/.4) if k<5 else 1.)*ke(ust[None]-np.arange(y0,y1,dtype='f4')[:,None]))[:,:,None]; q=o[y0:y1,XA:XB]; o[y0:y1,XA:XB]=q*(1-g)+(q*a+f*L[y0:y1,XA:XB])*g      # the bars for the next storey ; its columns are drawn over them
        return o
CIT_=None
def cit():
    """the fence and everything in front of it: always the photo"""
    global CIT_
    if CIT_ is None: Y=np.arange(HH,dtype='f4'); CIT_=np.clip(Y-(938.5*K+D),0,1)[:,None,None]
    return CIT_
def bulut_golge(t,hiz=430.,guc=.30,seed=5):
    """shadows of the clouds that pass over the houses and the street"""
    n=mask(('bg',seed),lambda: cv2.GaussianBlur(cv2.resize(noise2(seed,420,HH,3600,2),(900,HH//4),interpolation=cv2.INTER_AREA),(0,0),13)); X,Y=np.meshgrid(np.arange(0,CW,4,dtype='f4'),np.arange(0,HH,4,dtype='f4')); q=cv2.remap(n,((X*.7+1700-t*hiz)/4).astype('f4'),((Y*.6+60)/4).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101); return 1-guc*yum((cv2.resize(q,(CW,HH),interpolation=cv2.INTER_LINEAR)-.46)/.24)
def kameram(ciz,k=(1.0,1.05),dx=(0,0),dy=(0,0),hand=0.,fx=(),seed=1,ez=None):
    """camera on a tripod in front of a scene that is put together for every picture"""
    def fn(t,T):
        u=t/T; u=ez(min(1,u)) if ez else u; kk=max(PAY,k[0])*(max(PAY,k[1])/max(PAY,k[0]))**u; sx,sy,_=shake(t+seed*7.3,2.6*hand,seed,.42) if hand else (0,0,0); cx=yumusak(CX+dx[0]+(dx[1]-dx[0])*u+sx,W/2/(kk*K0),CW); cy=yumusak(HH/2+dy[0]+(dy[1]-dy[0])*(yum(u) if u<1 else 1.)+sy,H/2/(kk*K0),HH); v=V(None,cx,cy,kk); o=np.clip(v.get(ciz(t).astype('f4')),0,1)
        for f in fx: o=f(o,t,T,v)
        return np.ascontiguousarray(o.astype('f4'))
    return fn
# ---------- 0-2.5: five storeys in two seconds
def durum14(t,b0=.1167,adim=.4167,sok=2.10):
    q={}
    for k in range(1,6):
        a=b0+(k-1)*adim; c=np.clip((t-a)/.15,0,1); d=np.clip((t-a-.10)/.20,0,1); e=np.clip((t-(a+adim*1.55))/.20,0,1) if k<4 else np.clip((t-sok-(k-4)*.10)/.18,0,1); q[k]=(float(c),float(d),float(e))
    return q
def yukselen(gok='m_gok14',vin='gun',**kw):
    S={}
    def ciz(t):
        if not S: S['g']=Gok(gok); S['b']=Bina('c' if os.path.exists('/opt/ad/sets/f14_c.npy') else 'a')
        g=S['g'](t); v=vinc(vin,t); arka=ust(g,v); L=bulut_golge(t)[:,:,None]; Fb,Ab=kat('b'); o=ust(Fb*L+g*Ab,v); o=S['b'].ciz(o,arka,durum14(t),L); Fa,Aa=kat('a'); c=cit(); return o*(1-c)+(Fa*L+arka*Aa)*c
    return kameram(ciz,**kw)
def s_klip(n,yoksa=s_plain):
    """a strip that is a clip from edge to edge (gorsel/parca.py) ; as long as it is missing: the photo"""
    def f(c,X,Y,t,h):
        if not os.path.exists(f'/opt/ad/clip/{n}_60.npy'): return yoksa(c,X,Y,t,h)
        b=bolge(n); USED.add('b_'+n); a=np.array(c,'f4'); b.put(a,min(b.n-1,int(round(t*60)))); return rs(a,X,Y)
    return f
# the flooded foundation: only the water moves ; the steel bars, the timber and the walls keep still in front of it (water behind them filled in, so nothing bends)
SEL_SU=[(.078,.503),(.30,.462),(.545,.432),(.70,.455),(1,.507),(1,.888),(.955,.940),(.905,1),(.03,1),(0,.945),(0,.925),(.146,.862),(.120,.695),(.116,.655)]
SEL_ODUN=[[(.361,.553),(.405,.553),(.438,.574),(.438,.592),(.392,.600),(.361,.582)],[(.678,.559),(.704,.561),(.829,.617),(.827,.643),(.808,.643),(.677,.590)],[(.761,.521),(.782,.519),(.892,.551),(.889,.573),(.866,.573),(.761,.543)],[(.153,.800),(.189,.779),(.380,1),(.245,1),(.153,.832)]]
_selv=[]
def _sel():
    if not _selv:
        c=np.array(sset('f14_s_sel'),'f4'); h,w=c.shape[:2]; q=lambda L: np.array([(x*w,y*h) for x,y in L],'i4'); su=np.zeros((h,w),'f4'); cv2.fillPoly(su,[q(SEL_SU)],1.,cv2.LINE_AA); od=np.zeros((h,w),'f4')
        for L in SEL_ODUN: cv2.fillPoly(od,[q(L)],1.,cv2.LINE_AA)
        l=luma(c); yan=cv2.morphologyEx(cv2.GaussianBlur(l,(0,0),.7),cv2.MORPH_CLOSE,np.ones((1,27),'u1'))-l; dik=cv2.morphologyEx(((yan>.17)&(l<.36)).astype('u1'),cv2.MORPH_OPEN,np.ones((13,1),'u1')); d=np.maximum(cv2.dilate(dik,np.ones((5,3),'u1')).astype('f4'),od)
        k=(cv2.dilate((d>.3).astype('u1'),np.ones((5,7),'u1'))*(su>.02)).astype('u1'); b=cv2.inpaint((c*255).round().astype('u1'),k,5,cv2.INPAINT_TELEA).astype('f4')/255; b=np.where(k[:,:,None]>0,b,c)
        _selv.append((c,b,gb(su,2.)*(1-np.clip(gb(d,1.)*1.6,0,1)),np.clip((np.arange(h,dtype='f4')/h-.40)/.60,0,1)))
    return _selv[0]
_dam=np.random.default_rng(5); DAMLA=[(_dam.uniform(.04,.98),.45+.55*_dam.uniform(0,1)**.8,_dam.uniform(-.45,2.6),_dam.uniform(.7,1.2)) for _ in range(150)]
def s_sel(c,X,Y,t,h):
    c0,b,M,U=_sel(); H_,W_=c0.shape[:2]; m=rs(M,X,Y); u=np.interp(Y[:,0],np.arange(H_),U).astype('f4')[:,None]; n=noise2(81,34,1500,W,2); s=int(t*260)%700; a=n[s:s+h]-.5; a2=np.roll(n,331,1)[700-s:700-s+h]-.5; dx=(a*5+a2*4)*(.35+u); dy=(a*11+a2*9)*(.25+u); g=np.zeros((h,W),'f4')
    z=X[0,1]-X[0,0]
    for x,y,t0,q in DAMLA:      # rings of the rain drops
        k=t-t0
        if not 0<k<.62: continue
        cx,cy=(x*W_-X[0,0])/z,(y*H_-Y[0,0])/z; p=.30+.70*np.clip((y-.42)/.58,0,1); r=(6+150*k)*p*q/z; ry=r*(.24+.16*p); x0,x1,y0,y1=int(cx-r-9),int(cx+r+10),int(cy-ry-6),int(cy+ry+7); x0,y0=max(x0,0),max(y0,0); x1,y1=min(x1,W),min(y1,h)
        if x1-x0<3 or y1-y0<3: continue
        e=np.sqrt(((XX[y0:y1,x0:x1]-cx)/r)**2+((YY[y0:y1,x0:x1]-cy)/ry)**2); v=(1-k/.62)**1.4; g[y0:y1,x0:x1]+=(np.exp(-((e-.94)/.055)**2)-.8*np.exp(-((e-.80)/.07)**2)+.4*np.exp(-((e-.62)/.06)**2))*v*(1+.9*np.exp(-k/.05))
    su=rs(b,X+dx+g*5,Y+dy+g*9)*(1+(a+a2)*.22*(.4+u))[:,:,None]; su=su+(g*.115)[:,:,None]*np.array((.95,.98,1.02),'f4'); o=rs(c0,X,Y); o=o*(1-m[:,:,None])+su*m[:,:,None]; r=rain(t+3,1.)[900:900+h]; return np.clip(o+(r*(.05+gb(luma(o),40)*.26))[:,:,None]*np.array((.92,.98,1.05),'f4'),0,1)
# ---------- 2.5-5.0: the same site in a storm. The building is only wet, nothing breaks
BINA_=[(137,431),(376.9,248.6),(596.6,382),(603,851.5),(603,941),(130,941),(130,854)]
def simsek(seed,a,b,dal=6,pay=.17):
    """a bolt of lightning from a to b (pixels of the picture): bright core, thinner branches, glow -> brightness (HH x CW)"""
    r=np.random.default_rng(seed)
    def cizgi(a,b,n,d):
        P=[np.array(a,'f8'),np.array(b,'f8')]
        for _ in range(n):
            Q=[P[0]]
            for p,q in zip(P,P[1:]): v=q-p; Q+=[(p+q)/2+np.array((-v[1],v[0]))*r.normal(0,d),q]
            P=Q
        return np.array(P)
    m=np.zeros((HH,CW),'f4'); k=np.zeros((HH,CW),'f4'); A=cizgi(a,b,7,pay); L=float(np.hypot(*(np.array(b)-a)))
    def ek(P,g,w): q=np.zeros((HH,CW),'u1'); cv2.polylines(q,[np.round(P*16).astype('i4')],False,255,g,cv2.LINE_AA,4); np.maximum(m,q/255.*w,out=m)
    for i in range(0,len(A)-1,8): ek(A[i:i+9],4 if i<len(A)*.45 else 3,1.)
    for _ in range(dal):
        i=int(r.integers(len(A)//8,len(A)*3//4)); w=math.atan2(*(np.array(b)-a)[::-1])+r.choice((-1,1))*r.uniform(.35,.85); l=L*r.uniform(.12,.30); B=cizgi(A[i],A[i]+l*np.array((math.cos(w),math.sin(w))),5,pay)
        for q in range(0,len(B)-1,4): ek(B[q:q+5],2,.55*(1-q/len(B)))
    return (np.minimum(1,gb(m,.8)*1.25)+gb(m,7)*1.1+gb(m,34)*1.7)[:,:,None]
def salla(o,t,bolge,amp,seed):
    """leaves in the storm: only this rectangle (x0,y0,x1,y1) of the picture moves, softly up to its border, most at the top"""
    x0,y0,x1,y1=bolge; h,w=y1-y0,x1-x0; X,Y=np.meshgrid(np.arange(w,dtype='f4'),np.arange(h,dtype='f4')); m=mask(('salla',bolge),lambda: (yum((X+(1e4 if x0<=0 else 0))/40)*yum((w-1-X+(1e4 if x1>=CW else 0))/40)*yum(Y/50)*yum((h-1-Y)/90)).astype('f4'))
    n1=noise2(seed,120,900,2600,3); n2=noise2(seed+1,46,900,2600,2); s=int(t*210)%1300; q=int(t*420)%1300; f=.55+.45*math.sin(t*2.7+seed)
    dx=((n1[:h,s:s+w]-.42)*amp*2.6*f+(n2[:h,q:q+w]-.5)*amp*1.1)*m; dy=(n2[300:300+h,q:q+w]-.5)*amp*.8*m; o[y0:y1,x0:x1]=cv2.remap(o[y0:y1,x0:x1],X-dx.astype('f4'),Y-dy.astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
CITF=((0,898),(130,894),(240,890.5),(430,886),(640,892.5),(720,897))      # upper edge of the fence in the storm picture
def tas(o,k=.74):
    """what the lightning makes brighter than white bends softly towards white and keeps its hue (values above 1 would tip over in the colour curve of the film)"""
    m=o.max(2); i=m>k
    if i.any(): q=o[i]; v=m[i][:,None]; y=k+(1-k)*(1-np.exp(-(v-k)/(1-k))); q=q*(y/v); o[i]=q+(y-q)*np.clip((v-1.)*.55,0,.6)
    return o
def firtinada(gok='m_gok14f',vin='firtina',isik=((.10,1.),(1.52,.85)),**kw):
    S={}
    def ciz(t):
        if not S:
            S['g']=Gok(gok,geri=.10,yan=.15,kabar=18.); a=np.zeros((HH,CW,3),'f4'); a[EK:]=np.load('/opt/ad/sets/f14_s.npy'); A=kat('a')[1]; S['a'],S['A']=a*(1-A),A; y=np.arange(HH,dtype='f4')[:,None]; m=(ke(UY[5][XA:XB][None]-1.5-y)*(y>UY[5][XA:XB][None]-140))[:,:,None]; q=S['a'][:,XA:XB]; q[:]=q*(1-m)+(1-A[:,XA:XB])*np.array((.105,.115,.135),'f4')*m; b=pol([BINA_],.6); S['on']=np.maximum(b*(1-A[:,:,0]),ke(y-np.interp(_x,[p[0]*K for p in CITF],[p[1]*K+D for p in CITF]).astype('f4')[None]))[:,:,None]
            S['s']=[simsek(31,(300,-10),(95,1290)),simsek(43,(1010,60),(1105,1240))]
            Y=np.arange(HH,dtype='f4')[:,None]; S['x'],S['y']=np.meshgrid(np.arange(CW,dtype='f4'),np.arange(1985,HH,dtype='f4')); S['yol']=yum((S['y']-1985)/60)
        L=lightning(t,isik); g=S['g'](t); g=g*(1+1.1*L)+L*np.array((.07,.09,.13),'f4')
        for (t0,w),q in zip(isik,S['s']):
            if 0<=t-t0<.5: g=g+q*min(1.,1.25*lightning(t,((t0,w),)))*np.array((.86,.93,1.10),'f4')
        o=S['a'].copy(); salla(o,t,(0,1590,215,1905),13,61); salla(o,t,(1000,1560,CW,1905),14,67)
        o=o*(1+.95*L)+(1-S['A'])*L*np.array((.030,.036,.05),'f4')+g*S['A']
        d=S['yol']; f=o[1985:].copy(); o[1985:]=cv2.remap(f,(S['x']+d*(2.6*np.sin(S['y']*.16+t*7.)+1.8*np.sin(S['y']*.07-t*4.3+S['x']*.02))).astype('f4'),(S['y']-1985+d*1.6*np.sin(S['x']*.05+t*5.1)).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        v=vinc(vin,t)
        if v is not None: k=1-S['on']; q=v[0].mean(2,keepdims=True); o=o*(1-v[1]*k)+(v[0]*.62+q*.30)*np.array((.70,.80,.98),'f4')*k*(1+.9*L)
        return tas(o) if L>.02 else o
    return kameram(ciz,**kw)
# ---------- 13.75-17.5: the frame becomes a house, storey by storey ; at the end the fence goes and the garden comes
GOK['f']=GOK['g']=[GOK['a'][0],[(497,398),(577,398),(577,495),(497,452)],[(524,500),(579,500),(579,607),(524,582)]]
def bit14(t,adim=.4167): return [float(np.clip((t-(k*adim-.30))/.30,0,1)) for k in range(1,6)],float(np.clip((t-2.12)/.60,0,1))
def bitiyor(gok='m_gok14b',t0=0.,**kw):
    S={}
    def ciz(t):
        if not S: S['g']=Gok(gok,geri=.02,yan=.035,kabar=4.,t0=t0); S['k']={k:Kat(k) for k in range(1,6)}; S['b']=pol([BINA_],1.)[:,:,None]; S['x'],S['y']=np.meshgrid(np.arange(CW,dtype='f4'),np.arange(HH,dtype='f4'))
        kt,ba=bit14(t); g=S['g'](t); L=bulut_golge(t*.6+.5,guc=.22)[:,:,None]; L=L+(1-L)*yum((t-2.)/.8); Fa,Aa=kat('a'); Fg,Ag=kat('g'); o=Fa*L+g*Aa; alt=UY[0][XA:XB]
        for k,u in enumerate(kt,1):
            if u<=0: break
            q=S['k'][k]; b=q.b; m,dy=q.doseme(u,UY[k][XA:XB]-(3 if k==5 else 0),alt); alt=UY[k][XA:XB]; m=m[:,:,None]
            if np.abs(dy).max()>.05: Y=(q.Y-dy[None]).astype('f4'); f=cv2.remap(Fg,q.X,Y,cv2.INTER_LINEAR); a=cv2.remap(Ag,q.X,Y,cv2.INTER_LINEAR)[:,:,None]
            else: f,a=Fg[b],Ag[b]
            o[b]=o[b]*(1-m)+(f*L[b]+g[b]*a)*m
        if kt[4]>0:      # the steel bars on the roof are cut off with the last storey
            y0=int(UY[5][XA:XB].min())-135; y1=int(UY[5][XA:XB].max()); m=(ke(UY[5][XA:XB][None]-2.-np.arange(y0,y1,dtype='f4')[:,None])*yum(kt[4]*2.2-S['k'][5].sira[None]*1.2))[:,:,None]; o[y0:y1,XA:XB]=o[y0:y1,XA:XB]*(1-m)+g[y0:y1,XA:XB]*m
        if ba>0:
            Ff,Af=kat('f'); w=yum((ba*1.5-S['x']/CW)/.5); f=Ff if ba>=1 else cv2.remap(Ff,S['x'],S['y']-44*(1-w),cv2.INTER_LINEAR); w=w[:,:,None]; a=np.clip(Af+(g.sum(2,keepdims=True)*0),0,1); y0=int(420*K+D); w=w*np.clip((S['y']-y0)/120,0,1)[:,:,None] if ba<1 else w; o=o*(1-w)+(f*L+g*a)*w
        c=(t-2.05)/.75      # one beam of light runs over the new house
        if 0<c<1: z=(S['x']+.45*(S['y']-1200)-(-250+1900*c))/110; o=o+(np.exp(-z*z)*.30*math.sin(math.pi*c))[:,:,None]*S['b']*(.25+o)*np.array((1.,.95,.84),'f4')
        return o
    return kameram(ciz,**kw)
