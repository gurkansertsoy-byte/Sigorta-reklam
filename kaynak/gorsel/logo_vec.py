# rebuild the flat brand logo as clean vector shapes from the averaged light end card of the old film 5
import numpy as np,cv2,json,os
from skimage import measure
from scipy.ndimage import gaussian_filter1d
R=os.environ['AD']; a=np.load(R+'/../logo/l5_mean.npy')[:, :, ::-1]/255.   # rgb 0..1
y0,y1,x0,x1=296,585,140,940; c=a[y0:y1,x0:x1]
bg=np.median(np.concatenate([c[:8].reshape(-1,3),c[-8:].reshape(-1,3)]),0); print('bg',bg)
red=np.array([.80,.03,.06]); 
# red coverage: 1 - green/bg inside the emblem ; black coverage on the letters
xs=np.arange(x0,x1); em=xs<430
g=c[:,:,1]; k=np.zeros(c.shape[:2]); gmin_r=np.percentile(g[:,em],1); gmin_k=np.percentile(g[:,~em],1); print('min',gmin_r,gmin_k)
loc=cv2.GaussianBlur(np.where(g>bg[1]*.93,g,np.nan_to_num(np.full_like(g,bg[1]))),(0,0),25)
k[:,em]=np.clip((bg[1]-g[:,em])/(bg[1]-gmin_r),0,1); k[:,~em]=np.clip((bg[1]-g[:,~em])/(bg[1]-gmin_k),0,1)
k[k<.10]=0
U=6; K=cv2.resize(k.astype('f4'),None,fx=U,fy=U,interpolation=cv2.INTER_CUBIC); K=cv2.GaussianBlur(K,(0,0),U*.42)
def shapes(K,xa,xb,minarea):
    M=np.zeros_like(K); M[:,xa*U:xb*U]=K[:,xa*U:xb*U]; M=cv2.copyMakeBorder(M,2,2,2,2,cv2.BORDER_CONSTANT,value=0); o=[]
    for p in measure.find_contours(M,.5):
        p=p-2; ar=.5*np.sum(p[:-1,1]*p[1:,0]-p[1:,1]*p[:-1,0])
        if abs(ar)<minarea*U*U: continue
        q=p[:-1]; n=len(q); q=np.stack([gaussian_filter1d(q[:,i],1.6*U/6*2,mode='wrap') for i in(0,1)],1); q=q[::2]; o.append((q[:,::-1]/U).round(3).tolist())
    return o
E=shapes(K,0,430-x0,40); T=shapes(K,440-x0,x1-x0,18); print('emblem contours',len(E),'text contours',len(T))
json.dump(dict(w=x1-x0,h=y1-y0,emblem=E,text=T),open(R+'/plates/logo.json','w'))
def raster(scale,textcol,pad=0,emcol=(203,8,16)):
    S=4; W,H=int((x1-x0)*scale*S),int((y1-y0)*scale*S); r=np.zeros((H,W,4),'f4')
    for G,col in((E,emcol),(T,textcol)):
        m=np.zeros((H,W),'u1'); cv2.fillPoly(m,[np.round(np.array(p)*scale*S*16).astype('i4') for p in G],255,cv2.LINE_AA,4); m=m[:,:,None]/255.; r[:,:,:3]=r[:,:,:3]*(1-m)+np.array(col)*m; r[:,:,3:]=np.maximum(r[:,:,3:],m)
    r=cv2.resize(r,(W//S,H//S),interpolation=cv2.INTER_AREA); al=r[:,:,3:]; rgb=np.where(al>0,r[:,:,:3]/np.maximum(al,1e-4),0) ; return rgb,al[:,:,0]
def white_inside():   # the white "wing" inside the red disc: needed on dark backgrounds
    pass
for n,col in(('white',(255,255,255)),('black',(12,12,12))):
    rgb,al=raster(2.,col)
    # fill the emblem holes with white so the mark keeps its look on any background
    W,H=int((x1-x0)*2),int((y1-y0)*2); disc=np.zeros((H*4,W*4),'u1'); big=max(E,key=lambda p:np.ptp(np.array(p)[:,0])*np.ptp(np.array(p)[:,1])); cv2.fillPoly(disc,[np.round(np.array(big)*2*4*16).astype('i4')],255,cv2.LINE_AA,4); d=cv2.resize(disc,(W,H),interpolation=cv2.INTER_AREA)/255.
    A=np.maximum(al,d); C=np.where(A[:,:,None]>0,(rgb*al[:,:,None]+255.*(np.clip(A-al,0,1))[:,:,None])/np.maximum(A[:,:,None],1e-4),0); im=np.dstack([C[:,:,::-1],A*255]); ys,xs_=np.where(A>.02); im=im[ys.min():ys.max()+1,xs_.min():xs_.max()+1]; cv2.imwrite(R+f'/plates/logo_{n}.png',np.clip(im,0,255).round().astype('u1')); print(n,im.shape)
p=[]; 
for n,b in(('white',28),('black',242)):
    i=cv2.imread(R+f'/plates/logo_{n}.png',-1).astype('f4'); al=i[:,:,3:]/255; p.append(i[:,:,:3]*al+b*(1-al))
cv2.imwrite(R+'/plates/logo_prev.png',np.vstack(p).astype('u1'))
