# finished plates with a height ruler: ruler.py out.jpg height plate …
import sys,cv2,numpy as np
o,h=sys.argv[1],int(sys.argv[2]); L=[]
for n in sys.argv[3:]:
    i=(np.load(f'/opt/ad/sets/{n}.npy',mmap_mode='r')[:,:,::-1].astype('f4')*255).clip(0,255).astype('u1'); i=cv2.resize(i,(int(h*i.shape[1]/i.shape[0]),h),interpolation=cv2.INTER_AREA); w=i.shape[1]
    for k in range(1,20): y=int(h*k/20); cv2.line(i,(0,y),(w if k in(4,5,6,7,8) else 12,y),(0,255,255),1); cv2.putText(i,'.%02d'%(k*5),(2,y-2),0,.38,(0,255,255),1)
    for k in range(1,10): x=int(w*k/10); cv2.line(i,(x,h-10),(x,h),(0,255,0),1)
    cv2.putText(i,n,(50,14),0,.45,(255,255,255),1); L.append(cv2.copyMakeBorder(i,0,0,0,4,cv2.BORDER_CONSTANT))
cv2.imwrite(o,np.hstack(L),[1,90])
