# edges.py f1 f2 ... : looks for stretched (replicated) picture borders in every shot, before text and grain
import sys; sys.path.insert(0,'/opt/ad/comp')
import numpy as np,cv2,films
from multiprocessing import Pool
def test(a):
    n,t=a; F=FS[n]; x=F.pic(t).astype('f4'); r=[]
    for e,y in (('ust',x),('alt',x[::-1]),('sol',x.transpose(1,0,2)),('sag',x.transpose(1,0,2)[::-1])):
        y=y[:260]; d=np.median(np.abs(np.diff(y,axis=0)),axis=(1,2)); k=0
        while k<len(d) and d[k]<3e-4: k+=1
        g=y[:max(k,1)].mean(0); hp=g-cv2.blur(g[None],(61,1))[0]; s=float(np.abs(hp).mean())
        if k>=12 and s>.0025: r.append((e,k,round(s,4)))
    return n,round(t,2),r
if __name__=='__main__':
    names=sys.argv[1:]; FS={n:getattr(films,n.upper())() for n in names}; J=[]
    for n,F in FS.items():
        for h in F.shots: a,b=h[0],min(h[1],F.dur); J+=[(n,t) for t in (a+.45*(b-a),b-.06)]
    with Pool(4) as p: R=p.map(test,J,chunksize=1)
    print(len(J),'kare bakildi'); [print(*r) for r in R if r[2]]; print('bitti')
