import sys; sys.path.insert(0,'/opt/ad')
import cv2,numpy as np
from imgtools import *
U='/root/.claude/uploads/9e27faab-0ecf-5940-ae3f-f78c1d94b912/'
rd=lambda n: cv2.imread(U+n)
def poly(shape,*ps):
    m=np.zeros(shape[:2],'uint8')
    for p in ps: cv2.fillPoly(m,[np.array(p,'int32')],255)
    return m
def line(m,pts,w): cv2.polylines(m,[np.array(pts,'int32')],False,255,w); return m
if __name__!="__main__": raise SystemExit
# ---- crash
im=rd('4fbdf119-image.jpg')[:870].copy()
m=poly(im.shape,[(0,0),(430,0),(400,70),(372,140),(340,178),(300,194),(0,196)],[(0,262),(345,232),(380,240),(405,280),(464,392),(464,408),(438,426),(0,460)],
 [(478,58),(882,22),(886,134),(484,168)],[(402,176),(982,122),(984,226),(406,276)],[(456,272),(946,240),(948,286),(460,318)],[(518,306),(884,282),(888,322),(522,348)],[(516,340),(700,326),(930,318),(930,336),(640,352),(522,380)])
r=lama(im,m,(400,0,1024,624)); m2=m.copy(); m2[:,470:]=0
r=lama(r,m2,(0,0,624,624)); cv2.imwrite('/opt/ad/plates/crash.png',r)
# ---- villa
im=rd('7a43af29-image.jpg')[:513].copy(); m=np.zeros(im.shape[:2],'uint8')
P=lambda x,y:(440+x/2,y/2)
line(m,[P(*p) for p in [(628,98),(420,205),(190,292),(188,420),(194,520),(232,700),(262,770),(310,840),(380,905),(470,970),(570,1030)]],20)
line(m,[P(*p) for p in [(628,98),(840,205),(1094,282),(1094,430),(1084,540),(1052,650),(1000,765),(930,850),(840,935),(760,1000),(710,1030)]],20)
m=np.maximum(m,poly(im.shape,[(0,30),(345,30),(345,165),(525,165),(525,240),(572,240),(572,352),(470,352),(470,500),(0,500)]))
r=lama(im,m,(512,0,1024,512)); m3=m.copy(); m3[:,560:]=0; r=lama(r,m3,(200,0,712,512)); cv2.imwrite('/opt/ad/plates/villa.png',r)
# ---- office
im=rd('1f698b15-image.jpg')[:652].copy()
m=poly(im.shape,[(728,40),(1024,8),(1024,200),(848,214),(700,160),(712,150)],[(0,150),(440,150),(524,270),(524,440),(440,440),(440,570),(0,570)],[(0,590),(556,590),(560,652),(0,652)])
# keep roof: roof edge line from (697,160) to (845,212)
r=lama(im,m,(512,0,1024,512)); m3=m.copy(); m3[:,600:]=0; r=lama(r,m3,(240,140,752,652)); cv2.imwrite('/opt/ad/plates/office.png',r)
# ---- kids (no retouch on children, only native crop)
im=rd('c98d50b7-image.jpg')[:676].copy(); cv2.imwrite('/opt/ad/plates/kids.png',im)
# ---- disasters (clean area above icons)
d=rd('7a43af29-image.jpg')[510:825]; 
for n,(x0,x1,s0,s1) in dict(deprem=(0,250,0,0),sel=(296,540,0,0),yangin=(566,778,0,0),firtina=(804,1024,0,0)).items(): cv2.imwrite(f'/opt/ad/plates/{n}.png',d[7:145,x0:x1])
def fit(a,h): return cv2.resize(a,(int(a.shape[1]*h/a.shape[0]),h),interpolation=cv2.INTER_AREA)
row=[fit(cv2.imread(f'/opt/ad/plates/{n}.png'),620) for n in ('crash','villa','office')]; cv2.imwrite('/opt/ad/out/plates.jpg',np.hstack(row),[1,92])
