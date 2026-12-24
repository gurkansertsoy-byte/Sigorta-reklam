# disaster strips, all from real light simulation: earthquake (rigid bodies), flood (path traced water), fire (gas simulation), storm (sky photograph + fractal lightning)
import sys; sys.path.insert(0,'/opt/ad/comp')
import numpy as np,cv2,math,color
import roomart,storm,fire2d
from parts import *
from parts import _ls
_q={}
def mm(n):
    if n not in _q: _q[n]=np.load(f'/opt/ad/conf/{n}.npy',mmap_mode='r')
    return _q[n]
def film(x): return np.clip(color.agx(np.ascontiguousarray(np.clip(x,0,None).astype('f4')),.45),0,1)
def crisp(o,k=.45): return np.clip(o+np.clip(o-cv2.GaussianBlur(o,(0,0),1.2),-.06,.06)*k,0,1)   # sharpen after the film curve, limited, so bright lamps get no dark ring
def _noise(seed,h,w): r=np.random.default_rng(seed); return cv2.GaussianBlur(r.standard_normal((h,w)).astype('f4'),(0,0),1)
_N=np.tile(cv2.resize(_noise(3,64,48),(1536,2048),interpolation=cv2.INTER_CUBIC),(1,1)); _N=(_N-_N.min())/(_N.max()-_N.min())
def flick(t):   # failing power: the lamp dips and recovers
    v=1.
    for t0,d,a in((.20,.07,.55),(.33,.05,.35),(.60,.06,.6),(1.05,.16,.7),(1.42,.08,.5),(1.9,.2,.65)):
        if t0<=t<t0+d: v=1-a
    return v*(1+.03*math.sin(t*90))
def deprem(tl,h):
    m=mm('quake_a'); H0,W0=m.shape[1:3]; i=min(int(tl*24+.5),m.shape[0]-1); x=np.asarray(m[i],'f4')*1.22*flick(tl); q=max(0,1-tl/2.4); im=0
    for k in np.linspace(0,.5,7):
        sx,sy,ro=shake((tl+k/24)*2.4,17*q+2,3,3.2); M=cv2.getRotationMatrix2D((W0/2,H0/2),ro*.6,1.0); M[0,2]+=np.clip(sx,-34,34)-(W0-W)/2; M[1,2]+=np.clip(sy*.62,-17,17)-(H0-h)/2; im=im+cv2.warpAffine(x,M.astype('f4'),(W,h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)/7
    o=crisp(film(im)); y0=int(tl*330)%1500; d=_N[2048-h-y0:2048-y0,40:40+W]*.6+_N[2048-h-int(tl*140)%1400:2048-int(tl*140)%1400,300:300+W]*.4; a=np.clip((d-.42)*2.2,0,1)*min(1,.15+tl*1.6)*.30; lit=luma(cv2.GaussianBlur(o,(0,0),50)); return o*(1-a[:,:,None]*.55)+(a*(lit*.9+.05))[:,:,None]*np.array((1.,.95,.87),'f4')
_sm={}
def _selclean(x,boost=1.):
    """the empty wall left of the lamp is grainy in the render: smooth it; mute the flat red book cover"""
    if not _sm:
        H0,W0=x.shape[:2]; m=np.zeros((H0,W0),'u1'); cv2.fillPoly(m,[np.array([(-40,-40),(327,-40),(327,42),(372,50),(372,215),(193,260),(100,284),(-40,286)])],255); m=cv2.erode(m,np.ones((5,5))).astype('f4')/255; r=np.zeros((H0,W0),'f4'); r[384:,300:470]=1; b=np.zeros((H0,W0),'f4'); b[296:330,258:356]=1
        _sm['w']=(m[:,:,None],cv2.GaussianBlur(m,(0,0),15)[:,:,None]+1e-4,(cv2.GaussianBlur(m,(0,0),2.5)*m*np.clip((366-np.arange(W0,dtype='f4'))/62,0,1)[None]**.8)[:,:,None]); _sm['r']=cv2.GaussianBlur(r,(0,0),9)[:,:,None]; _sm['b']=cv2.GaussianBlur(b,(0,0),3)
    m,d,k=_sm['w']; y=cv2.GaussianBlur(np.minimum(x,cv2.blur(x,(41,41))*2.5+.002)*m,(0,0),15)/d; x=x*(1-k)+y*k; q=_sm['r']; x=x*(1-q)+cv2.GaussianBlur(x,(0,0),2.6)*q
    c=np.clip((x[:,:,0]-2.2*np.maximum(x[:,:,1],x[:,:,2]))/(x[:,:,0]+1e-4)*4,0,1)*_sm['b']; c=cv2.GaussianBlur(c,(0,0),1.2)[:,:,None]; return x*(1-c)+(x[:,:,:1]*np.array((.17,.105,.08),'f4'))*c
def sel(tl,h):
    a,b=mm('sel_a'),mm('sel_b'); H0,W0=a.shape[1:3]; i=min(int(tl*24+6.5),a.shape[0]-1); f=.80+.20*flick(tl+.35); x=roomart.selwin(_selclean(np.asarray(a[i],'f4'))*1.75*f+_selclean(np.asarray(b[i],'f4'))*3.0,i); z=1.0+.02*tl; M=np.array([[z,0,-(W0*z-W)/2],[0,z,-(H0*z-h)*.72]],'f4'); y=cv2.warpAffine(x,M,(W,h),flags=cv2.INTER_LINEAR); return crisp(film(y))
def yangin(tl,h): return fire2d.shot(tl,h)
def firtina(tl,h):
    p=storm.shot(tl,h); r=rain(tl+3,1.)[1160:1160+h]; return p+(r*(.05+luma(p)*.42))[:,:,None]*np.array((.86,.95,1.08),'f4')
SHOTS=(deprem,sel,yangin,firtina)
def strips(dt=.625,flash=True,size=128,out=None):
    lab=[line_sprite(((l,WHT),),size,BC7,3,.7) for _,l in SN]
    def fn(t,T):
        o=np.zeros((H,W,3),'f4')+.010; cur=min(3,int(t/dt))
        for i,((y0,y1),(n,l)) in enumerate(zip(SY,SN)):
            tl=t-i*dt
            if tl<0: continue
            h=y1-y0-(6 if i<3 else 0); e=ease(tl/.26,3.6); e2=ease((tl+1/48)/.26,3.6); dx=(1-e)*(W*1.02)*(1 if i%2 else -1); p=SHOTS[i](tl,h).astype('f4')
            if tl<.12: p=p+(1-tl/.12)*.40*(.25+luma(p)[:,:,None])
            if abs(dx)>.5:
                v=int(abs(e2-e)*W*1.02); p=cv2.warpAffine(p,np.array([[1,0,dx],[0,1,0]],'f4'),(W,h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=(.010,.010,.010))
                if v>2: p=cv2.blur(p,(v|1,1),borderType=cv2.BORDER_REPLICATE)
            if cur>i and t<4*dt-.02: f=min(1,(t-(i+1)*dt)/.2); p=p*(1-f)+sat(p,.62)*.56*f
            elif cur==3 and i<3: f=min(1,max(0,(t-3*dt)/.2)); p=p*(1-f)+sat(p,.62)*.56*f
            o[y0:y0+h]=np.clip(p,0,1.6)
        o=np.ascontiguousarray(o)
        if t>2*dt: k=1. if cur==2 else .6; g=np.zeros((H,W,3),'f4'); g=embers(g,t,40,.8,box=(800,1160),up=260); o[800:1154]+=g[800:1154]*k
        for i,(y0,y1) in enumerate(SY):
            tl=t-i*dt-.05
            if tl<0: continue
            b=415 if i==0 else y0+130 if i==3 else y1-46; f=1. if cur==i else .8; e=ease(tl/.3,3.5); o[y0:y1]=_ls(o,y0,y1,b,min(1,tl/.2)); paste(o,lab[i],65-(1-e)*60,b,min(1,tl*8)*f)
        return o
    return fn
