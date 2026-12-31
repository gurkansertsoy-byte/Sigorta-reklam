"""one strip of the four-risk scene alone, full size:  serit_bak.py plate fx-expression height seconds[,seconds...] out.png"""
import sys; sys.path[:0]=['/opt/ad/comp','/opt/ad/src']
from foto import *
import sahne14 as S
n,fx,h,ts,o=sys.argv[1:6]; h=int(h); f=eval(fx); c=sset(n); R=[]
for t in map(float,ts.split(',')):
    zf=max(W/c.shape[1],h/c.shape[0]); z=zf*(1.045+.05*min(1.6,t)); cx,cy=c.shape[1]/2,c.shape[0]/2; X=((XX[:h]-W/2)/z+cx).astype('f4'); Y=((YY[:h]-h/2)/z+cy).astype('f4'); R.append(np.clip(f(c,X,Y,t,h),0,1))
cv2.imwrite(o,(np.vstack(R)[:,:,::-1]*255+.5).astype('u1'))
