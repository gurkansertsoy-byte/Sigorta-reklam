# draws and keeps the frames of all shots that do not wait for a motion clip.  precache.py "f1 f2 …"
import sys,time; sys.path[:0]=['/opt/ad/comp','/opt/ad/src']
import cv2; cv2.setNumThreads(1)
import engine as E,filmler as F
for k in sys.argv[1].split():
    f=E.FILM=F.ALL[k](); E.CODE=E._code(f); E.WAIT=E._wait(); E.os.makedirs(E.FC+f.name,exist_ok=True); W=[]; t=time.time(); n=m=0
    for h in f.shots:
        E.USED.clear()
        try: h[2]((h[1]-h[0])*.5,h[1]-h[0]); w=any((u[:-2] if u.endswith('_d') else u) in E.WAIT for u in E.USED)
        except FileNotFoundError: w=True
        W.append(w)
    for i in range(f.N):
        q=[j for j,h in enumerate(f.shots) if h[0]<=i/E.FPS+1e-6][-1]; h=f.shots[q]
        if W[q] or (q and W[q-1] and len(h)>3 and h[3][0]=='x' and i/E.FPS-h[0]<h[3][1]): m+=1; continue
        E._w(i); n+=1
    print('KEPT',k,n,'frames, waiting',m,'%.0fs'%(time.time()-t),flush=True)
