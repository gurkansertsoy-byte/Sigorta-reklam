# 3D frames (EXR, linear light) -> enlarged float16 film strip: cg_npy.py <out name> <pattern> [between] [rows=y0-y1]      rows: only these rows hold fine detail and go through the enlarging model (logo: rows=232-488), five times as fast
# enlarging works on a tone-mapped copy; "between" adds one in-between frame per pair (slow camera moves)
import sys,glob; sys.path[:0]=['/opt/ad/comp','/opt/ad/src']
import numpy as np,cv2,exr,sr
def enc(x): return np.power(np.clip(x,0,None)/(1+np.clip(x,0,None)),1/2.2)          # any brightness -> 0..1
def dec(y): y=np.clip(y,0,.9995)**2.2; return y/(1-y)
def soften(x,b,s):
    h,w=x.shape[:2]; m=np.zeros((h,w),'f4'); cv2.ellipse(m,(int((b[0]+b[2])/2*w),int((b[1]+b[3])/2*h)),(int((b[2]-b[0])/2*w),int((b[3]-b[1])/2*h)),0,0,360,1.,-1); m=cv2.GaussianBlur(m,(0,0),4)[:,:,None]; return x*(1-m)+cv2.GaussianBlur(cv2.medianBlur(x.astype('f4'),5),(0,0),s)*m
if __name__=='__main__':
    n,pat=sys.argv[1:3]; F=sorted(glob.glob(pat)); bt='between' in sys.argv; R=next((tuple(int(v) for v in x[5:].split('-')) for x in sys.argv if x.startswith('rows=')),None); N=len(F)*2-1 if bt else len(F); o=np.lib.format.open_memmap(f'/opt/ad/conf/{n}.npy','w+','f2',(N,1920,1080,3)); prev=None
    for i,f in enumerate(F):
        r=exr.read(f)[:,:,:3].astype('f4')
        if r.shape[:2]==(1920,1080): o[i]=np.clip(r,0,60); continue      # rendered in full size: nothing to enlarge
        y=enc(r)
        if n.startswith('takvim'): y=soften(y,(.69,.895,.905,.965),1.3)
        l=cv2.resize(y,(1080,1920),interpolation=cv2.INTER_CUBIC)
        if R: k=1920/y.shape[0]; a,b=round(R[0]*k),round(R[1]*k); u=l.copy(); q=np.arange(b-a,dtype='f4'); q=np.clip(np.minimum(q,b-a-1-q)/14,0,1)[:,None,None]; u[a:b]=sr.up(np.ascontiguousarray(y[R[0]:R[1]]),1080,b-a)*q+l[a:b]*(1-q)
        else: u=sr.up(y,1080,1920)
        u=np.clip(u*.8+l*.2,0,1); x=dec(u); j=i*2 if bt else i; o[j]=np.clip(x,0,60)
        if bt and i:
            D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); g=lambda a: (cv2.cvtColor(cv2.resize(a,(540,960),interpolation=cv2.INTER_AREA).astype('f4'),cv2.COLOR_RGB2GRAY)*255).astype('u1'); a,b=g(prev),g(u); X,Y=np.meshgrid(np.arange(1080,dtype='f4'),np.arange(1920,dtype='f4')); fa,fb=[cv2.resize(cv2.GaussianBlur(D.calc(p,q,None),(0,0),2),(1080,1920))*2 for p,q in((a,b),(b,a))]
            w=lambda im,fl: cv2.remap(im.astype('f4'),X-fl[:,:,0]*.5,Y-fl[:,:,1]*.5,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); o[j-1]=np.clip(dec(w(prev,fa)*.5+w(u,fb)*.5),0,60)
        prev=u
        if i%10==0: print(n,i,len(F),flush=True)
    o.flush(); print('NPYDONE',n,o.shape)
