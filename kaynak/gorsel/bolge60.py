# finished cut-out clip -> film: 60 pictures a second, size and place in whole pixels of the plate, light and colour of the photo, so that no border shows.   bolge60.py name...
import sys,os,json,time; sys.path[:0]=['/opt/ad/src','/opt/ad/comp']
import numpy as np,cv2
from concurrent.futures import ThreadPoolExecutor
import ara
CL='/opt/ad/clip/'; G=cv2.GaussianBlur
def cutout(j,x,y,w,h): return np.clip(np.load(f'/opt/ad/sets/{j["k"]}.npy').astype('f4')[y:y+h,x:x+w],0,1)
DIS=None
def akis(a,b,k=.5):
    """dense movement from picture a to picture b (float 0..1), pixels"""
    global DIS
    if DIS is None: DIS=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    g=lambda q: cv2.resize((cv2.cvtColor(q.astype('f4'),cv2.COLOR_RGB2GRAY)*255).clip(0,255).astype('u1'),None,fx=k,fy=k,interpolation=cv2.INTER_AREA); F=DIS.calc(g(a),g(b),None); return cv2.resize(F,(a.shape[1],a.shape[0]),interpolation=cv2.INTER_LINEAR)/k
def yanlar(j,P,w,h):
    """sides of the cut-out where the photo goes on: left, top, right, bottom"""
    return j['x']>3,j['y']>3,j['x']+w<P.shape[1]-3,j['y']+h<P.shape[0]-3
def ss(u): u=np.clip(u,0,1); return u*u*(3-2*u)
def uzak(X,Y,w,h,yan):
    """distance (inside positive) to the nearest side where the photo goes on"""
    d=np.full(X.shape,1e6,'f4')
    for on,q in zip(yan,(X,Y,w-1-X,h-1-Y)):
        if on: d=np.minimum(d,q)
    return d
IC,DIS_,KE=150,300,140      # over how many pixels the movement at the edge fades out: inside the clip, outside in the photo, towards the edge of the photo
def kenar(V,a0,fit,D,yan,j,P,x,y,dur=(),gec=None,uzun=45):
    """People move across the border of the cut-out. There half of the clip's movement is taken back and the photo around follows the other half, both fading out: shoulders and arms go on without a seam.
    gec: (left, top, right, bottom) the sides that people really cross ; at the others nothing is bent, so that lines of the room next to a moving head stay straight. None: all sides
    -> pictures (uint8), field for the photo around: (N,gh,gw,2) at 1/8 size, its rectangle on the plate"""
    h,w=a0.shape[:2]; X,Y=np.meshgrid(np.arange(w,dtype='f4'),np.arange(h,dtype='f4')); ic=min(IC,.36*min(w,h)); gec=yan if gec is None else tuple(bool(a and b) for a,b in zip(gec,yan)); pw,ph=P.shape[1],P.shape[0]
    ke=lambda a,b: np.minimum(np.minimum(ss((a+x)/KE),ss((pw-1-a-x)/KE)),np.minimum(ss((b+y)/KE),ss((ph-1-b-y)/KE)))      # a shoulder that moves away from the edge of the photo would leave a gap there: towards that edge the photo stands still and the clip takes back all of the movement
    m=(1-.5*ke(X,Y))*(1-ss((uzak(X,Y,w,h,gec)-22)/(ic-22)))
    C=[np.clip(fit(q.astype('f4')/255)+D,0,1) for q in V]; L=[]
    for q in C: F=akis(a0,q); L.append(np.dstack([G(cv2.medianBlur(F[:,:,c].astype('f4'),5),(0,0),9) for c in(0,1)]))
    # an arm that sweeps past the border is not a shoulder that shifts: its long way (more than uzun px) is left to the clip alone. A whole body that leans far needs a larger uzun, or it tears apart at the border
    kisa=lambda f: f*G(1-ss((np.hypot(f[:,:,0],f[:,:,1])-uzun)/30),(0,0),12)[:,:,None]
    N=len(L); L=[kisa(.25*L[max(i-1,0)]+.5*L[i]+.25*L[min(i+1,N-1)]) for i in range(N)]; r=m>.45; mv=np.percentile([np.percentile(np.hypot(f[...,0],f[...,1])[r],98) for f in L],[50,100]) if r.any() else (0,0)
    R0,R1,R2,R3=max(0,x-(DIS_ if yan[0] else 0)),max(0,y-(DIS_ if yan[1] else 0)),min(P.shape[1],x+w+(DIS_ if yan[2] else 0)),min(P.shape[0],y+h+(DIS_ if yan[3] else 0)); gw,gh=(R2-R0+7)//8+1,(R3-R1+7)//8+1
    gx,gy=np.meshgrid(R0+8.*np.arange(gw,dtype='f4')-x,R1+8.*np.arange(gh,dtype='f4')-y); e=20.; cx,cy=np.clip(gx,e,w-1-e).astype('f4'),np.clip(gy,e,h-1-e).astype('f4'); d=-uzak(gx,gy,w,h,yan); b=.5*ke(gx,gy)*(1-ss(d/DIS_)); far=np.clip(d/70,0,1); b=b if gec==tuple(yan) else b*(1-ss((uzak(gx,gy,w,h,gec)-22)/(ic-22)))
    for u0,v0,u1,v1 in dur: b=b*np.clip(np.maximum(np.maximum(u0-gx-x,gx+x-u1),np.maximum(v0-gy-y,gy+y-v1))/12,0,1)      # table, glass, … in the photo: they stand still whatever moves behind them
    O=[]; B=np.zeros((N,gh,gw,2),'f4'); hx,hy=((X+x-R0)/8).astype('f4'),((Y+y-R1)/8).astype('f4'); wt=1-ss((uzak(X,Y,w,h,yan)-6)/(ic-6)); lo=lambda a: cv2.resize(G(cv2.resize(a,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA),(0,0),7),(w,h),interpolation=cv2.INTER_LINEAR)
    for i,(q,f) in enumerate(zip(C,L)):
        g=cv2.remap(f,cx,cy,cv2.INTER_LINEAR); g=G(g,(0,0),1.2)*(1-far[:,:,None])+G(g,(0,0),6)*far[:,:,None]; B[i]=g*b[:,:,None]
        o=cv2.remap(q,(X+f[:,:,0]*m).astype('f4'),(Y+f[:,:,1]*m).astype('f4'),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
        k=cv2.remap(B[i],hx,hy,cv2.INTER_LINEAR); a=cv2.remap(a0,X-k[:,:,0],Y-k[:,:,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); e_=a-np.clip(o,0,1); es=np.exp(-(np.abs(G(e_,(0,0),1.5)).mean(2)/.10)**2).astype('f4'); o=o+lo(e_*es[:,:,None])/(lo(es)+.06)[:,:,None]*wt[:,:,None]      # colour of the photo, measured only where both show the same thing
       
        z=ss((uzak(X+f[:,:,0]*m,Y+f[:,:,1]*m,w,h,yan)-1)/16)[:,:,None]; o=o*z+a*(1-z); O.append((np.clip(o,0,1)*255+.5).astype('u1'))      # z: what would come from beyond the clip is taken from the photo
    print('  movement at the edge: usual %.1f, most %.1f px'%tuple(mv)); return np.array(O),B,(R0,R1,R2,R3)
SURE=None
def sure(n):
    """seconds the shot needs this clip (with the cross-fade into the next shot), None: not used in a film"""
    global SURE
    if SURE is None:
        import filmler; SURE={}
        for i in range(1,15):
            L=getattr(filmler,f'F{i}')().shots
            for q,nx in zip(L,L[1:]+[None]):
                for a in getattr(q[2],'klip',()): SURE[a]=q[1]-q[0]+(nx[3][1] if nx and len(nx)>3 and nx[3][0]=='x' else 0)
    return SURE.get(n)
def make(n,th=4,up=None):
    j=json.load(open(CL+n+'.json')); V=np.load(CL+n+'.npy'); import parca; q=parca.P.get(n,{})
    if q.get('durgun'):      # rectangles x0,y0,x1,y1 in clip pixels where nothing may move (a thing at the edge that rose and sank): they stay as in the first picture, soft edge outside the edge of the clip
        V=np.array(V); A0=V[0].astype('f4')
        for x0,y0,x1,y1 in q['durgun']:
            X_,Y_=np.arange(V.shape[2]),np.arange(V.shape[1]); r=lambda t,a,b,n: np.clip(np.minimum((t-a+1)/14 if a>0 else 1.,(b-t)/14 if b<n else 1.),0,1); mm=(r(Y_,y0,y1,V.shape[1])[:,None]*r(X_,x0,x1,V.shape[2])[None])[:,:,None]; mm=(mm*mm*(3-2*mm)).astype('f4')[y0:y1,x0:x1]
            for i in range(1,len(V)): V[i,y0:y1,x0:x1]=(V[i,y0:y1,x0:x1]*(1-mm)+A0[y0:y1,x0:x1]*mm+.5).astype('u1')
    if q.get('sil'): import klipsil; V=klipsil.sil(V,**q['sil'])      # an invented print comes off the cloth
    if q.get('kal'): import yerinde; V=yerinde.kal(V,**q['kal'])      # somebody at the edge keeps to a good stretch of the clip
    if q.get('uc'): import yerinde; V=yerinde.uc(V,**q['uc'])      # a dark thing that sticks out behind a sleeve goes away
    if q.get('don'): import yerinde; V=yerinde.don(V,**q['don'])      # something goes wrong later on: the clip comes to rest before that and runs softly back
    if q.get('boya'): import boya; V=boya.boya(np.array(V),**q['boya'])      # cloth that came into sight in a wrong colour
    if q.get('alev'): import alev; V=alev.yak(V,alev.kes(j),**q['alev']); j['serbest']=False      # a fire: the drift of the camera comes out, only the fire goes into the photo
    if q.get('duzle'): import yerinde; V=np.array(V); V=np.stack([(yerinde.duzle(z,*q['duzle'])+.5).clip(0,255).astype('u1') for z in V])      # the edge of a frame that had a bump in the photo
    if q.get('net'): import netlik; V=netlik.esitle(np.array(V),j['fps'])      # a face that turns quickly stays as sharp as in the calm pictures around
    V0=V[0]; V=V[q.get('bas',0):q.get('bit',10**6)+1][::-1 if q.get('ters') else 1]; j['serbest']=q.get('serbest',j.get('serbest',True))      # adim: steps that are longer than one picture, {picture: length} (adim.py) ; bas, bit: first and last picture that are used ; ters: played backwards (a smile that fades becomes one that begins) ; serbest=False: the border stands still, simply laid in
    tz=np.r_[0,np.cumsum([q.get('adim',{}).get(i,1) for i in range(len(V)-1)])].astype('f8'); S=q.get('sure') or sure(n); f0=j['fps']; j['fps']=f0*min(1.,tz[-1]/f0/S) if S else f0; s=j['w']/j['W']; x,y=int(round(j['x'])),int(round(j['y'])); w=int(round(j['W']*s)); P=np.load(f'/opt/ad/sets/{j["k"]}.npy',mmap_mode='r'); h=min(int(round(j['H']*s)),P.shape[0]-y); w=min(w,P.shape[1]-x); t0=time.time()
    X,Y=np.meshgrid(((np.arange(w,dtype='f4')+.5+x-j['x'])/s-.5),((np.arange(h,dtype='f4')+.5+y-j['y'])/s-.5)); fit=(lambda a: a[:h,:w]) if abs(s-1)<1e-3 and x==j['x'] and y==j['y'] else (lambda a: cv2.remap(a if s>.85 else G(a,(0,0),.36/s),X,Y,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE))
    # light and colour: the first picture of the clip is the photo; whatever differs there in the large is taken off everywhere
    a0=cutout(j,x,y,w,h); b0=fit(V0.astype('f4')/255); lo=lambda a: G(a,(0,0),38); D=lo(a0)-lo(b0); B=None
    dt=fit_sharp(a0,b0); gec=q.get('gec')
    if q.get('govde'):      # a body that leans far goes on below the clip as a layer of its own (govde.py): the clip grows downwards and its lower border stands still
        import govde; V,g_=govde.uzat([np.clip(fit(v.astype('f4')/255)+D,0,1) for v in V],P,x,y,w,h,q['govde']); yy=np.arange(g_.H,dtype='f4')[:,None,None]; dt=dt*(1-.6*ss((yy-h+40)/40)); h=g_.H; a0=cutout(j,x,y,w,h); fit=lambda a: a; D=np.zeros((h,w,1),'f4'); gec=tuple((1,1,1) if gec is None else gec)[:3]+(0,)
    if j.get('serbest',True): V,B,rc=kenar(V,a0,fit,D,yanlar(j,P,w,h),j,P,x,y,q.get('dur',()),gec,q.get('uzun',45)); fit=lambda a: a; D=D*0
    ara.IZ=[]; W_=ara.retime(V,j['fps'],60,t=tz,th=th) if j['fps']<59 else V; L=sorted(((round(e,2),a,b) for e,a,b in ara.IZ),reverse=True); ara.IZ=None
    if L and L[0][0]>.2: print('  SEEN DOUBLE in',sum(l[0]>.2 for l in L),'in-between pictures, strongest (how strong, x, y):',L[:3],'-> cifte.py',flush=True)
    if B is not None: q=np.interp(np.arange(len(W_))*j['fps']/60,tz,np.arange(len(tz))); i0=np.floor(q).astype(int); i1=np.minimum(i0+1,len(B)-1); u=(q-i0)[:,None,None,None]; np.save(CL+n+'_60f.npy',(B[i0]*(1-u)+B[i1]*u).astype('f2'))
    if up is not None: W_=up(W_)
    o=np.lib.format.open_memmap(CL+n+'_60.npy','w+','u1',(len(W_),h,w,3))
    for i,q in enumerate(W_): p=fit(q.astype('f4')/255)+D; p=p+(p-G(p,(0,0),1.1))*dt; o[i]=(np.clip(p,0,1)*255+.5).astype('u1')
    q=parca.P.get(n,{}); e=dict(isik=alev.isik(o,j,x,y,**q['alev'])) if q.get('alev',{}).get('duvar') else {}; e.update({'uzat':dict(q['uzat'],k=j['k'])} if q.get('uzat') else {})
    if 'yum' in q: e['feather']=q['yum']      # soft edge of the cut-out in pixels of the plate (usual 34)
    o.flush(); json.dump(dict(x=x,y=y,w=w,h=h,k=j['k'],tam=bool(S),**e,**({'alan':[int(v) for v in rc]} if B is not None else {})),open(CL+n+'_60.json','w')); print('B60',n,o.shape,'speed %.2f'%(j['fps']/f0),'tone %.3f'%np.abs(D).mean(),'sharpen %.2f'%np.max(dt),'%.0fs'%(time.time()-t0),flush=True)
def fit_sharp(a,b,top=.9):
    """how much fine detail the clip lost against the photo -> strength of a mild sharpening"""
    e=lambda q: float(np.std((q-G(q,(0,0),1.1))[24:-24,24:-24])); r=e(a)/max(e(b),1e-5); return float(np.clip((r-1)*.8,0,top))
if __name__=='__main__':
    for n in sys.argv[1:]: make(n)
    print('B60DONE',flush=True)
