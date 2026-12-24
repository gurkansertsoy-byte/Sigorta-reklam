import cv2,numpy as np
o=cv2.imread('/opt/ad/plates/office.png').astype('f4'); e=lambda x:158.6+(x-698.5)*.3875
src=o.copy()
for x in range(699,872):
    y1=e(x); y0=y1-26
    for y in range(int(y0),int(y1)+2):
        a=np.clip(y1-y,0,1); q=int(y0-6-(int(y1)-y)%9); o[y,x]=o[y,x]*(1-a)+src[q,x]*a
reg=o[120:226,696:880]; b=cv2.GaussianBlur(reg,(0,0),3); yy,xx=np.mgrid[120:226,696:880]; k=np.clip((e(xx)-3-yy)/3,0,1)[...,None]; o[120:226,696:880]=reg*(1-k)+b*k
o=np.clip(o,0,255).astype('uint8'); cv2.imwrite('/opt/ad/plates/office.png',o); cv2.imwrite('/opt/ad/out/office_roof.png',cv2.resize(o[100:300,640:960],None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC))
G='/home/user/khronosgroup/gltf-sample-assets/Models/CarConcept/glTF/'
a=cv2.imread(G+'Tireside_C.png',-1); b=cv2.imread(G+'Tireside_N.png',-1); print(a.shape,b.shape)
a=a[:,:,:3] if a.ndim==3 else cv2.cvtColor(a,cv2.COLOR_GRAY2BGR); b=b[:,:,:3]; h=300; f=lambda x:cv2.resize(x,(int(x.shape[1]*h/x.shape[0]),h)); cv2.imwrite('/opt/ad/out/tire.png',np.vstack([cv2.resize(f(a),(1500,300)),cv2.resize(f(b),(1500,300))]))
