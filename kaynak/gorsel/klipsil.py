"""takes an invented print, sign or mark off plain cloth in a raw clip (24 pictures a second), picture by picture.
parca.py: sil=dict(yer=[(picture,x0,y0,x1,y1),…], doku=(picture,x0,y0), ten=(.04,.13))
 yer : where the mark is; between the given pictures it is followed on a straight line
 doku: top left corner of a clean piece of the same cloth; its weave is laid over the place and travels with the cloth
 ten : an arm or a hand in front stays as it is: green minus blue of (the cloth, surely skin)"""
import numpy as np,cv2
def _g(a,s): return cv2.GaussianBlur(a,(0,0),s)
def _yer(K,i):
    k=np.array(K,'f8'); return [float(np.interp(i,k[:,0],k[:,c])) for c in range(1,5)]
def tek(q,R,doku=None,ten=(.04,.13),pay=6):
    """q: picture 0…1 (float32), R: place of the mark in it; the cloth around it is carried on into the place"""
    h,w=q.shape[:2]; X,Y=np.meshgrid(np.arange(w,dtype='f4')+.5,np.arange(h,dtype='f4')+.5); x0,y0,x1,y1=R; d=np.maximum(np.maximum(x0-X,X-x1),np.maximum(y0-Y,Y-y1))
    m=np.clip(1-d/pay,0,1); m=m*m*(3-2*m); g=_g(q,.8); sc=g[:,:,1]-g[:,:,2]; K=lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
    sure=((sc>ten[1])&(g.mean(2)>.42)).astype('f4'); sure=cv2.morphologyEx(sure,cv2.MORPH_OPEN,K(5)); near=cv2.dilate(sure,K(41)); on=cv2.dilate(((near>0)&(sc>ten[0]+.02)).astype('f4'),K(7)); v=((d>pay)&(on<.5)).astype('f4'); f=None
    for sg in(60,30,15,8,4):
        a=_g(v,sg)[:,:,None]; b=_g(q*v[:,:,None],sg); f=b/np.maximum(a,1e-4) if f is None else (b+f*.03)/(a+.03)
    # skin has much more green than blue, this cloth and its print have not: the soft edge of a moving arm stays soft
    t=np.clip((sc-np.maximum(ten[0],f[:,:,1]-f[:,:,2]))/.05,0,1)*(cv2.dilate(sure,K(25))>0); t=_g(cv2.morphologyEx(t,cv2.MORPH_OPEN,K(5)),.9); t=t*t*(3-2*t)
    if doku is not None:
        T=cv2.warpAffine(doku,np.array([[1,0,x0-pay],[0,1,y0-pay]],'f8'),(w,h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0)); f=f+T
    u=(m*(1-t))[:,:,None]; return q*(1-u)+f*u
def sil(V,yer,doku=None,ten=(.04,.13),pay=6,kenar=110):
    """V: clip as uint8 array (changed in memory, not in the file)"""
    V=np.array(V); K=yer; i0,i1=int(K[0][0]),min(int(K[-1][0]),len(V)-1); D=None
    if doku:
        W=int(max(k[3]-k[1] for k in K)+2*pay+2); H=int(max(k[4]-k[2] for k in K)+2*pay+2); a=V[int(doku[0]),int(doku[2]):int(doku[2])+H,int(doku[1]):int(doku[1])+W].astype('f4')/255; D=a-_g(a,3.); D=cv2.copyMakeBorder(D,0,H-a.shape[0],0,W-a.shape[1],cv2.BORDER_REFLECT)
    for i in range(i0,i1+1):
        x0,y0,x1,y1=_yer(K,i); a,b=max(0,int(x0)-kenar),max(0,int(y0)-kenar); c,d=min(V.shape[2],int(x1)+kenar),min(V.shape[1],int(y1)+kenar)
        q=V[i,b:d,a:c].astype('f4')/255; V[i,b:d,a:c]=(np.clip(tek(q,(x0-a,y0-b,x1-a,y1-b),D,ten,pay),0,1)*255+.5).astype('u1')
    return V
