# film 14, the excavator: arm and bucket are cut out of the photo and turn in their joints like the real machine -- steel stays steel, nothing melts.
# What comes into sight behind the arm is filled in from its surroundings ; earth trickles out of the bucket.  The driver moves in a clip of the picture model (f14_sofor)
from foto import *
KOL=[(335,1695),(340,1660),(358,1588),(382,1480),(398,1400),(422,1335),(468,1278),(512,1238),(534,1188),(548,1170),(635,1085),(650,1068),(678,1076),(696,1050),(690,1028),(708,1018),(724,1028),(714,1000),(742,978),(798,964),(838,910),(858,878),(878,882),(902,900),(920,884),(934,912),(968,916),(996,946),(1000,1022),(988,1076),(930,1126),(890,1134),(830,1152),(780,1166),(726,1198),(718,1224),(686,1234),(672,1231),(628,1274),(601,1303),(571,1333),(541,1361),(528,1378),(518,1393),(506,1414),(496,1431),(490,1450),(482,1460),(464,1560),(448,1690),(430,1760),(392,1760),(392,1720)]
KEPCE=[(724,1052),(716,1024),(712,1000),(742,976),(798,962),(838,908),(858,876),(878,880),(902,898),(920,882),(936,910),(970,914),(998,944),(1002,1022),(990,1078),(932,1128),(890,1138),(828,1156),(762,1152),(752,1142),(738,1106),(730,1076)]
BAG=[(652,1074),(676,1062),(688,1030),(706,1012),(726,1016),(738,1052),(752,1096),(748,1106),(730,1114),(716,1102),(710,1084),(700,1066),(680,1090),(662,1094)]      # the link between arm and bucket
KX0,KY0,KX1,KY1=270,780,CW,1800      # the part of the plate that is worked on
AYAK=(378.,1668.); PIM=(747.,1116.); DUDAK=[(858.,884.),(920.,892.),(966.,920.),(992.,952.),(996.,1010.)]      # foot of the arm, pin of the bucket, edge of the bucket over which the earth runs
_mk={}
def kes(P,poly,ic=17):
    c=(P[KY0:KY1,KX0:KX1,::-1]*255).astype('u1').copy(); m=np.zeros(c.shape[:2],'u1'); cv2.fillPoly(m,[np.round(np.array(poly,'f4')-(KX0,KY0)).astype('i4')],1); g=np.where(cv2.erode(m,np.ones((ic,ic),'u1'))>0,1,np.where(m>0,3,np.where(cv2.dilate(m,np.ones((7,7),'u1'))>0,2,0))).astype('u1')
    cv2.setRNGSeed(5); cv2.grabCut(c,g,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK); r=((g==1)|(g==3)).astype('u1'); n,l,st,_=cv2.connectedComponentsWithStats(r); r=(l==1+st[1:,4].argmax()).astype('u1'); return cv2.morphologyEx(r,cv2.MORPH_CLOSE,np.ones((3,3),'u1')).astype('f4')
def hazir():
    if _mk: return _mk
    P=np.array(sset('f14_makine')[:CH],'f4'); K=kes(P,KOL); dol=lambda L: cv2.fillPoly(np.zeros_like(K),[np.round((np.array(L,'f4')-(KX0,KY0))*8).astype('i4')],1.,cv2.LINE_AA,3); b=dol(KEPCE); l=dol(BAG)*(1-b); h,w=K.shape; c=P[KY0:KY1,KX0:KX1]
    # behind the left edge of the arm: the lines of the house go on in their direction, the leaves are mirrored
    B=c.copy(); d_=cv2.dilate(K,np.ones((9,9),'u1')); X_,Y_=np.meshgrid(np.arange(w,dtype='f4'),np.arange(h,dtype='f4')); xb=np.where(d_.any(1),d_.argmax(1),w).astype('f4'); xb=cv2.GaussianBlur(cv2.medianBlur(xb[:,None],5),(1,0),sigmaX=1,sigmaY=2.)[:,0]; x_=X_-xb[:,None]
    def cizgi(eg):      # the row where the line through (x,y) meets the edge of the arm
        yk_=Y_.copy()
        for _ in range(6): yk_=Y_+eg*(X_-np.interp(yk_,np.arange(h),xb).astype('f4'))
        xk=np.interp(yk_,np.arange(h),xb).astype('f4')-3.; return cv2.remap(cv2.GaussianBlur(c,(0,0),.8),xk,yk_.astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    ev=cizgi(.46); yap=cv2.remap(c,(2*(xb[:,None]-2.)-X_).astype('f4'),Y_+18*np.clip((1530-KY0-Y_)/50,0,1),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); g1=np.clip((Y_+KY0-1326)/16,0,1)[:,:,None]; dol_=ev*(1-g1)+yap*g1; dol_=dol_+(gb(np.random.default_rng(8).normal(0,1,(h,w)).astype('f4'),.8)*.010)[:,:,None]*(1-g1); m_=((x_>-1)&(x_<70)&(Y_+KY0>1165)&(Y_+KY0<1700)).astype('f4')[:,:,None]; B=B*(1-m_)+np.clip(dol_,0,1)*m_
    yk=cv2.dilate(K,np.ones((15,15),'u1')); gok=dol([(270,780),(CW,780),(CW,1010),(1010,1030),(880,1160),(700,1160),(640,1180),(470,1236),(430,1330),(300,1500),(270,1500)])*(1-yk); f,g_=c*0,gok*0      # sky: pulled together from larger and larger surroundings
    for s_ in (6,14,30,60,120): q=gb(gok,s_)[:,:,None]; v=gb(c*gok[:,:,None],s_)/np.maximum(q,1e-6); t_=np.clip(q*40,0,1)*(1-g_[:,:,None]); f+=v*t_; g_+=t_[:,:,0]
    f+=v*(1-g_[:,:,None]); sis=np.random.default_rng(3).normal(0,1,K.shape).astype('f4'); f=f+(gb(sis,.8)*.010)[:,:,None]; ust=gb(dol([(270,780),(CW,780),(CW,1060),(880,1130),(690,1150),(600,1180),(520,1190),(470,1230),(446,1290),(400,1420),(270,1420)]),2.)*np.clip(gb(yk,3.)*1.5,0,1); nok=((np.abs(gb(c,.8)-f).max(2)>.045)&(cv2.erode(dol([(270,780),(CW,780),(CW,985),(1010,1000),(880,1130),(700,1130),(640,1150),(470,1215),(300,1380),(270,1380)]),np.ones((9,9),'u1'))>.5)&(cv2.dilate(K,np.ones((141,141),'u1'))>0)).astype('u1'); nok=np.clip(gb(cv2.dilate(nok,np.ones((9,9),'u1')).astype('f4'),1.5)*1.5,0,1); ust=np.maximum(ust,nok); B=B*(1-ust[:,:,None])+f*ust[:,:,None]
    # soft edge ; the outermost pixel still holds light of the old background: its colour comes from further inside
    al=np.clip(gb(K,.8)*1.5-.35,0,1); ic=cv2.erode(K,np.ones((5,5),'u1')); w1=gb(ic,1.6)[:,:,None]; renk=gb(c*ic[:,:,None],1.6)/np.maximum(w1,1e-3); e=np.clip((1-ic)*np.clip(w1[:,:,0]*6,0,1),0,1)[:,:,None]*.75; F=c*(1-e)+renk*e
    y,x=np.mgrid[KY0:KY1,KX0:KX1].astype('f4'); s=np.clip((1652-y)/170,0,1); s=s*s*(3-2*s)      # the foot disappears in the machine: there the turn fades out
    z=al*0; yk=dil=cv2.dilate(K,np.ones((9,9),'u1')); hb=np.maximum(np.clip(gb(yk,2.)*1.6,0,1),nok)      # where the photo is replaced by the picture without an arm
    ek=np.clip((1700-y)/60,0,1); kc=cv2.erode(np.maximum(np.maximum(b,l),1-K),np.ones((7,7),'u1'))*cv2.dilate(np.maximum(b,l),np.ones((11,11),'u1'));      # under the bucket and the link the arm goes on for three pixels, but only where they touch it
    _mk.update(P=P,B=B,F=F,al=al,al1=al*(1-kc),b=np.minimum(b,1),l=l,lw=np.clip((x-650)/72,0,1)**.8,X=x,Y=y,s=s,hb=(hb*ek)[:,:,None],h=h,w=w); return _mk
def don(X,Y,m,a):
    """where the point that now lies at X,Y was before the turn by a (radian, clockwise) around m"""
    c,s=math.cos(a),math.sin(a); dx,dy=X-m[0],Y-m[1]; return m[0]+c*dx+s*dy,m[1]-s*dx+c*dy
def aci(t,T):
    """arm and bucket (degrees, clockwise) at second t of T: the arm comes down slowly, then the bucket tips"""
    u=np.clip((t+.35)/(T+.55),0,1); k=u*u*(3-2*u)*4.4; v=np.clip((t-.62)/1.9,0,1); q=v*v*(3-2*v)*13.; tit=.10*math.sin(t*41)*math.exp(-((t-1.3)/.9)**2); return k+tit*.35,q+tit*1.6
def kol(o,t,T):
    """draws the turned arm into the plate o"""
    d=hazir(); ka,kb=(math.radians(z) for z in aci(t,T)); X,Y=d['X'],d['Y']; o=o.copy(); r=o[KY0:KY1,KX0:KX1]; r[:]=r*(1-d['hb'])+d['B']*d['hb']
    g=lambda A,x,y: cv2.remap(A,(x-KX0).astype('f4'),(y-KY0).astype('f4'),cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT)
    s=d['s']; c,n=np.cos(ka*s),np.sin(ka*s); dx,dy=X-AYAK[0],Y-AYAK[1]; x1,y1=AYAK[0]+c*dx+n*dy,AYAK[1]-n*dx+c*dy      # back from the turned arm to the photo
    f=np.clip(g(d['F'],x1,y1),0,1); a=np.clip(g(d['al1'],x1,y1),0,1)[:,:,None]; r[:]=r*(1-a)+f*a
    kl=kb*g(d['lw'],x1,y1); c,n=np.cos(kl),np.sin(kl); dx,dy=x1-PIM[0],y1-PIM[1]; x3,y3=PIM[0]+c*dx+n*dy,PIM[1]-n*dx+c*dy; f=np.clip(g(d['F'],x3,y3),0,1); a=np.clip(g(d['al']*d['l'],x3,y3),0,1)[:,:,None]; r[:]=r*(1-a)+f*a      # the link
    x2,y2=don(x1,y1,PIM,kb); f=np.clip(g(d['F'],x2,y2),0,1); a=np.clip(g(d['al']*d['b'],x2,y2),0,1)[:,:,None]; r[:]=r*(1-a)+f*a
    toprak(o,t,T); return o
def yer(p,ka,kb):
    x,y=p; c,s=math.cos(kb),math.sin(kb); dx,dy=x-PIM[0],y-PIM[1]; x,y=PIM[0]+c*dx-s*dy,PIM[1]+s*dx+c*dy; c,s=math.cos(ka),math.sin(ka); dx,dy=x-AYAK[0],y-AYAK[1]; return AYAK[0]+c*dx-s*dy,AYAK[1]+s*dx+c*dy
# ---------- the earth: a curtain of fine crumbs, irregular clods in it, a little dust ; it comes in gushes and lands in front of the fence
def _zaman(r,n):
    """seconds after the beginning of the tipping at which crumbs leave the bucket: three gushes and a trickle"""
    g=np.concatenate([r.normal(.62,.16,int(n*.30)),r.normal(1.22,.20,int(n*.34)),r.normal(1.95,.17,int(n*.16))]); return np.concatenate([g,r.uniform(.25,3.4,n-len(g))])
def _yap():
    r=np.random.default_rng(14); n=9000; t0=_zaman(r,n); km=np.sin(t0*9.3+1.)*.22+r.normal(.50,.17,n); D=dict(t0=t0,u=np.clip(km,0,1),vx=r.normal(22,27,n),vy=r.normal(26,24,n),h=r.uniform(.62,1.35,n),r=np.exp(r.normal(-.12,.50,n)),yer=r.uniform(1922,1968,n))
    m=230; T=_zaman(r,m); K=dict(t0=T,u=np.clip(np.sin(T*9.3+1.)*.22+r.normal(.5,.16,m),0,1),vx=r.normal(20,18,m),vy=r.normal(18,16,m),b=np.clip(np.exp(r.normal(1.62,.42,m)),3.2,13.),d=r.uniform(-5,5,m),a=r.uniform(0,6.28,m),c=r.integers(0,14,m),yer=r.uniform(1925,1970,m)); S=[]
    for c in range(14):      # clods: lumpy outline, light from the left
        q=np.linspace(0,2*np.pi,48,endpoint=False); e=1+sum(r.normal(0,.13/f)*np.cos(f*q+r.uniform(0,6.28)) for f in (2,3,4,5,7)); y,x=np.mgrid[-32:32,-32:32].astype('f4')/22.; w=np.interp(np.arctan2(y,x)%(2*np.pi),q,e,period=2*np.pi); m_=np.clip((w-np.hypot(x,y))*9,0,1); no=gb(r.normal(0,1,(64,64)).astype('f4'),2.2); no/=no.std(); l=np.clip(.80-.34*x-.30*y+no*.16,.35,1.5); S.append((m_.astype('f4'),l.astype('f4')))
    return D,K,S
_tp=[]
RENK=np.array((.45,.285,.175),'f4')
def toprak(o,t,T,G=2350.):
    if not _tp: _tp.append(_yap())
    D,K,S=_tp[0]; bas=.62; k=t-bas-D['t0']; sec=np.where((k>=0)&(k<1.05))[0]; h0=870; H_=CH-h0; x0=790; W_=CW-x0; A=np.zeros((H_,W_),'f4'); L=np.zeros((H_,W_),'f4')
    def cik(u,z): ka,kb=(math.radians(q) for q in aci(z,T)); j=u*(len(DUDAK)-1); i=min(int(j),len(DUDAK)-2); f=j-i; return yer(tuple(DUDAK[i][c]*(1-f)+DUDAK[i+1][c]*f for c in(0,1)),ka,kb)
    for i in sec:
        q=k[i]; x,y=cik(D['u'][i],bas+D['t0'][i]); y+=D['vy'][i]*q+.5*G*q*q; x+=D['vx'][i]*q
        if y>D['yer'][i]: continue
        l=max(1.,(D['vy'][i]+G*q)/60*.26); p=lambda a,b: (int(round((a-x0)*8)),int(round((b-h0)*8))); v=min(1.,.60*D['r'][i]); cv2.line(A,p(x,y-l/2),p(x-D['vx'][i]/120,y+l/2),v,1 if D['r'][i]<1.7 else 2,cv2.LINE_AA,3); cv2.line(L,p(x,y-l/2),p(x-D['vx'][i]/120,y+l/2),float(D['h'][i]),2,cv2.LINE_AA,3)
    r=o[h0:CH,x0:CW]; tz=gb(A,30); tz=(np.clip(tz*1.5,0,.34)*np.clip((np.arange(h0,CH)-h0-30)/160.,0,1)[:,None])[:,:,None]; r[:]=r*(1-tz)+np.array((.66,.52,.40),'f4')*tz; a=np.clip(gb(A,.55)*1.15,0,1)[:,:,None]; r[:]=r*(1-a)+RENK*np.clip(L,.5,1.4)[:,:,None]*a
    k=t-bas-K['t0']
    for i in np.where((k>=0)&(k<1.05))[0]:
        q=k[i]; x,y=cik(K['u'][i],bas+K['t0'][i]); y+=K['vy'][i]*q+.5*G*q*q; x+=K['vx'][i]*q; b=K['b'][i]
        if y>K['yer'][i]: continue
        m,l=S[K['c'][i]]; z=b/44.; w=int(b*1.6)+3; hh=w+int((K['vy'][i]+G*q)/60*.26/2)+2; X=int(x); Y=int(y)
        if X-w<x0 or X+w+1>=CW or Y-hh<h0 or Y+hh+1>=CH: continue
        c,n=math.cos(K['a'][i]+K['d'][i]*q)/z,math.sin(K['a'][i]+K['d'][i]*q)/z; M=np.array([[c,n,32-c*(x-X+w)-n*(y-Y+hh)],[-n,c,32+n*(x-X+w)-c*(y-Y+hh)]],'f4'); f=cv2.INTER_AREA|cv2.WARP_INVERSE_MAP; mm=cv2.warpAffine(m,M,(2*w+1,2*hh+1),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP); ll=cv2.warpAffine(l*m,M,(2*w+1,2*hh+1),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP); u=max(1,int((K['vy'][i]+G*q)/60*.26))
        if u>1: mm=cv2.blur(mm,(1,u)); ll=cv2.blur(ll,(1,u))
        e=o[Y-hh:Y+hh+1,X-w:X+w+1]; e[:]=e*(1-mm[:,:,None])+RENK*ll[:,:,None]
def makine(k=(1.02,1.07),dx=(0,0),dy=(0,0),fx=(),hand=.5,seed=3):
    """the shot: photo, driver from the clip (as soon as it is there), turning arm, falling earth"""
    f0=canli('f14_makine',(),k=k,dx=dx,dy=dy,hand=hand,fx=fx,seed=seed)
    def fn(t,T):
        import foto; d=hazir(); a=d['P'].copy(); kabin(a,t); a=kol(a,t,T); u=t/T; kk=max(PAY,k[0])*(k[1]/k[0])**u; sx,sy,_=shake(t+seed*7.3,2.6*hand,seed,.42); z=kk*K0; h=a.shape[0]
        cx=yumusak(CX+dx[0]+(dx[1]-dx[0])*u+sx,W/2/z,CW); cy=yumusak(h/2+dy[0]+(dy[1]-dy[0])*u+sy,H/2/z,h); v=V(None,cx,cy,kk); o=np.clip(v.get(a),0,1)
        for g in fx: o=g(o,t,T,v)
        return np.ascontiguousarray(o.astype('f4'))
    return fn
CAM=[(486,1474),(560,1462),(690,1478),(712,1530),(738,1660),(742,1770),(560,1776),(498,1764),(472,1730),(471,1560),(478,1500)]      # glass of the cab, with the window behind the post: his arm is there
def kabin(a,t):
    if not os.path.exists('/opt/ad/clip/f14_sofor_60.npy'): return
    b=bolge('f14_sofor'); USED.add('b_f14_sofor'); c=a.copy(); b.put(c,min(b.n-1,int(round(t*60)))); m=mask(('cam14',),lambda: poly(CAM,3.))[:,:,None]; a[:]=a*(1-m)+c*m
