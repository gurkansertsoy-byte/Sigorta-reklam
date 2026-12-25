# finished cut-out clip -> film: 60 pictures a second, size and place in whole pixels of the plate, light and colour of the photo, so that no border shows.   bolge60.py name...
import sys,os,json,time; sys.path[:0]=['/opt/ad/src','/opt/ad/comp']
import numpy as np,cv2
from concurrent.futures import ThreadPoolExecutor
import ara
CL='/opt/ad/clip/'; G=cv2.GaussianBlur
def cutout(j,x,y,w,h): return np.clip(np.load(f'/opt/ad/sets/{j["k"]}.npy').astype('f4')[y:y+h,x:x+w],0,1)
def make(n,th=4,up=None):
    j=json.load(open(CL+n+'.json')); V=np.load(CL+n+'.npy'); s=j['w']/j['W']; x,y=int(round(j['x'])),int(round(j['y'])); w=int(round(j['W']*s)); P=np.load(f'/opt/ad/sets/{j["k"]}.npy',mmap_mode='r'); h=min(int(round(j['H']*s)),P.shape[0]-y); w=min(w,P.shape[1]-x); t0=time.time()
    X,Y=np.meshgrid(((np.arange(w,dtype='f4')+.5+x-j['x'])/s-.5),((np.arange(h,dtype='f4')+.5+y-j['y'])/s-.5)); fit=(lambda a: a[:h,:w]) if abs(s-1)<1e-3 and x==j['x'] and y==j['y'] else (lambda a: cv2.remap(a,X,Y,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE))
    # light and colour: the first picture of the clip is the photo; whatever differs there in the large is taken off everywhere
    a0=cutout(j,x,y,w,h); b0=fit(V[0].astype('f4')/255); lo=lambda a: G(a,(0,0),38); D=lo(a0)-lo(b0); W_=ara.retime(V,j['fps'],60,th=th) if j['fps']<59 else V
    if up is not None: W_=up(W_)
    o=np.lib.format.open_memmap(CL+n+'_60.npy','w+','u1',(len(W_),h,w,3)); dt=fit_sharp(a0,b0)
    for i,q in enumerate(W_): p=fit(q.astype('f4')/255)+D; p=p+(p-G(p,(0,0),1.1))*dt; o[i]=(np.clip(p,0,1)*255+.5).astype('u1')
    o.flush(); json.dump(dict(x=x,y=y,w=w,h=h,k=j['k']),open(CL+n+'_60.json','w')); print('B60',n,o.shape,'tone %.3f'%np.abs(D).mean(),'sharpen %.2f'%dt,'%.0fs'%(time.time()-t0),flush=True)
def fit_sharp(a,b,top=.9):
    """how much fine detail the clip lost against the photo -> strength of a mild sharpening"""
    e=lambda q: float(np.std((q-G(q,(0,0),1.1))[24:-24,24:-24])); r=e(a)/max(e(b),1e-5); return float(np.clip((r-1)*.8,0,top))
if __name__=='__main__':
    for n in sys.argv[1:]: make(n)
    print('B60DONE',flush=True)
