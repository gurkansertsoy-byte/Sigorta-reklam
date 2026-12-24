# removes the blue sky smudges left in the garden of the house plate (runs once, keeps the original beside it)
import numpy as np,cv2,os,shutil
P='/opt/ad/sets/villa_fg.npy'; B='/opt/ad/out/villa_fg_once.npy'
if not os.path.exists(B): shutil.copy(P,B)
raw=np.load(B); f=raw.astype('f4'); H,W=f.shape[:2]; yy,xx=np.mgrid[0:H,0:W].astype('f4'); r,g,b=f[:,:,0],f[:,:,1],f[:,:,2]
box=lambda x0,x1,y0,y1,e=30:np.clip((xx-x0)/e,0,1)*np.clip((x1-xx)/e,0,1)*np.clip((yy-y0)/e,0,1)*np.clip((y1-yy)/e,0,1)
reg=np.maximum.reduce([box(-60,372,1432,1700),box(300,470,1600,1712),box(925,1035,1470,1700),box(1000,1135,1372,1668)])
blue=np.clip((b-np.maximum(r,g))*11,0,1); w=cv2.GaussianBlur((reg*blue).astype('f4'),(0,0),2.4); w=np.clip(w*1.5,0,1)*reg
l=.30*r+.55*g+.15*b; n=np.dstack([l*.93,l*.99,l*.92])*.84; o=f.copy(); o[:,:,:3]=np.clip(f[:,:,:3]*(1-w[:,:,None])+n*w[:,:,None],0,1); np.save(P,o.astype(raw.dtype))
