# apartment bell panel with one row per company: planar camera over three light passes (daylight a, lit labels b, sheen c)
from parts import *
import json
SC=560.; P_=.36; N=len(json.load(open('/opt/ad/tex/sirketler.json'))); TOPZ=2.55; NM='/opt/ad/conf/zil_%s.npy'
_z={}
def P(p):
    if p not in _z: _z[p]=np.load(NM%p,mmap_mode='r')
    return _z[p]
rowy=lambda i:(.65+TOPZ+P_*(i+.5))*SC      # plate y of row i
def win(p,cx,cy,k):
    """window 1080/k x 1920/k of a pass; the wall continues above and below the plate"""
    a=P(p); h,w=a.shape[:2]; s=1/k; x0=cx-W/2*s; y0=cy-H/2*s; X=(np.arange(W,dtype='f4')*s+x0+(s-1)/2); Y=(np.arange(H,dtype='f4')*s+y0+(s-1)/2); ya=int(max(0,math.floor(Y[0])-3)); yb=int(min(h,math.ceil(Y[-1])+4)); 
    if yb-ya<8: ya=max(0,h-600) if ya>h/2 else 0; yb=min(h,ya+600)
    c=np.asarray(a[ya:yb],'f4'); c=gb(c,.42*s) if s>1.3 else c; mx=np.broadcast_to(X[None],(H,W)); my=np.broadcast_to((Y-ya)[:,None],(H,W)); return cv2.remap(c,mx.astype('f4'),my.astype('f4'),cv2.INTER_AREA if s>1.3 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
def weights(on,cy,k):
    """per screen line: how strongly the lit pass of the row under it is switched on"""
    y=(np.arange(H,dtype='f4')-H/2)/k+cy; r=(y/SC-.65-TOPZ)/P_-.5; o=np.zeros(H,'f4'); i0=np.floor(r).astype(int); f=r-i0; f=f*f*(3-2*f); f=np.clip((f-.32)/.36,0,1); L=np.array([0.]+list(on)+[0.],'f4'); g=lambda i: L[np.clip(i+1,0,N+1)]; return g(i0)*(1-f)+g(i0+1)*f
def etiket(cx,cy,k):
    """screen mask of the name plates"""
    r=((np.arange(H,dtype='f4')-H/2)/k+cy)/SC; r=(r-.65-TOPZ)/P_-.5; d=np.abs(r-np.clip(np.round(r),0,N-1))*P_*SC; x=(np.arange(W,dtype='f4')-W/2)/k+cx; return (np.clip((84-d)*k/2+.5,0,1)[:,None]*np.clip(np.minimum(x-CXP+538,CXP+323-x)*k/2+.5,0,1)[None])[:,:,None]
def shot(cam,on,amb=.42,exp=.35,sheen=lambda t,T:.0,focus=None,blur=0.,mb=None,top=None):
    """cam(t,T)->(cx,cy,k) ; on(t,T)->N levels ; focus: screen y that stays sharp"""
    def fn(t,T):
        cx,cy,k=cam(t,T); a=val(amb,t,T); x=win('a',cx,cy,k)*np.array((.86,.94,1.08),'f4')*a; w=weights(on(t,T),cy,k)[:,None,None]; x=x+win('b',cx,cy,k)*w; s=val(sheen,t,T)
        if s: c=win('c',cx,cy,k); m=etiket(cx,cy,k); x=x+(c*(1-m)+c/(1+c/.30)*m)*s      # the lamp mirrored in the glass of a name plate must not wash out the name
        if mb:
            v=abs(cam(t+1/120,T)[1]-cam(t-1/120,T)[1])*k*mb*1.1      # a very short exposure: the names stay sharp and readable while they move
            if v>2: x=cv2.blur(x,(1,int(v)|1),borderType=cv2.BORDER_REPLICATE)
        if blur:
            d=np.clip((np.abs(np.arange(H,dtype='f4')-focus)-250)/620,0,1)[:,None,None]*blur; b1=gb(x,5); b2=gb(x,14); x=np.where(d<.5,x*(1-d*2)+b1*d*2,b1*(2-2*d)+b2*(2*d-1))
        if top: y0,y1,a_=top; a_=val(a_,t,T); q=np.clip((np.arange(H,dtype='f4')-y0)/(y1-y0),0,1); x=x*(1-a_*(1-q*q*(3-2*q)))[:,None,None]      # quiet, dark place for the counter
        x=bloom(x.astype('f4'),.035,.9,(5,18,60)); return color.agx(x,exp,'AgX - Medium High Contrast')
    return fn
CXP=(LXC:=(-.95+.93)/2+1.45)*SC      # middle between label edge and button
def lamp(d):   # one label switching on, d = seconds since its beat
    return 0. if d<0 else (1.5 if d<.05 else .35 if d<.085 else .66+.45*math.exp(-(d-.085)/.07))
def glide(T_,dt,k=1.0,sy=1010):
    """one company per beat: the camera steps from row to row, the name always lands on the same line"""
    def cam(t,T):
        i=min(N-1,int(t/dt)); f=ease((t-i*dt)/(dt*.62),3.0); y0=rowy(i-1) if i else rowy(0)-60; y=y0+(rowy(i)-y0)*f; return CXP,y-(sy-H/2)/k,k*(1+.02*t/T)
    def on(t,T): return [ (lamp(t-i*dt)*(1. if t-i*dt<dt*1.02 else .55)) for i in range(N)]
    return shot(cam,on,amb=.34,focus=sy,blur=1.,mb=.14,sheen=lambda t,T:.03,top=(700,880,.996))
def brand(k=.74,sy=1010): return (1.45*SC,(.65+1.62)*SC-(sy-H/2)/k,k)
yavas=lambda t: 0. if t<=0 else t*t/(t+.6)      # begins softly, then goes on evenly
def konus(x,s,xa,xe):
    """way of the camera from 0 to 1: s = share of even speed ; up to xa as always, then it slows down softly and stands still at xe (it used to stop from full speed within one picture)"""
    b=lambda x: s*x+(1-s)*x*x*(3-2*x)
    if x<=xa: return b(max(0,x))
    if x>=xe: return 1.
    h=xe-xa; q=(x-xa)/h; p0=b(xa); v0=(s+(1-s)*6*xa*(1-xa))*h; a0=(1-s)*6*(1-2*xa)*h*h; D=1-p0-v0-a0/2; E=-v0-a0; F=-a0      # quintic: place, speed and slowing down go on without a break and end at 1,0,0
    return p0+v0*q+a0/2*q*q+(10*D-4*E+F/2)*q**3+(-15*D+7*E-F)*q**4+(6*D-3*E+F/2)*q**5
def reveal(d=1.35,k0=1.02,k1=.74):
    """draws back so that many lit rows are seen at once, rises over them and lands on the agency's own plate"""
    def cam(t,T):
        u=konus(t/d,.25,.62,1.22); k=(k0+(k1-k0)*u)*(1-.42*max(0.,math.sin(math.pi*u))**1.5); a=rowy(N-1)-(1010-H/2)/k0; b=brand(k1); return CXP+(b[0]-CXP)*u,a+(b[1]-a)*u,k*(1+.012*yavas(t-d))
    return shot(cam,lambda t,T:[.60]*N,amb=lambda t,T:.36+.55*easeio((t-d*.6)/.6),mb=.14,sheen=lambda t,T:.06+.5*math.exp(-((t-d-.30)/.28)**2),top=(650,900,lambda t,T:.90*easeio((t-.50)/.42)))
def wide(d=2.2,k0=.56,k1=.74):
    """short version for the general film: rows light up from the last to the first while the camera rises evenly to the agency plate, far enough away that the names can be read"""
    def cam(t,T): u=konus(t/d,.42,.62,1.14); y=rowy(N-1)-540/k0; b=brand(k1); return CXP+(b[0]-CXP)*u,y+(b[1]-y)*u,(k0+(k1-k0)*u)*(1+.010*yavas(t-d))
    def on(t,T): return [lamp(t-(.02+(N-1-i)*(d*.86)/N))*.80 for i in range(N)]
    return shot(cam,on,amb=lambda t,T:.34+.55*easeio((t-d*.7)/.6),mb=.14,sheen=lambda t,T:.08+.5*math.exp(-((t-d-.20)/.28)**2),top=(650,900,lambda t,T:.82*easeio((t-1.62)/.5)))
class Names:
    """running counter: big number / N"""
    def __init__(s,t0,t1,dt,x=65,y=400):
        s.t0,s.t1,s.dt,s.x,s.y=t0,t1,dt,x,y; s.n=[line_sprite(((str(i+1),WHT),),250,BC7,0,.6) for i in range(N)]; s.r=line_sprite(((f'/{N}',(.95,.10,.13)),),250,BC7,0,.6); s.s=line_sprite((('ŞİRKET, TEK TEK',WHT),),62,BC7,3,.7)
    def draw(s,img,t):
        if t<s.t0 or t>s.t1: return img
        i=min(N-1,int((t-s.t0)/s.dt)); d=t-s.t0-i*s.dt; o=min(1,(t-s.t0)/.15,(s.t1-t)/.06+.0) if s.t1-t<.06 else min(1,(t-s.t0)/.15); k=1+.10*math.exp(-d/.07); y=s.y+250*.70; sp=s.n[i]; w=sp.tw; paste(img,sp,s.x+w/2-w/2*k,y,o,scale=k); paste(img,s.r,s.x+w+6,y,o); paste(img,s.s,s.x+4,y+82,o); return img
