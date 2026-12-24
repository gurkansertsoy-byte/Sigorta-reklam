# burning window: own gas simulation seen through the rendered facade. shot(tl,h) -> display image
import sys; sys.path.insert(0,'/opt/ad/scenes'); sys.path.insert(0,'/opt/ad/comp')
import numpy as np,cv2,color,exr,math,os,glob
W=1080; D='/opt/ad/r/fs2'; _c={}
# camera-like fire colour: every channel saturates on its own -> deep orange, then yellow, then a pale core
CH=np.array((1.,.25,.022),'f4')
def march(vol):
    T,K,B=vol.astype('f4'); NY=T.shape[1]; ds=1./T.shape[2]; I=np.zeros((T.shape[0],T.shape[2]),'f4'); A=np.ones_like(I)
    for j in range(NY):
        t=T[:,j]; u=np.clip((t-.20)/.6,0,None); e=u**2.3+.25*B[:,j]; k=8.*K[:,j]*np.clip(1.15-t,.1,1)+15.*np.clip(u,0,1.5); I+=A*e*ds; A*=np.exp(-k*ds)
    I=cv2.GaussianBlur(I,(0,0),.6); b1,b2=cv2.GaussianBlur(I,(0,0),5)+1e-3,cv2.GaussianBlur(I,(0,0),16)+1e-3; I=I*np.clip(I/b1,.4,2.2)**1.1*np.clip(b1/b2,.35,2.4)**.9; return I.T[::-1],1-A.T[::-1]
def layer(i):
    if i not in _c: _c[i]=march(np.load(f'{D}/f_{i:04d}.npy'))
    return _c[i]
def at(f):
    n=len(glob.glob(D+'/f_*.npy')); f=min(max(f,0),n-1.001); i=int(f); q=f-i; a,b=layer(i),layer(i+1); return a[0]*(1-q)+b[0]*q,a[1]*(1-q)+b[1]*q
def put(I,H,Wd,x0,y1,h,flip=False,sh=0.):
    """place a flame sheet: base at y1, height h, left edge x0"""
    if flip: I=I[:,::-1]
    w=int(h*I.shape[1]/I.shape[0]); M=np.array([[w/I.shape[1],sh,x0],[0,h/I.shape[0],y1-h]],'f4'); return cv2.warpAffine(I,M,(Wd,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT,borderValue=0)
def tone(x): return 1-np.exp(-np.clip(x,0,None))
def shot(tl,h,f0=4.,dbg=False):
    if 'fac' not in _c:
        a,b=exr.read4('/opt/ad/r/facade_a.exr'),exr.read4('/opt/ad/r/facade_b.exr'); al=np.clip(a[:,:,3],0,1); ys,xs=np.where(al<.1); _c['fac']=(a[:,:,:3],b[:,:,:3],al,(xs.min(),xs.max(),ys.min(),ys.max()))
    a,b,al,(x0,x1,y0,y1)=_c['fac']; H,Wd=al.shape; wh=y1-y0; f=f0+tl*24
    # main fire inside the room + a second sheet further back
    I,A=at(f); I2,A2=at(f*.9+9); hh=wh*1.62; F=put(I,H,Wd,x0-.36*wh,y1+.30*wh,hh); G=put(I2,H,Wd,x0-.42*wh,y1+.22*wh,wh*1.42,True)*.42; S=put(A,H,Wd,x0-.36*wh,y1+.30*wh,hh); inn=F+G*(1-np.clip(S,0,1)*.8)
    ex=15.5; inn=np.clip(inn,0,None); I3=np.clip(I3,0,None) if False else 0; e=(ex*inn)**1.42; e=e/(1+e/16.)
    # tongues that roll out under the lintel and climb the wall
    I3,A3=at(f*1.05+3); O=put(np.clip(I3,0,None)**1.3*ex**.3,H,Wd,x0-.10*wh,y0+1.02*wh,wh*1.72,True,.05); yy,xx=np.mgrid[0:H,0:Wd].astype('f4'); m=np.clip((y0+.30*wh-yy)/(.26*wh),0,1)*np.clip((xx-x0+.05*wh)/(.18*wh),0,1)*np.clip((x1+.05*wh-xx)/(.18*wh),0,1)*np.clip((yy-y0+.80*wh)/(.6*wh),0,1); o_=np.clip(O,0,None)*m*ex*.62
    lum=float(np.clip(F[y0:y1,x0:x1]*ex,0,2.5).mean()); fl=(lum/_c.setdefault('ref',lum))**1.4 if lum>0 else 1.; fl*=1+.05*math.sin(tl*37)+.04*math.sin(tl*61+1)
    lit=np.clip(color.agx(np.ascontiguousarray((a*9.*fl+b*.60).astype('f4')),.45),0,1); 
    fire=lambda q:tone(q[:,:,None]*CH*1.)**(1/2.1)
    bg=tone((e[:,:,None]*CH+np.array((.055,.012,.002),'f4')*fl))**(1/2.1); im=bg*(1-al[:,:,None])+lit*al[:,:,None]
    of=fire(o_); im=1-(1-im)*(1-of)
    glow=cv2.GaussianBlur((e*(1-al)+o_).astype('f4'),(0,0),26)*.16+cv2.GaussianBlur((e*(1-al)+o_).astype('f4'),(0,0),90)*.20; im=1-(1-im)*(1-tone(glow[:,:,None]*np.array((1.,.20,.012),'f4'))*.75)
    # heat shimmer just above the opening, slow push-in, crop to the strip
    z=1.0+.035*tl; s=W/(Wd*.985)*z; cx,cy=Wd*.505,H*.525; X=(np.arange(W)-W/2)[None,:]/s+cx; Y=(np.arange(h)-h/2)[:,None]/s+cy; X=np.repeat(X,h,0).astype('f4'); Y=np.repeat(Y,W,1).astype('f4'); hz=np.clip((y0+.1*wh-Y)/(.3*wh),0,1)*np.clip((X-x0)/60,0,1)*np.clip((x1-X)/60,0,1); X+=hz*1.6*np.sin(Y*.16+tl*30); r=cv2.remap(im.astype('f4'),X,Y,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101); return np.clip(r,0,1)
if __name__=='__main__':
    T=[shot(t,354) for t in(.05,.35,.7,1.05)]; o=np.vstack(T); cv2.imwrite('/opt/ad/out/fire2.jpg',(o[:,:,::-1]*255).astype('u1'),[1,92]); print('ok',o.shape)
