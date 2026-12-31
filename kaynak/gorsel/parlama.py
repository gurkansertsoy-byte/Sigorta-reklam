# single pictures of a raw clip in which the light jumps (the picture model sometimes fires a camera flash in a group portrait) are made anew from their two neighbours; small flicker of the light is smoothed.   parlama.py name...   (before bolge60.py)
import sys,json,os
import numpy as np,cv2
CL='/opt/ad/clip/'; G=cv2.GaussianBlur
def ara(a,b):
    """picture half-way between a and b (uint8)"""
    d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); g=lambda z:cv2.cvtColor(z,cv2.COLOR_RGB2GRAY); f=(d.calc(g(a),g(b),None)-d.calc(g(b),g(a),None))/2; h,w=f.shape[:2]; X,Y=np.meshgrid(np.arange(w,dtype='f4'),np.arange(h,dtype='f4'))
    p=cv2.remap(a.astype('f4'),X-f[:,:,0]/2,Y-f[:,:,1]/2,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); q=cv2.remap(b.astype('f4'),X+f[:,:,0]/2,Y+f[:,:,1]/2,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); return np.clip((p+q)/2+.5,0,255).astype('u1')
def isik(v): return np.stack([G(cv2.resize(x.astype('f4').mean(2),None,fx=.125,fy=.125,interpolation=cv2.INTER_AREA),(0,0),4) for x in v])      # light of every picture, only its large areas
def duzelt(n,esik=3.):
    v=np.load(CL+n+'.npy'); L=isik(v); T=len(v); K=[i for i in range(1,T-1) if np.abs(L[i]-(L[i-1]+L[i+1])/2).max()>esik and min(np.abs(L[i]-L[i-1]).max(),np.abs(L[i]-L[i+1]).max())>esik and np.abs(L[i+1]-L[i-1]).max()<esik*1.5]; print(n,'flashes in pictures',K)
    for i in K: v[i]=ara(v[i-1],v[i+1])
    L=isik(v); M=np.stack([np.median(L[max(0,i-2):i+3],0) for i in range(T)]); M=np.stack([M[max(0,i-1):i+2].mean(0) for i in range(T)]); f=np.clip(M/np.maximum(L,4),.94,1.06); h,w=v.shape[1:3]; print('light smoothed by at most %.1f %%, usual %.2f %%'%(100*np.abs(f-1).max(),100*np.abs(f-1).mean()))
    for i in range(T): v[i]=np.clip(v[i].astype('f4')*cv2.resize(f[i],(w,h),interpolation=cv2.INTER_CUBIC)[:,:,None]+.5,0,255).astype('u1')
    np.save(CL+n+'.tmp.npy',v); os.replace(CL+n+'.tmp.npy',CL+n+'.npy')
if __name__=='__main__':
    for n in sys.argv[1:]: duzelt(n)
