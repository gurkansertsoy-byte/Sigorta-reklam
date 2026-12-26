# does anything pop, jump or melt between two pictures of a clip?   titrek.py name...
# every picture is compared with what its two neighbours, moved along the motion, predict for it. Real movement is continuous: the difference stays small. Teeth or eyes that change place show up as a peak.
import sys,json,cv2,numpy as np
cv2.setNumThreads(1); CL='/opt/ad/clip/'
def olc(v,s=.75):
    D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); G=[cv2.GaussianBlur(cv2.cvtColor(cv2.resize(a,None,fx=s,fy=s,interpolation=cv2.INTER_AREA),cv2.COLOR_RGB2GRAY),(0,0),.8) for a in v]
    h,w=G[0].shape; X,Y=np.meshgrid(np.arange(w,dtype='f4'),np.arange(h,dtype='f4')); R=[]
    for t in range(1,len(G)-1):
        P=[]
        for n in(t-1,t+1): f=D.calc(G[t],G[n],None); P.append(cv2.remap(G[n],X+f[...,0],Y+f[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype('f4'))
        # a covered or uncovered place is explained by one of the two neighbours
        e=np.minimum(np.minimum(np.abs(G[t]-P[0]),np.abs(G[t]-P[1])),np.abs(G[t]-(P[0]+P[1])/2)); e=cv2.GaussianBlur(e,(0,0),2.2); b=8; q=e[b:-b,b:-b]; i=int(q.argmax()); R.append((float(q.max()),(i%q.shape[1]+b)/s,(i//q.shape[1]+b)/s))
    return np.array(R)
if __name__=='__main__':
    for n in sys.argv[1:]:
        v=np.load(CL+n+'_60.npy',mmap_mode='r'); R=olc(v); m=R[:,0]; o=np.argsort(-m)[:4]
        print(f"{n:12s} {v.shape[0]:4d} pictures  usual {np.median(m):4.1f}  99%% {np.percentile(m,99):4.1f}  peaks: "%()+'  '.join(f"{m[i]:.1f} at {(i+1)/60:.2f}s ({R[i,1]:.0f},{R[i,2]:.0f})" for i in o),flush=True)
