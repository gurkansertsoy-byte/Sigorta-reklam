import sys; sys.path.insert(0,'/opt/ad')
import cv2,numpy as np
from imgtools import *
def poly(shape,*ps):
    m=np.zeros(shape[:2],'uint8')
    for p in ps: cv2.fillPoly(m,[np.array(p,'int32')],255)
    return m
def line(m,pts,w): cv2.polylines(m,[np.array(pts,'int32')],False,255,w); return m
U='/root/.claude/uploads/9e27faab-0ecf-5940-ae3f-f78c1d94b912/'
P=lambda x,y:(440+x/2,y/2)
which=sys.argv[1]
if which=='crash':
    r=cv2.imread('/opt/ad/plates/crash.png')
    m=poly(r.shape,[(400,20),(928,14),(930,110),(984,118),(984,228),(948,236),(948,300),(888,332),(700,388),(520,388),(455,330),(400,290)])
    r=lama(r,m,(400,0,1024,624)); r=lama(r,m,(330,0,1024,694)); cv2.imwrite('/opt/ad/plates/crash.png',r)
if which=='villa':
    r=cv2.imread('/opt/ad/plates/villa.png'); m=np.zeros(r.shape[:2],'uint8')
    line(m,[P(*p) for p in [(628,98),(420,205),(190,292),(188,420),(194,520),(232,700),(262,770),(310,840),(380,905),(470,970),(570,1030)]],34)
    line(m,[P(*p) for p in [(628,98),(840,205),(1094,282),(1094,430),(1084,540),(1052,650),(1000,765),(930,850),(840,935),(760,1000),(710,1030)]],34)
    r=lama(r,m,(512,0,1024,512)); cv2.imwrite('/opt/ad/plates/villa.png',r)
if which=='office':
    im=cv2.imread(U+'1f698b15-image.jpg')[:652].copy()
    m=poly(im.shape,[(690,20),(1024,0),(1024,206),(848,215),(832,208),(712,163),(704,156),(690,152)],[(0,150),(440,150),(524,270),(524,440),(440,440),(440,570),(0,570)],[(0,590),(556,590),(560,652),(0,652)],[(0,0),(360,0),(360,150),(0,150)])
    r=lama(im,m,(512,0,1024,512)); m3=m.copy(); m3[:,600:]=0; r=lama(r,m3,(240,140,752,652)); cv2.imwrite('/opt/ad/plates/office.png',r)
