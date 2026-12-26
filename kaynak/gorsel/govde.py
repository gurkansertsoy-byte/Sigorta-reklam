"""Somebody leans or turns so far that the body crosses the lower border of the clip by 20-60 px. Bending photo and clip together (kenar in bolge60.py) tears the outline there, because the room behind stands still.
Here the photo below the clip is taken apart instead: the people (rough outline by hand, made exact with GrabCut) and the room. The people go on with the movement of the clip, fading out downwards ; the room stands still ; what comes into sight behind them is filled from beside.
parca.py: govde=dict(cevre=[[(x,y),…],…], son=1960, dur=[[(x,y),…],…], ust=150, yan=130)
 cevre: rough outlines of the people, pixels of the plate, from about 160 px above the lower border of the clip down to where nothing moves any more
 son  : row of the plate where the movement has faded out ;  dur: outlines of what must stand still (hands on a bag), yan: over how many pixels the movement fades out towards it
 -> the clip grows downwards to row son+30, everything after that is done as if the clip had been that large from the beginning"""
import numpy as np,cv2
G=cv2.GaussianBlur
ss=lambda u: (lambda c: c*c*(3-2*c))(np.clip(u,0,1))
def maske(P,cevre,x0,y0,x1,y1,band=11):
    """exact outline of the people in this part of the photo, 0..1"""
    q=(np.clip(np.array(P[y0:y1,x0:x1],'f4'),0,1)*255+.5).astype('u1')[:,:,::-1].copy(); a=np.zeros(q.shape[:2],'u1')
    for c in cevre: cv2.fillPoly(a,[np.round(np.array(c,'f4')-(x0,y0)).astype('i4')],1)
    b=cv2.copyMakeBorder(a,2,2,2,2,cv2.BORDER_REPLICATE); ic=cv2.distanceTransform(b,cv2.DIST_L2,5)[2:-2,2:-2]; dis=cv2.distanceTransform(1-b,cv2.DIST_L2,5)[2:-2,2:-2]      # the border of the picture is no outline
    m=np.where(a>0,np.where(ic>band,cv2.GC_FGD,cv2.GC_PR_FGD),np.where(dis>band,cv2.GC_BGD,cv2.GC_PR_BGD)).astype('u1')
    cv2.setRNGSeed(1); cv2.grabCut(q,m,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK); f=((m==1)|(m==3)).astype('u1')
    f=cv2.morphologyEx(cv2.morphologyEx(f,cv2.MORPH_OPEN,np.ones((3,3),'u1')),cv2.MORPH_CLOSE,np.ones((3,3),'u1')); n,l,st,_=cv2.connectedComponentsWithStats(f)
    for i in range(1,n):
        if st[i,4]<400: f[l==i]=0
    return np.clip(G(f.astype('f4'),(0,0),1.0),0,1)
def oda(P,M):
    """the room without the people: people move sideways, so what they uncover is drawn on from the same row (bumper, shelf, wall go on straight), softened"""
    k=cv2.dilate((M>.02).astype('u1'),np.ones((5,5),'u1'))>0; H,W=k.shape; x=np.arange(W)[None]; l=np.maximum.accumulate(np.where(k,-10**6,x),1); r=np.minimum.accumulate(np.where(k,10**6,x)[:,::-1],1)[:,::-1]; dl,dr=x-l,r-x; d=np.minimum(dl,dr); c=np.where(dl<=dr,l,r); yok=d>W
    B=P[np.arange(H)[:,None],np.clip(c,0,W-1)].copy(); B[yok]=.3; u=ss(d/16)[:,:,None].astype('f4'); s=G(B,(0,0),sigmaX=2,sigmaY=.8)*(1-u)+G(B,(0,0),sigmaX=4,sigmaY=2.2)*u; return np.where(k[:,:,None],s,P).astype('f4')
class Govde:
    def __init__(s,P,x,y,w,h,cevre,son,dur=(),ust=150,yan=130):
        """x,y,w,h: place of the clip on the plate"""
        s.H=min(son+30,P.shape[0])-y; s.h,s.w,s.ust=h,w,ust; y0=y+h-ust; s.P=np.clip(np.array(P[y0:y+s.H,x:x+w],'f4'),0,1); s.M=maske(P,cevre,x,y0,x+w,y+s.H); s.B=oda(s.P,s.M); H,W=s.M.shape
        s.X,s.Y=np.meshgrid(np.arange(W,dtype='f4'),np.arange(H,dtype='f4')); s.d=1-ss((s.Y-ust)/(son-y-h))      # 1 at the lower border of the clip, 0 at row son
        if dur:
            a=np.zeros((H,W),'u1')
            for c in dur: cv2.fillPoly(a,[np.round(np.array(c,'f4')-(x,y0)).astype('i4')],1)
            s.d*=ss(cv2.distanceTransform(1-a,cv2.DIST_L2,5)/yan)
        s.ic=cv2.erode((s.M>.98).astype('u1'),np.ones((13,13),'u1')).astype('f4'); s.ic[ust-5:]=0; s.ic[:12]=0; s.D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    def akis(s,a,b,k=.5):
        g=lambda q: cv2.resize((cv2.cvtColor(q.astype('f4'),cv2.COLOR_RGB2GRAY)*255).clip(0,255).astype('u1'),None,fx=k,fy=k,interpolation=cv2.INTER_AREA); F=s.D.calc(g(a),g(b),None); F=np.dstack([cv2.medianBlur(F[:,:,c],5) for c in(0,1)]); return cv2.resize(F,(a.shape[1],a.shape[0]),interpolation=cv2.INTER_LINEAR)/k
    def yay(s,F,w,sx,sy):
        """known only where w: carried on smoothly to everywhere else ; below the clip the last row goes on"""
        u=s.ust; F,w=F[:u],w[:u]; k=[(sx,sy),(3*sx,2*sy),(9*sx,4*sy)]; o=None
        for a,b in reversed(k):
            n=G(w,(0,0),sigmaX=a,sigmaY=b,borderType=cv2.BORDER_REPLICATE); v=np.dstack([G(F[:,:,c]*w,(0,0),sigmaX=a,sigmaY=b,borderType=cv2.BORDER_REPLICATE) for c in(0,1)])/np.maximum(n,1e-6)[:,:,None]; t=ss(n/.12)[:,:,None]; o=v if o is None else v*t+o*(1-t)
        q=o[u-14]; return np.vstack([o[:u-14],np.repeat(q[None],s.P.shape[0]-u+14,0)]).astype('f4')
    def kat(s,U):
        """photo with the people shifted by U"""
        x,y=s.X-U[:,:,0],s.Y-U[:,:,1]; r=lambda a: cv2.remap(a,x,y,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101); A=np.clip(r(s.M),0,1)[:,:,None]; c=ss(np.hypot(U[:,:,0],U[:,:,1])/1.5)[:,:,None]; return np.clip((r(s.P)*A+s.B*(1-A))*c+s.P*(1-c),0,1),A
    def alan(s,c):
        """way of the people at the lower border of this picture (c: clip, float, size of the plate) -> field for this whole part"""
        z=c[s.h-s.ust:s.h]; return s.yay(s.akis(s.P[:s.ust],z),s.ic[:s.ust],30,24)
    def ciz(s,c,U,tur=3):
        z=c[s.h-s.ust:s.h]; e=0; u=s.ust; Z=np.zeros_like(U)
        for k in range(tur):      # what is still left between both, measured on the outline too
            K,A=s.kat((U+Z)*s.d[:,:,None]); E=s.akis(K[:u],z); g=np.hypot(E[:,:,0],E[:,:,1]); wt=(cv2.dilate(A[:,:,0][:u],np.ones((7,7),'u1'))*(1-ss((g-32)/14))+1e-4).astype('f4'); wt[:8]*=.01; Z=Z+s.yay(E,wt,11,9)*(1-ss((s.Y-u)/170))[:,:,None]
        K,_=s.kat((U+Z)*s.d[:,:,None]); e=float(np.abs(K[u-30:u-4]-z[u-30:u-4]).mean())
        q=K[:u]-z; es=np.exp(-(np.abs(G(q,(0,0),1.5)).mean(2)/.10)**2).astype('f4'); lo=lambda a: G(a,(0,0),24); t=ss((s.Y[:u]-8)/(u-40))[:,:,None]; z=z+lo(q*es[:,:,None])/(lo(es)+.06)[:,:,None]*t      # colour of the photo towards the border
        t=ss((s.Y[:u]-(u-28))/22)[:,:,None]; O=np.zeros((s.H,s.w,3),'f4'); O[:s.h]=c[:s.h]; O[s.h-u:s.h]=z*(1-t)+K[:u]*t; O[s.h:]=K[u:]; return np.clip(O,0,1),e
def uzat(C,P,x,y,w,h,q,bak=None):
    """C: pictures (24 a second, float 0..1, size of the plate) -> pictures (uint8) that reach down to row son+30. bak: only these pictures"""
    g=Govde(P,x,y,w,h,**q); L=[g.alan(c) for c in C]; N=len(L); O=[]; E=[]
    for i in range(N) if bak is None else bak:
        U=.25*L[max(i-1,0)]+.5*L[i]+.25*L[min(i+1,N-1)]; o,e=g.ciz(C[i],U); O.append((o*255+.5).astype('u1')); E.append(e)
    print('  body goes on below the clip: way at the border up to %.0f px, left over at the seam %.3f, most %.3f'%(max(np.percentile(np.hypot(l[g.ust-14,:,0],l[g.ust-14,:,1])[g.M[g.ust-14]>.5],98) for l in L),np.mean(E),np.max(E)),flush=True); return O,g
