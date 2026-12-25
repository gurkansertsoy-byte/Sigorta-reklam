# handwriting as pen strokes with a time for every point: single-line letters (Hershey 'futural', public domain) made uneven, slanted and rounded by hand-like noise
import numpy as np,cv2,math
from HersheyFonts import HersheyFonts
_h=HersheyFonts(); _h.load_default_font('futural'); _h.normalize_rendering(1.)
_g={}
def raw(c): return [np.array(list(s),'f8') for s in _h.strokes_for_text(c)]
def glyph(c):
    """strokes (y up, capital height 1) and advance width"""
    if c in _g: return _g[c]
    B={'ı':'i','İ':'I','ğ':'g','Ğ':'G','ş':'s','Ş':'S','ç':'c','Ç':'C','ö':'o','Ö':'O','ü':'u','Ü':'U'}; b=B.get(c,c)
    if c==' ': _g[c]=([],.42); return _g[c]
    S=raw(b); y0=min(s[:,1].min() for s in raw('H')); S=[s-[0,y0] for s in S]; k=max(s[:,1].max() for s in raw('H'))-y0; S=[s/k for s in S]; x0=min(s[:,0].min() for s in S); x1=max(s[:,0].max() for s in S); S=[s-[x0,0] for s in S]; w=x1-x0; m=w/2; dot=lambda x,y: np.array([[x-.015,y+.01],[x+.02,y-.02]])
    if b in 'ij' and len(S)>1: q=sorted(S,key=lambda s: np.ptp(s[:,1])); S=q[1:]; S+=[] if c=='ı' else [dot(m,.93)]
    if c=='İ': S.append(dot(m,1.22))
    if c in 'öüÖÜ': t=1.2 if c.isupper() else .92; S+=[dot(m-.13,t),dot(m+.15,t)]
    if c in 'ğĞ': t=1.18 if c.isupper() else .90; a=np.linspace(math.pi,2*math.pi,9); S.append(np.stack([m+.16*np.cos(a),t+.09*np.sin(a)+.05],1))
    if c in 'şŞçÇ': S.append(np.array([[m,.0],[m+.02,-.09],[m+.07,-.15],[m+.0,-.22],[m-.07,-.20]]))
    _g[c]=(S,w+.24); return _g[c]
def smooth(s,n=.05,sg=1.1):
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(s,axis=0).T))]
    if d[-1]<.08: return s
    q=np.linspace(0,d[-1],max(3,int(d[-1]/n)+1)); r=np.stack([np.interp(q,d,s[:,i]) for i in(0,1)],1); p=np.pad(r,((4,4),(0,0)),'reflect',reflect_type='odd'); k=np.exp(-.5*(np.arange(-4,5)/sg)**2); k/=k.sum(); r=np.stack([np.convolve(p[:,i],k,'valid') for i in(0,1)],1); return r
def write(text,x,y,h,seed=1,slant=.20,sx=.80,wild=1.):
    """strokes in pixels of the form: text starts at x, stands on the line y, capitals are h high -> list of [n,2]"""
    r=np.random.default_rng(seed); o=[]; cx=0.; drift=0.
    for c in text:
        S,w=glyph(c); k=1+r.normal(0,.05)*wild; kx=sx*(1+r.normal(0,.06)*wild); drift+=r.normal(0,.018)*wild; drift*=.8; a=slant+r.normal(0,.035)*wild
        for s in S:
            s=smooth(s); n=len(s); f=np.array([r.normal(0,.022,2)*wild for _ in range(4)]); u=np.linspace(0,3,n); jx=np.interp(u,range(4),f[:,0]); jy=np.interp(u,range(4),f[:,1]); X=(s[:,0]+jx)*kx; Y=(s[:,1]+jy)*k+drift; o.append(np.stack([x+(cx+X+a*Y)*h,y-Y*h],1))
        cx+=w*kx*(1+r.normal(0,.05)*wild)
    return o
def timed(S,speed,lift=.075,t0=0.):
    """time of every point: speed in pixels a second, slower in tight curves, a short jump between the strokes. -> list of (points,times) and the end time"""
    o=[]; t=t0; last=None
    for s in S:
        if last is not None: t+=lift+np.hypot(*(s[0]-last))/(speed*2.2)
        d=np.hypot(*np.diff(s,axis=0).T); a=np.unwrap(np.arctan2(*np.diff(s,axis=0).T[::-1])); c=np.r_[0,np.abs(np.diff(a))]; dt=d/speed*(1+1.1*np.clip(c/.5,0,1)); T=t+np.r_[0,np.cumsum(dt)]+(.02 if len(s)<4 else 0)*np.linspace(0,1,len(s)); o.append((s,T)); t=T[-1]; last=s[-1]
    return o,t
def tip(P,t):
    """where the pen tip is and how high it is lifted (0 on the paper .. 1)"""
    if t<=P[0][1][0]: return P[0][0][0].copy(),0. if t==P[0][1][0] else 1.
    for i,(s,T) in enumerate(P):
        if t<=T[-1]:
            if t>=T[0]: return np.array([np.interp(t,T,s[:,0]),np.interp(t,T,s[:,1])]),0.
            a,b=P[i-1][0][-1],s[0]; u=(t-P[i-1][1][-1])/max(1e-6,T[0]-P[i-1][1][-1]); return a+(b-a)*(u*u*(3-2*u)),math.sin(math.pi*u)
    return P[-1][0][-1].copy(),1.
def ink(m,P,t,w=4.2,seed=3,ox=0,oy=0):
    """draws everything that is written up to t into the coverage map m (float 0..1); w: line width in pixels"""
    S=16; r=np.random.default_rng(seed); q=np.zeros(m.shape,'u1')
    for s,T in P:
        n=int(np.searchsorted(T,t,'right')); p=r.uniform(.86,1.12)
        if n==0: continue
        a=s[:n]
        if n<len(s): u=(t-T[n-1])/max(1e-6,T[n]-T[n-1]); a=np.vstack([a,s[n-1]+(s[n]-s[n-1])*u])
        a=a-[ox,oy]
        if len(a)<2: a=np.vstack([a,a+.3])
        cv2.polylines(q,[np.round(a*S).astype('i4').reshape(-1,1,2)],False,int(255*min(1,p)),max(1,int(round(w*p))),cv2.LINE_AA,4)
    return np.maximum(m,q.astype('f4')/255)
