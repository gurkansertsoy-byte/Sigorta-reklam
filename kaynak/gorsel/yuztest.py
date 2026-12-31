# Does every face stay the same face?  A head that turns fast loses it: hair and outline stay where they are, eyes, nose and mouth slide over the head.  Every face is followed picture by picture (478 points, mediapipe).
#   yuztest.py film nr…  [dir]        every face of these films (dir: out/son or out) ; result also in out/yuz/ozet.json
#   yuztest.py klip name…             the raw clips before they go into a film
# turn/nod/lean: how far the head moves in the shot (degrees) ; speed: fastest turn (degrees a second) ; shape: how far the hard parts of the face (bridge of the nose, corners of the eyes, forehead, temples) leave their places against each other, % of the width of the face ; slide: how fast they do it, % a second
import sys,os,json; sys.path[:0]=['/opt/ad/src','/opt/ad/comp']
import numpy as np,cv2
from scipy.ndimage import gaussian_filter1d as G1, median_filter as MF
cv2.setNumThreads(2); HIZ,DONUS=60.,20.      # above this a face is looked at by eye: speed, turn
# where the faces are half a second after the shot begins: x, y of the upper left corner, width, in pixels of the film
YUZ={'f1_berberb':dict(berber=(437,738,152)),'f1_aile':dict(cocuk=(507,823,95),anne=(708,960,106),baba=(332,893,124)),'f1_araba':dict(kadin=(773,713,146)),'f2_cekici':dict(adam=(710,869,168)),'f14_ekip':dict(kadin=(253,1137,165),adam=(664,1099,200)),'f14_isci':dict(yasli=(103,1096,205),genc=(447,1142,205),usta=(776,1134,200)),
 'f3_aile':dict(adam=(651,957,154),kadin=(300,972,134)),'f4_kepenk':dict(kadin=(638,917,166)),'f4_dukkan':dict(kadin=(194,1013,157),adam=(736,982,174)),'f5_muayene':dict(adam=(752,866,251),doktor=(211,869,215)),
 'f5_erkek':dict(adam=(448,851,216)),'f5_kadin':dict(kadin=(472,852,189)),'f5_cift':dict(kadin=(605,864,143),adam=(391,790,155)),'f5_uc':dict(bebek=(462,1051,159),anne=(633,1037,201),baba=(240,885,228)),
 'f5_dort':dict(kiz=(418,988,169),anne=(614,866,186),oglan=(767,1041,169),baba=(192,834,206)),'f5_kontrol':dict(hemsire=(213,955,167),kadin=(526,1056,163),adam=(744,837,181)),'f6_kapi':dict(adam=(507,839,90)),
 'f7_telefon':dict(adam=(389,895,341)),'f8_ucgen':dict(adam=(471,797,170)),'f8_ara112':dict(kadin=(424,855,197)),'f8_acente':dict(adam=(413,840,253)),'f9_duzen':dict(kadin=(309,1085,185),adam=(515,939,215)),
 'f10_cift':dict(kadin=(355,918,201),adam=(559,885,216)),'f10_hamile':dict(kadin=(498,836,252)),'f10_bebek':dict(anne=(330,1041,269),baba=(584,908,240),bebek=(611,1379,143)),
 'f11_vapur':dict(kadin=(461,1042,152),adam=(599,842,161)),'f11_masa':dict(adam=(695,997,187),kadin=(270,1011,156)),'f12_bisiklet':dict(kiz=(417,1003,115),baba=(627,869,136)),
 'f12_cizgi':dict(kiz=(428,1217,208),anne=(656,998,202),baba=(873,1358,235)),'f12_sofra':dict(kiz=(608,1122,140),anne=(782,1038,160),baba=(354,992,176),nine=(129,1070,138)),
 'f13_cekici2':dict(sofor=(443,1000,210))}
yuzler=lambda k: YUZ.get(k) or YUZ.get(k[:-1]) or {}      # the quiet version of a clip has an s at the end of its name
SERT=[168,6,197,195,5,4,1,2,98,327,33,133,362,263,10,151,9,8,109,338,67,297,103,332,54,284,21,251,162,389,127,356,234,454,93,323]
_l=None
def bul(a,cx,cy,w,tol=.62):
    """the face nearest to cx,cy with about the width w in the RGB picture a -> its points in pixels, pose, blink 0..1, open mouth 0..1"""
    global _l; import mediapipe as mp
    if _l is None:
        from mediapipe.tasks import python as T; from mediapipe.tasks.python import vision as V; _l=V.FaceLandmarker.create_from_options(V.FaceLandmarkerOptions(base_options=T.BaseOptions('/opt/ad/mp/face_landmarker.task'),num_faces=3,min_face_detection_confidence=.2,min_face_presence_confidence=.2,output_face_blendshapes=True,output_facial_transformation_matrixes=True))
    for k in (2.1,2.8,1.6):
        s=w*k; x0,y0=cx-s/2,cy-s/2; r=cv2.warpAffine(a,np.float32([[448/s,0,-x0*448/s],[0,448/s,-y0*448/s]]),(448,448),flags=cv2.INTER_CUBIC if s<448 else cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE); d=_l.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(r))); best=None
        for i,l in enumerate(d.face_landmarks):
            P=np.array([(p.x,p.y,p.z) for p in l],'f4')*s; P[:,0]+=x0; P[:,1]+=y0; b=max(np.ptp(P[:,0]),np.ptp(P[:,1])); m=P[:,:2].mean(0); q=np.hypot(m[0]-cx,m[1]-cy)/w+abs(np.log(b/w/1.05))*.5
            if (best is None or q<best[0]) and q<tol: B={c.category_name:c.score for c in d.face_blendshapes[i]}; best=(q,P,np.array(d.facial_transformation_matrixes[i],'f4'),(B['eyeBlinkLeft']+B['eyeBlinkRight'])/2,B['jawOpen'])
        if best: return best[1:]
def izle(al,n,cx,cy,w,i0=0):
    """follows one face through the pictures al(0..n-1), from picture i0 to both ends"""
    P=np.full((n,478,3),np.nan,'f4'); M=np.full((n,4,4),np.nan,'f4'); g=np.full((n,2),np.nan,'f4'); b=(cx,cy,w)
    for yol in (range(i0,n),range(i0-1,-1,-1)):
        if yol.step<0 and np.isfinite(P[i0,0,0]): m=P[i0,:,:2].mean(0); b=(m[0],m[1],max(np.ptp(P[i0,:,0]),np.ptp(P[i0,:,1]))/1.05)
        cx,cy,w=b
        for i in yol:
            r=bul(al(i),cx,cy,w,.75 if i==i0 else .62)
            if r is None: continue
            P[i],M[i]=r[:2]; g[i]=r[2:]; m=P[i,:,:2].mean(0); cx,cy=.4*cx+.6*m[0],.4*cy+.6*m[1]; w=.8*w+.2*max(np.ptp(P[i,:,0]),np.ptp(P[i,:,1]))/1.05
    return P,M,g
def benzet(a,b):
    ma,mb=a.mean(0),b.mean(0); u,s,vt=np.linalg.svd((a-ma).T@(b-mb)); D=np.diag([1,1,np.sign(np.linalg.det(vt.T@u.T))]); R=vt.T@D@u.T; k=(s*np.diag(D)).sum()/((a-ma)**2).sum(); return k*a@R.T+mb-k*R@ma
def olc(P,M,g,fps):
    """-> dict, or None if the face was found in too few pictures (seen from the side or from behind)"""
    ok=np.isfinite(P[:,0,0]); n=len(P); i=np.where(ok)[0]
    if len(i)<max(12,.35*n): return None
    c=P[i,:,:2].mean(1); b=np.ptp(P[i,:,1],axis=1); c0,b0=MF(c,(9,1)),MF(b,9); i=i[(np.linalg.norm(c-c0,axis=1)<.25*b0)&(np.abs(np.log(b/b0))<.2)]      # a picture in which the finder took a neighbour's face
    P,M,g=P[i],M[i],g[i]; sg=2. if fps>30 else 1.5; R=M[:,:3,:3]; R=R/np.linalg.norm(R,axis=1,keepdims=True); f=lambda a: G1(MF(np.degrees(np.unwrap(a)),5),sg); y,p,r=f(np.arctan2(R[:,0,2],R[:,2,2])),f(np.arcsin(np.clip(-R[:,1,2],-1,1))),f(np.arctan2(R[:,1,0],R[:,1,1])); dt=np.gradient(i/fps); v=np.sqrt(np.gradient(y)**2+np.gradient(p)**2+np.gradient(r)**2)/dt
    X=P[:,SERT].astype('f8'); w=np.median(np.linalg.norm(P[:,234]-P[:,454],axis=1)); m=X[len(X)//2]
    for _ in range(3): Y=np.array([benzet(a,m) for a in X]); m=np.median(Y,0)
    Y=G1(MF(Y,(5,1,1)),sg,axis=0); s=np.sqrt(((np.linalg.norm(Y-np.median(Y,0),axis=2)/w*100)**2).mean(1)); k=np.sqrt((np.linalg.norm(np.gradient(Y,axis=0),axis=2)**2).mean(1))/w*100/dt; b=g[:,0]
    return dict(turn=float(np.ptp(y)),nod=float(np.ptp(p)),lean=float(np.ptp(r)),speed=float(v.max()),at=float(i[v.argmax()]/fps),shape=float(np.percentile(s,95)),slide=float(np.percentile(k,98)),blinks=int(((b[1:]>.5)&(b[:-1]<=.5)).sum()),mouth=float(np.ptp(g[:,1])),found=float(ok.mean()))
def satir(n,q): return '%-26s seen from the side or behind: look by eye'%n if q is None else '%-26s turn %3.0f nod %3.0f lean %3.0f | speed %4.0f at %5.2f s | shape %5.2f slide %5.1f | blinks %d mouth %.2f | found %3.0f%% %s'%(n,q['turn'],q['nod'],q['lean'],q['speed'],q['at'],q['shape'],q['slide'],q['blinks'],q['mouth'],100*q['found'],'  <-- LOOK' if q['speed']>HIZ or q['turn']>DONUS else '')
def film(nr,yer='out/son'):
    import filmler; F=getattr(filmler,f'F{nr}')(); c=cv2.VideoCapture(f'/opt/ad/{yer}/{F.name}.mp4'); O={}; L=F.shots
    for h,nx in zip(L,L[1:]+[None]):
        K=[k for k in (getattr(h[2],'klip',()) or ()) if yuzler(k)]
        if not K: continue
        x=h[3][1] if len(h)>3 and h[3][0]=='x' else 0; a0,a1=int((h[0]+x)*60)+1,int(round(h[1]*60)); c.set(cv2.CAP_PROP_POS_FRAMES,a0); B=[]
        for i in range(a0,a1):
            ok,z=c.read()
            if not ok: break
            B.append(z[600:1700,:,::-1].copy())
        for k in K:
            for who,(X,Y,w) in yuzler(k).items():
                P,M,g=izle(lambda i:B[i],len(B),X+w/2,Y+w/2-600,w,min(max(0,27-int(x*60)),len(B)-1)); q=olc(P,M,g,60)
                if q: q['at']+=a0/60
                O[f'{nr} {k} {who}']=q; print(satir(f'{nr} {k} {who}',q),flush=True)
    return O
def klip(n):
    import parca; A=np.load(f'/opt/ad/clip/{n}.npy',mmap_mode='r'); q=parca.P[n]; s=q['w']/q['W']; z=1080/1188*1.05; O={}
    for who,(x,y,w) in yuzler(n).items(): r=olc(*izle(lambda i:np.asarray(A[i]),len(A),((x+w/2-540)/z+594-q['x'])/s,((y+w/2-960)/z+1056-q['y'])/s,w/z/s,min(12,len(A)-1)),24); O[who]=r; print(satir(n+' '+who,r),flush=True)
    return O
if __name__=='__main__':
    if sys.argv[1]=='klip': [klip(n) for n in sys.argv[2:]]
    else:
        a=sys.argv[2:]; yer=a.pop() if a and not a[-1].isdigit() else 'out/son'; f='/opt/ad/out/yuz/ozet.json'; os.makedirs('/opt/ad/out/yuz',exist_ok=True)
        for nr in map(int,a or range(1,14)): O=film(nr,yer); T=json.load(open(f)) if os.path.exists(f) else {}; T={k:v for k,v in T.items() if not k.startswith(f'{nr} ')}; T.update(O); json.dump(T,open(f,'w'),indent=1)
