# round car emblem -> plain round badge: the ring stays, the sign inside becomes smooth metal:  amblem2.py [-t] file cx cy rx ry inner ...
import sys,cv2,numpy as np,shutil,os
a=sys.argv[1:]; test=a[0]=='-t'; a=a[test:]; R=[]
while a:
    f,cx,cy,rx,ry,t=a[0],*map(float,a[1:6]); a=a[6:]; q=cv2.imread(f).astype('f4'); h,w=q.shape[:2]; Y,X=np.mgrid[:h,:w].astype('f4'); r=np.hypot((X-cx)/rx,(Y-cy)/ry); m=np.clip((t-r)/.16+.5,0,1); d=(r<t).astype('f4'); s=max(rx,ry)*.8
    b=cv2.GaussianBlur(q*d[:,:,None],(0,0),s)/(cv2.GaussianBlur(d,(0,0),s)[:,:,None]+1e-4); sh=1+.22*np.clip((cy-Y)/ry,-1,1)*(r<1.2); o=q*(1-m[:,:,None])+b*sh[:,:,None]*m[:,:,None]; o=np.clip(o+.5,0,255).astype('u1')
    x0,y0=int(cx-34),int(cy-26); R.append(np.vstack([cv2.resize(z[max(0,y0):y0+52,max(0,x0):x0+68].astype('u1'),(408,312),interpolation=cv2.INTER_CUBIC) for z in(q,o)]))
    if not test:
        k=f[:-4]+'_marka.png'
        if not os.path.exists(k): shutil.copy2(f,k)
        cv2.imwrite(f,o)
cv2.imwrite('/opt/ad/out/w.jpg',np.hstack(R),[1,94])
