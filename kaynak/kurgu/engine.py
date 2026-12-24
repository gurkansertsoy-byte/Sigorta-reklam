import sys; sys.path[:0]=['/opt/ad/comp','/opt/ad/rife']
import numpy as np,cv2,math,os,subprocess,time
from multiprocessing import Pool
import fx,color
from fx import *
from type import *
cv2.setNumThreads(1)
FPS=24
_mm={}
def conf(n,p):
    k=f'{n}_{p}'
    if k not in _mm: _mm[k]=np.load(f'/opt/ad/conf/{k}.npy',mmap_mode='r')
    return _mm[k]
def sset(n):
    if n not in _mm: _mm[n]=np.load(f'/opt/ad/sets/{n}.npy').astype('f4')
    return _mm[n]
val=lambda v,t,T: v(t,T) if callable(v) else v
def camx(x,z,dx,dy,r):
    """move the plate; anything above its top edge becomes a soft reflection instead of stretched pixels"""
    o=xform(x,z,dx,dy,r,bm=cv2.BORDER_REFLECT_101); e=dy+H/2*(1-z)
    if e>2: h=int(e+170); m=np.clip((e+16-YY[:h])/100,0,1)[:,:,None]; m=m*m*(3-2*m); o[:h]=o[:h]*(1-m)+gb(o[:h],24)*m
    return o
def cg(name,gain=None,start=0,rate=1.,exp=0.,bl=.05,fl=0.,flthr=4.,lin=None,post=None,cam=None,look='AgX - Medium High Contrast',thr=1.,tint=None):
    """3D shot. gain: dict pass->value or f(t,T)"""
    gain=gain or {'a':1.}
    def fn(t,T):
        m=conf(name,next(iter(gain))); f=start+rate*t*FPS; f=min(max(0,f),m.shape[0]-1); i=int(f+.5); x=np.zeros((H,W,3),'f4')
        for p,g in gain.items():
            g=val(g,t,T)
            if g: x+=np.asarray(conf(name,p)[i],'f4')*np.array(g,'f4')
        if tint is not None: x*=np.array(val(tint,t,T),'f4')
        if cam: z,dx,dy,r=cam(t,T); x=camx(x,z,dx,dy,r)
        if lin: x=lin(x,t,T)
        if bl: x=bloom(x,val(bl,t,T),thr)
        if fl: x=flare(x,val(fl,t,T),flthr)
        o=color.agx(x,val(exp,t,T),look); return post(o,t,T) if post else o
    return fn
def rainlin(amt=.5,base=.02,layers=(0,1,2),fogamt=0.,fogcol=(.5,.6,.8)):
    """rain and mist lit by the picture itself (linear light)"""
    def f(x,t,T):
        L=gb(luma(np.minimum(x,6)),70); a=val(amt,t,T); r=rain(t+3.1,1.,layers); x=x+(r*(base+L*.55)*a)[:,:,None]*np.array((.92,1.,1.12),'f4')
        if fogamt: x=x+(fog(t)*(L*.5+.004)*fogamt)[:,:,None]*np.array(fogcol,'f4')
        return x
    return f
def chain(*fs):
    def f(x,t,T):
        for g in fs: x=g(x,t,T)
        return x
    return f
# ---------- photographic sets
def crop(can,cx,cy,z,depth=None,par=(0,0)):
    """window of 1080/z x 1920/z px centred on (cx,cy) of the canvas"""
    h,w=can.shape[:2]; s=1/z; X=(XX-W/2)*s+cx; Y=(YY-H/2)*s+cy
    if depth is not None:
        d=cv2.remap(depth,X,Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); X=X-par[0]*(d-.5); Y=Y-par[1]*(d-.5)
    return cv2.remap(can,X,Y,cv2.INTER_LINEAR if s<=1.15 else cv2.INTER_AREA,borderMode=cv2.BORDER_REFLECT_101)
_g={}
def house(n,sky,yb,gcache=True):
    """static composite pieces for villa/office: returns fg(rgb),alpha,sky canvas"""
    k=(n,sky)
    if k not in _g:
        fgc=sset(n+'_fg'); s=sset(sky); b=np.zeros((2304,s.shape[1],3),'f4'); b[:s.shape[0]]=s; _g[k]=(fgc[:,:,:3],fgc[:,:,3],b)
    return _g[k]
from sets2 import ground
def housefn(n,sky,yb,cam,grade=None,between=None,front=None,k=.55,skydrift=6.,floor=True):
    """cam(t,T)->(cx,cy,z). layers: sky (slow) / between(img,t,T,view) / house / floor reflection"""
    def fn(t,T):
        F_,A,Sk=house(n,sky,yb); cx,cy,z=cam(t,T); V=(cx,cy,z); bgz=1+(z-.86)*.45; s=crop(Sk,Sk.shape[1]/2+(cx-648)*.35+skydrift*t,cy*.9+60,bgz)
        a=crop(A,cx,cy,z)[:,:,None]; f=crop(F_,cx,cy,z)
        if grade: s,f=grade(s,f,t,T)
        if between: s=between(s,t,T,V)
        o=s*(1-a)+f*a; y=int((yb-cy)*z+H/2)
        if front: o=front(o,a,t,T,V)
        if floor and y<H-4: o=_floor(o,y,t,k)
        return o
    return fn
def _floor(o,y,t,k):
    n=H-y; Y=np.arange(n,dtype='f4')[:,None]; u=Y/max(1,n); X=XX[:n]; d=(5*np.sin(X*.011+Y*.11+t*1.9)+3.2*np.sin(-X*.019+Y*.23-t*2.6)+2*np.sin(X*.033+Y*.41+t*3.3))*(.3+u*1.6); sy=y-3-Y-6*np.sin(X*.008+Y*.05-t*1.3)*(.2+u); r=cv2.remap(o,(X+d).astype('f4'),np.broadcast_to(np.clip(sy,0,y-1),(n,W)).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
    a=cv2.GaussianBlur(r,(0,0),sigmaX=2,sigmaY=7); b=gb(r,24); m=np.clip(u*2,0,1)[:,:,None]; r=a*(1-m)+b*m; o=o.copy(); o[y:]=r*(k*(1-.6*u))[:,:,None]*np.array((.92,.97,1.05),'f4')+.014; w=min(22,y); q=np.linspace(0,1,w)[:,None,None]; o[y-w:y]=o[y-w:y]*(1-.45*q*q); return o
def crashfn(cam,par=lambda t,T:(0,0),grade=None):
    def fn(t,T):
        c=sset('crash'); cx,cy,z=cam(t,T); o=crop(c,cx,cy,z,sset('crash_d'),par(t,T)); return grade(o,t,T) if grade else o
    return fn
# ---------- timeline
class Film:
    def __init__(s,name,dur,shots,texts=(),post=None,logo=None,grain=.012,vig=.32,overlay=None):
        s.name=name; s.dur=dur; s.N=int(round(dur*FPS)); s.shots=shots; s.texts=texts; s.post=post; s.logo=logo; s.gr=grain; s.vig=vig; s.overlay=overlay
    def pic(s,t):
        """picture without text"""
        idx=[i for i,h in enumerate(s.shots) if h[0]<=t+1e-6]; i=idx[-1]; h=s.shots[i]; tr=h[3] if len(h)>3 else ('cut',); tl=t-h[0]; T=h[1]-h[0]; a=h[2](tl,T)
        if tr[0]=='x' and tl<tr[1] and i>0: p=s.shots[i-1]; b=p[2](t-p[0],p[1]-p[0]); u=easeio(tl/tr[1]); a=b*(1-u)+a*u
        elif tr[0]=='black' and tl<tr[1]: a=a*easeio(tl/tr[1])
        elif tr[0]=='flash' and tl<tr[1]: u=(1-tl/tr[1])**2; a=a*(1-u*.3)+u*np.array(tr[2] if len(tr)>2 else (1.,1.,1.),'f4')
        elif tr[0]=='zoom' and tl<tr[1]: u=(1-tl/tr[1])**2; a=zoomblur(a,.16*u,7) if u>.02 else a
        elif tr[0]=='whip' and tl<tr[1]: u=(1-tl/tr[1]); a=dirblur(xform(a,1,W*.16*u*u*(tr[2] if len(tr)>2 else 1),0),1+220*u*u,0)
        nx=s.shots[i+1] if i+1<len(s.shots) else None
        if nx and len(nx)>3 and nx[3][0]=='whip' and nx[0]-t<nx[3][1]*.7: u=1-(nx[0]-t)/(nx[3][1]*.7); a=dirblur(xform(a,1,-W*.16*u*u*(nx[3][2] if len(nx[3])>2 else 1),0),1+220*u*u,0)
        if nx and len(nx)>3 and nx[3][0]=='black' and nx[0]-t<nx[3][1]: a=a*easeio((nx[0]-t)/nx[3][1])
        return a.astype('f4')
    def frame(s,i,text=True):
        t=i/FPS; a=np.ascontiguousarray(s.pic(t)); a=vignette(a,val(s.vig,t,s.dur))
        if s.post: a=s.post(a,t)
        if s.gr: a=grain(a,i,s.gr)
        a=np.ascontiguousarray(a.astype('f4'))
        if text:
            for t0,t1,dark in (s.logo or ()):
                if t0<=t<=t1: logo(a,65,282,232,max(0,min(1,(t-t0)/.35,(t1-t)/.2)),dark)
            for x in s.texts: 
                r=x.draw(a,t) if hasattr(x,'draw') else x(a,t)
                if r is not None: a=r
        return (np.clip(a,0,1)*255+.5).astype('uint8')
FILM=None
def _w(i): return FILM.frame(i).tobytes()
def run(film,out,audio=None,procs=4,crf=17,rng=None):
    global FILM; FILM=film; t=time.time(); mr='9M' if film.N>650 else '10M';     # the longest film stays under 32 MB
    ids=range(film.N) if rng is None else rng
    cmd=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-']+(['-i',audio] if audio else [])+['-c:v','libx264','-preset','medium','-crf',str(crf),'-maxrate',mr,'-bufsize','16M','-profile:v','high','-level','4.2','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-g','48']+(['-c:a','aac','-b:a','256k','-ar','48000','-shortest'] if audio else [])+['-movflags','+faststart',out]
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    with Pool(procs) as pool:
        for b in pool.imap(_w,ids,chunksize=2): p.stdin.write(b)
    p.stdin.close(); p.wait(); print(film.name,out,'frames',len(ids),'%.0fs'%(time.time()-t))
def sheet(film,ts,out,cols=6,w=270,text=True):
    I=[cv2.resize(film.frame(int(round(t*FPS)),text)[:,:,::-1],(w,int(w*16/9)),interpolation=cv2.INTER_AREA) for t in ts]
    for i,t in zip(I,ts): cv2.putText(i,f'{t:.2f}',(6,int(w*16/9)-8),0,.45,(0,255,255),1,cv2.LINE_AA)
    while len(I)%cols: I.append(np.zeros_like(I[0]))
    cv2.imwrite(out,np.vstack([np.hstack(I[k:k+cols]) for k in range(0,len(I),cols)]),[1,90])
# ---------- shared end card
PHONE='0541 198 02 98'
def endcard(t0,t1,slogan,cta='HEMEN TEKLİF ALIN',size=70):
    sl=[(l if not isinstance(l,str) else l,size) for l in slogan]; g=(.80,.80,.82); a=t0+.75
    return [Text(a,t1+9,W/2,742,sl,align='c',anim='rise',maxw=930), Text(a+.45,t1+9,W/2,925,[(PHONE,150,'BarlowCondensed-700',2)],align='c',anim='punch',maxw=950), Text(a+.75,t1+9,W/2,1080,[(cta,62,'BarlowCondensed-700',2,RED)],align='c',anim='fade',shadow=0), Text(a+1.0,t1+9,W/2,1172,[((('Yeşim Sertsoy',(1,1,1)),(', Uzman  |  Demirağ Sigorta Acenteliği',g)),37,'Barlow-500')],align='c',anim='fade')]
def endshot(exp=.35):
    def post(o,t,T): return shade(o,1050,650,.80)
    return cg('logo',exp=exp,bl=.05,rate=1.15,post=post)
