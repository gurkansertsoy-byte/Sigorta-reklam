# lightning over the real sky photograph. storm.shot(tl,h) -> display image; bolts are fractal, light is added in linear space before the film curve
import numpy as np,cv2,color,persp,math
W=1080; _c={}
def bolt(seed,p0,p1,w,h,ss=2,amp=.125,br=.62):
    rng=np.random.default_rng(seed); segs=[]
    def path(a,b,am,n):
        if n==0: return [a,b]
        m=(a+b)/2; d=b-a; L=math.hypot(*d); m=m+np.array((-d[1],d[0]))/max(L,1e-6)*rng.normal(0,am*L); return path(a,m,am*.98,n-1)[:-1]+path(m,b,am*.98,n-1)
    def go(a,b,wd,lev):
        p=path(np.array(a,'f8'),np.array(b,'f8'),amp if lev==0 else amp*1.25,7 if lev==0 else 6 if lev==1 else 5); n=len(p)
        for i,(q,r) in enumerate(zip(p,p[1:])): segs.append((q,r,wd*(1-.75*i/n if lev else 1.0),lev))
        if lev<3:
            for i in range(4,n-6):
                if rng.random()<(br/9 if lev==0 else br/7): 
                    q=p[i]; k=min(n-1,i+8); d=p[k]-p[max(0,i-8)]; an=math.atan2(d[1],d[0])+rng.choice((-1,1))*rng.uniform(.35,1.0); L=math.hypot(*(np.array(b)-np.array(a)))*rng.uniform(.10,.36)*(1-.4*i/n); go(q,q+L*np.array((math.cos(an),math.sin(an))),wd*rng.uniform(.28,.5),lev+1)
    go(p0,p1,1.,0); L=np.zeros((h*ss,w*ss),'f4')
    for q,r,wd,lev in segs:
        t=max(1,int(round(wd*1.5*ss))); v=float(rng.uniform(.75,1.)) if lev==0 else max(.07,wd*.9); z=np.zeros(1)
        cv2.line(L,tuple(int(round(k*ss*8)) for k in q),tuple(int(round(k*ss*8)) for k in r),v,t,cv2.LINE_AA,3)
    return cv2.resize(L,(w,h),interpolation=cv2.INTER_AREA)
def plate(h):
    if h in _c: return _c[h]
    s=persp.persp(persp.hdr('cloudy_cliffside_road'),122,21.3,70,int(W*1.06),int(h*1.06)); s=np.clip(s,1e-4,None); s*=.16/np.median(s[:h//2]); H_,W_=s.shape[:2]
    lu=s.mean(2); base=cv2.GaussianBlur(lu,(0,0),70); det=lu/base; det2=np.clip(1+(det-1)*2.6,.25,3.2); s=s/lu[:,:,None]*(base*det2)[:,:,None]   # local contrast: heavier clouds
    s=s*np.array((.60,.78,1.18),'f4'); sky=np.clip((np.arange(H_)-0)/H_,0,1)[:,None].astype('f4')
    b1=bolt(7,(W_*.60,-20),(W_*.44,H_*.895),W_,H_); b2=bolt(23,(W_*.86,-20),(W_*.93,H_*.64),W_,H_,br=.5)
    g=lambda b:(cv2.GaussianBlur(b,(0,0),1.8)*3.0+cv2.GaussianBlur(b,(0,0),7)*3.2+cv2.GaussianBlur(b,(0,0),30)*6.+cv2.GaussianBlur(b,(0,0),120)*13.)
    _c[h]=(s,b1,g(b1),b2,g(b2)); return _c[h]
def pulse(t,ts):  # return strokes: hard on, quick decay, two re-strikes
    v=0.
    for t0,a in ts:
        d=t-t0
        if d>=0: v+=a*math.exp(-d/.075)
    return v
def shot(tl,h,S1=((.14,1.),(.25,.65),(.36,.9)),S2=((.70,.8),(.80,.5))):
    s,b1,g1,b2,g2=plate(h); H_,W_=s.shape[:2]; p1,p2=pulse(tl,S1),pulse(tl,S2); am=.085
    x=s*am; cl=s/.16
    for b,g,p,cx in((b1,g1,p1,.53),(b2,g2,p2,.85)):
        if p<.004: continue
        yy,xx=np.mgrid[0:H_,0:W_].astype('f4'); fall=np.exp(-(((xx/W_-cx)/.40)**2+((yy/H_-.30)/.62)**2)); x=x+cl*(fall*.62*p+.09*p)[:,:,None]*np.array((.80,.86,1.12),'f4')*.55; x=x+(b[:,:,None]*np.array((1.,1.,1.06),'f4')*26+g[:,:,None]*np.array((.42,.50,1.),'f4')*.55)*min(1.4,p)*min(1.,p*1.6)
    hz=int(H_*.897); r=x[max(0,2*hz-H_):hz][::-1]; n=min(len(r),H_-hz); sea=np.clip(1-xx[hz:hz+n]/W_*1.9+.42,0,1)[:,:,None] if p1+p2>.004 else 0; x[hz:hz+n]+=cv2.GaussianBlur(np.clip(r[:n],0,9).astype('f4'),(0,0),sigmaX=5,sigmaY=22)*.42*sea
    z=1+.018*tl; M=np.array([[z,0,-(W_*z-W)/2],[0,z,-(H_*z-h)*.6]],'f4'); x=cv2.warpAffine(x,M,(W,h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); return np.clip(color.agx(np.ascontiguousarray(np.clip(x,0,None).astype('f4')),.45),0,1).astype('f4')
if __name__=='__main__':
    T=[shot(t,760) for t in(.0,.11,.30,.45,.68,.9)]; o=np.vstack([np.hstack(T[i:i+3]) for i in(0,3)]); cv2.imwrite('/opt/ad/out/storm.jpg',cv2.resize((o[:,:,::-1]*255).astype('u1'),(1944,912),interpolation=cv2.INTER_AREA),[1,92]); print('ok')
