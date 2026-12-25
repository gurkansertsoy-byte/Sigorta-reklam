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
        s.c=cfg; s.bos=lin(rd(cfg['bos'])); s.dolu=lin(rd(cfg['dolu'])); F=cv2.imread('/opt/ad/girdi/tutanak.webp')[:,:,::-1].astype('f4')/255; s.fh,s.fw=F.shape[:2]
        s.form=lin(F)*np.array((.965,.96,.945),'f4')+.012; s.HF=cv2.getPerspectiveTransform(np.array([(0,0),(s.fw,0),(s.fw,s.fh),(0,s.fh)],'f4'),np.array(cfg['kose'],'f4')).astype('f8')
        m=np.zeros((s.fh,s.fw),'f4'); r=0
        for txt,x,y,h in cfg.get('yazili',DOLU): P,_=yazi.timed(yazi.write(txt,x,y,h,seed=11+r),900.); m=yazi.ink(m,P,1e9,w=cfg.get('kalin',2),seed=r); r+=1
        s.m0=m; txt,x,y,h=cfg.get('canli',CANLI); S=yazi.write(txt,x,y,h,seed=5); s.P,s.T=yazi.timed(S,cfg.get('hiz',260.),lift=cfg.get('lift',.05),t0=cfg.get('t0',.35))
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
        if c.get('yumusak'): P=G(P,(0,0),c['yumusak'])
        o=o*(1+(np.clip(P,0,1.05)-1)*M[:,:,None])
        # hand, pen and shadow
        a,b=s.yer(t); D=lambda i: (a[i]+b[i]*cv2.remap(s.wf,X-a[0].astype('f4'),Y-a[1].astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)).astype('f4'); qx,qy=X-D(0),Y-D(1); bd=dict(borderMode=cv2.BORDER_REPLICATE); o*=cv2.remap(s.sh,qx.astype('f4'),qy.astype('f4'),cv2.INTER_LINEAR,**bd)[:,:,None]; e=cv2.remap(s.el,qx.astype('f4'),qy.astype('f4'),cv2.INTER_CUBIC,**bd); A=np.clip(e[:,:,3:],0,1); return o*(1-A)+np.clip(e[:,:,:3],0,1)
_s={}
def tutanak(fx=()):
    def fn(t,T):
        if 't' not in _s: _s['t']=Tutanak(json.load(open(I_+'tutanak.json')))
        o=gam(_s['t'].kare(t,T))
        for f in fx: o=f(o,t,T,None)
        return np.ascontiguousarray(np.clip(o,0,1).astype('f4'))
    return fn
def fold(fx=()):
    def fn(t,T): return np.zeros((H,W,3),'f4')+.2
    return fn
