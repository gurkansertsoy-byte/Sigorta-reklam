"""shows drawn states of the house on a plain sky:  bina_bak.py out.png file.png [x0 y0 x1 y1 (parts of the picture)] """
import sys,cv2,numpy as np
o,f=sys.argv[1:3]; a=cv2.imread(f,-1).astype('f4')/65535.; al=a[:,:,3:]; h,w=a.shape[:2]; g=np.linspace(0,1,h)[:,None,None]; bg=np.array((.80,.58,.36))*(1-g)+np.array((.93,.84,.74))*g; c=a[:,:,:3]*al+bg*(1-al)
if len(sys.argv)>3: x0,y0,x1,y1=[float(v) for v in sys.argv[3:7]]; c=c[int(y0*h):int(y1*h),int(x0*w):int(x1*w)]
cv2.imwrite(o,(np.clip(c,0,1)*255+.5).astype('u1'))
