import os,sys,glob,re,numpy as np; os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
import cv2; sys.path[:0]=['/opt/ad/rife','/opt/ad/comp']
import rife,exr; from multiprocessing import Process
# conform.py dir name passes first last n_out procs : keyed EXR -> (n,1920,1080,3) float16 memmap
d,name,passes,first,last,n,procs=sys.argv[1:8]; oname=sys.argv[8] if len(sys.argv)>8 else name; passes=passes.split(','); first,last,n,procs=int(first),float(last),int(n),int(procs)
keys=sorted(int(re.findall(r'_(\d{4})\.exr',f)[0]) for f in glob.glob(f'{d}/{name}_{passes[0]}_*.exr')); rd=lambda p,k: exr.read(f'{d}/{name}_{p}_{k:04d}.exr')
out={p:np.lib.format.open_memmap(f'/opt/ad/conf/{oname}_{p}.npy',mode='w+',dtype='f2',shape=(n,1920,1080,3)) for p in passes}; [o.flush() for o in out.values()]
def guide(ims): x=np.clip(sum(ims),0,None); return (x/(x+.16))**.75
def up(x):
    if x.shape[0]==1920: return x
    y=cv2.resize(np.log1p(np.clip(x,0,None)*8),(1080,1920),interpolation=cv2.INTER_CUBIC); b=cv2.GaussianBlur(y,(0,0),1.0); y=y+(y-b)*(.45 if x.shape[0]>=1600 else .7); return np.expm1(np.clip(y,0,None))/8
def work(ids):
    cv2.setNumThreads(1); mm={p:np.load(f'/opt/ad/conf/{oname}_{p}.npy',mmap_mode='r+') for p in passes}; cache={}
    def K(k):
        if k not in cache:
            if len(cache)>3: cache.pop(next(iter(cache)))
            cache[k]=[rd(p,k) for p in passes]
        return cache[k]
    for i in ids:
        f=first+(last-first)*i/max(1,n-1); lo=max([k for k in keys if k<=f+1e-6],default=keys[0]); hi=min([k for k in keys if k>=f-1e-6],default=keys[-1])
        if hi==lo or f-lo<.02: r=K(lo)
        elif hi-f<.02: r=K(hi)
        else: A,B=K(lo),K(hi); r=rife.interp(A,B,guide(A),guide(B),(f-lo)/(hi-lo),fs=.5,th=1)
        for p,x in zip(passes,r): mm[p][i]=np.clip(up(x),0,60000).astype('f2')
if __name__=='__main__':
    P=[Process(target=work,args=(range(j*n//procs,(j+1)*n//procs),)) for j in range(procs)]; [p.start() for p in P]; [p.join() for p in P]; print(name,'keys',len(keys),keys[0],keys[-1],'->',n,'exit',[p.exitcode for p in P])
