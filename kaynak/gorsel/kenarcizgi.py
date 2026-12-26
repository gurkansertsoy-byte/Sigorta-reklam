"""kenarcizgi.py film.mp4 … : looks for places at the left and right edge of the picture where the photo ended too early: the last pixels of every row are drawn out sideways there
(detail up and down, none sideways). Lists film, side, seconds, rows. Still picture parts that really look like that (blinds, shelves) are found at the first picture of a shot too, a gap opens only in the course of it."""
import sys,cv2,numpy as np
def bak(f,adim=6,n=16,b=32):
    c=cv2.VideoCapture(f); i=0; A={}
    while c.grab():
        if i%adim==0:
            g=cv2.cvtColor(c.retrieve()[1],cv2.COLOR_BGR2GRAY).astype('f4')
            for yan,e,ic in(('left',g[:,:n],g[:,n+16:n+16+40]),('right',g[:,-n:],g[:,-n-56:-n-16])):
                q=lambda a:(np.abs(np.diff(a,axis=1)).mean(1),np.abs(a[1:]-a[:-1]).mean(1)); gx,gy=q(e); hx,hy=q(ic); m=len(gy)//b; r=lambda v: v[:m*b].reshape(m,b).mean(1); gx,gy,hx,hy=r(gx),r(gy),r(hx),r(hy)
                k=np.where((gy>1.2)&(gx<.22*gy)&(hx>.45*hy))[0]
                if len(k)>=2: A.setdefault(yan,[]).append((i/60,int(k.min()*b),int(k.max()*b+b),len(k)))
        i+=1
    print(f.split('/')[-1],flush=True)
    for y,L in A.items():
        s=[L[0]]
        for a in L[1:]+[(1e9,0,0,0)]:
            if a[0]-s[-1][0]>.25:
                if len(s)>1: print('   %s %.2f-%.2f s, rows %d-%d, up to %d blocks'%(y,s[0][0],s[-1][0],min(v[1] for v in s),max(v[2] for v in s),max(v[3] for v in s)),flush=True)
                s=[]
            s.append(a)
for f in sys.argv[1:]: bak(f)
