# cutting a car out of a photo: rough outline by hand -> exact edge by colour (GrabCut) -> soft edge
import sys; sys.path.insert(0,'/opt/ad/comp')
import numpy as np,cv2
def kes(img,poly,out=26,inn=20,it=6,soft=1.0,thin=(),keep=(),drop=(),ek=()):
    """img: display rgb float ; poly: outline by hand ; out/inn: how far the real edge may lie outside / inside of it ; thin: extra strokes that belong to the car (aerial) ; keep/drop: polygons that surely belong / do not belong ; ek: more outlines (bent bonnet)"""
    h,w=img.shape[:2]; p=np.array(poly,'i4'); A_=np.concatenate([p]+[np.array(e,'i4') for e in ek]); x0,y0=np.maximum(A_.min(0)-out*3,0); x1,y1=np.minimum(A_.max(0)+out*3,(w,h)); q=p-np.array([x0,y0]); a=(np.clip(img[y0:y1,x0:x1,::-1],0,1)*255).astype('u1'); m=np.zeros(a.shape[:2],'u1'); cv2.fillPoly(m,[q],1); [cv2.fillPoly(m,[np.array(e,'i4')-np.array([x0,y0])],1) for e in ek]; E=lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*n+1,)*2)
    o=cv2.dilate(m,E(out)); i=cv2.erode(m,E(inn)); g=np.where(i>0,cv2.GC_FGD,np.where(m>0,cv2.GC_PR_FGD,np.where(o>0,cv2.GC_PR_BGD,cv2.GC_BGD))).astype('u1')
    for k in keep: cv2.fillPoly(g,[np.array(k,'i4')-np.array([x0,y0])],cv2.GC_FGD)
    for k in drop: cv2.fillPoly(g,[np.array(k,'i4')-np.array([x0,y0])],cv2.GC_BGD)
    cv2.grabCut(a,g,None,np.zeros((1,65)),np.zeros((1,65)),it,cv2.GC_INIT_WITH_MASK); r=((g==1)|(g==3)).astype('u1'); n,l,s,_=cv2.connectedComponentsWithStats(r,connectivity=4); r=(l==(1+np.argmax(s[1:,4]))).astype('u1'); inv=1-r; n,l,s,_=cv2.connectedComponentsWithStats(inv,connectivity=4)
    for k in range(1,n):
        if s[k,4]<900 and l[0,0]!=k: r[l==k]=1
    r=cv2.morphologyEx(r,cv2.MORPH_OPEN,E(2)); f=cv2.GaussianBlur(r.astype('f4'),(0,0),2.2); f=np.clip((f-.5)*3.2/soft+.5-.12,0,1)
    for t in thin: cv2.line(f,tuple(int(v) for v in np.array(t[0])-np.array([x0,y0])),tuple(int(v) for v in np.array(t[1])-np.array([x0,y0])),.8,2,cv2.LINE_AA)
    al=np.zeros((h,w),'f4'); al[y0:y1,x0:x1]=f; return al
