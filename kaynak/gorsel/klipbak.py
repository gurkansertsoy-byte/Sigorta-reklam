# klipbak.py out.jpg <clip name> n w [x0 y0 x1 y1 as fractions] : pictures of one clip in a row
import sys,cv2,numpy as np
o,a,n,w=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); v=np.load(f'/opt/ad/clip/{a}.npy',mmap_mode='r'); T,H,W=v.shape[:3]; b=[float(x) for x in sys.argv[5:9]] or [0,0,1,1]; y0,y1,x0,x1=int(b[1]*H),int(b[3]*H),int(b[0]*W),int(b[2]*W); I=[]
for i in np.linspace(0,T-1,n).round().astype(int): c=np.asarray(v[i,y0:y1,x0:x1])[:,:,::-1]; c=cv2.resize(c,(w,int(w*c.shape[0]/c.shape[1])),interpolation=cv2.INTER_AREA if w<c.shape[1] else cv2.INTER_CUBIC); cv2.putText(c,str(i),(6,20),0,.6,(0,255,255),1,cv2.LINE_AA); I.append(c)
cv2.imwrite(o,np.hstack(I),[1,92])
