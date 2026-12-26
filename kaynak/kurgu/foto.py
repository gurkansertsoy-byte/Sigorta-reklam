# photographs that move: depth-based camera, hand-held sway, weather, lamps, smoke, fire, water. Plates are 1188x2112 (10 % larger than the frame).
from parts import *
CW,CH=1188,2112; CX,CY=CW/2,CH/2; K0=W/CW
val=lambda v,t,T: v(t,T) if callable(v) else v
def lin(x): return np.power(np.clip(x,0,1),2.2)
def gam(x): return np.power(np.clip(x,0,None),1/2.2)
class V:
    """camera window: maps plate pixels to the screen, so masks follow the picture"""
    def __init__(s,n,cx,cy,k,par=(0,0),dol=0.,rot=0.):
        z=k*K0; X=(XX-W/2)/z; Y=(YY-H/2)/z
        if rot: a=math.radians(rot); X,Y=X*math.cos(a)-Y*math.sin(a),X*math.sin(a)+Y*math.cos(a)
        d=sset(n+'_d') if n and os.path.exists(f'/opt/ad/sets/{n}_d.npy') else None
        if d is not None and (par[0] or par[1] or dol):
            q=cv2.remap(d,X+cx,Y+cy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)-.5
            if dol: f=1-dol*q; X=X*f; Y=Y*f
            X=X-par[0]*q; Y=Y-par[1]*q
        s.X=(X+cx).astype('f4'); s.Y=(Y+cy).astype('f4'); s.z=z; s.cx=cx; s.cy=cy
    def get(s,can,dX=None,dY=None):
        X=s.X if dX is None else s.X+dX; Y=s.Y if dY is None else s.Y+dY
        return cv2.remap(can,X.astype('f4'),Y.astype('f4'),cv2.INTER_CUBIC if can.ndim==3 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
    def pt(s,x,y): return (x-s.cx)*s.z+W/2,(y-s.cy)*s.z+H/2
_m={}
def mask(key,fn):
    if key not in _m: _m[key]=fn().astype('f4')
    return _m[key]
def box(x0,y0,x1,y1,s=24):
    m=np.zeros((CH,CW),'f4'); m[int(max(0,y0)):int(y1),int(max(0,x0)):int(x1)]=1; return gb(m,s) if s else m
def poly(pts,s=20): m=np.zeros((CH,CW),'u1'); cv2.fillPoly(m,[np.array(pts,'i4')],255); return gb(m.astype('f4')/255,s)
def ell(x,y,rx,ry,s=14): m=np.zeros((CH,CW),'f4'); cv2.ellipse(m,(int(x),int(y)),(int(rx),int(ry)),0,0,360,1.,-1,cv2.LINE_AA); return gb(m,s)
PAY=1.006      # smallest zoom: leaves the hand-held sway 3 pixels of room on every side
def yumusak(c,hw,L):
    """centre of the window (half width hw) on a plate of length L: follows c and comes to rest softly at the edge of the plate ; a hard limit makes the camera stop or turn round within one picture"""
    r=L/2-hw; d=c-L/2
    return L/2 if r<=0 else L/2+d/(1+(d/max(r,1e-6))**4)**.25
def ph(n,k=(1.0,1.07),dx=(0,0),dy=(0,0),par=(16,0),dol=.10,hand=1.,fx=(),disp=None,mix=None,seed=1,ez=None):
    """k: zoom start,end ; dx,dy: window travel in plate px ; par: sideways parallax ; mix(t,T)-> list of (plate,weight) blended in linear light"""
    k=tuple(max(PAY,x) for x in k)
    def fn(t,T):
        u=t/T; u=ez(min(1,u)) if ez else u; kk=k[0]*(k[1]/k[0])**u; sx,sy,r=shake(t+seed*7.3,2.6*hand,seed,.42)      # u goes on beyond 1 while the next shot fades in: the camera does not stop there
        cx=yumusak(CX+dx[0]+(dx[1]-dx[0])*u+sx,W/2/(kk*K0),CW); cy=yumusak(CY+dy[0]+(dy[1]-dy[0])*u+sy,H/2/(kk*K0),CH); v=V(n,cx,cy,kk,(par[0]*(2*u-1),par[1]*(2*u-1)),dol*(u-.35),0.)
        D=disp(t,T,v) if disp else (None,None)
        if mix:
            o=0
            for m,w in mix(t,T):
                if w>.002: o=o+lin(v.get(sset(m),*D))*w
            o=gam(o).astype('f4')
        else: o=v.get(sset(n),*D)
        o=np.clip(o,0,1)
        for f in fx: o=f(o,t,T,v)
        return np.ascontiguousarray(o.astype('f4'))
    return fn
# ---------- effects: f(img,t,T,view)
def fx_rain(amt=1.,ground=None,n=70,wet=.4,base=.05):
    def f(o,t,T,v):
        a=val(amt,t,T); Lm=gb(luma(o),50); o=o+(rain(t+2.3,1.)*(base+Lm*.42)*a)[:,:,None]*np.array((.90,.97,1.06),'f4')
        if ground is not None: y=v.pt(0,ground)[1]; o=splashes(np.ascontiguousarray(o.astype('f4')),t,max(0,min(H-60,y)),H,n,wet*a) if y<H-60 else o
        return o
    return f
def fx_flash(ts,amt=.62,far=True,n=None):
    def f(o,t,T,v):
        L=lightning(t,ts)
        if L<=.01: return o
        w=np.ones((H,W),'f4')
        if n: w=.55+.75*np.clip(1-v.get(sset(n+'_d'))*1.6,0,1)
        g=luma(o)[:,:,None]; return o*(1+.9*L*w[:,:,None])+(g*.5+.06)*L*amt*w[:,:,None]*np.array((.80,.90,1.18),'f4')
    return f
def fx_blink(key,spots,hz=1.45,glow=.5,ph0=0.,col=(1.,.50,.10),on=None):
    """turn signals: spots (x,y,rx,ry) in plate px"""
    def f(o,t,T,v):
        m=mask(('bl',key),lambda: np.clip(sum(ell(x,y,a,b,max(2,min(a,b)*.35)) for x,y,a,b in spots),0,1)); g=mask(('blg',key),lambda: np.clip(gb(m,60)*3.2,0,1)); u=((t+ph0)*hz)%1; p=1. if u<.46 else 0.; p=ss(0,.05,u)*(1-ss(.44,.54,u)) if p or u<.54 else 0.
        a=v.get(m)[:,:,None]; G=v.get(g)[:,:,None]; return o*(1-a*.62*(1-p))+a*p*np.array(col,'f4')*.42+G*p*glow*np.array(col,'f4')*.30
    return f
def fx_dortlu(n,boxes,hz=1.6,on=.31,glow=.55):
    """hazard lights: the lit amber parts of the lamps in the photo n (found by their colour inside the boxes x0,y0,x1,y1) go out and come back ; the first flash starts with the shot, together with the relay in the sound"""
    def core():
        c=np.clip(sset(n),0,1).astype('f4'); b=np.zeros(c.shape[:2],'f4')
        for x0,y0,x1,y1 in boxes: b[y0:y1,x0:x1]=1
        return gb(np.clip((c[:,:,0]-.62)*5,0,1)*np.clip((c[:,:,1]-.26)*5,0,1)*np.clip((c[:,:,0]-c[:,:,2]-.30)*5,0,1)*b,1.6)
    def f(o,t,T,v):
        m=mask(('dl',n),core); g=mask(('dlg',n),lambda: np.clip(gb(m,46)*2.6,0,1)); u=t%(1/hz); p=ss(0,.030,u)*(1-ss(on,on+.055,u)); a=v.get(m)[:,:,None]; G=v.get(g)[:,:,None]      # a bulb needs a moment to light up and to go out
        d=luma(o)[:,:,None]*np.array((.50,.12,.05),'f4')+.02; off=o*(1-a*.86)+d*a*.86; return off*(1-p)+(o*(1+a*.22)+G*glow*np.array((1.,.50,.10),'f4')*.34)*p
    return f
def noisefield(seed,cell,h=CH,w=CW): return noise2(seed,cell,h+1024,w,3)
def fx_smoke(key,region,amt=.5,col=(.62,.64,.68),up=130,cell=190,seed=5,lit=None):
    """rising smoke / steam inside a soft region (function returning a plate-space mask)"""
    def f(o,t,T,v):
        M=v.get(mask(('sm',key),region)); n=noise2(seed,cell,2048,W,4); n2=noise2(seed+3,cell*.55,2048,W,3); sh=lambda q,s: np.roll(q,-int(t*s)%2048,0)[:H]; q=sh(n,up)*.6+sh(n2,up*1.7)*.4; a=np.clip((q-.40)*2.6,0,1)*M*val(amt,t,T); c=np.array(col,'f4') if lit is None else np.array(val(lit,t,T),'f4'); return o*(1-a[:,:,None])+a[:,:,None]*c*(.35+.9*gb(luma(o),60)[:,:,None])
    return f
def fx_glow(key,region,col,f_,amt=.5):
    def f(o,t,T,v): return o+v.get(mask(('gl',key),region))[:,:,None]*np.array(col,'f4')*amt*f_(t,T)
    return f
def fx_dust(amt=.22,n=70,col=(1,.95,.85),seed=21): return lambda o,t,T,v: dust(o,t,n,amt,seed,col)
def fx_embers(b,amt=.7,n=46,up=240): return lambda o,t,T,v: embers(np.ascontiguousarray(o),t,n,val(amt,t,T),box=b,up=up)
def fx_sun(x,y,col=(1.,.80,.52),amt=.20,r=700):
    """slow breathing sunlight from one side"""
    g=np.exp(-(((XX-x)**2+(YY-y)**2)/(2*r*r)))[:,:,None]*np.array(col,'f4')
    return lambda o,t,T,v: 1-(1-np.clip(o,0,1))*(1-g*amt*(.85+.15*math.sin(t*1.3+1)))
def fx_shade(a=.45,y0=240,y1=860,col=(0,0,0)): return lambda o,t,T,v: shade(o,y0,y1,val(a,t,T),col)
def fx_gain(g): return lambda o,t,T,v: o*val(g,t,T)
def fx_grade(s=1.,c=1.,tint=(1,1,1),g=1.): return lambda o,t,T,v: np.clip(contrast(sat(o,s),c),0,None)*np.array(tint,'f4')*g
def fx_band(y,sg,a): g=1-a*np.exp(-.5*((np.arange(H,dtype='f4')-y)/sg)**2)[:,None,None]; return lambda o,t,T,v: o*g
# ---------- moving parts of the picture (displacement of the plate before sampling)
def d_wave(key,region,amp=5.,cell=150,sp=.55,ax=(1.,.35),seed=11):
    """leaves, laundry, curtains"""
    def f(t,T,v):
        M=v.get(mask(('wv',key),region)); a=noise2(seed,cell,CH,CW*2,2); b=noise2(seed+1,cell,CH,CW*2,2); s=int(t*sp*cell*2)%CW; g=.6+.4*math.sin(t*1.1+seed)
        A=v.get(a[:,s:s+CW])-.5; B=v.get(b[:,s:s+CW])-.5; return A*M*amp*2.4*ax[0]*g,B*M*amp*2.4*ax[1]*g
    return f
def d_flame(key,region,amp=16.,cell=64,up=520,seed=31):
    def f(t,T,v):
        M=v.get(mask(('fl',key),region)); a=noise2(seed,cell,CH+2048,CW,3); b=noise2(seed+1,cell*1.4,CH+2048,CW,3); s=int(t*up)%2000; A=v.get(a[s:s+CH])-.5; B=v.get(b[s:s+CH])-.5; return A*M*amp*2,B*M*amp*2.6
    return f
def d_water(key,region,amp=7.,cell=46,sp=70,seed=41,fall=0.):
    def f(t,T,v):
        M=v.get(mask(('wa',key),region)); a=noise2(seed,cell,CH+2048,CW,2); s=int(-t*(fall or sp))%2000; A=v.get(a[s:s+CH])-.5; y=v.Y; return (A*amp*1.8+2.2*np.sin(y*.055+t*4.1))*M,(A*amp*(.7 if not fall else 2.2)+1.6*np.sin(y*.09-t*5.3))*M
    return f
def d_swing(key,region,pivot,ang=2.2,hz=.85,ph0=0.,decay=0.):
    """a hanging lamp turns around its hook"""
    def f(t,T,v):
        M=v.get(mask(('sw',key),region)); a=math.radians(ang)*math.sin(2*math.pi*hz*t+ph0)*math.exp(-decay*t)*M; dx=v.X-pivot[0]; dy=v.Y-pivot[1]; return -a*dy-dx*a*a*.5,a*dx-dy*a*a*.5
    return f
def d_sum(*fs):
    def f(t,T,v):
        r=[g(t,T,v) for g in fs]; return sum(a for a,_ in r),sum(b for _,b in r)
    return f
# ---------- four wide strips
SY=((0,440),(440,790),(790,1130),(1130,1920)); SB=(412,752,1092,1238)
def strips(items,dt=.625,size=120):
    """items: (label,plate,fx(img,tl,h)->img, focus (cx,cy) 0..1)"""
    lab=[line_sprite(((i[0],WHT),),size,BC7,3,.75) for i in items]
    def fn(t,T):
        o=np.zeros((H,W,3),'f4')+.010; cur=min(3,int(t/dt))
        for i,((y0,y1),it) in enumerate(zip(SY,items)):
            tl=t-i*dt
            if tl<0: continue
            c=sset(it[1]); h=y1-y0-(6 if i<3 else 0); zf=max(W/c.shape[1],h/c.shape[0]); z=zf*(1.045+.05*min(1.6,tl)); hw,hh=W/2/z,h/2/z; cx=min(max(it[3][0]*c.shape[1],hw+1),c.shape[1]-hw-1); cy=min(max(it[3][1]*c.shape[0],hh+1),c.shape[0]-hh-1); sx=sy=0.; S=it[4] if len(it)>4 else 0
            if S: q=max(0,1-tl/2.4); sx,sy,_=shake(tl*2.4,S*q+1.5,3,3.2)
            X=((XX[:h]-W/2)/z+cx+sx/z).astype('f4'); Y=((YY[:h]-h/2)/z+cy+sy/z).astype('f4'); p=it[2](c,X,Y,tl,h).astype('f4'); e=ease(tl/.26,3.6); e2=ease((tl+1/90)/.26,3.6); dx=(1-e)*(W*1.02)*(1 if i%2 else -1)
            if tl<.12: p=p+(1-tl/.12)*.40*(.25+luma(p)[:,:,None])
            if abs(dx)>.5:
                b=int(abs(e2-e)*W*1.02); p=cv2.warpAffine(p,np.array([[1,0,dx],[0,1,0]],'f4'),(W,h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=(.010,.010,.010))
                if b>2: p=cv2.blur(p,(b|1,1),borderType=cv2.BORDER_REPLICATE)
            f=min(1,(t-(i+1)*dt)/.2) if cur>i and t<4*dt-.02 else min(1,max(0,(t-3*dt)/.2)) if cur==3 and i<3 else 0.
            if f: p=p*(1-f)+sat(p,.62)*.56*f
            o[y0:y0+h]=np.clip(p,0,1.6)
        o=np.ascontiguousarray(o)
        for i,(y0,y1) in enumerate(SY):
            tl=t-i*dt-.05
            if tl<0: continue
            b=SB[i]; f=1. if cur==i else .8; e=ease(tl/.3,3.5); r=o[y0:y1]; g=np.exp(-((YY[y0:y1]-(b-44))/92)**2)*np.exp(-np.clip(XX[y0:y1]-160,0,None)/460)*.60*min(1,tl/.2); o[y0:y1]=r*(1-g[:,:,None]); paste(o,lab[i],65-(1-e)*60,b,min(1,tl*8)*f)
        return o
    return fn
def rs(c,X,Y): return np.clip(cv2.remap(c,X.astype('f4'),Y.astype('f4'),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101),0,1)
def s_plain(c,X,Y,t,h): return rs(c,X,Y)
def s_quake(c,X,Y,t,h):
    o=rs(c,X,Y); n=noise2(61,150,1400,W,4); a=np.clip((np.roll(n,-int(t*150)%1400,0)[:h]-.40)*2.2,0,1)*min(1,.2+t*1.5)*.34; l=gb(luma(o),40); return o*(1-a[:,:,None]*.5)+(a*(l*.9+.06))[:,:,None]*np.array((1.,.95,.87),'f4')
def s_fire(region=None,amp=13.):
    def f(c,X,Y,t,h):
        k=('sfm',id(c)); M=mask(k,lambda: np.clip(gb(np.clip((c[:,:,0]-.62)*3,0,1)*np.clip((c[:,:,0]-c[:,:,2]-.22)*3,0,1),7)*1.8,0,1)); m=rs(M,X,Y); a=noise2(71,60,1500,W,3); b=noise2(72,80,1500,W,3); s=int(t*560)%1000; dx=(a[s:s+h]-.5)*amp*2*m; dy=(b[s:s+h]-.5)*amp*2.8*m; o=rs(c,X+dx,Y+dy); fl=1+.10*math.sin(t*19)+.08*math.sin(t*31+1); g=gb(np.clip(m*luma(o),0,1),60); o=o*(1+(fl-1)*(.5+m)[:,:,None])+(g*.22*fl)[:,:,None]*np.array((1.,.45,.12),'f4'); q=np.zeros((H,W,3),'f4'); q=embers(q,t,34,.8,box=(0,h+60),up=300); return o+q[:h]
    return f
ISK=1.15      # how far beyond the cut-out the light of a fire reaches
def s_alev(n,box):
    """flames and smoke that really burn: the moving cut-out n (src/parca.py) lies in the photo, its light falls on what is orange around it ; box: x0,y0,x1,y1 of the flames on the photo ; as long as the cut-out is missing: s_fire"""
    old=s_fire()
    def f(c,X,Y,t,h):
        if not os.path.exists(f'/opt/ad/clip/{n}_60.npy'): return old(c,X,Y,t,h)
        b=bolge(n); USED.add('b_'+n); i=min(b.n-1,int(round(t*60))); a=np.array(c,'f4'); M=mask(('orl',n),lambda: gb(np.clip((c[:,:,0]-c[:,:,2]-.06)*4,0,1).astype('f4'),22))
        if n not in _ys: x0,y0,x1,y1=box; q=np.asarray(b.a[:,y0-b.y:y1-b.y,x0-b.x:x1-b.x],'f4').mean((1,2,3)); q=cv2.GaussianBlur(q[:,None],(1,0),sigmaX=1,sigmaY=1.6)[:,0]; _ys[n]=q/q.mean()
        b.put(a,i)
        if b.isik:      # the pool of light around the fire runs on over the wall, softer and softer (inside the cut-out it is already in the clip)
            e=b.isik; l,u,r,d=e['yari']; dx,dy=X-e['mer'][0],Y-e['mer'][1]; z=np.hypot(dx/np.where(dx<0,l,r),dy/np.where(dy<0,u,d)); ic=e['ic']; k=(.5-.5*np.cos(np.pi*np.clip((z-ic)/(1-ic),0,1)))*np.exp(-(np.maximum(z-ic,0)/ISK)**2); o=rs(a,X,Y)*(1+k[:,:,None]*(np.array(e['L'][i],'f4')-1))
        else: m=rs(M,X,Y); o=rs(a,X,Y)*(1+(_ys[n][i]-1)*.55*m)[:,:,None]
        q=np.zeros((H,W,3),'f4'); q=embers(q,t,16,.6,box=(0,h+60),up=300); return o+q[:h]
    return f
def alan(c,P,s=8,ad='aln'):
    """soft mask of the parts of a strip photo that may move: polygons in 0..1 of the photo (a second list = parts that stay still although they lie inside)"""
    def fn():
        h,w=c.shape[:2]; m=np.zeros((h,w),'f4'); q=lambda L: [np.array([(x*w,y*h) for x,y in p],'i4') for p in L]
        cv2.fillPoly(m,q(P[0]),1.,cv2.LINE_AA)
        if len(P)>1: cv2.fillPoly(m,q(P[1]),0.,cv2.LINE_AA)
        return gb(m,s)
    return mask((ad,id(c)),fn)
def s_water(P,yagmur=None,damla=()):
    """only the surface of the water ripples (P: see alan); furniture, walls and cars stay whole ; yagmur: where it rains (the open door, never inside the room) ; damla: drops that fall from the ceiling, (x, from y, to y, first second) in 0..1 of the photo"""
    def f(c,X,Y,t,h):
        M=rs(alan(c,P),X,Y); n=noise2(81,40,1500,W,2); s=int(-t*620)%1000; a=n[s:s+h]-.5; o=rs(c,X+(a*7+2.*np.sin(YY[:h]*.05+t*5))*M,Y+a*15*M)
        if yagmur: r=rain(t+1,1.,(1,2))[600:600+h]*rs(alan(c,(yagmur,),2,'yag'),X,Y); o=o+(r*(.05+gb(luma(o),40)*.34))[:,:,None]*np.array((.92,.98,1.05),'f4')
        for x,y0,y1,t0 in damla:
            H_,W_=c.shape[:2]; q=((t+t0)%.62)/.46      # free fall, then a short pause
            if q>1: continue
            y=(y0+(y1-y0)*q*q)*H_; L=3+(y1-y0)*H_*q*.06; d=np.exp(-((X-x*W_)/1.25)**2)*np.clip(1-((Y-y)/L)**2,0,1); o=o+(d*(.80-luma(o)*.35))[:,:,None]*np.array((.90,.96,1.),'f4')*.55
        return o
    return f
def s_storm(P,ts=((.10,1.),(1.0,.7))):
    """only leaves and branches bend in the wind (P: see alan); houses and lamp posts stay whole"""
    def f(c,X,Y,t,h):
        M=rs(alan(c,P,16),X,Y); n=noise2(91,120,1500,W*2,2); s=int(t*420)%W; a=(n[:h,s:s+W]-.5)*M; o=rs(c,X+a*18,Y+a*6); L=lightning(t,ts); o=o*(1+.9*L)+L*.07; r=rain(t+3,1.)[900:900+h]; return o+(r*(.06+gb(luma(o),40)*.45))[:,:,None]*np.array((.86,.95,1.08),'f4')
    return f
def s_breath(c,X,Y,t,h): z=1+.006*math.sin(t*2.2); return rs(c,(X-c.shape[1]/2)*z+c.shape[1]/2,(Y-c.shape[0]*.7)*z+c.shape[0]*.7)
# ---------- small disclosure label next to the logo, on every generated picture
class AI:
    TXT='Görüntüler yapay zekâ ile oluşturulmuştur.'
    def __init__(s,t0,t1,x=1015,y=322,dark=False): s.t0,s.t1,s.x,s.y=t0,t1,x,y; c=(.12,.11,.11) if dark else (.93,.93,.94); s.sp=[line_sprite(((l,c),),27,B5,0,0 if dark else .9) for l in('Görüntüler yapay zekâ','ile oluşturulmuştur.')]
    def draw(s,img,t):
        if t<s.t0 or t>s.t1: return img
        a=min(1,(t-s.t0)/.3+.4,(s.t1-t)/.15+.0) if s.t1-t<.15 else min(1,(t-s.t0)/.3+.4)
        for i,sp in enumerate(s.sp): paste(img,sp,s.x-sp.tw,s.y+i*33,a*.92)
        return img
# ---------- finished clips (photo brought to life by the video model, then sharpened with the photo): /opt/ad/clip/<name>_hd.npy, JPEG pictures 1188 x 2112
_c={}
class Clip:
    """pictures of a clip, kept as JPEG in one file (src/cliphd.py pack); the last three stay unpacked"""
    def __init__(s,f): s.a=np.load(f,mmap_mode='r'); s.n=int(np.frombuffer(s.a[:8].tobytes(),'<i8')[0]); s.q=np.frombuffer(s.a[8:8+8*(s.n+1)].tobytes(),'<i8'); s.o=8+8*(s.n+1); s.k={}
    def __len__(s): return s.n
    def __getitem__(s,i):
        if i not in s.k:
            if len(s.k)>2: del s.k[next(iter(s.k))]
            s.k[i]=cv2.imdecode(np.array(s.a[s.o+s.q[i]:s.o+s.q[i+1]]),cv2.IMREAD_COLOR)[:,:,::-1]
        return s.k[i]
def clip_(n):
    USED.add(n)
    if n not in _c: _c[n]=Clip(f'/opt/ad/clip/{n}_hd.npy')
    return _c[n]
def has(n): return os.path.exists(f'/opt/ad/clip/{n}_hd.npy')
def between(c,i,f):
    """picture between two clip pictures, along the optical flow"""
    if f<.04: return np.asarray(c[i],'f4')
    if f>.96: return np.asarray(c[i+1],'f4')
    A,B=np.asarray(c[i]),np.asarray(c[i+1]); h,w=A.shape[:2]; k=4; sm=lambda a: cv2.cvtColor(cv2.resize(a,(w//k,h//k),interpolation=cv2.INTER_AREA),cv2.COLOR_RGB2GRAY); a,b=sm(A),sm(B); D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); D.setFinestScale(0)
    ab=cv2.resize(cv2.GaussianBlur(D.calc(a,b,None),(0,0),1.2),(w,h),interpolation=cv2.INTER_LINEAR)*k; ba=cv2.resize(cv2.GaussianBlur(D.calc(b,a,None),(0,0),1.2),(w,h),interpolation=cv2.INTER_LINEAR)*k; X,Y=np.meshgrid(np.arange(w,dtype='f4'),np.arange(h,dtype='f4'))
    wa=cv2.remap(A,X-ab[:,:,0]*f,Y-ab[:,:,1]*f,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype('f4'); wb=cv2.remap(B,X-ba[:,:,0]*(1-f),Y-ba[:,:,1]*(1-f),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype('f4'); return wa*(1-f)+wb*f
def vid(n,sp=1.,t0=0.,k=(1.0,1.04),dx=(0,0),dy=(0,0),hand=.5,fx=(),seed=1):
    """sp: playing speed (1 = 24 pictures a second); in-between pictures are blended"""
    def fn(t,T):
        c=clip_(n); u=min(1,t/T); kk=k[0]*(k[1]/k[0])**u; sx,sy,_=shake(t+seed*7.3,2.6*hand,seed,.42); q=min(len(c)-1.001,max(0,(t*sp+t0)*24)); i=int(q); f=q-i; a=between(c,i,f)
        z=kk*K0; hw,hh=W/2/z+2,H/2/z+2; cx=min(max(CX+dx[0]+(dx[1]-dx[0])*u+sx,hw),CW-hw) if hw*2<CW else CX; cy=min(max(CY+dy[0]+(dy[1]-dy[0])*u+sy,hh),CH-hh) if hh*2<CH else CY
        v=V(None,cx,cy,kk); o=np.clip(v.get((a/255).astype('f4')),0,1)
        for g in fx: o=g(o,t,T,v)
        return np.ascontiguousarray(o.astype('f4'))
    return fn
import json,sys
sys.path.append('/opt/ad/src')
def live(n,tail=.30,vfx=None,hiz=1.,**k):
    """photo whose people (or wheels, hands ...) really move: the moving cut-outs of src/parca.py, played just slowly enough to fill the shot ; as long as they are missing: the photo with the depth camera"""
    import parca; L=[a for a,q in parca.P.items() if q['k']==n]
    if not L or not all(os.path.exists(f'/opt/ad/clip/{a}_60.npy') for a in L): f=ph(n,**k); f.klip=L; return f
    q={a:b for a,b in k.items() if a in('dx','dy','fx')}
    if vfx is not None: q['fx']=vfx
    kk=tuple(1+(x-1)*.6 for x in k.get('k',(1.,1.06)))
    f=lambda t,T: canli(n,L,k=kk,hand=.5*k.get('hand',1.),sp=1. if all(bolge(a).tam for a in L) else min(hiz,min((bolge(a).n-1)/60 for a in L)/(T+tail)),**q)(t,T); f.klip=L; return f      # tam: src/bolge60.py has already spread the clip exactly over this shot

_ys={}
def fx_yansi(n,box,region,amt=1.):
    """the reflection of a fire that burns in the moving cut-out n becomes brighter and darker together with it; box: x0,y0,x1,y1 of the flame on the plate"""
    def f(o,t,T,v):
        if not os.path.exists(f'/opt/ad/clip/{n}_60.npy'): return o
        if n not in _ys: b=bolge(n); x0,y0,x1,y1=box; a=np.asarray(b.a[:,y0-b.y:y1-b.y,x0-b.x:x1-b.x],'f4').mean((1,2,3)); a=cv2.GaussianBlur(a[:,None],(1,0),sigmaX=1,sigmaY=1.6)[:,0]; _ys[n]=a/a.mean()
        s=_ys[n]; return o*(1+(s[min(len(s)-1,int(round(t*60)))]-1)*amt*v.get(mask(('yn',n),region))[:,:,None])
    return f

# ---------- second version: the photo itself stays as sharp as it is, only cut-outs of it move (src/bolge.py -> src/bolge60.py: 60 pictures a second in film size)
_b={}
class Bolge:
    """one moving cut-out: clip/<name>_60.npy (uint8), its place on the plate in clip/<name>_60.json"""
    def __init__(s,n):
        q=json.load(open(f'/opt/ad/clip/{n}_60.json')); s.isik=q.get('isik'); s.a=np.load(f'/opt/ad/clip/{n}_60.npy',mmap_mode='r'); s.n=len(s.a); s.x,s.y,s.w,s.h=q['x'],q['y'],q['w'],q['h']; s.tam=q.get('tam',False)      # x,y,w,h: whole pixels of the plate
        m=np.load(f'/opt/ad/clip/{n}_60m.npy').astype('f4') if os.path.exists(f'/opt/ad/clip/{n}_60m.npy') else None
        if m is None:      # soft edge inside the border that stayed still (halka in src/bolge.py), except where the cut-out touches the edge of the plate
            f=q.get('feather',34); X=np.arange(s.w,dtype='f4')+.5; Y=np.arange(s.h,dtype='f4')+.5; u=np.ones_like(X); v=np.ones_like(Y)
            if s.x>2: u=np.minimum(u,X/f)
            if s.x+s.w<CW-2: u=np.minimum(u,(s.w-X)/f)
            if s.y>2: v=np.minimum(v,Y/f)
            if s.y+s.h<CH-6: v=np.minimum(v,(s.h-Y)/f)
            q_=lambda z: (lambda c: c*c*(3-2*c))(np.clip(z,0,1)); m=q_(u)[None]*q_(v)[:,None]
        s.m=m[:,:,None].astype('f4')
        s.f=np.load(f'/opt/ad/clip/{n}_60f.npy',mmap_mode='r') if 'alan' in q else None; s.rc=q.get('alan')      # the photo around follows the movement at the border (kenar in src/bolge60.py)
        s.uz=uzat_hazirla(s,q['uzat']) if q.get('uzat') else None      # the clip goes on behind something in front (sheet of paper, hand)
    def put(s,a,i):
        i=min(max(0,i),s.n-1)
        if s.f is not None:
            f=np.asarray(s.f[i],'f4')
            if np.abs(f).max()>.12:
                x0,y0,x1,y1=s.rc; x1,y1=min(x1,a.shape[1]),min(y1,a.shape[0]); X,Y=np.meshgrid(np.arange(x1-x0,dtype='f4'),np.arange(y1-y0,dtype='f4')); f=cv2.remap(f,X/8,Y/8,cv2.INTER_LINEAR); a[y0:y1,x0:x1]=cv2.remap(a[y0:y1,x0:x1],X-f[:,:,0],Y-f[:,:,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
        c=np.asarray(s.a[i],'f4')/255; r=a[s.y:s.y+s.h,s.x:s.x+s.w]
        if c.shape[:2]!=(s.h,s.w): c=cv2.resize(c,(s.w,s.h),interpolation=cv2.INTER_CUBIC)
        r[:]=r*(1-s.m)+c*s.m
        if s.uz: s.uz(a,c,i)
def uzat_hazirla(s,q):
    """The lowest rows of the clip are drawn out downwards until they lie behind something that stands in front in the photo: hair or cloth that moves sideways is not cut off in a straight line there.
    q: ust [(x,y)] from where the rows are drawn out, alt [(x,y)] how far down they reach, on [polygons] what lies in front, sol/sag (x0,x1) soft ends left and right, son last row used of the clip, bas (i0,i1): from picture i0 to i1 the photo's own lower end glides down behind it ; everything in pixels of the plate"""
    P=sset(q['k']); L=lambda k,x: np.interp(x,[v[0] for v in q[k]],[v[1] for v in q[k]]); x0,x1=q['sol'][0],q['sag'][1]; y0,y1=int(min(v[1] for v in q['ust']))-4,int(max(v[1] for v in q['alt']))+30; X,Y=np.meshgrid(np.arange(x0,x1,dtype='f4'),np.arange(y0,y1,dtype='f4')); g=lambda z: (lambda c: c*c*(3-2*c))(np.clip(z,0,1))
    ya=L('ust',X); ye=np.maximum(L('alt',X),q['son']); U=ye-ya; t=np.clip((Y-ya)/U,0,1); i0,i1=q.get('bas',(-1,0)); son=q['son']
    al=g((X-q['sol'][0])/(q['sol'][1]-q['sol'][0]))*g((q['sag'][1]-X)/(q['sag'][1]-q['sag'][0]))*g((ye-Y)/q.get('yum',18)+1); on=np.zeros(((y1-y0)*4,(x1-x0)*4),'u1')
    for v in q['on']: cv2.fillPoly(on,[np.round((np.array(v,'f4')-[x0,y0])*4).astype('i4')],255,cv2.LINE_AA)
    on=cv2.GaussianBlur(cv2.resize(on,(x1-x0,y1-y0),interpolation=cv2.INTER_AREA).astype('f4')/255,(0,0),.8)[:,:,None]; ark=np.array(P[y0:y1,x0:x1],'f4'); w=g((son+14-Y)/14)[:,:,None]; al=al[:,:,None].astype('f4'); mx=(X-x0).astype('f4'); cx,cy=(X-s.x).astype('f4'),(Y-s.y).astype('f4')
    def ciz(a,c,i):
        if i<=i0: return
        p=g((i-i0)/(i1-i0)); S=(son-ya)+(1-p)*(ye-son); r=S/U; ys=ya+S*(3*t**2-2*t**3)+U*(t**3-2*t**2+t)+U*r*(.8+.2*r)*(t**3-t**2); ys=np.where(Y<=ya,Y,ys)      # one smooth stretch from ya down to ye ; at p=0 everything stays where it is
        k=cv2.remap(c,cx,cy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)*w+ark*(1-w); u=np.clip(cv2.remap(k.astype('f4'),mx,(ys-y0).astype('f4'),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),0,1); m=al*float(g((i-i0)/8)); b=a[y0:y1,x0:x1]; b[:]=(b*(1-m)+u*m)*(1-on)+ark*on
    return ciz
def bolge(n):
    if n not in _b: _b[n]=Bolge(n)
    return _b[n]
def canli(n,parts,k=(1.0,1.04),dx=(0,0),dy=(0,0),hand=.5,fx=(),seed=1,sp=1.,t0=0.,par=None,dol=0.):
    """photo n with moving cut-outs; parts: names or (name,start second)"""
    parts=[(p,t0) if isinstance(p,str) else p for p in parts]; k=tuple(max(PAY,x) for x in k)
    def fn(t,T):
        u=t/T; kk=k[0]*(k[1]/k[0])**u; sx,sy,_=shake(t+seed*7.3,2.6*hand,seed,.42); a=np.array(sset(n)[:CH],'f4'); h=a.shape[0]
        for p,s0 in parts: USED.add('b_'+p); bolge(p).put(a,int(round((t*sp+s0)*60)))
        z=kk*K0; cx=yumusak(CX+dx[0]+(dx[1]-dx[0])*u+sx,W/2/z,CW); cy=yumusak(h/2+dy[0]+(dy[1]-dy[0])*u+sy,H/2/z,h)
        v=V(None,cx,cy,kk); o=np.clip(v.get(a),0,1)
        for g in fx: o=g(o,t,T,v)
        return np.ascontiguousarray(o.astype('f4'))
    return fn
