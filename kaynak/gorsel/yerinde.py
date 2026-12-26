"""someone at the edge of a raw clip (24 pictures a second) turns away or does something odd: that person alone keeps to a good stretch of the clip and swings
softly to and fro in it, everybody else goes on as before.
parca.py: kal=dict(cevre=[(x,y),…], kare=(0,15), tur=1)
 cevre: outline round the person, pixels of the clip, wide enough for every picture of the clip
 kare : the good stretch, first and last picture;  tur: how many times there and back
 The cloth behind is measured in every picture and the borrowed piece laid on it in step, so that no border shows."""
import math
import numpy as np,cv2,ara
G=lambda a,s: cv2.GaussianBlur(a,(0,0),s)
def kal(V,cevre,kare,tur=1,pay=14,cerceve=70):
    V=np.array(V); n,h,w=V.shape[:3]; P=np.array(cevre,'f4'); x0,y0=np.maximum(P.min(0)-cerceve,0).astype(int); x1,y1=np.minimum(P.max(0)+cerceve,(w,h)).astype(int); K=V[:,y0:y1,x0:x1].astype('f4')/255; hh,ww=K.shape[1:3]
    ic=np.zeros((hh,ww),'u1'); cv2.fillPoly(ic,[np.round(P-(x0,y0)).astype(int)],1); dis=cv2.distanceTransform(1-ic,cv2.DIST_L2,5); u=np.clip(1-dis/pay,0,1); M=(u*u*(3-2*u))[:,:,None]
    # movement of the cloth: known outside the outline, carried on inwards and fading out towards the person
    b=(dis>3).astype('f4'); den=G(b,22); den2=G(b,5); derin=cv2.distanceTransform(ic,cv2.DIST_L2,5); sol=np.clip(1-derin/45,0,1); sol=(sol*sol*(3-2*sol))[:,:,None]; X,Y=np.meshgrid(np.arange(ww,dtype='f4'),np.arange(hh,dtype='f4')); D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); g8=lambda q:(cv2.cvtColor(q,cv2.COLOR_RGB2GRAY)*255).clip(0,255).astype('u1'); a,c=kare
    for i in range(n):
        f=a+(c-a)/2*(1-np.cos(2*np.pi*tur*i/(n-1))); j=min(int(f),n-2); L=ara.between(K[j],K[j+1],f-j) if f-j>.01 else K[j]
        F=D.calc(g8(K[i]),g8(L),None); F=np.dstack([cv2.medianBlur(F[:,:,k],5) for k in(0,1)]); ge=np.dstack([G(F[:,:,k]*b,22)/np.maximum(den,1e-3) for k in(0,1)]); ya=np.dstack([G(F[:,:,k]*b,5)/np.maximum(den2,1e-3) for k in(0,1)]); t=np.clip(den2/.25,0,1)[:,:,None]; F=(ya*t+ge*(1-t))*sol
        L=cv2.remap(L,X+F[:,:,0],Y+F[:,:,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); r=((dis>1)&(dis<pay+16)).astype('f4'); e=np.dstack([G((K[i]-L)[:,:,k]*r,24)/np.maximum(G(r,24),1e-3) for k in range(3)]).clip(-.05,.05)      # light of this picture
        V[i,y0:y1,x0:x1]=(np.clip(K[i]*(1-M)+(L+e*sol)*M,0,1)*255+.5).astype('u1')
    return V
def don(V,tepe,n,yum=5):
    """the clip runs up to picture tepe, comes to rest there and runs softly back, n pictures in all: for a clip in which something goes wrong after picture tepe. yum: over how many pictures it slows down (and speeds up again)"""
    import ara
    k=np.arange(n,dtype='f8'); a=tepe-yum/2      # way: straight, a round top, straight back
    s=np.where(k<=a-yum/2+1e-9,k,0.); u=k-(a-yum/2); s=np.where((u>0)&(u<=2*yum),a-yum/2+u-u*u/(2*yum),s); s=np.where(u>2*yum,a-yum/2-(u-2*yum),s); s=np.clip(s,0,len(V)-1); O=[]
    for p in s:
        i=int(np.floor(p+1e-6)); f=p-i
        O.append(V[i] if f<.02 else V[i+1] if f>.98 else (np.clip(ara.between(V[i].astype('f4')/255,V[i+1].astype('f4')/255,float(f)),0,1)*255+.5).astype('u1'))
    print('  turned back at picture %.1f, last picture %.1f'%(s.max(),s[-1]),flush=True); return np.array(O)

def uc(V,x0,x1,y0,son):
    """a dark thing sticks out behind a sleeve: between the columns x0 and x1 there is only the wall from row y0 down to the sleeve (mirrored from above y0), and the edge of the sleeve runs straight from left to right of it. pictures 0..son"""
    V=np.array(V)
    for i in range(min(son+1,len(V))):
        K=V[i].astype('f4'); L=K.mean(2); ke=[]
        for a,b in ((x0-4,x0),(x1+1,x1+5)):
            r=[]
            for x in range(a,b): c=L[y0-20:y0+100,x]; j=int(np.where(c<110)[0][0]); r.append(y0-20+j-(110-c[j])/max(c[j-1]-c[j],1))
            ke.append(float(np.median(r)))
        for x in range(x0-1,x1+2):
            y=ke[0]+(ke[1]-ke[0])*(x-(x0-2.5))/(x1-x0+5.5); m=1. if x0<=x<=x1 else .5; e=int(y)+4; Y=np.arange(y0-2,e); al=np.clip(y-Y+.5,0,1)[:,None]; duvar=K[2*(y0-2)-Y-1,x]; kol=K[min(int(round(y))+4,K.shape[0]-1),x]
            ye=duvar*al+kol*(1-al); g=np.clip((e-Y)/2.,0,1)[:,None]*m; V[i,y0-2:e,x]=(K[y0-2:e,x]*(1-g)+ye*g+.5).clip(0,255).astype('u1')
    return V

def duzle(a,x0,y0,x1,y1,up):
    """the upper edge of a dark bar runs straight from x0,y0 to x1,y1; what stuck out above it (up to up rows) becomes the surface above it. one picture, any brightness range"""
    a=np.array(a,'f4'); h=a.shape[0]
    for x in range(int(math.ceil(x0)),int(x1)+1):
        y=y0+(y1-y0)*(x-x0)/(x1-x0); u=min(1.,(x-x0)/8,(x1-x)/8); u=u*u*(3-2*u); Y=np.arange(int(y-up),min(int(y)+4,h)); q=2*(y-up)-Y; i=np.clip(q.astype(int),0,h-2); f=(q-i)[:,None]; ust=a[i,x]*(1-f)+a[i+1,x]*f
        al=np.clip(y-Y+.5,0,1)[:,None]; a[Y,x]=a[Y,x]*(1-u)+(ust*al+a[min(int(round(y))+3,h-1),x]*(1-al))*u
    return a
