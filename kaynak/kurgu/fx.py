import numpy as np,cv2,math,os
W,H=1080,1920
YY,XX=np.mgrid[0:H,0:W].astype('f4')
def ss(a,b,x):
    t=np.clip((x-a)/(b-a),0,1) if b!=a else np.float32(np.asarray(x)>=a); return t*t*(3-2*t)
def ease(t,p=3.0): t=min(1,max(0,t)); return 1-(1-t)**p
def easeio(t): t=min(1,max(0,t)); return t*t*(3-2*t)
def lerp(a,b,t): return a+(b-a)*t
def luma(i): return i[:,:,0]*.2126+i[:,:,1]*.7152+i[:,:,2]*.0722
def gb(i,s,ds=None):
    """fast large blur"""
    ds=ds or max(1,int(s/3)); 
    if ds<=1: return cv2.GaussianBlur(i,(0,0),s)
    h,w=i.shape[:2]; a=cv2.resize(i,(max(2,w//ds),max(2,h//ds)),interpolation=cv2.INTER_AREA); a=cv2.GaussianBlur(a,(0,0),s/ds); return cv2.resize(a,(w,h),interpolation=cv2.INTER_LINEAR)
def bloom(lin,amt=.06,thr=1.0,sizes=(6,22,70)):
    hi=np.maximum(lin-thr,0); hi=hi/(1+hi*.04); return lin+amt*sum(gb(hi,s)*w for s,w in zip(sizes,(1.0,.8,.7)))
def flare(lin,amt=.05,thr=4.0,sx=170,tint=(.55,.75,1.25)):
    hi=np.maximum(luma(lin)-thr,0); hi=np.minimum(hi,40); a=cv2.resize(hi,(W//4,H//4),interpolation=cv2.INTER_AREA); a=cv2.GaussianBlur(a,(0,0),sigmaX=sx/4,sigmaY=.9); a=a+.35*cv2.GaussianBlur(a,(0,0),sigmaX=sx/1.6,sigmaY=.7); a=cv2.resize(a,(W,H),interpolation=cv2.INTER_LINEAR); return lin+amt*a[:,:,None]*np.array(tint,'f4')
# ---------- noise fields
_c={}
def noise2(seed,cell,h=H,w=W,oct=3):
    k=(seed,cell,h,w,oct)
    if k not in _c:
        r=np.random.default_rng(seed); o=np.zeros((h,w),'f4'); a=1.
        for i in range(oct):
            c=max(2,cell/2**i); o+=a*cv2.resize(r.random((int(h/c)+3,int(w/c)+3)).astype('f4'),(w,h),interpolation=cv2.INTER_CUBIC); a*=.5
        _c[k]=(o-o.min())/(o.max()-o.min())
    return _c[k]
def fog(t,seed=1,cell=420,sp=(40,-6)):
    n=noise2(seed,cell,H,W*2,4); m=noise2(seed+7,cell*.6,H,W*2,3); a=int(t*sp[0])%W; b=int(t*sp[0]*1.7+300)%W; return n[:,a:a+W]*m[:,b:b+W]*1.6
# ---------- rain
def _rainlayer(seed,n,ln,wd,blur,tile=(H,W)):
    k=('r',seed,n,ln,wd,blur)
    if k not in _c:
        r=np.random.default_rng(seed); h,w=tile; S=2; a=np.zeros((h*S,w*S),'f4')
        for _ in range(n):
            x=r.uniform(0,w)*S; y=r.uniform(0,h)*S; L=ln*r.uniform(.6,1.3)*S; v=r.uniform(.35,1.); th=max(1,int(round(wd*S*r.uniform(.7,1.2))))
            for dy in(0,-h*S): cv2.line(a,(int(x),int(y+dy)),(int(x+L*.10),int(y+dy+L)),float(v),th,cv2.LINE_AA)
        a=cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA); 
        if blur: a=cv2.GaussianBlur(np.vstack([a[-60:],a,a[:60]]),(0,0),blur)[60:-60]
        _c[k]=a
    return _c[k]
RAIN=((11,620,34,.8,.5,2050,.55),(12,260,70,1.3,.9,2900,.75),(13,46,150,3.0,3.2,4300,.60))
def rain(t,amt=1.,layers=(0,1,2)):
    o=np.zeros((H,W),'f4')
    for i in layers:
        s,n,ln,wd,bl,v,a=RAIN[i]; L=_rainlayer(s,n,ln,wd,bl); dy=int(t*v)%H; dx=int(t*v*.10)%W; o+=a*np.roll(L,(dy,dx),(0,1)) if amt else 0
    return o*amt
def splashes(img,t,y0,y1,n=70,amt=.5,seed=5,fps=24):
    """drops hitting the road: new ones fps times a second, every ring grows without steps"""
    u=t*fps; f=int(math.floor(u)); base=img; img=np.zeros_like(base); S=8   # rings are light added on top, never darker than the road ; positions in 1/8 pixel
    for j in range(5):
        age=u-(f-j); fade=min(1,age/.6)*max(0,1-age/4.4)
        if fade<=0: continue
        r=np.random.default_rng(seed*100003+(f-j)+1000)
        for _ in range(n//4):
            y=y0+(y1-y0)*r.random()**.7; x=r.uniform(0,W); sc=.35+.9*(y-y0)/(y1-y0+1); v=amt*fade*r.uniform(.4,1); R=(3+age*5)*sc
            cv2.ellipse(img,(int(x*S),int(y*S)),(int((R*1.6+1)*S),int((R*.5+1)*S)),0,0,360,(v*.5,)*3,1,cv2.LINE_AA,3)
            for k in range(3):
                a=r.normal(0,5*sc); b=r.uniform(3,13)*sc
                if age<2: h=b*(age+1)*(1.35-.35*age); cv2.circle(img,(int((x+a*(1+.25*age))*S),int((y-h)*S)),max(S,int(1.3*sc*S)),(v,)*3,-1,cv2.LINE_AA,3)
    return base+img*np.clip(1.15-base,.25,1)
def embers(img,t,n=120,amt=1.,seed=9,col=(1.,.42,.10),box=(0,H),up=230):
    r=np.random.default_rng(seed); x=r.uniform(-60,W+60,n); y=r.uniform(0,1,n); s=r.uniform(.8,3.2,n); v=r.uniform(.5,1.4,n)*up; ph=r.uniform(0,6.28,n); h=box[1]-box[0]; L=np.zeros((H//2,W//2,3),'f4')
    for i in range(n):
        yy=box[1]-((y[i]*h+v[i]*t)%h); xx=x[i]+38*math.sin(t*1.7+ph[i])+22*math.sin(t*3.1+ph[i]*2); a=amt*(.5+.5*math.sin(t*9*v[i]/up+ph[i]))**.6*min(1,(yy-box[0])/160+.1); c=[a*q for q in col]; cv2.line(L,(int(xx/2),int(yy/2)),(int((xx-2)/2),int((yy+v[i]*.03)/2)),c,max(1,int(s[i]/1.6)),cv2.LINE_AA)
    L=cv2.resize(L,(W,H),interpolation=cv2.INTER_LINEAR); return img+L*1.6+gb(L,14)*3.0
def dust(img,t,n=90,amt=.25,seed=21,col=(1,.95,.85)):
    r=np.random.default_rng(seed); L=np.zeros((H//2,W//2,3),'f4')
    for i in range(n):
        d=r.random()**2; x=(r.uniform(0,W)+t*r.uniform(-26,26)*(1+d*2))%W; y=(r.uniform(0,H)+t*r.uniform(-22,8)*(1+d*2))%H; R=1+d*7; a=amt*r.uniform(.3,1)*(1-.75*d)*(.6+.4*math.sin(t*r.uniform(.6,2)+r.uniform(0,6))); cv2.circle(L,(int(x/2),int(y/2)),max(1,int(R/2)),[a*q for q in col],-1,cv2.LINE_AA)
    return img+cv2.resize(cv2.GaussianBlur(L,(0,0),1.1),(W,H),interpolation=cv2.INTER_LINEAR)
_vig=None
def vignette(img,a=.35):
    global _vig
    if _vig is None: _vig=((XX-W/2)/(W*.78))**2+((YY-H*.48)/(H*.66))**2
    return img*(1-a*np.clip(_vig,0,1.4)[:,:,None])
_gr=[]
def grain(img,f,a=.022):
    if not _gr:
        r=np.random.default_rng(77)
        for _ in range(6): g=r.normal(0,1,(H+64,W+64)).astype('f4'); g=.75*cv2.GaussianBlur(g,(0,0),.75)/.38+.25*cv2.GaussianBlur(g,(0,0),1.6)/.18; _gr.append(g)
    r=np.random.default_rng(f*7+1); g=_gr[f%6]; y,x=r.integers(0,64,2); g=g[y:y+H,x:x+W]; 
    if r.random()<.5: g=g[:,::-1]
    l=luma(img); m=(.35+.65*np.clip(1-abs(l-.38)*1.7,0,1))*a; return img+(g*m)[:,:,None]
def shake(t,amp,seed=0,fr=1.7):
    s=lambda k:math.sin(t*fr*2.1*k+seed*1.3+k)*.5+math.sin(t*fr*3.7*k+seed*2.1+k*2)*.3+math.sin(t*fr*6.3*k+seed+k*3)*.2; return amp*s(1.),amp*s(1.13),amp*.012*s(.8)
def xform(img,z=1.,dx=0.,dy=0.,rot=0.,c=(W/2,H/2),bm=cv2.BORDER_REFLECT_101):
    if abs(z-1)<1e-4 and abs(dx)+abs(dy)<.02 and abs(rot)<1e-3: return img
    M=cv2.getRotationMatrix2D(c,rot,z); M[0,2]+=dx; M[1,2]+=dy; return cv2.warpAffine(img,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=bm)
def dirblur(img,n,ang=90):
    n=int(n)
    if n<3: return img
    if ang==0: return cv2.blur(img,(n,1))
    if ang==90: return cv2.blur(img,(1,n))
def zoomblur(img,a,n=6):
    o=np.zeros_like(img)
    for i in range(n): o+=xform(img,1+a*i/(n-1))
    return o/n
def sat(img,s): l=luma(img)[:,:,None]; return l+(img-l)*s
def contrast(img,c,p=.42): return np.clip(p+(img-p)*c,0,None)
def srgb2lin(x): x=np.clip(x,0,1); return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4).astype('f4')
def lin2srgb(x): x=np.clip(x,0,1); return np.where(x<=.0031308,x*12.92,1.055*np.power(np.maximum(x,1e-8),1/2.4)-.055).astype('f4')
