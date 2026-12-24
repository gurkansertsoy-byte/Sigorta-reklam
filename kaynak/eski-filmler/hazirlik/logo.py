import cv2,numpy as np,json,subprocess,os
from fontTools.ttLib import TTFont
from fontTools import merge
for out,p,w in (('Quicksand','quicksand',700),('Quicksand','quicksand',600),('Dosis','dosis',700),('Nunito','nunito',700)):
    fs=[]
    for sub in ('latin','latin-ext'):
        t=TTFont(f'/opt/ad/npm/fonts/{p}/package/files/{p}-{sub}-{w}-normal.woff2'); t.flavor=None; q=f'/tmp/_{out}{w}{sub}.ttf'; t.save(q); fs.append(q)
    merge.Merger().merge(fs).save(f'/opt/ad/ttf/{out}-{w}.ttf')
# office roof strip
o=cv2.imread('/opt/ad/plates/office.png'); f=o.astype(int); red=((f[:,:,2]-f[:,:,1]>28)&(f[:,:,2]-f[:,:,0]>28)); m=np.zeros(o.shape[:2],'uint8'); m[140:225,690:870]=red[140:225,690:870]*255; m=cv2.dilate(m,np.ones((5,5))); o=cv2.inpaint(o,m,5,cv2.INPAINT_TELEA); cv2.imwrite('/opt/ad/plates/office.png',o); cv2.imwrite('/opt/ad/out/office_roof.png',cv2.resize(o[100:300,640:960],None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC))
# logo
L=cv2.imread('/opt/ad/plates/logo_x4.png'); S=4; B=cv2.resize(L,None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC).astype('f4')
R,G,Bl=B[:,:,2],B[:,:,1],B[:,:,0]; redn=np.clip((R-(G+Bl)/2)/200,0,1)
rm=(redn>.5).astype('uint8'); rm[:,int(500*S):]=0; ys,xs=np.nonzero(rm); (cx,cy),rad=cv2.minEnclosingCircle(np.stack([xs,ys],1).astype('f4')); print('circle',cx/S,cy/S,rad/S)
yy,xx=np.mgrid[:B.shape[0],:B.shape[1]]; inside=((xx-cx)**2+(yy-cy)**2)<(rad*.985)**2
def trace(field,name):
    k=cv2.GaussianBlur(field.astype('f4'),(0,0),5)>.5; pbm=f'/tmp/{name}.pbm'; cv2.imwrite(pbm,np.where(k,0,255).astype('uint8')); subprocess.run(['potrace','-b','geojson','-a','1.15','-O','0.6','-t','200','-o',f'/tmp/{name}.json',pbm],check=True)
    g=json.load(open(f'/tmp/{name}.json')); H=B.shape[0]; polys=[]
    for ft in g['features']: polys.append([[((x-cx)/rad,(y-(H-cy))/rad) for x,y in ring] for ring in ft['geometry']['coordinates']])
    print(name,len(polys),[len(r) for p in polys for r in p]); return polys
white=np.clip(1-redn*1.6,0,1)*inside; dark=np.clip((255-B.mean(2))/255,0,1); dark[:,:int(530*S)]=0
d=dict(white=trace(white,'white'),text=trace(dark,'text')); json.dump(d,open('/opt/ad/plates/logo.json','w'))
# 2D raster logos (transparent): white wordmark + black wordmark
def raster(h,textcol,pad=.06):
    allp=[p for k in d for poly in d[k] for r in poly for p in r]; x1=max(p[0] for p in allp); W=int((x1+1+2*pad)*h/(2+2*pad)); ss=4; sc=h*ss/(2+2*pad); im=np.zeros((h*ss,W*ss,4),'uint8')
    def draw(polys,col):
        m=np.zeros(im.shape[:2],'uint8'); cv2.fillPoly(m,[np.round(np.array([[(p[0]+1+pad)*sc*16,(1+pad-p[1])*sc*16] for p in r])).astype('int32') for poly in polys for r in poly],255,cv2.LINE_AA,4); im[m>127]=(*col[::-1],255)
    c=(int((1+pad)*sc),int((1+pad)*sc)); cv2.circle(im,c,int(sc),(16,8,206,255),-1,cv2.LINE_AA); draw(d['white'],(255,255,255)); draw(d['text'],textcol)
    a=im[:,:,3:].astype('f4')/255; pm=np.concatenate([im[:,:,:3]*a,im[:,:,3:]],2).astype('f4'); s=cv2.resize(pm,(W,h),interpolation=cv2.INTER_AREA); s[:,:,:3]/=np.maximum(s[:,:,3:]/255,1e-3); return np.clip(s,0,255).astype('uint8')
cv2.imwrite('/opt/ad/plates/logo_white.png',raster(520,(255,255,255))); cv2.imwrite('/opt/ad/plates/logo_black.png',raster(520,(12,12,12)))
a=cv2.imread('/opt/ad/plates/logo_white.png',-1); al=a[:,:,3:]/255.; cv2.imwrite('/opt/ad/out/logo_prev.png',(a[:,:,:3]*al+30*(1-al)).astype('uint8'))
