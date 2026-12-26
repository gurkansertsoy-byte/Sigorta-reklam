# a clip of a fire whose camera drifts: every picture is laid back on the photo by the still things in it (pan, hob, heater, window frame), and only the fire, its smoke and its light go into the photo.
# used by bolge60.py for the entries of parca.py that have  alev=dict(sabit=[(x0,y0,x1,y1), …] still things, mer=, yari=, … see yak, tut=[(x0,y0,x1,y1,softness), …] what stays photo)      pixels of the clip
import numpy as np,cv2
G=cv2.GaussianBlur
def _e(a): a=G(a,(0,0),1.2); return np.log1p(cv2.magnitude(cv2.Sobel(a,cv2.CV_32F,1,0),cv2.Sobel(a,cv2.CV_32F,0,1)))
def ayar(V,sabit):
    """affine maps picture 0 -> picture i, measured on the outlines of the still things, smoothed over time"""
    h,w=V.shape[1:3]; m=np.zeros((h,w),'u1')
    for x0,y0,x1,y1 in sabit: m[y0:y1,x0:x1]=255
    g=[_e(cv2.cvtColor(q,cv2.COLOR_RGB2GRAY).astype('f4')) for q in V]; M=np.eye(2,3,dtype='f4'); R=[M.copy()]; c=[1.]
    for q in g[1:]:
        try: k,M=cv2.findTransformECC(g[0],q,M,cv2.MOTION_AFFINE,(3,120,1e-6),m,5)
        except cv2.error: k=0.; M=R[-1].copy()
        R.append(M.copy()); c.append(k)
    R=np.array(R); c=np.array(c); P=np.array([[0,0,1],[w,0,1],[0,h,1],[w,h,1]],'f4').T; Q=np.array([r@P for r in R]).reshape(len(R),-1)      # smooth the way of the four corners, not the numbers of the matrix
    n=np.arange(len(R)); S=np.stack([np.polyval(np.polyfit(n,q,4,w=np.maximum(c,.05)),n) for q in Q.T],1).reshape(-1,2,4); S-=S[:1]-P[None,:2]
    print('  drift of the camera taken out: corners up to %.0f px, fit %.2f, off the smooth way by %.1f px'%(np.abs(S-P[None,:2]).max(),c.min(),np.abs(Q.reshape(-1,2,4)-S).mean()),flush=True)
    return np.array([(np.linalg.lstsq(P.T,s.T,rcond=None)[0]).T for s in S],'f4')
def kes(j):
    """the cut-out of the photo in the size of the clip (as in bolge.py)"""
    im=np.clip(np.load(f'/opt/ad/sets/{j["k"]}.npy').astype('f4'),0,1); s=j['w']/j['W']; X,Y=np.meshgrid((np.arange(j['W'],dtype='f4')+.5)*s-.5+j['x'],(np.arange(j['H'],dtype='f4')+.5)*s-.5+j['y'])
    return np.clip(cv2.remap(im if s<=1.05 else G(im,(0,0),.45*s),X,Y,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),0,1)
def yak(V,a0,sabit,mer=None,yari=None,ic=.5,ust=30,tut=(),duvar=None,cam=None,on=()):
    """V clip (uint8), a0 the same cut-out of the photo (0..1) -> clip (uint8) that equals the photo at its border.
    mer: middle of the fire ; yari: how far its light reaches (left, top, right, bottom): full up to the part ic of the way, then fading out round, like a pool of light ; the flames themselves are always whole ; ust: soft end of the flames at the top border
    cam: window panes (outlines) instead of mer and yari: only what is seen through them comes from the clip ; on: outlines of things in front of the panes, they stay photo"""
    h,w=V.shape[1:3]; M=ayar(V,sabit); s=lambda u: (lambda q: q*q*(3-2*q))(np.clip(u,0,1)); X,Y=np.meshgrid(np.arange(w,dtype='f4'),np.arange(h,dtype='f4'))
    if cam:
        dolu=lambda L: (lambda b: ([cv2.fillPoly(b,[np.round(np.array(p,'f4')*4).astype('i4')],255) for p in L],G(cv2.resize(b,(w,h),interpolation=cv2.INTER_AREA).astype('f4')/255,(0,0),1.6))[1])(np.zeros((h*4,w*4),'u1'))
        b=np.clip(dolu(cam)*2-1,0,1)*(1-np.clip(dolu(on)*2,0,1)); m=np.ones((h,w),'f4')
    else:
        dx,dy=X-mer[0],Y-mer[1]; r=np.hypot(dx/np.where(dx<0,yari[0],yari[2]),dy/np.where(dy<0,yari[1],yari[3])); m=(.5+.5*np.cos(np.pi*np.clip((r-ic)/(1-ic),0,1))).astype('f4'); b=s((np.minimum(X,w-1-X)-2)/24)*s((Y-2)/ust)*s((h-1-Y-2)/24)
    for x0,y0,x1,y1,k in tut: b=b*s(np.maximum(np.maximum(x0-X,X-x1),np.maximum(y0-Y,Y-y1))/k)
    lo=lambda q: G(q,(0,0),30); D=lo(a0)-lo(V[0].astype('f4')/255); O=[]
    for q,T in zip(V,M):
        p=np.clip(cv2.warpAffine(q.astype('f4')/255,T,(w,h),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)+D,0,1); g=cv2.warpAffine(np.ones((h,w),'f4'),T,(w,h),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP); g=s(G(cv2.erode(g,np.ones((9,9),'u1')),(0,0),6)*2-1)
        a=s((p[:,:,1]-.60)/.22)*s((p[:,:,0]-.86)/.10)*s((p[:,:,0]-p[:,:,2]-.10)/.15); a=np.maximum(a,s((p.min(2)-.80)/.1)*s((G(a,(0,0),14)-.10)/.15)); a=np.clip(G(cv2.dilate(a.astype('f4'),np.ones((5,5),'u1')),(0,0),2.5)*1.1,0,1)      # flames: yellow, or white right next to yellow
        k=((1-(1-m)*(1-a))*b*g)[:,:,None]; O.append((np.clip(a0*(1-k)+p*k,0,1)*255+.5).astype('u1'))
    return np.array(O)
def isik(O,j,x,y,mer,yari,ic,duvar,**e):
    """what the fire does to the wall beside it (patch duvar, pixels of the clip): light per picture against the photo, and the pool of light in pixels of the plate -> for s_alev in comp/foto.py, which lets the light run on in the photo around the cut-out"""
    s=j['w']/j['W']; x0,y0,x1,y1=[int(round(v*s)) for v in duvar]; q=np.asarray(O[:,y0:y1,x0:x1],'f4'); q=np.median(q.reshape(len(q),-1,3),1); L=q/np.maximum(q[:1],8); L=G(L[:,None],(1,0),sigmaX=1,sigmaY=2.)[:,0]
    r=lambda X,Y: float(np.hypot((X-mer[0])/(yari[0] if X<mer[0] else yari[2]),(Y-mer[1])/(yari[1] if Y<mer[1] else yari[3]))); m=.5+.5*np.cos(np.pi*np.clip((r((duvar[0]+duvar[2])/2,(duvar[1]+duvar[3])/2)-ic)/(1-ic),0,1))
    return dict(mer=[j['x']+mer[0]*s,j['y']+mer[1]*s],yari=[v*s for v in yari],ic=ic,L=np.round(1+(L-1)/max(m,.3),3).tolist())
