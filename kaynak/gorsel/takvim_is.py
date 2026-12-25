# tear-off calendar of film 7: the camera stands still, so only the part around the flying page has to be drawn for every picture.
#   takvim_is.py plan     small trial pictures out/tk/tak_a_0030..0062.png -> out/tk3/isler.json (what to draw: six quiet pictures in full, 150 parts)
#   (bvenv/bin/python scenes/takvim.py 1080 1920 8 out/tk3 out/tk3/isler.json   with SABIT=45)
#   takvim_is.py birles   -> conf/takvim_a.npy and conf/takvim_a_i.npy (which stored picture belongs to which moment)
import sys,json,os; sys.path[:0]=['/opt/ad/comp','/opt/ad/src']
import numpy as np,cv2
O_='/opt/ad/out/tk3/'; N=228; FL=[(12+13*n)*2.5 for n in range(5)]; L=30.      # flights begin at these pictures (60 a second) and last 30 pictures ; page n shows 5-n before and 4-n after it
def box(D,m=9):
    h,w=D.shape; ys,xs=np.where(D>8)
    return [0,0,.05,.05] if len(xs)==0 else [max(0,(xs.min()-m)/w),max(0,(ys.min()-m)/h),min(1,(xs.max()+m)/w),min(1,(ys.max()+m)/h)]
ar=lambda b: (b[2]-b[0])*(b[3]-b[1]); un=lambda a,b: [min(a[0],b[0]),min(a[1],b[1]),max(a[2],b[2]),max(a[3],b[3])]
def plan():
    os.makedirs(O_,exist_ok=True); im=lambda i: cv2.GaussianBlur(cv2.imread(f'/opt/ad/out/tk/tak_a_{i:04d}.png').astype('f4'),(0,0),1.2); A={i:im(i) for i in range(30,63)}; B={}
    for i in range(30,63): B[i]=[box(np.abs(A[i]-A[r]).max(2)) for r in(30,61)]      # against the quiet picture before and after the flight
    J=[[0,O_+'dur_5.exr',None]]+[[int(np.ceil(FL[n]+L))+1,O_+f'dur_{4-n}.exr',None] for n in range(5)]; M={}
    for n in range(5):
        for i in range(int(np.ceil(FL[n])),int(np.ceil(FL[n]+L))):
            p=i-FL[n]; a,b=30+int(np.floor(p)),min(62,30+int(np.ceil(p))); C=[un(B[a][r],B[b][r]) for r in(0,1)]; r=int(ar(C[1])<ar(C[0])); k=[round(v,4) for v in C[r]]; J.append([i,O_+f'par_{i:04d}.exr',k]); M[i]=(5-n-r,k)
    json.dump(J,open(O_+'isler.json','w')); json.dump({str(i):v for i,v in M.items()},open(O_+'yer.json','w')); print(len(J),'jobs, mean part %.2f'%np.mean([ar(v[1]) for v in M.values()]))
def birles():
    import exr; M={int(i):v for i,v in json.load(open(O_+'yer.json')).items()}; S={k:exr.read(O_+f'dur_{k}.exr')[:,:,:3].astype('f4') for k in range(6)}; H,W=S[0].shape[:2]; idx=np.zeros(N,'i4'); K=sorted(M); o=np.lib.format.open_memmap('/opt/ad/conf/takvim_a.npy','w+','f2',(6+len(K),H,W,3))
    for k in range(6): o[k]=np.clip(S[k],0,60)
    for q,i in enumerate(K):
        r,b=M[i]; c=exr.read(O_+f'par_{i:04d}.exr')[:,:,:3].astype('f4'); h,w=c.shape[:2]; x0,y0=int(b[0]*W),H-int((1-b[3])*H)-h; x0,y0=min(max(0,x0),W-w),min(max(0,y0),H-h); m=np.zeros((h+2,w+2),'f4'); m[1:-1,1:-1]=1; m=np.pad(m[1:-1,1:-1],1)
        X=np.minimum(np.arange(w)+1.,np.arange(w,0,-1)); Y=np.minimum(np.arange(h)+1.,np.arange(h,0,-1)); f=26.
        if x0<=1: X[:w//2]=f
        if x0+w>=W-1: X[w//2:]=f
        if y0<=1: Y[:h//2]=f
        if y0+h>=H-1: Y[h//2:]=f
        s_=lambda u: (lambda v: v*v*(3-2*v))(np.clip(u/f,0,1)); m=(s_(X)[None]*s_(Y)[:,None])[:,:,None].astype('f4'); a=S[r].copy(); a[y0:y0+h,x0:x0+w]=a[y0:y0+h,x0:x0+w]*(1-m)+c*m; o[6+q]=np.clip(a,0,60); idx[i]=6+q
    for i in range(N):
        if i not in M: idx[i]=5-sum(i>=v+L for v in FL)
    np.save('/opt/ad/conf/takvim_a_i.npy',idx); o.flush(); print('takvim',o.shape)
if __name__=='__main__': dict(plan=plan,birles=birles)[sys.argv[1]]()
