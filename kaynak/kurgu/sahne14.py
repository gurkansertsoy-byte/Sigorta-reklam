# film 14: one ten-storey house in one view, from the foundation to the finished home. Everything stands still like on a tripod. The house, its states and the crane are drawn in 3D (sahne/bina.py, sahne/vinc.py) with the camera of the photo of the empty plot (kurgu/olcu14.py) ; the plot, the town behind it, its stormy evening and its garden are photos (gorsel/tabak14.py).
import sys,os; sys.path.insert(0,'/opt/ad/comp')
from foto import *
import olcu14 as O
from olcu14 import N,Z,CY,F
EK=160; HH=CH+EK; CX_=O.CX      # 160 more rows of sky above the plates: the camera rises together with the building
Y0,Y1=690,1985      # rows of the plate in which the house stands
def yum(u): u=np.clip(u,0,1); return u*u*(3-2*u)
ke=lambda d: np.clip(d+.5,0,1)
_L={}
def kat(n):
    """photo of the plot: picture without its sky (premultiplied) and share of sky ; d: day, f: storm, b: garden"""
    if n not in _L: z=np.load(f'/opt/ad/sets/f14_{n}_m.npz'); _L[n]=(z['F'].astype('f4'),z['A'].astype('f4'))
    return _L[n]
def kare(c): a,b,d=c[...,0],c[...,1],c[...,2]; return np.stack([np.ones_like(a),a,b,d,a*a,b*b,d*d,a*b,a*d,b*d],-1)
def bina(ad):
    """state of the house (premultiplied colour, cover ; with its shadow on the ground)"""
    if ad not in _L:
        a=cv2.imread(f'/opt/ad/out/bina/{ad}.png',-1)[Y0:Y1].astype('f4')/65535.; al=np.clip(a[:,:,3:],0,1); c=np.clip(a[:,:,2::-1],0,1); q=c.mean(2,keepdims=True); h=ad.split('_')[1]
        if ad=='f_gun':      # the light of the garden photo, then colour by colour the walls and the glass of its lower floors
            p,z,d=np.load('/opt/ad/sets/f14_b_renk.npy'); y=c@np.array((.30,.55,.15),'f4'); w=np.clip(al*3-2,0,1); c=c*(1-w)+w*np.clip((q+(c-q)*.94)*(np.interp(y,p,z).astype('f4')/np.maximum(y,1e-3))[:,:,None]*d[:3],0,1); r='/opt/ad/sets/f14_b_renk2.npy'
            if os.path.exists(r): c=c*(1-w)+w*np.clip(kare(c)@np.load(r),0,1).astype('f4')
        else: c=np.clip((q+(c-q)*DOY[h])*TON[h],0,1)
        g=RNG_('grn',al.shape[:2]); _L[ad]=((c+g[:,:,None]*.010*al)*al,al)
    return _L[ad]
DOY=dict(gun=.92,firtina=.80); TON=dict(gun=np.array((1.01,1.,.985),'f4'),firtina=np.array((1.15,1.23,1.33),'f4'))
def RNG_(ad,s): return mask((ad,s),lambda: gb(np.random.default_rng(14).normal(0,1,s).astype('f4'),.8))
def sira(ad):
    """when does which part of this state appear: (order within the storey 0..1, storey, kind, belongs to the house?)"""
    k=ad+'_h'
    if k not in _L:
        import exr; a=exr.read4(f'/opt/ad/out/bina/{k}.exr')[Y0:Y1].astype('f4'); al=np.clip(a[:,:,3],0,1); v=al>.35; d=np.maximum(al,1e-3); Q=[np.where(v,a[:,:,c]/d,0.).astype('f4') for c in range(3)]
        u=v.astype('f4'); b=lambda z: cv2.blur(z,(9,9)); w=b(u); bos=(~v)&(w>1e-4)      # thin rails and edges cover less than a pixel: they come together with what lies beside them
        _L[k]=[np.where(bos,b(q*u)/np.maximum(w,1e-4),q).astype('f4') for q in Q]+[v|bos]
        _L[k][0]=np.clip(_L[k][0],0,1)
    return _L[k]
# ---------- the sky: clouds that race past, laid behind everything
class Gok:
    """a photo of nothing but clouds, taken as a flat layer of cloud high above the street: the layer moves (geri: towards the viewer, yan: to the side ; parts of the height of the horizon a second), so what is overhead rushes past and what stands above the roofs hardly moves, like in a time-lapse film. kabar: how much the clouds swell and curl while they move"""
    UF=CY      # row of the horizon
    def __init__(s,n,geri=.17,yan=.21,kabar=14.,t0=0.,h=1768,pay=1.34,yedek=None):
        f=next((q for q in (f'/opt/ad/sets/{n}.npy',f'/opt/ad/img/{n}_11.png',f'/opt/ad/img/{yedek}_11.png') if os.path.exists(q)),None); a=np.load(f).astype('f4') if f and f.endswith('.npy') else cv2.imread(f)[:,:,::-1].astype('f4')/255 if f else np.full((64,64,3),(.45,.62,.85),'f4')
        s.a=np.ascontiguousarray(a.astype('f4')); s.geri,s.yan,s.kabar,s.t0,s.h=geri,yan,kabar,t0,h; s.k=a.shape[1]/(CW*pay); s.ky=min(s.k,a.shape[0]/(h*1.03)); s.y0=(a.shape[0]/s.ky-h)*.35; s.X,s.Y=np.meshgrid(np.arange(0,CW+4,4,dtype='f4'),np.arange(0,h+4,4,dtype='f4')); s.q=None if n.endswith('b') else 1
    def __call__(s,t):
        t=t+s.t0; d=(s.UF-s.Y)/s.UF; v=1/d+s.geri*t; Y=s.UF*(1-1/v); X=CX_+(s.X-CX_)/(d*v)-s.yan*t*s.UF/v*.5      # where this piece of the layer was at t=0
        h,w=s.X.shape; z=t*.35; i=int(z); f=yum(z-i); N=lambda q: noise2(q,34,h,w,3)-.42; G=lambda k: N(71+2*k)*(1-f)+N(73+2*k)*f; b=s.kabar/v; X=X+(G(i)*2*b).astype('f4'); Y=Y+((N(171+2*i)*(1-f)+N(173+2*i)*f)*2*b).astype('f4')
        mx=(X-CX_)*s.k+s.a.shape[1]/2; my=(Y+s.y0)*s.ky; u=lambda q: cv2.resize(q.astype('f4'),(w*4,h*4),interpolation=cv2.INTER_LINEAR)[2:s.h+2,2:CW+2]
        q=cv2.remap(s.a,u(mx),u(my),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101); o=np.empty((HH,CW,3),'f4'); o[:s.h]=np.clip(q,0,1); o[s.h:]=o[s.h-1]; return o
def vinc(ad,t):
    """picture of the crane (premultiplied colour, cover): the mast with its foot and its shadow is one picture, what turns another for every moment"""
    def oku(f):
        a=cv2.imread(f,-1)
        if a is None: return None
        a=a.astype('f4')/65535.; al=np.clip(a[:,:,3:],0,1); c=np.clip(a[:,:,2::-1],0,1); q=c.mean(2,keepdims=True); c=(q+(c-q)*.84)*np.array((.95,.93,.98),'f4')+.012; return c*al,al      # paint that has seen a few years
    k='vinc_'+ad
    if k not in _L: _L[k]=oku(f'/opt/ad/out/vinc_{ad}/{ad}_sabit.png')
    h=oku(f'/opt/ad/out/vinc_{ad}/{ad}_{max(0,int(round(t*60))):04d}.png'); s=_L[k]
    if h is None or s is None: return h or s
    return s[0]*(1-h[1])+h[0],s[1]*(1-h[1])+h[1]
YER=1500      # the crane stands in front of the house, its jib reaches over it: above this row it is drawn behind the house, below it in front
def ust(o,g): return o if g is None else o*(1-g[1])+g[0]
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
# ---------- 0-2.5: ten storeys in two seconds, one on every eighth of the music
ADIM=5/24.
def adimlar(t):
    """(storeys that stand, how far the next one has come)"""
    k=int(min(N,max(0,math.floor(t/ADIM+1e-6)))); return k,0. if k>=N else float(np.clip((t-(k+1)*ADIM+.17)/.17,0,1))
def yukselen(gok='m_gok14',vin='gun',**kw):
    S={}
    def ev(t):
        k,u=adimlar(t); C,A=bina(f's{k}_gun')
        if u<=0: return C,A
        C2,A2=bina(f's{k+1}_gun'); r,g,b,v=sira(f's{k+1}_gun'); yeni=v&(np.abs(g*20-(k+1))<.4); tur=np.round(b*10)
        s=np.where(tur<=0.5,r*.50,.42+.52*r)      # first the columns from below, then the slab from the corner to both ends
        x=S.setdefault('x',np.linspace(0,1,CW,dtype='f4')[None]*np.ones((Y1-Y0,1),'f4')); m=np.where(yeni,yum((u*1.22-s)/.22),yum((u*1.4-x)/.4))[:,:,None].astype('f4'); return C*(1-m)+C2*m,A*(1-m)+A2*m
    def ciz(t):
        if not S: S['g']=Gok(gok)
        g=S['g'](t); v=vinc(vin,t); L=bulut_golge(t)[:,:,None]; Fb,Ab=kat('d'); o=ust(Fb*L+g*Ab,v); C,A=ev(t); q=o[Y0:Y1]; o[Y0:Y1]=q*(1-A)+C*L[Y0:Y1]; o[YER:]=ust(o[YER:],v and (v[0][YER:],v[1][YER:])); c=cit(); return o*(1-c)+Fb*L*c
    return kameram(ciz,**kw)
CITU=((0,787.),(360,792.),(720,796.))      # upper edge of the fence in the photo of the plot
def cit():
    """the fence and everything in front of it: always the photo"""
    def f(): x=np.arange(CW,dtype='f4'); y=np.interp(x/1.65,[p[0] for p in CITU],[p[1] for p in CITU])*1.65+CY-O.UFUK*1.65; return ke(np.arange(HH,dtype='f4')[:,None]-y[None])
    return mask('cit14',f)[:,:,None]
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
        # the rings of the photo would stand still under the moving ones (and break into a pattern): the water is calm there, all rings are drawn
        hl=np.zeros((h,w),'f4'); [cv2.ellipse(hl,(int(x*w),int(y*h)),(int(p*w),int(q_*h)),0,0,360,1.,-1,cv2.LINE_AA) for x,y,p,q_ in ((.549,.553,.125,.085),(.353,.848,.100,.082),(.712,.727,.040,.030))]; hl=gb(hl,9.)[:,:,None]*(su>.5)[:,:,None]; sakin=cv2.GaussianBlur(b,(0,0),sigmaX=26,sigmaY=10); sakin=sakin+(gb(np.random.default_rng(4).normal(0,1,(h,w)).astype('f4'),.8)*.010)[:,:,None]; cb=np.clip(gb(d,1.)*1.6,0,1)[:,:,None]; b=b*(1-hl)+sakin*hl; hc=hl*(1-cb); c=c*(1-hc)+sakin*hc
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
def tas(o,k=.74):
    """what the lightning makes brighter than white bends softly towards white and keeps its hue (values above 1 would tip over in the colour curve of the film)"""
    m=o.max(2); i=m>k
    if i.any(): q=o[i]; v=m[i][:,None]; y=k+(1-k)*(1-np.exp(-(v-k)/(1-k))); q=q*(y/v); o[i]=q+(y-q)*np.clip((v-1.)*.55,0,.6)
    return o
def cit_ust(x): return np.interp(np.asarray(x)/1.65,[p[0] for p in CITU],[p[1] for p in CITU])*1.65+CY-O.UFUK*1.65
def damla(o,t,guc=1.,n=70,oyma=.045):
    """raindrops that burst on the upper edge of the fence and on the wet earth in front of the house (upright sheet metal shows no rings)"""
    for k in range(int(t/oyma)-2,int(t/oyma)+1):
        r=np.random.default_rng(9000+k); u=(t/oyma-k)/3.; g=math.sin(math.pi*min(1,max(0,u+.12)))*guc
        x=r.uniform(4,CW-5,2*n); f=np.arange(2*n)<n; y=np.where(f,cit_ust(x)-r.uniform(0,5,2*n)*(.3+u),r.uniform(1905,1975,2*n)); b=r.uniform(.25,1.,2*n)*np.where(f,.42,.26)*g; m=np.zeros((130,CW),'f4')
        for q,(a,c,d) in enumerate(zip(x,y-1880,b)): w=(1.4+1.8*u)*(1.2 if f[q] else .8); [cv2.circle(m,(int((a+e*w)*8),int((c-(1.5+h*2.4*u))*8)),int((.75 if f[q] else .6)*8),float(d),-1,cv2.LINE_AA,3) for e,h in((-1,.4),(0,1.),(1,.5))]
        m=gb(m,.6)[:,:,None]; q=o[1880:2010]; o[1880:2010]=q+(1-q).clip(0)*m*np.array((.80,.90,1.),'f4')
def firtinada(gok='m_gok14f',vin='firtina',isik=((.10,1.),(1.52,.85)),**kw):
    S={}
    def ciz(t):
        if not S:
            S['g']=Gok(gok,geri=.10,yan=.15,kabar=18.); S['s']=[simsek(31,(300,-10),(70,1500)),simsek(43,(1010,60),(1150,1560))]; S['x'],S['y']=np.meshgrid(np.arange(CW,dtype='f4'),np.arange(Y1-100,HH,dtype='f4')); S['yer']=yum((S['y']-(Y1-90))/60)
        L=lightning(t,isik); g=S['g'](t); g=g*(1+L*np.array((.80,1.06,1.45),'f4'))+L*np.array((.05,.09,.15),'f4'); Fs,As=kat('f'); C,A=bina('s10_firtina')
        for (t0,w),q in zip(isik,S['s']):
            if 0<=t-t0<.5: g=g+q*min(1.,1.25*lightning(t,((t0,w),)))*np.array((.86,.93,1.10),'f4')
        o=Fs.copy(); salla(o,t,(0,1650,470,1800),7,61); salla(o,t,(940,1650,CW,1800),7,67); o=o*(1+.95*L)+(1-As)*L*np.array((.030,.036,.05),'f4')+g*As
        v=vinc(vin,t)
        if v is not None: q=v[0].mean(2,keepdims=True); v=((v[0]*.62+q*.30)*np.array((.70,.80,.98),'f4')*(1+.9*L),v[1]); o=ust(o,v)
        q=o[Y0:Y1]; o[Y0:Y1]=q*(1-A)+C*(1+1.05*L)+A*L*np.array((.030,.036,.05),'f4'); o[YER:]=ust(o[YER:],v and (v[0][YER:],v[1][YER:])); c=cit(); o=o*(1-c)+Fs*(1+.95*L)*c
        damla(o,t); return tas(o) if L>.02 else o
    return kameram(ciz,**kw)
# ---------- 18.75-22.5: the shell becomes a home, two storeys on every note ; at the end the fence goes and the garden comes
def bit14(t,adim=5/12.): return float(sum(yum((t-(k*adim-.30))/.30) for k in range(1,6))/5.),float(np.clip((t-2.10)/.65,0,1))
def bitiyor(gok='m_gok14b',t0=0.,**kw):
    S={}
    def ciz(t):
        if not S:
            S['g']=Gok(gok,geri=.02,yan=.035,kabar=4.,t0=t0); r,g,b,v=sira('f_gun'); y=np.arange(Y0,Y1,dtype='f4')[:,None]; h=np.clip((CY+118-y)/(CY+118-800.),0,1)*np.ones((1,CW),'f4')
            s=np.where(b>.75,g,((g*20-1)+r*.85)/N); S['s']=np.where(v,s,h).astype('f4'); S['v']=v; S['x'],S['y']=np.meshgrid(np.arange(CW,dtype='f4'),np.arange(HH,dtype='f4')); S['gl']=((~v)&(y>CY+4)).astype('f4')
        p,ba=bit14(t); g=S['g'](t); L=bulut_golge(t*.6+.5,guc=.22)[:,:,None]; L=L+(1-L)*yum((t-2.)/.8); Fb,Ab=kat('d'); o=Fb*L+g*Ab; C,A=bina('s10_gun'); C2,A2=bina('f_gun'); w=yum((ba*1.5-S['x']/CW)/.5)
        m=yum((p*1.04-S['s'])/.04); m=np.where(S['gl']>0,w[Y0:Y1],m)[:,:,None].astype('f4'); C=C*(1-m)+C2*m; A=A*(1-m)+A2*m; q=o[Y0:Y1]; o[Y0:Y1]=q*(1-A)+C*L[Y0:Y1]; c=cit(); o=o*(1-c)+Fb*L*c
        if ba>0: Fg,Ag,on=bahce(); w=w[:,:,None]; on=1-on[Y0:Y1]; q=(Fg*L+g*Ag); q[Y0:Y1]=q[Y0:Y1]*(1-A2*on)+C2*L[Y0:Y1]*on; o=o*(1-w)+q*w
        c=(t-2.05)/.75      # one beam of light runs over the new house
        if 0<c<1: z=(S['x']+.45*(S['y']-1300)-(-250+1900*c))/110; b=np.zeros((HH,CW,1),'f4'); b[Y0:Y1]=A2*S['v'][:,:,None]; o=o+(np.exp(-z*z)*.26*math.sin(math.pi*c))[:,:,None]*b*(.25+o)*np.array((1.,.95,.84),'f4')
        return o
    return kameram(ciz,**kw)
def bahce():
    """the garden photo: picture, share of sky, and where it stays in front of the drawn house (plants, path, ground floor)"""
    Fg,Ag=kat('b'); return Fg,Ag,mask('on14',lambda: np.load('/opt/ad/sets/f14_b_on.npy').astype('f4'))[:,:,None]
