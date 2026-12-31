"""full-size composite of one state on the photo of the plot, and cut-outs of it:  tam.py state.png out.png [x0,y0,x1,y1 ...]   (pixels of the 1188 x 2272 plate)"""
import sys; sys.path.insert(0,'/opt/ad/comp')
import cv2,numpy as np; from olcu14 import *
s,o=sys.argv[1:3]; a=cv2.imread('/opt/ad/img/f14_arsa_11.png').astype('f4')/255; D=CY-UFUK*1.65; b=cv2.warpAffine(a,np.array([[1.65,0,0],[0,1.65,D]],'f4'),(PW,PH),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
q=cv2.imread(s,-1).astype('f4')/65535; al=np.clip(q[:,:,3:],0,1); c=b*(1-al)+np.clip(q[:,:,:3],0,1)*al
P=[tuple(int(v) for v in z.split(',')) for z in sys.argv[3:]] or [(0,700,1188,2100)]; I=[(np.clip(c[y0:y1,x0:x1],0,1)*255+.5).astype('u1') for x0,y0,x1,y1 in P]; h=max(i.shape[0] for i in I); cv2.imwrite(o,np.hstack([np.pad(i,((0,h-i.shape[0]),(0,6),(0,0))) for i in I]))
