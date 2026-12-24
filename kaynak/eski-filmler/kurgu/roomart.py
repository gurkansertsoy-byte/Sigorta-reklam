# puts a landscape print into the wall frame and a real cover on the floating book in the living-room shot (projected with the shot's own camera)
import numpy as np,cv2,math
N=76
def _cam(f):
    u=f/(N-1); v=u*u*(3-2*u); p=np.array((.30-.16*v,-5.15+.45*u,1.06-.02*u)); d=np.array((.16-.03*v,0,.98))-p; d/=np.linalg.norm(d); r=np.cross(d,(0,0,1.)); r/=np.linalg.norm(r); return p,d,r,np.cross(r,d)
def proj(P,f):
    p,d,r,u=_cam(f); q=np.asarray(P,'f8')-p; z=q@d; return np.stack([540+1920*(q@r)/z,960-1920*(q@u)/z],-1).astype('f4')
def _rot(a,b,c):
    ca,sa,cb,sb,cc,sc=math.cos(a),math.sin(a),math.cos(b),math.sin(b),math.cos(c),math.sin(c); X=np.array([[1,0,0],[0,ca,-sa],[0,sa,ca]]); Y=np.array([[cb,0,sb],[0,1,0],[-sb,0,cb]]); Z=np.array([[cc,-sc,0],[sc,cc,0],[0,0,1]]); return Z@Y@X
_t={}
lin=lambda a:np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4).astype('f4')
def _tex():
    if _t: return _t
    a=cv2.imread('/opt/ad/r/art.png')[:,:,::-1].astype('f4')/255; h,w=a.shape[:2]; hh=int(w/1.636); a=a[max(0,(h-hh)//2):][:hh]; a=cv2.resize(a,(540,330),interpolation=cv2.INTER_AREA); _t['art']=lin(np.clip(a*1.05,0,1))
    r=np.random.default_rng(4); w,h=450,630; c=np.zeros((h,w,3),'f4')+np.array((.36,.030,.030),'f4'); g=cv2.GaussianBlur(r.normal(0,1,(h,w)).astype('f4'),(0,0),1.6); c*=(1+.22*g/g.std()*.5)[:,:,None]; wear=np.zeros((h,w),'f4'); cv2.rectangle(wear,(0,0),(w-1,h-1),1.,10); wear=cv2.GaussianBlur(wear,(0,0),5); c+=wear[:,:,None]*np.array((.16,.07,.05),'f4')
    m=np.zeros((h,w),'f4'); S=8
    cv2.rectangle(m,(40,40),(w-40,h-40),1.,9,cv2.LINE_AA); cv2.rectangle(m,(60,60),(w-60,h-60),1.,3,cv2.LINE_AA); cv2.rectangle(m,(118,150),(w-118,292),1.,-1,cv2.LINE_AA); cv2.circle(m,(w//2,440),44,1.,8,cv2.LINE_AA); cv2.circle(m,(w//2,440),16,1.,-1,cv2.LINE_AA); gold=np.array((.62,.44,.17),'f4'); c=c*(1-m[:,:,None])+gold*m[:,:,None]
    p=np.zeros((h,w),'f4'); cv2.rectangle(p,(130,162),(w-130,280),1.,-1); c=c*(1-p[:,:,None])+np.array((.66,.60,.48),'f4')*p[:,:,None]; q=np.zeros((h,w),'f4'); cv2.rectangle(q,(160,196),(w-160,212),1.,-1); cv2.rectangle(q,(184,232),(w-184,242),1.,-1); c=c*(1-q[:,:,None]*.8); _t['book']=np.clip(c,0,1); return _t
def _put(tex,quad,H,W,inset=.0):
    h,w=tex.shape[:2]; k=inset; M=cv2.getPerspectiveTransform(np.array([(0,0),(w,0),(w,h),(0,h)],'f4'),quad); x0,y0=np.floor(quad.min(0)).astype(int)-3; x1,y1=np.ceil(quad.max(0)).astype(int)+4; T=np.array([[1,0,-x0*1.],[0,1,-y0*1.],[0,0,1]])
    s=4; Z=np.diag([s,s,1.]); m=cv2.warpPerspective(np.ones((h,w),'f4'),Z@T@M,((x1-x0)*s,(y1-y0)*s),flags=cv2.INTER_LINEAR); c=cv2.warpPerspective(tex,Z@T@M,((x1-x0)*s,(y1-y0)*s),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    m=cv2.resize(m,(x1-x0,y1-y0),interpolation=cv2.INTER_AREA); c=cv2.resize(c,(x1-x0,y1-y0),interpolation=cv2.INTER_AREA); m=cv2.GaussianBlur(m,(0,0),.7); c=cv2.GaussianBlur(c,(0,0),.6); return x0,y0,x1,y1,m[:,:,None],c
def _over(x,q,tex,fn):
    H,W=x.shape[:2]; x0,y0,x1,y1,m,c=_put(tex,q,H,W); a0,b0,a1,b1=max(0,x0),max(0,y0),min(W,x1),min(H,y1)
    if a1<=a0 or b1<=b0: return x
    m=m[b0-y0:b1-y0,a0-x0:a1-x0]; c=c[b0-y0:b1-y0,a0-x0:a1-x0]; r=x[b0:b1,a0:a1]; x[b0:b1,a0:a1]=r*(1-m)+fn(r,c)*m; return x
WX0,WX1,WZ0,WZ1=.62,1.72,.80,2.30; WM=(WX0+WX1)/2
def fixwin(x,prj,which):
    """where two window bars overlap the render left black squares: cover them with the bar running next to them"""
    zs={'t':(WZ1-.05,WZ1),'b':(WZ0,WZ0+.05),'m':(WZ0+.9775,WZ0+1.0225)}; xs={'l':(WX0,WX0+.05),'c':(WM-.0225,WM+.0225),'r':(WX1-.05,WX1)}; H,W=x.shape[:2]
    for h,v in which:
        x0,x1=xs[h]; z0,z1=zs[v]; e=.0035; q=prj([(x0-e,.025,z1+e),(x1+e,.025,z1+e),(x1+e,.025,z0-e),(x0-e,.025,z0-e)]); a0,b0=np.floor(q.min(0)).astype(int)-4; a1,b1=np.ceil(q.max(0)).astype(int)+5; a0,b0,a1,b1=max(0,a0),max(0,b0),min(W,a1),min(H,b1)
        if a1-a0<4 or b1-b0<4: continue
        m=np.zeros((b1-b0,a1-a0),'u1'); cv2.fillPoly(m,[np.round((q-(a0,b0))*16).astype('i4')],255,cv2.LINE_AA,4); m=cv2.GaussianBlur(m.astype('f4')/255,(0,0),.8)[:,:,None]; w=int(round(abs(q[1,0]-q[0,0])))+3; s=[k for k in((w,) if h=='l' else (-w,) if h=='r' else (-w,w)) if a0+k>=0 and a1+k<=W]
        if s: x[b0:b1,a0:a1]=x[b0:b1,a0:a1]*(1-m)+sum(x[b0:b1,a0+k:a1+k].copy() for k in s)/len(s)*m
    return x
def selwin(x,i):
    """the same repair for the flood strip (its own low camera)"""
    u=i/59.; p=np.array((.62-.10*u,-4.55+.12*u,.74)); d=np.array((.18,-.9,.70))-p; d/=np.linalg.norm(d); r=np.cross(d,(0,0,1.)); r/=np.linalg.norm(r); up=np.cross(r,d); H,W=x.shape[:2]; F=88/36*H
    def prj(P): q=np.asarray(P,'f8')-p; z=q@d; return np.stack([W/2+F*(q@r)/z,H/2-F*(q@up)/z],-1).astype('f4')
    return fixwin(np.array(x),prj,('lb','cb','rb'))
def dress(x,t,T):
    f=min(int(t*24+.5),90)*76/90.; T_=_tex(); u=f/(N-1); L=.10+.27*u; tt=f/24.; x=x.copy()
    x=fixwin(x,lambda P:proj(P,f),('lt','ct','lb','cb','cm'))
    q=proj([(-.90,-.039,1.83),(-.54,-.039,1.83),(-.54,-.039,1.61),(-.90,-.039,1.61)],f); x=_over(x,q,T_['art'],lambda r,c:r/np.array((.10,.12,.13),'f4')*c*.85)
    loc=np.array((.22-.12*u,-1.86-.12*u,L+.003+.004*math.sin(tt*2.6+2))); R=_rot(.03*math.sin(tt*2),.03*math.sin(tt*2.3+1),.5+.25*u); P=np.array([(-.0745,.1045,.0112),(.0745,.1045,.0112),(.0745,-.1045,.0112),(-.0745,-.1045,.0112)])@R.T+loc; q=proj(P,f)
    cu=proj([(.62-.10*u,-1.30-.16*u,L+.075)],f)[0]; a,b=int(cu[0]),int(cu[1]); c0=x[max(0,b-10):b+10,max(0,a-12):a+12].reshape(-1,3); lc=c0.mean(0) if len(c0) else np.ones(3,'f4'); lc=lc/max(lc[0],1e-5)
    def fn(r,c): E=np.minimum(r[:,:,:1]/.42,30); s=np.minimum(r[:,:,1:2],r[:,:,2:3]); return c*E*lc*np.array((1,.92,.88),'f4')*.95+s*.55
    return _over(x,q,T_['book'],fn)
