# bak.py out.jpg w name… : finished pictures side by side
import sys,cv2,numpy as np
w=int(sys.argv[2]); I=[cv2.imread(f'/opt/ad/img/{n}.png') for n in sys.argv[3:]]; I=[cv2.resize(i,(w,int(w*i.shape[0]/i.shape[1])),interpolation=cv2.INTER_AREA) for i in I]; h=max(i.shape[0] for i in I); I=[cv2.copyMakeBorder(i,0,h-i.shape[0],0,6,cv2.BORDER_CONSTANT) for i in I]; cv2.imwrite(sys.argv[1],np.hstack(I),[1,92])
