# conform2.py dir name passes n first last out procs : EXR keys of any size -> float16 memmap at that size, missing frames by RIFE
import os,sys,glob,re,numpy as np,cv2; sys.path[:0]=['/opt/ad/rife','/opt/ad/comp']
import exr; from multiprocessing import Process
d,name,ps,n,first,last,oname,pr=sys.argv[1:9]; ps=ps.split(','); n,pr=int(n),int(pr); first,last=float(first),float(last); keys=sorted(int(re.findall(r'_(\d{4})\.exr',f)[0]) for f in glob.glob(f'{d}/{name}_{ps[0]}_*.exr')); rd=lambda p,k: exr.read(f'{d}/{name}_{p}_{k:04d}.exr'); h,w=rd(ps[0],keys[0]).shape[:2]
def guide(ims): x=np.clip(sum(ims),0,None); return (x/(x+.16))**.75
def work(ids):
    import rife; cv2.setNumThreads(1); mm={p:np.load(f'/opt/ad/conf/{oname}_{p}.npy',mmap_mode='r+') for p in ps}; C={}
    def K(k):
        if k not in C:
            if len(C)>3: C.pop(next(iter(C)))
            C[k]=[rd(p,k) for p in ps]
        return C[k]
    for i in ids:
        f=first+(last-first)*i/max(1,n-1); lo=max([k for k in keys if k<=f+1e-6],default=keys[0]); hi=min([k for k in keys if k>=f-1e-6],default=keys[-1])
        if hi==lo or f-lo<.02: r=K(lo)
        elif hi-f<.02: r=K(hi)
        else: A,B=K(lo),K(hi); r=rife.interp(A,B,guide(A),guide(B),(f-lo)/(hi-lo),fs=1.,th=1)
        for p,x in zip(ps,r): mm[p][i]=np.clip(x,0,60000).astype('f2')
if __name__=='__main__':
    for p in ps: np.lib.format.open_memmap(f'/opt/ad/conf/{oname}_{p}.npy',mode='w+',dtype='f2',shape=(n,h,w,3)).flush()
    P=[Process(target=work,args=(range(j*n//pr,(j+1)*n//pr),)) for j in range(pr)]; [p.start() for p in P]; [p.join() for p in P]; print(oname,'keys',len(keys),'->',n,(h,w),[p.exitcode for p in P])
