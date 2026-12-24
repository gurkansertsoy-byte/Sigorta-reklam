# hdbak.py out.jpg <clip name> n w [x0 y0 x1 y1 as fractions] : pictures of a finished (sharpened) clip in a row
import sys; sys.path[:0]=['/opt/ad/comp','/opt/ad/src']
import cv2,numpy as np,foto
o,a,n,w=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); c=foto.Clip(f'/opt/ad/clip/{a}_hd.npy'); b=[float(x) for x in sys.argv[5:9]] or [0,0,1,1]; I=[]
for i in np.linspace(0,len(c)-1,n).round().astype(int): f=c[int(i)]; H,W=f.shape[:2]; f=f[int(b[1]*H):int(b[3]*H),int(b[0]*W):int(b[2]*W),::-1]; f=cv2.resize(f,(w,int(w*f.shape[0]/f.shape[1])),interpolation=cv2.INTER_AREA if w<f.shape[1] else cv2.INTER_CUBIC); cv2.putText(f,str(i),(6,20),0,.6,(0,255,255),1,cv2.LINE_AA); I.append(f)
cv2.imwrite(o,np.hstack(I),[1,92])
