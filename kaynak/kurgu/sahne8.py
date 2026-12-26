# film 8, step 4: the report the customer sent is really filled in. The form lies in perspective on the sheet of the photo, the ink appears exactly at the pen tip,
# hand, pen and their shadow are one layer that follows the writing: big movements carry the whole arm, small ones only the fingers and the pen.
import sys; sys.path.insert(0,'/opt/ad/comp')
import numpy as np,cv2,math,os,json
import yazi
W,H=1080,1920; I_='/opt/ad/img/'
lin=lambda x: np.power(np.clip(x,0,1),2.2)
gam=lambda x: np.power(np.clip(x,0,None),1/2.2)
def rd(f): return cv2.imread(f)[:,:,::-1].astype('f4')/255
def ss(a,b,x): x=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return x*x*(3-2*x)
G=cv2.GaussianBlur
XX,YY=np.meshgrid(np.arange(W,dtype='f4'),np.arange(H,dtype='f4'))
def salla(t,a=2.,seed=1): return a*(math.sin(t*1.31+seed)*.6+math.sin(t*2.17+seed*2.3)*.4),a*(math.sin(t*1.07+seed*1.7)*.6+math.sin(t*2.63+seed)*.4)
# ---------- made-up entries (nobody's data: the identity number breaks the check-digit rule, the plate letters do not exist in Turkey)
DOLU=[('14.11.2026',118,394,21),('14.20',372,394,21),('Ankara',772,366,20),('Çankaya',792,395,20),('Gül',1300,366,20),('Lale',1282,395,20),
      ('Örnek Sürücü',226,704,22),('00000000012',256,741,22),('B-000000',376,778,21),('Ankara',300,815,22)]
CANLI=('Lale Cad. No:12',182,852,23)
class Tutanak:
    def __init__(s,cfg):
        """cfg: sheet corners on the plate (tl,tr,br,bl), pen tip on the plate, window of the camera, names of the two photos, outline of hand and pen"""
        s.c=cfg; s.sol=np.load(cfg['sol']).astype('f4') if cfg.get('sol') else None; s.bos=lin(rd(cfg['bos'])); s.dolu=lin(rd(cfg['dolu'])); F=cv2.imread('/opt/ad/girdi/tutanak.webp')[:,:,::-1].astype('f4')/255; s.fh,s.fw=F.shape[:2]
        s.form=lin(F)*np.array((.965,.96,.945),'f4')+.012; s.HF=cv2.getPerspectiveTransform(np.array([(0,0),(s.fw,0),(s.fw,s.fh),(0,s.fh)],'f4'),np.array(cfg['kose'],'f4')).astype('f8')
        m=np.zeros((s.fh,s.fw),'f4'); r=0
        for txt,x,y,h in cfg.get('yazili',DOLU): P,_=yazi.timed(yazi.write(txt,x,y,h,seed=11+r),900.); m=yazi.ink(m,P,1e9,w=cfg.get('kalin',2),seed=r); r+=1
        s.m0=np.clip(G(m,(0,0),cfg.get('dagil',1.25))*1.12,0,1)      # what is already written has sunk into the paper: there, but not easy to read
        txt,x,y,h=cfg.get('canli',CANLI); S=yazi.write(txt,x,y,h,seed=5); s.P,s.T=yazi.timed(S,cfg.get('hiz',260.),lift=cfg.get('lift',.05),t0=cfg.get('t0',.35))
        # path of the pen tip on the plate, 240 values a second ; slow part = whole arm, quick part = fingers
        q=np.arange(-1.,8.,1/240); U=[yazi.tip(s.P,max(0,t)) for t in q]; to=lambda p: cv2.perspectiveTransform(np.array(p,'f8').reshape(-1,1,2),s.HF)[:,0]; p=to([u for u,_ in U]); s.up=G(np.array([l for _,l in U],'f4')[None],(0,0),6)[0]; k=cv2.getGaussianKernel(481,.30*240)[:,0]; pad=np.pad(p,((240,240),(0,0)),'edge'); s.slow=np.stack([np.convolve(pad[:,i],k,'valid') for i in(0,1)],1); s.q=q; s.p=p; s.fast=p-s.slow
        s._hand(cfg)
    def _hand(s,c):
        """hand and pen cut out of the photo, the shadow they throw as a separate darkness"""
        h,w=s.bos.shape[:2]; a=np.load(c['el']).astype('f4'); s.al=a; A=a[:,:,None]; F=np.where(A>.96,s.dolu,np.clip((s.dolu-(1-A)*s.bos)/np.maximum(A,.08),0,1)); s.el=np.dstack([F*A,a]).astype('f4')
        q=np.clip(s.dolu.mean(2)/np.maximum(s.bos.mean(2),.004),.05,1.12); k=(G(a,(0,0),2)<.02).astype('f4'); near=np.clip(G(cv2.dilate((a>.5).astype('f4'),np.ones((9,9),'u1')),(0,0),c.get('golge',70))*2.2,0,1); w_=G(k,(0,0),4)+1e-4; r=G(q*k,(0,0),4)/w_; big_=G(k,(0,0),24)+1e-4; r2=G(q*k,(0,0),24)/big_; f=np.clip(w_*3-.2,0,1); r=r*f+r2*(1-f); s.sh=(1+(np.minimum(r,1.02)-1)*near).astype('f4')
        x0,y0=c['uc']; d=np.hypot(np.arange(w)[None]-x0,np.arange(h)[:,None]-y0)/c.get('el_boy',420.); s.wf=(1-ss(.35,1.35,d)).astype('f4')      # 1 at pen and fingers, 0 from the wrist on
    def yer(s,t):
        i=lambda a: np.array([np.interp(t,s.q,a[:,0]),np.interp(t,s.q,a[:,1])]); u=float(np.interp(t,s.q,s.up)); uc=np.array(s.c['uc'],float); return i(s.slow)-uc,i(s.fast)+np.array(s.c.get('kalk',(2.,-9.)))*u
    def kare(s,t,T,k=None):
        c=s.c; u=min(1,t/T); z=c['z'][0]*(c['z'][1]/c['z'][0])**u; sx,sy=salla(t,2.2); cx=c['m'][0][0]+(c['m'][1][0]-c['m'][0][0])*u+sx; cy=c['m'][0][1]+(c['m'][1][1]-c['m'][0][1])*u+sy; X=(XX-W/2)/z+cx; Y=(YY-H/2)/z+cy; o=cv2.remap(s.bos,X,Y,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
        # the form: straight from its own pixels into the film picture
        V=np.array([[z,0,W/2-cx*z],[0,z,H/2-cy*z],[0,0,1]],'f8')@s.HF; g=yazi.ink(s.m0.copy(),s.P,t,w=c.get('kalin',2),seed=77) if t>s.P[0][1][0] else s.m0; col=np.array(c.get('murekkep',(.030,.055,.26)),'f4'); f=s.form*(1-g[:,:,None]*.93)+g[:,:,None]*.93*col; e=cv2.perspectiveTransform(np.array([[[s.fw*.4,s.fh*.4]],[[s.fw*.4+10,s.fh*.4]]],'f8'),V)[:,0]; sc=np.linalg.norm(e[1]-e[0])/10
        if sc<.85: r=G(f,(0,0),.42/sc)
        else: r=f
        P=cv2.warpPerspective(r,V,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT,borderValue=(1,1,1)); M=cv2.warpPerspective(np.ones((s.fh,s.fw),'f4'),V,(W,H),flags=cv2.INTER_LINEAR)
        if s.sol is not None: M=M*(1-np.clip(cv2.remap(s.sol,X,Y,cv2.INTER_LINEAR),0,1))      # the left hand lies on the sheet
        if c.get('yumusak'): P=G(P,(0,0),c['yumusak'])
        o=o*(1+(np.clip(P,0,1.05)-1)*M[:,:,None])
        a,b=s.yer(t); ux,uy=(np.array(c['uc'],float)+a+b-np.array([cx,cy]))*z+np.array([W/2,H/2]); d=ss(330,980,np.hypot(XX-ux,(YY-uy)*.92))[:,:,None]*c.get('derin',1.)
        if d.max()>0: g1=G(o,(0,0),1.15); g2=G(o,(0,0),2.3); o=np.where(d<.5,o+(g1-o)*np.minimum(d*2,1),g1+(g2-g1)*np.clip(d*2-1,0,1))
        # hand, pen and shadow ; where the photo of the hand ends at the right the sleeve goes on with its own slope
        D=lambda i: (a[i]+b[i]*cv2.remap(s.wf,X-a[0].astype('f4'),Y-a[1].astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)).astype('f4'); qx,qy=X-D(0),Y-D(1); qy=qy-.6*np.maximum(qx-(s.al.shape[1]-1),0); bd=dict(borderMode=cv2.BORDER_REPLICATE); o*=cv2.remap(s.sh,qx.astype('f4'),qy.astype('f4'),cv2.INTER_LINEAR,**bd)[:,:,None]; e=cv2.remap(s.el,qx.astype('f4'),qy.astype('f4'),cv2.INTER_CUBIC,**bd); A=np.clip(e[:,:,3:],0,1); return o*(1-A)+np.clip(e[:,:,:3],0,1)
_s={}
def tutanak(fx=()):
    def fn(t,T):
        if 't' not in _s: _s['t']=Tutanak(json.load(open('/opt/ad/comp/tutanak.json')))
        o=gam(_s['t'].kare(t,T))
        for f in fx: o=f(o,t,T,None)
        return np.ascontiguousarray(np.clip(o,0,1).astype('f4'))
    return fn
# ---------- step 3: the folding phone (3D, sahne/fold.py, real size) in two photographed hands ; the left hand opens the cover, the right thumb takes the pictures
import telefon as TL
PX=45.; DD=45.; HX,CYF=468.,1098.6; WIN=(96,640,768,928); UP=1.25      # film pixels per cm, distance, hinge and middle of the phone in the film picture, rendered window
T0,T1=.55,1.52; CEK=(2.65,3.45); FD='/opt/ad/out/fold/'                  # unfolding from..to ; moments of the two photos
def phi(t): u=min(1,max(0,(t-T0)/(T1-T0))); u=.35*u+.65*u*u*(3-2*u) if u<1 else 1.; return 180.*(1-u)
def iz(X,Y,Z): f=PX*DD; tx=(HX-540)/PX; ty=(CYF-960)/PX; return 540+f*(X+tx)/(DD-Z),960+f*(-Y+ty)/(DD-Z)      # phone (cm) -> film picture
NF=int(round((T1+.02)*60)); N0=int(T0*60)      # pictures 0..N0-1: still closed (one picture is enough) ; from NF on: open, the screen is put in as a flat picture
def gorus(t,big=False):
    """what the camera of the phone sees: sharp crash, moves a little with the hand"""
    if 'g' not in _s: a=rd(I_+('y8_arka_11_x2.png' if os.path.exists(I_+'y8_arka_11_x2.png') else 'y8_arka_11.png')); _s['g']=a
    a=_s['g']; h,w=a.shape[:2]; q=GOR[2]*w; sx,sy=salla(t*1.15,.0035*w,5); s_=q/TL.IW; X,Y=np.meshgrid(np.arange(TL.IW,dtype='f4'),np.arange(TL.IH,dtype='f4')); X=(X-TL.IW/2)*s_+GOR[0]*w+sx; Y=(Y-TL.IH/2)*s_+GOR[1]*h+sy
    if s_>1.2: a=_s.setdefault('gb',G(a,(0,0),.42*s_))
    return np.clip(cv2.remap(a,X,Y,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101),0,1)
GOR=[.53,.585,.94]      # middle (x,y) and width of the seen part, as fractions of the photo
def ekran(t):
    pr=max([math.exp(-((t-c)/.050)**2) for c in CEK]); f=float(ss(1.75,1.95,t)*(1-ss(2.45,2.6,t))); th=None
    for c in CEK:
        if t>c+.06: th=cv2.resize(gorus(c)[150:900,50:800],(80,80),interpolation=cv2.INTER_AREA)
    return TL.inner(gorus(t),CEK,t,pr,(394,600,f) if f>.01 else None,th)
def hazirla():
    """cam.json and the screen pictures for sahne/fold.py: pictures 0..NF-1 = the unfolding, NF = open with the screen off, NF+1 = open with a white screen"""
    os.makedirs(FD+'tex',exist_ok=True); f=PX*DD*UP; P=[phi((i+.25)/60) for i in range(NF)]+[0.,0.]
    json.dump(dict(K=[f,(540-WIN[0])*UP,(960-WIN[1])*UP],R=[[1,0,0],[0,-1,0],[0,0,-1]],t=[(HX-540)/PX,(CYF-960)/PX,DD],phi=P,tex=FD+'tex/%s_%04d.png',glow=1.),open(FD+'cam.json','w')); w=lambda n,a: cv2.imwrite(n,(np.clip(a,0,1)[:,:,::-1]*255+.5).astype('u1'))
    for i in range(NF):
        t=(i+.25)/60; on=float(ss(95,60,-0+phi(t))) if phi(t)<95 else 0.
        if on>0: w(FD+f'tex/inner_{i:04d}.png',ekran(t)*on)
        if phi(t)>88: w(FD+f'tex/cover_{i:04d}.png',TL.cover(1.))
    w(FD+f'tex/inner_{NF:04d}.png',np.zeros((TL.IH,TL.IW,3))); w(FD+f'tex/inner_{NF+1:04d}.png',np.ones((TL.IH,TL.IW,3))); print('sahne',NF,'resim',int(WIN[2]*UP),int(WIN[3]*UP))
class Telefon:
    def __init__(s):
        a=rd(I_+'y8_arka_11.png'); h,w=a.shape[:2]; k=1.62; a=cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC); r=15; D=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,)*2).astype('f4'); D/=D.sum(); s.bg=cv2.filter2D(lin(a),-1,D,borderType=cv2.BORDER_REFLECT_101)      # round blur of a lens
        e=rd(I_+('y8_eller_11_x2.png' if os.path.exists(I_+'y8_eller_11_x2.png') else 'y8_eller_11.png')); e=e if e.shape[1]==1440 else cv2.resize(e,(1440,2560),interpolation=cv2.INTER_CUBIC); E=lin(e); s.el={}
        for n in('sol','sag'):
            al=np.load(I_+f'y8_el_{n}_al.npy').astype('f4'); m=np.zeros(al.shape,'f4'); cv2.fillPoly(m,[np.array(PARMAK[n],'i4')*2],1.); m=G(m,(0,0),7); q=cv2.GaussianBlur((al>.97).astype('f4'),(0,0),3); F=np.where(al[:,:,None]>.97,E,G(E*(al>.97)[:,:,None],(0,0),3)/np.maximum(q,1e-3)[:,:,None]); 
            if n=='sol':      # what the phone hid in the photo gets a natural round edge ; the arm is continued a little beyond the edge of the photo
                q=np.zeros(al.shape,'f4'); cv2.fillPoly(q,[np.array(KENAR,'i4')*2],1.); al=al*(1-G(q,(0,0),2.2)); d=UZ*2; X,Y=np.meshgrid(np.arange(-d,al.shape[1],dtype='f4'),np.arange(al.shape[0],dtype='f4')); Y=np.where(X<0,Y+2.52*X,Y).astype('f4'); X=np.abs(X); g=lambda a: cv2.remap(a,X,Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0); F,al,m=g(F.astype('f4')),g(al),g(m)
            s.el[n]=(np.dstack([F*al[:,:,None],al]).astype('f4'),m)
        s.off=s.yuk(NF); s.on=s.yuk(NF+1); s.tr=np.clip(s.on[:,:,:3]-s.off[:,:,:3],0,None)
        x0,y0=iz(-6.8,7.545,0); x1,y1=iz(6.8,-7.545,0); c=lambda x,y: ((x-WIN[0])*UP,(y-WIN[1])*UP); s.SH=cv2.getPerspectiveTransform(np.array([(0,0),(TL.IW,0),(TL.IW,TL.IH),(0,TL.IH)],'f4'),np.array([c(x0,y0),c(x1,y0),c(x1,y1),c(x0,y1)],'f4'))
    def yuk(s,i):
        a=cv2.imread(FD+f'{i:04d}.png',cv2.IMREAD_UNCHANGED); a=a[:,:,[2,1,0,3]].astype('f4')/(65535 if a.dtype==np.uint16 else 255); al=a[:,:,3:]; return np.dstack([lin(a[:,:,:3])*al,al]).astype('f4')
    def tel(s,t):
        """phone, premultiplied, linear light, in the rendered window"""
        i=int(round(t*60))
        if i<NF: return s.yuk(i if i>=N0 else 0)
        o=s.off.copy(); u=cv2.warpPerspective(lin(ekran(t)).astype('f4'),s.SH,(o.shape[1],o.shape[0]),flags=cv2.INTER_AREA if 0 else cv2.INTER_LINEAR); o[:,:,:3]+=u*s.tr; return o
    def el_(s,n,A,thumb=0.):
        """hand layer (whole hand, thumb) placed in the film picture; A: photo pixel (x2) -> film ; thumb: how far the thumb is bent to the button"""
        L,m=s.el[n]; Ai=cv2.invertAffineTransform(np.array(A,'f8')); X=(Ai[0,0]*XX+Ai[0,1]*YY+Ai[0,2]).astype('f4'); Y=(Ai[1,0]*XX+Ai[1,1]*YY+Ai[1,2]).astype('f4')
        if thumb:
            bx,by=[v*2 for v in KOK]; 
            for _ in range(2):
                dx,dy=X-bx,Y-by; w=ss(-10,150,-dy)*np.exp(-(np.maximum(0,dx-120)/160)**2)*(1-ss(330,430,-dy)); a=math.radians(BUK)*thumb*w; c,q=np.cos(a),np.sin(a); break
            X,Y=(bx+c*dx-q*dy).astype('f4'),(by+q*dx+c*dy).astype('f4')
        bd=dict(borderMode=cv2.BORDER_CONSTANT,borderValue=0); return cv2.remap(L,X,Y,cv2.INTER_CUBIC,**bd),cv2.remap(m,X,Y,cv2.INTER_LINEAR,**bd)
    def sol(s,t):
        """left hand: comes in, takes the cover when it stands up, leads it down to the side"""
        ph=phi(t); a=math.radians(ph); e=lambda p: iz(-HW*math.cos(math.radians(p)),-.8,HW*math.sin(math.radians(p))); x,_=e(min(ph,96.)); sc=1+.17*math.sin(math.radians(min(ph,96.))); ta=T0+(T1-T0)*.50; u=float(ss(T0-.18,ta,t)); off=(1-u)
        x=x+(-760)*off; y=230*off; return x,y,sc
    def kare(s,t,T):
        u=t/T; kk=1.0+.035*u; sx,sy=salla(t,3.0,3); bx,by=salla(t*.8+2,2.0,9); gir=1-float(ss(-.10,.46,t)); dy=330*gir**1.3
        # background, a little parallax against the hands
        z=1.0+.02*u; h,w=s.bg.shape[:2]; o=cv2.warpAffine(s.bg,np.array([[1/z,0,w*.5+ARK[0]-W/2/z-bx],[0,1/z,h*.5+ARK[1]-H/2/z-by]],'f4'),(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT_101)
        M=np.array([[kk,0,540*(1-kk)+sx],[0,kk,1098*(1-kk)+sy+dy]]); C=lambda A: np.array([[kk*A[0][0],0,kk*A[0][2]+M[0,2]],[0,kk*A[1][1],kk*A[1][2]+M[1,2]]]); over=lambda o,L,m=1.: o*(1-np.clip(L[:,:,3:]*m,0,1))+np.clip(L[:,:,:3],0,None)*m
        th=max([float(ss(c-.42,c-.06,t)*(1-ss(c+.10,c+.50,t))) for c in CEK]+[float(ss(CEK[0]-.42,CEK[0]-.06,t)*(1-ss(CEK[1]+.10,CEK[1]+.5,t)))*.62]); sag=s.el_('sag',C([[.75,0,HX+HW*PX-SAG*1.5],[0,.75,0]]),th); sol=[]
        if t>T0-.2:
            n=5 if t<T1 else 1
            for i in range(n): x,y,sc=s.sol(t+(i/n)*.5/60); q=.75*sc; sol.append(s.el_('sol',C([[q,0,x-(SOL+UZ)*2*q],[0,q,y+1200*(1-sc)]])))
            sol=[sum(a[j] for a in sol)/len(sol) for j in(0,1)]
        P=s.tel(t); A=np.array([[kk/UP,0,kk*WIN[0]+M[0,2]],[0,kk/UP,kk*WIN[1]+M[1,2]]],'f4'); P=cv2.warpAffine(P,A,(W,H),flags=cv2.INTER_AREA if 0 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT,borderValue=0); P=np.clip(P,0,None)
        o=over(o,sag[0])
        if len(sol): o=over(o,sol[0])
        # hands darken the edges they touch
        d=G(sag[0][:,:,3]*sag[1],(0,0),9)+(G(sol[0][:,:,3]*sol[1],(0,0),9) if len(sol) else 0); P=P.copy(); P[:,:,:3]*=(1-.34*np.clip(d,0,1))[:,:,None]; o=over(o,P); o=over(o,sag[0],sag[1][:,:,None])
        if len(sol): o=over(o,sol[0],sol[1][:,:,None])
        return o
HW=7.16; UZ=90; KENAR=[(222,868),(227,905),(233,950),(240,990),(243,1020),(238,1052),(232,1076),(262,1060),(300,1010),(330,960),(330,860),(222,850)]; SOL,SAG=224.,529.      # where the edge of the phone lies in the photo (left, right hand)
PARMAK=dict(sol=[(150,640),(235,640),(235,745),(205,770),(192,792),(150,800),(110,790)],sag=[(500,630),(570,630),(640,720),(660,800),(612,800),(575,780),(545,752),(500,745)])
KOK=(604,812); BUK=27.; ARK=(0,-60)
def fold(fx=()):
    def fn(t,T):
        if 'f' not in _s: _s['f']=Telefon()
        o=gam(np.clip(_s['f'].kare(t,T),0,1))
        for f in fx: o=f(o,t,T,None)
        return np.ascontiguousarray(o.astype('f4'))
    return fn
if __name__=='__main__':
    if sys.argv[1]=='hazirla': hazirla()
    else:
        f=dict(fold=fold,tutanak=tutanak)[sys.argv[1]](); T=dict(fold=4.375,tutanak=3.75)[sys.argv[1]]; ts=[float(x) for x in sys.argv[2].split(',')]; k=float(sys.argv[3]) if len(sys.argv)>3 else .35; n=int(sys.argv[4]) if len(sys.argv)>4 else 6; import time; q=time.time(); R=[cv2.resize((f(t,T)*255+.5).astype('u1')[:,:,::-1],None,fx=k,fy=k,interpolation=cv2.INTER_AREA) for t in ts]; print('%.1fs per picture'%((time.time()-q)/len(ts))); cv2.imwrite('/opt/ad/out/w.jpg',np.vstack([np.hstack((R[i:i+n]+[np.zeros_like(R[0])]*n)[:n]) for i in range(0,len(R),n)]),[1,91])
