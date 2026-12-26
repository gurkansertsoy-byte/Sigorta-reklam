# faces stay sharp while they move: where a clip gets softer for some pictures (a head turns quickly), its fine detail is brought back to the strength the same place has in the calm pictures around.
#   used by bolge60.py;   netlik.esitle(V,fps) V (n,h,w,3) uint8 -> the same, in place where needed
import numpy as np,cv2
G=lambda a,s: cv2.GaussianBlur(a,(0,0),s)
BANT=((0,1.),(1.,2.),(2.,4.)); EN=(2.6,2.2,1.6)      # detail bands (sigma from..to) and how much each may be raised at most
def _bant(L): S=[L]+[G(L,s) for s in (1.,2.,4.)]; return [S[i]-S[i+1] for i in range(3)]
def guc(V,k=4):
    """strength of the detail in every band, at 1/k size"""
    O=[]
    for q in V:
        L=cv2.cvtColor(q,cv2.COLOR_RGB2GRAY).astype('f4'); O.append(np.dstack([cv2.resize(G(np.abs(b),7.),None,fx=1/k,fy=1/k,interpolation=cv2.INTER_AREA) for b in _bant(L)]))
    return np.array(O,'f4')
def akislar(V,k=4):
    D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); g=[cv2.resize(cv2.cvtColor(q,cv2.COLOR_RGB2GRAY),None,fx=2/k,fy=2/k,interpolation=cv2.INTER_AREA) for q in V]; h,w=V.shape[1:3]; z=lambda f: cv2.resize(cv2.GaussianBlur(f,(0,0),3),(round(w/k),round(h/k)),interpolation=cv2.INTER_AREA)*.5
    return [z(D.calc(a,b,None)) for a,b in zip(g,g[1:])],[z(D.calc(b,a,None)) for a,b in zip(g,g[1:])]
def kazanc(V,uz,k=4):
    """gain (n,h/k,w/k,3): the strongest detail the same place shows within uz pictures before and after, against now"""
    E=guc(V,k); I,B=akislar(V,k); n,h,w=E.shape[:3]; X,Y=np.meshgrid(np.arange(w,dtype='f4'),np.arange(h,dtype='f4')); R=E.copy()
    for yon in (1,-1):      # the detail travels along with the picture: from one picture to the next, a little weaker each time
        c=E[0 if yon==1 else -1].copy(); yas=np.zeros((h,w),'f4')
        for i in (range(1,n) if yon==1 else range(n-2,-1,-1)):
            f=B[i-1] if yon==1 else I[i]; c=cv2.remap(c,X+f[...,0],Y+f[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)*(1-1/uz); c=np.maximum(c,E[i]); R[i]=np.maximum(R[i],c)
    return np.clip(R*.94/np.maximum(E,.12),1,np.array(EN,'f4'))
def esitle(V,fps=24.,uz=None,rapor=True):
    uz=uz or max(8,int(round(fps*.9))); K=kazanc(V,uz); h,w=V.shape[1:3]; O=np.empty_like(V); mx=[]
    for i,q in enumerate(V):
        g=cv2.resize(G(K[i],1.5),(w,h),interpolation=cv2.INTER_LINEAR); a=q.astype('f4'); L=cv2.cvtColor(a,cv2.COLOR_RGB2GRAY); d=sum((g[...,j]-1)*b for j,b in enumerate(_bant(L)))
        lo,hi=cv2.erode(L,np.ones((5,5),'u1')),cv2.dilate(L,np.ones((5,5),'u1')); y=np.clip(L+d,lo-2.5,hi+2.5); O[i]=np.clip(a+(y-L)[...,None]+.5,0,255).astype('u1'); mx.append(float(np.percentile(g[...,1],99)))      # no bright or dark rims: a pixel stays between its neighbours
    if rapor: print('  detail raised most in picture %d (x%.2f), usual x%.2f'%(int(np.argmax(mx)),max(mx),float(np.median(mx))),flush=True)
    return O
