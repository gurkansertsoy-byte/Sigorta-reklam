# side by side: show.py out.jpg height plate_seed …
import sys,cv2,numpy as np
o,h=sys.argv[1],int(sys.argv[2]); L=[]
for n in sys.argv[3:]:
    i=cv2.imread(f'/opt/ad/img/{n}.png'); i=cv2.resize(i,(int(h*i.shape[1]/i.shape[0]),h),interpolation=cv2.INTER_AREA)
    for k in range(1,10): cv2.line(i,(0,int(h*k/10)),(14 if k!=5 else 30,int(h*k/10)),(0,255,255),2)
    L.append(cv2.copyMakeBorder(i,0,0,0,6,cv2.BORDER_CONSTANT))
cv2.imwrite(o,np.hstack(L),[1,92])
