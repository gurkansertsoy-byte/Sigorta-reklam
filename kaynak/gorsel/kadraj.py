"""quick look at the whole picture: photo of the plot + crane + one state of the house, half size, as the film frames it:  kadraj.py photo.png state.png out.png [crane.png] [k dy]"""
import sys; sys.path.insert(0,'/opt/ad/comp')
import cv2,numpy as np; from olcu14 import *
f,s,o=sys.argv[1:4]; v=sys.argv[4] if len(sys.argv)>4 and sys.argv[4]!='-' else None; k,dy=(float(sys.argv[5]),float(sys.argv[6])) if len(sys.argv)>6 else (1.03,-80.)
a=cv2.imread(f).astype('f4')/255; D=CY-UFUK*1.65; b=cv2.warpAffine(a,np.array([[1.65,0,0],[0,1.65,D]],'f4'),(PW,PH),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def ust(b,p):
    q=cv2.imread(p,-1).astype('f4')/65535; q=cv2.resize(q,(PW,PH),interpolation=cv2.INTER_CUBIC); al=np.clip(q[:,:,3:],0,1); return b*(1-al)+np.clip(q[:,:,:3],0,1)*al
if v: b=ust(b,v)
b=ust(b,s); a_=cv2.warpAffine(a,np.array([[1.65,0,0],[0,1.65,D]],'f4'),(PW,PH),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); y=int(D+788*1.65); b[y:]=a_[y:]
hw,hh=PW/k/2,PW/k/2*1920/1080; cx,cy=PW/2,min(max(PH/2+dy,hh),PH-hh); c=cv2.warpAffine(b,np.array([[540/hw/2,0,-(cx-hw)*540/hw/2],[0,540/hw/2,-(cy-hh)*540/hw/2]],'f4'),(540,960),flags=cv2.INTER_AREA); cv2.imwrite(o,(np.clip(c,0,1)*255).astype('u1'))
