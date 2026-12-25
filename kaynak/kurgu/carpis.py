# real collisions. Every car is ONE rigid layer cut from a photo; it stands on the road in metres and is seen by the photo's own camera, so it can drive, brake, turn and crash without anything sliding inside it.
import sys; sys.path.insert(0,'/opt/ad/comp')
import numpy as np,cv2,math,os,json
from scipy.optimize import least_squares
from scipy.interpolate import LinearNDInterpolator,NearestNDInterpolator
W,H=1080,1920
lin=lambda x: np.power(np.clip(x,0,1),2.2)
gam=lambda x: np.power(np.clip(x,0,None),1/2.2)
def rd(f): return cv2.imread(f)[:,:,::-1].astype('f4')/255
# ---------- camera of the photo: ground plane Y=0, camera at (0,h,0), looks along +Z and th radians down
class Kam:
    def __init__(s,f,th,h,cx,cy,roll=0.): s.f,s.th,s.h,s.cx,s.cy,s.r=f,th,h,cx,cy,roll; c,q=math.cos(th),math.sin(th); s.R=np.array([[1,0,0],[0,-c,-q],[0,-q,c]])      # rows: right, down, forward
    def pr(s,P):
        P=np.asarray(P,float); q=(P-np.array([0,s.h,0]))@s.R.T; z=np.maximum(q[...,2],.05); u=s.f*q[...,0]/z; v=s.f*q[...,1]/z; c,k=math.cos(s.r),math.sin(s.r); return np.stack([s.cx+c*u-k*v,s.cy+k*u+c*v],-1)
    def gr(s,uv):
        """picture point -> (x,z) on the road"""
        uv=np.asarray(uv,float); a=uv[...,0]-s.cx; b=uv[...,1]-s.cy; c,k=math.cos(s.r),math.sin(s.r); u=(c*a+k*b)/s.f; v=(-k*a+c*b)/s.f; d=np.stack([u,v,np.ones_like(u)],-1)@s.R; t=-s.h/d[...,1]; return np.stack([d[...,0]*t,d[...,2]*t],-1)
# ---------- car: a = forward, b = left, c = up (metres), origin on the road under the middle of the car
def yer(P,pose,dip=(0,0,0)):
    """car -> world. pose: x,z,heading (0 = away from the camera, clockwise seen from above) ; dip: pitch (nose down +), roll (left side down +), lift -> moves the body on its springs, the wheels stay on the road"""
    x,z,y=pose; a,b,c=P[...,0],P[...,1],P[...,2]; w=np.clip((c-.34)/.34,0,1); p,r,l=dip; c=c+w*(-a*p-b*r+l); a=a+w*(P[...,2]-.4)*p; b=b+w*(P[...,2]-.4)*r; s,k=math.sin(y),math.cos(y); return np.stack([x+a*s-b*k,c,z+a*k+b*s],-1)
PROF={'hatch':[(.485,.20),(.500,.45),(.488,.70),(.455,.83),(.235,1.02),(.060,1.44),(-.130,1.50),(-.360,1.45),(-.478,1.02),(-.500,.60),(-.485,.28)],
      'sedan':[(.485,.20),(.500,.45),(.488,.68),(.455,.80),(.215,.98),(.045,1.40),(-.120,1.46),(-.290,1.40),(-.395,1.06),(-.480,1.00),(-.500,.70),(-.488,.28)],
      'suv':[(.485,.24),(.500,.55),(.490,.86),(.450,1.00),(.255,1.14),(.095,1.60),(-.120,1.68),(-.380,1.62),(-.480,1.10),(-.500,.70),(-.488,.32)]}
class Kaporta:
    """rough body surface that the photo is stretched over: points with outward directions"""
    def __init__(s,kind,L,B,Hh,n=46,m=11):
        q=np.array(PROF[kind],float); q[:,0]*=L; q[:,1]*=Hh/q[:,1].max(); d=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; u=np.linspace(0,d[-1],n); a=np.interp(u,d,q[:,0]); c=np.interp(u,d,q[:,1]); s.L,s.B,s.H=L,B,Hh
        hw=lambda c: B/2*(1-.24*np.clip((c-Hh*.62)/(Hh*.38),0,1)); ta=np.gradient(a); tc=np.gradient(c); P=[]; N=[]
        for i in range(n):
            for v in np.linspace(-1,1,m): k=1-.10*abs(v)**4*(1 if a[i]>.40*L or a[i]<-.44*L else 0); P.append((a[i]*k,v*hw(c[i]),c[i])); l=math.hypot(ta[i],tc[i])+1e-9; N.append((-tc[i]/l*-1,0,ta[i]/l*-1))
        top=np.array([(x,y) for x,y in zip(a,c)]); A=np.linspace(-.485*L,.485*L,30)
        for x in A:
            i=np.argmin(np.abs(top[:,0]-x)+(top[:,1]<.5*Hh)*9); t=top[i,1]
            for y in np.linspace(.20,t,9):
                for e in(-1,1): P.append((x*(1-.02*(abs(x)>.46*L)),e*hw(y),y)); N.append((0,e,.15 if y>Hh*.62 else 0))
        s.P=np.array(P); s.N=np.array(N)
    def vis(s,cam,pose):
        w=yer(s.P,pose); o=yer(np.zeros((1,3)),pose)[0]; n=yer(s.N,(0,0,pose[2]))-0; n[:,1]=s.N[:,2]; d=np.array([0,cam.h,0])-w; return (n*d).sum(1)>.06*np.linalg.norm(d,axis=1)
def warp(src,dst,x0,y0,x1,y1,step=12):
    """smooth map from picture dst back to picture src through scattered points ; returns two maps for the box"""
    M,_=cv2.findHomography(dst.astype('f8'),src.astype('f8'),0); X,Y=np.meshgrid(np.arange(x0,x1+step,step,dtype='f8'),np.arange(y0,y1+step,step,dtype='f8')); g=np.stack([X.ravel(),Y.ravel()],1); hom=lambda p: (lambda q: q[:,:2]/q[:,2:])(np.c_[p,np.ones(len(p))]@M.T); r=src-hom(dst); d=dst+np.random.default_rng(0).normal(size=dst.shape)*.01
    v=LinearNDInterpolator(d,r)(g); b=np.isnan(v[:,0]); v[b]=NearestNDInterpolator(d,r)(g[b]); v=v.reshape(X.shape+(2,)).astype('f4'); v=cv2.GaussianBlur(v,(0,0),1.1); o=hom(g).reshape(X.shape+(2,)).astype('f4')+v; h,w=y1-y0,x1-x0
    A=np.array([[1/step,0,0],[0,1/step,0]],'f4'); return [cv2.warpAffine(o[:,:,i],A,(w,h),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE) for i in(0,1)]
class Araba:
    """img: photo (display values) in plate pixels ; al: cut-out mask ; yol: the same view without cars ; pose: where the car stands in the photo"""
    def __init__(s,cam,kind,dim,pose,img,al,yol,wheels=(),r=.31,hasar=None,ezik=None,golge=True,diger=None):
        s.cam,s.pose0,s.r=cam,tuple(pose),r; s.g=Kaporta(kind,*dim); s.v=s.g.vis(cam,pose); s.P=s.g.P[s.v]; s.src=cam.pr(yer(s.P,pose)); s.tek=wheels; s.ezik=ezik or (lambda P,k: P*0)
        def cut(img,al):
            I=lin(img); B=lin(yol); a=al[:,:,None]; F=np.where(a>.5,I,0); e=np.clip((I-(1-a)*B)/np.maximum(a,.08),0,1); F=np.where(a>.96,I,np.where(a>.04,e,0)); 
            m=(a[:,:,0]>.75).astype('f4'); q=cv2.GaussianBlur(F*m[:,:,None],(0,0),3)/np.maximum(cv2.GaussianBlur(m,(0,0),3),1e-3)[:,:,None]; F=np.where(a>.96,F,F*.35+q*.65); return np.dstack([F*a,al]).astype('f4')
        ys,xs=np.where((al if hasar is None else np.maximum(al,hasar[-1][1]))>.004); X0,Y0,X1,Y1=max(0,xs.min()-24),max(0,ys.min()-24),min(al.shape[1],xs.max()+25),min(al.shape[0],ys.max()+25); s.o=np.array([X0,Y0],'f4'); k=np.s_[Y0:Y1,X0:X1]; full=yol; yol=yol[k]      # layers only as large as the car
        s.S=[cut(img[k],al[k])]
        for i,l in hasar or (): s.S.append(cut(i[k],l[k]))
        yol=full
        # what the car does to the road around it: soft shadow of an overcast sky (golge='gun'), or taken from the photo (wet road: shadow and mirror image; 'foto', diger = the other car's cut-out)
        s.R=None; s.isl=False; L_,B_,_=dim; K_=lambda gx,gy: np.array([(x*(L_/2+gx),y*(B_/2+gy),0) for x,y in((1,-1),(1,1),(-1,1),(-1,-1))]); fill=lambda P: cv2.fillConvexPoly(np.zeros(al.shape,'f4'),np.round(cam.pr(yer(P,pose))*16).astype('i4'),1.,cv2.LINE_AA,4); px=np.linalg.norm(cam.pr(yer(np.array([(.5,0,0.)]),pose))-cam.pr(yer(np.array([(-.5,0,0.)]),pose))); G=lambda q,m: cv2.GaussianBlur(q,(0,0),max(.6,px*m)); s.fp=K_(1.6,1.6)
        if golge=='gun' or golge is True:
            u=fill(K_(-.10,-.06)); v=fill(K_(-.30,-.22)); q=1-np.clip(.46*G(u,.055)+.26*G(u,.20)+.20*G(v,.42)*1.25,0,.90); s.R=np.dstack([q**1.03,q,q**.96]).astype('f4')
        elif golge=='islak':      # wet road: only the dark place under the car ; the mirror image is drawn in ayna()
            u=fill(K_(-.10,-.06)); v=fill(K_(-.26,-.18)); q=1-np.clip(.55*G(u,.05)+.22*G(u,.16)+.22*G(v,.30)*1.2,0,.94); s.R=np.dstack([q,q,q]).astype('f4'); s.isl=True
        elif golge=='foto':
            q=np.clip(lin(img)/np.maximum(lin(yol),.003),.03,6.); k=(al<.02).astype('f4'); 
            if diger is not None: k*=(cv2.dilate(diger,np.ones((9,9),'u1'))<.02)
            k=cv2.erode(k,np.ones((5,5),'u1')); w=G(k,.05)+1e-4; q=np.dstack([G(q[:,:,c]*k,.05) for c in range(3)])/w[:,:,None]; u=G(fill(K_(-.05,-.03)),.05)[:,:,None]; hid=(1-np.clip(w*4,0,1))[:,:,None]; q=q*(1-hid)+(1-.80*u)*hid; n=G(fill(K_(1.1,1.1)),.28)[:,:,None]; s.R=(1+(q-1)*np.clip(n*1.35-.12,0,1)).astype('f4')
        if s.R is not None:
            q=cam.pr(yer(s.fp,pose)); x0,y0=np.maximum(np.floor(q.min(0)).astype(int)-4,0); x1,y1=np.minimum(np.ceil(q.max(0)).astype(int)+5,(al.shape[1],al.shape[0])); s.ro=np.array([x0,y0],float); s.R=s.R[y0:y1,x0:x1].copy()
        for w in s.tek: s._rim(w)
    def _disk(s,w):
        """homography: unit circle of the rim -> photo"""
        a,b,c,q=w['a'],w['b'],w.get('c',s.r),w['rim']; t=np.linspace(0,2*np.pi,16,endpoint=False); C=np.stack([np.cos(t),np.sin(t)],1); st=w.get('st',0.); P=np.stack([a+q*C[:,0]*math.cos(st),b+q*C[:,0]*math.sin(st),c+q*C[:,1]],1); off=np.array(w['uv'],float)-s.cam.pr(yer(np.array([[a,b,c]]),s.pose0))[0] if 'uv' in w else np.zeros(2); M,_=cv2.findHomography(C,s.cam.pr(yer(P,s.pose0))+off,0); return M      # uv: where the middle of the rim really is in the photo ; st: how far the wheel is steered
    def _rim(s,w):
        """light that stays while the rim turns"""
        w['M']=s._disk(w); w['Mi']=np.linalg.inv(w['M']); n=64; X,Y=np.meshgrid(np.linspace(-1,1,n),np.linspace(-1,1,n)); q=np.stack([X.ravel(),Y.ravel(),np.ones(n*n)],1)@w['M'].T; m=(q[:,:2]/q[:,2:]-s.o).astype('f4').reshape(n,n,2); L=cv2.remap(s.S[0][:,:,:3].mean(2),m[:,:,0],m[:,:,1],cv2.INTER_LINEAR); R=np.hypot(X,Y); k=R<.95; b=(R*12).astype(int); A=np.zeros_like(L)
        for i in range(12): j=(b==i)&k; A[j]=L[j].mean() if j.any() else 0
        T=np.c_[np.ones(k.sum()),X[k],Y[k]]*A[k][:,None]; w['sh']=np.linalg.lstsq(T,L[k],rcond=None)[0]
    def ciz(s,o,vw,pose,dip=(0,0,0),roll=0.,crush=0.,mix=0.,light=1.):
        """draws the car into o (linear light, HxWx3). vw: (cx,cy,z) window of the film camera in plate pixels ; roll: rolled angle of the wheels"""
        cx,cy,z=vw; dst=(s.cam.pr(yer(s.P+s.ezik(s.P,crush),pose,dip))-np.array([cx,cy]))*z+np.array([W/2,H/2]); m=72*z; x0,y0=np.floor(dst.min(0)-m).astype(int); x1,y1=np.ceil(dst.max(0)+m).astype(int); x0,y0,x1,y1=max(0,x0),max(0,y0),min(W,x1),min(H,y1)
        if x1-x0<4 or y1-y0<4: return o
        mx,my=warp(s.src,dst,x0,y0,x1,y1)
        def smp(S,mx,my): return cv2.remap(S,mx-s.o[0],my-s.o[1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT,borderValue=0)
        q=smp(s.S[0],mx,my)
        for w in s.tek:
            if roll:
                M=w['Mi']; d=M[2,0]*mx+M[2,1]*my+M[2,2]; X=(M[0,0]*mx+M[0,1]*my+M[0,2])/d; Y=(M[1,0]*mx+M[1,1]*my+M[1,2])/d; R=np.hypot(X,Y); k=R<1.02
                if not k.any(): continue
                ys,xs=np.where(k); a,b,c,e=ys.min(),ys.max()+1,xs.min(),xs.max()+1; X,Y,R=X[a:b,c:e],Y[a:b,c:e],R[a:b,c:e]; g=roll; Xr=X*math.cos(g)-Y*math.sin(g); Yr=X*math.sin(g)+Y*math.cos(g); N=w['M']; d=N[2,0]*Xr+N[2,1]*Yr+N[2,2]; p=smp(s.S[0],((N[0,0]*Xr+N[0,1]*Yr+N[0,2])/d).astype('f4'),((N[1,0]*Xr+N[1,1]*Yr+N[1,2])/d).astype('f4')); h=w['sh']; l0=np.maximum(h[0]+h[1]*Xr+h[2]*Yr,.25); l1=np.maximum(h[0]+h[1]*X+h[2]*Y,.25); f=np.clip((1.0-R)/.07,0,1)[:,:,None]; p[:,:,:3]*=(l1/l0)[:,:,None]; q[a:b,c:e]=q[a:b,c:e]*(1-f)+p*f
        if mix>0 and len(s.S)>1:      # further stages of the damage, all stretched over the same crushed body, so nothing is seen twice
            u=min(1.,mix)*(len(s.S)-1); i=min(int(u),len(s.S)-2); f=u-i; f=f*f*(3-2*f); q=(q if i==0 else smp(s.S[i],mx,my))*(1-f)+smp(s.S[i+1],mx,my)*f
        q=np.clip(q,0,None); r=o[y0:y1,x0:x1]; a=np.clip(q[:,:,3:],0,1); r[:]=r*(1-a)+q[:,:,:3]*light; return o
    def golge(s,o,vw,pose,k=1.):
        """shadow / reflection on the road"""
        if s.R is None: return o
        cx,cy,z=vw; a=s.cam.pr(yer(s.fp,s.pose0))-s.ro; b=(s.cam.pr(yer(s.fp,pose))-np.array([cx,cy]))*z+np.array([W/2,H/2]); x0,y0=np.maximum(np.floor(b.min(0)).astype(int),0); x1,y1=np.minimum(np.ceil(b.max(0)).astype(int),(W,H))
        if x1-x0<3 or y1-y0<3: return o
        M=cv2.getPerspectiveTransform(a.astype('f4'),(b-np.array([x0,y0])).astype('f4')); q=cv2.warpPerspective(s.R,M,(int(x1-x0),int(y1-y0)),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=(1,1,1)); r=o[y0:y1,x0:x1]; r*=1+(q-1)*k; return o
def _ayna(s,o,vw,pose,dip,crush,mix,tex,light=1.,guc=.24,sak=.66,q=4):
    """mirror image of the car on the wet road: hides what the road mirrored there before (shop windows, sky) and shows the car upside down, broken up by the rough surface. Worked out in a quarter of the size"""
    cx,cy,z=vw; w,h=W//q,H//q; f=lambda P,d=(0,0,0): (s.cam.pr(yer(P,pose,d))-np.array([cx,cy]))*z/q+np.array([w/2,h/2]); P=s.P+s.ezik(s.P,crush); D=yer(P,pose,dip); D[:,1]*=-1; dst=(s.cam.pr(D)-np.array([cx,cy]))*z/q+np.array([w/2,h/2]); m=14; x0,y0=np.floor(dst.min(0)-m).astype(int); x1,y1=np.ceil(dst.max(0)+m).astype(int); x0,y0,x1,y1=max(0,x0),max(0,y0),min(w,x1),min(h,y1)
    if x1-x0<4 or y1-y0<4: return o
    mx,my=warp(s.src,dst,x0,y0,x1,y1,4); S=s.S[min(len(s.S)-1,int(round(min(1.,mix)*(len(s.S)-1))))]; k=cv2.remap(cv2.GaussianBlur(S,(0,0),max(.5,1.1*q/z/2.2)),mx-s.o[0],my-s.o[1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0); px=s.cam.f/max(1.,math.hypot(pose[0],pose[1]))*z/q; u=np.zeros(k.shape[:2],'f4'); cv2.fillConvexPoly(u,np.round((cv2.convexHull(dst.astype('f4'))[:,0]-np.array([x0,y0]))*16).astype('i4'),1.,cv2.LINE_AA,4); k=k*u[:,:,None]; k=cv2.GaussianBlur(np.pad(k,((0,24),(0,0),(0,0))),(0,0),sigmaX=max(.6,.035*px),sigmaY=max(1.,.15*px)); y1=min(h,y1+24); k=k[:y1-y0]; k*=np.clip(1.12-.75*(np.arange(k.shape[0],dtype='f4')/max(1,k.shape[0])),0,1)[:,None,None]; K=np.zeros((h,w,4),'f4'); K[y0:y1,x0:x1]=np.clip(k,0,None); K=cv2.resize(K,(W,H),interpolation=cv2.INTER_LINEAR); a=np.clip(K[:,:,3:],0,1); X0,Y0,X1,Y1=x0*q,max(0,y0*q-q),x1*q,min(H,y1*q+q)
    r=o[Y0:Y1,X0:X1]; t=1. if tex is None else np.clip(tex[Y0:Y1,X0:X1],.15,2.6)[:,:,None]**.55; r[:]=r*(1-sak*a[Y0:Y1,X0:X1])+K[Y0:Y1,X0:X1,:3]*light*guc*t; return o
Araba.ayna=_ayna
def asamalar(key,img,al,img_h,al_h,box,K=7):
    """stages between the sound and the damaged photo: the sheet metal really moves from one to the other (motion between the two pictures, src/ara.py) -> list of (img,al), the last one is the damaged photo"""
    f=f'/opt/ad/img/{key}_asama.npz'; x0,y0,x1,y1=box; src=[os.path.getmtime(f'/opt/ad/img/{key}{e}') for e in('.png','_h.png','_al.npy','_h_al.npy') if os.path.exists(f'/opt/ad/img/{key}{e}')]
    if not os.path.exists(f) or os.path.getmtime(f)<max(src):
        sys.path.append('/opt/ad/src'); import ara; A,B=img[y0:y1,x0:x1],img_h[y0:y1,x0:x1]; a,b=al[y0:y1,x0:x1],al_h[y0:y1,x0:x1]; h,w=a.shape; X,Y=np.meshgrid(np.arange(w,dtype='f4'),np.arange(h,dtype='f4')); I=[]; L=[]
        for i in range(1,K):
            m=i/K; fa,fb,q=ara.motion(A,B,m); g=lambda p,fl,mo: cv2.remap(p,X+fl[:,:,0],Y+fl[:,:,1],mo,borderMode=cv2.BORDER_REPLICATE); q=q[:,:,0]; pa,pb=g(a,fa,cv2.INTER_LINEAR),g(b,fb,cv2.INTER_LINEAR); wa=q*pa+1e-4; wb=(1-q)*pb+1e-4      # colours only from inside the car
            I.append((np.clip((g(A,fa,cv2.INTER_CUBIC)*wa[:,:,None]+g(B,fb,cv2.INTER_CUBIC)*wb[:,:,None])/(wa+wb)[:,:,None],0,1)*255+.5).astype('u1')); r=pa*q+pb*(1-q); r=np.maximum(r,np.minimum(pa,pb)); L.append((np.clip((r-.22)/.56,0,1)*255+.5).astype('u1'))
        np.savez(f[:-4]+f'.{os.getpid()}.npz',I=np.array(I),L=np.array(L)); os.replace(f[:-4]+f'.{os.getpid()}.npz',f)
    d=np.load(f); O=[]
    for i,l in zip(d['I'],d['L']): p,q=img_h.copy(),al_h.copy(); p[y0:y1,x0:x1]=i.astype('f4')/255; q[y0:y1,x0:x1]=l.astype('f4')/255; O.append((p,q))
    return O+[(img_h,al_h)]
# ---------- finding the camera from points on the cars (car coordinates known, picture coordinates read off the photo)
def ayarla(obs,cars,f0,th0,h0,cx,cy,w_f=.2,ufuk=None):
    """obs: per car a list of ((a,b,c),(u,v)) ; cars: first guess (x,z,heading) and size (L,B,H) -> camera, poses, scale factors"""
    n=len(cars)
    def un(p): return Kam(f0*math.exp(p[0]),p[1],h0*math.exp(p[2]),cx,cy,p[3]),[p[4+6*i:10+6*i] for i in range(n)]
    def res(p):
        k,q=un(p); r=[]
        for o,c in zip(obs,q): P=np.array([a for a,_ in o],float)*np.array([math.exp(c[3]),math.exp(c[4]),math.exp(c[5])]); r+=list((k.pr(yer(P,c[:3]))-np.array([b for _,b in o],float)).ravel()); r+=[c[3]*60,c[4]*60,c[5]*60]
        if ufuk: r.append((cy-k.f*math.tan(k.th)-ufuk)*.8)
        return r+[p[0]*6*w_f*5,p[2]*2,p[3]*200]
    p0=[0,th0,0,0]
    for (x,z,y) in cars: p0+=[x,z,y,0,0,0]
    s=least_squares(res,p0,loss='soft_l1',f_scale=4.,max_nfev=4000); k,q=un(s.x); e=np.array(res(s.x)); return k,[tuple(c[:3]) for c in q],[np.exp(c[3:]) for c in q],e
# ---------- the crash itself: two bodies, corners made of tin, tyres that rub
def fizik(A,B,vA,vB,cA,cB,k=5.2e5,mu=.72,T=2.2,dt=1/1920,m=(1230.,1280.),I=(1750.,1900.),fr=.25,R=.36,sert=False):
    """A,B: pose x,z,heading at first touch ; v: speed (m/s, forward) ; c: touching corner (a,b) in car coordinates ; sert: the bent metal stays bent, a second push meets full resistance (one car behind the other) -> arrays t, pose A, pose B, crush 0..1 (first index = moment of touch)"""
    P=[np.array(A,float),np.array(B,float)]; hd=lambda y: np.array([math.sin(y),math.cos(y)]); lf=lambda y: np.array([-math.cos(y),math.sin(y)]); V=[hd(A[2])*vA,hd(B[2])*vB]; w=[0.,0.]; c=[(q[0]-R*.7*np.sign(q[0]),q[1]-(R*.7*np.sign(q[1]) if abs(q[1])>R*.7 else 0)) for q in(cA,cB)]; n=int(T/dt); O=[[],[],[]]; dm=0.; D0=None
    for i in range(n):
        r=[hd(P[j][2])*c[j][0]+lf(P[j][2])*c[j][1] for j in(0,1)]; X=[P[j][:2]+r[j] for j in(0,1)]; d=X[1]-X[0]; l=np.linalg.norm(d)+1e-9; u=d/l
        if sert: u=-hd(P[0][2]); l=float(d@u)      # flat tail against flat front: they push along the first car and cannot slip past each other
        if D0 is None: D0=l
        pen=max(0.,D0-l); vr=[V[j]+w[j]*np.array([r[j][1],-r[j][0]]) for j in(0,1)]; rel=vr[1]-vr[0]; cl=-(rel@u); F=0.
        if pen>0: F=k*pen if cl>0 and pen>=dm*.995 else k*pen*.10*(pen/max(dm,1e-6))**2
        if sert and pen<dm*.995: q=(pen/max(dm,1e-6)-.90)/.10; F=k*dm*max(0.,q)*(1. if cl>0 else .35)
        dm=max(dm,pen); t_=np.array([-u[1],u[0]]); vt=rel@t_; ft=-fr*F*math.tanh(vt/.3); f=[-u*F-t_*ft,u*F+t_*ft]
        for j in(0,1):
            acc=f[j]/m[j]; tq=r[j][1]*f[j][0]-r[j][0]*f[j][1]; al=tq/I[j]
            if i*dt>.004 or F>0:
                fw=hd(P[j][2]); vl=V[j]@fw; vs=V[j]-vl*fw; sp=math.hypot(np.linalg.norm(vs),abs(w[j])*1.2)+1e-6; acc=acc-fw*np.sign(vl)*min(abs(vl)/dt,mu*.55*9.81*min(1,abs(vl)/.25))-vs/sp*mu*9.81*min(1,sp/.25); al-=np.sign(w[j])*min(abs(w[j])/dt,mu*9.81*1.25*m[j]/I[j]*min(1,sp/.25)*abs(w[j])*1.2/sp)
            V[j]=V[j]+acc*dt; w[j]+=al*dt; P[j][:2]+=V[j]*dt; P[j][2]+=w[j]*dt
        O[0].append(P[0].copy()); O[1].append(P[1].copy()); O[2].append(dm)
    c_=np.array(O[2]); return np.arange(n)*dt,np.array(O[0]),np.array(O[1]),c_/c_.max(),c_.max()
# ---------- things that fly around
def ss(a,b,x): x=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return x*x*(3-2*x)
class Parcalar:
    """pieces of plastic, paint and glass: thrown out at the moment of touch, fall, bounce, slide"""
    def __init__(s,at,vel,cols,n=150,seed=3,T=2.6,dt=1/240,wet=False):
        r=np.random.default_rng(seed); s.dt=dt; s.n=n; s.glass=r.random(n)<.62; big_=r.random(n)**3.2; s.size=np.where(s.glass,.005+.010*r.random(n),.010+.070*big_); s.b=r.uniform(0,.055,n)+np.where(s.glass,0,.02); s.col=np.where(s.glass[:,None],np.array([.80,.88,.90]),np.array(cols)[r.integers(0,len(cols),n)]*(.75+.5*r.random((n,1)))); m=int(T/dt)
        az=r.uniform(0,2*np.pi,n); el=r.uniform(.12,1.25,n); sp=r.gamma(2.6,1.05,n)*np.where(s.glass,1.15,.85); v=np.stack([np.cos(az)*np.cos(el)*sp,np.sin(el)*sp*.9+.5,np.sin(az)*np.cos(el)*sp],1)+np.array([vel[0]*.35,0,vel[1]*.35]); p=np.array([at[0],.55,at[1]])+r.normal(size=(n,3))*np.array([.22,.13,.22]); w=r.normal(size=(n,3))*np.where(s.glass,16,8)[:,None]; an=r.uniform(0,6.28,(n,3)); P=[]; A=[]; mu=3.0 if wet else 5.2
        for i in range(m):
            P.append(p.copy()); A.append(an.copy()); v[:,1]-=9.81*dt; p=p+v*dt; an=an+w*dt; h=p[:,1]<s.size*.35
            v[h,1]=np.where(np.abs(v[h,1])<.5,0,-v[h,1]*.30); p[h,1]=s.size[h]*.35; sp=np.hypot(v[:,0],v[:,2])+1e-6; k=np.where(h,np.maximum(0,1-mu*dt/sp),1-.25*dt); v[:,0]*=k; v[:,2]*=k; rest=h&(sp<.35)&(np.abs(v[:,1])<.05); w[h]*=.90; w[rest]=0; an[rest,0]*=.7; an[rest,2]*=.7
        s.P=np.array(P); s.A=np.array(A); s.sh=[(lambda k,q: np.stack([np.cos(q)*k,0*q,np.sin(q)*k],1))(.55+.6*r.random(j),np.sort(r.uniform(0,6.28,j))) for j in r.integers(3,7,n)]; s.at=at; s.sp=r.uniform(0,1,n)
    def gizli(s,cam,t,cars):
        """which pieces are hidden behind (or under) a car: does the line of sight pass through its body first?"""
        P=s.P[min(int(t/s.dt),len(s.P)-1)]; h=np.zeros(len(P),bool); C=np.array([0,cam.h,0.])
        for pose,L_,B_,H_ in cars:
            x,z,y=pose; q=lambda Q: np.stack([(Q[:,0]-x)*math.sin(y)+(Q[:,2]-z)*math.cos(y),-(Q[:,0]-x)*math.cos(y)+(Q[:,2]-z)*math.sin(y),Q[:,1]],1); a=q(C[None])[0]; d=q(P)-a; lo=np.array([-L_/2*.94,-B_/2*.92,.02]); hi=np.array([L_/2*.94,B_/2*.92,H_*.62]); d=np.where(np.abs(d)<1e-9,1e-9,d); t0=(lo-a)/d; t1=(hi-a)/d; n=np.minimum(t0,t1).max(1); f=np.maximum(t0,t1).min(1); h|=(n<f)&(n<.985)&(f>0)
        return h
    def ciz(s,o,cam,vw,t,front=None,light=(1.,1.,1.),spark=.5,hid=None):
        if t<0: return o
        i=min(int(t/s.dt),len(s.P)-1); P,A=s.P[i],s.A[i]; cx,cy,z=vw; uv=(cam.pr(P)-np.array([cx,cy]))*z+np.array([W/2,H/2]); L=np.array([.25,.85,-.45])
        for j in np.argsort(-P[:,2]):
            if t<s.b[j] or (hid is not None and hid[j]==front): continue
            if not(-40<uv[j,0]<W+40 and -40<uv[j,1]<H+40): continue
            a,b,c=A[j]; ca,sa,cb,sb,cc,sc=math.cos(a),math.sin(a),math.cos(b),math.sin(b),math.cos(c),math.sin(c); R=np.array([[cb*cc,-cb*sc,sb],[sa*sb*cc+ca*sc,-sa*sb*sc+ca*cc,-sa*cb],[-ca*sb*cc+sa*sc,ca*sb*sc+sa*cc,ca*cb]]); q=(cam.pr(P[j]+(s.sh[j]*s.size[j])@R.T)-np.array([cx,cy]))*z+np.array([W/2,H/2]); nrm=R[:,1]; d=abs(float(nrm@L)); g=(.35+.95*d)
            if s.glass[j]: g=.55+.6*d+(spark*5*max(0,d-.93)/.07)
            col=np.clip(s.col[j]*g*np.array(light),0,4); f=np.round(q*16).astype('i4'); 
            if np.ptp(q[:,0])<.6 and np.ptp(q[:,1])<.6:
                x,y=int(q[0,0]),int(q[0,1])
                if 0<=x<W and 0<=y<H: o[y,x]=o[y,x]*.6+col*.4
            else: cv2.fillConvexPoly(o,cv2.convexHull(f.reshape(-1,1,2)),tuple(float(v) for v in col),cv2.LINE_AA,4)
        return o
_puf=None
def pufs():
    """soft clouds with grain in them"""
    global _puf
    if _puf is None:
        r=np.random.default_rng(5); _puf=[]; n=160; y,x=np.mgrid[-1:1:n*1j,-1:1:n*1j]; R=np.hypot(x,y)
        for i in range(8):
            q=sum(cv2.resize(r.random((k,k)).astype('f4'),(n,n),interpolation=cv2.INTER_CUBIC)*a for k,a in((4,.5),(8,.28),(16,.15),(32,.07))); _puf.append((np.clip(1-R,0,1)**1.4*np.clip((q-.28)*2.1,0,1)).astype('f4'))
    return _puf
class Duman:
    """list of (birth, x,y,z, vx,vy,vz, size, growth, life, strength)"""
    def __init__(s,src,seed=1): s.q=src; r=np.random.default_rng(seed); s.r=r.uniform(0,360,len(src)); s.i=r.integers(0,8,len(src)); s.w=r.uniform(-25,25,len(src))
    def ciz(s,o,cam,vw,t,col=(.62,.63,.65)):
        cx,cy,z=vw
        for (b,x,y,zz,vx,vy,vz,sz,gr,life,k),ro,i,w in zip(s.q,s.r,s.i,s.w):
            a=t-b
            if a<=0 or a>=life: continue
            e=(1-math.exp(-a*1.6))/1.6; P=np.array([x+vx*e,max(.05,y+vy*e),zz+vz*e]); R=sz+gr*math.sqrt(a); u,v=(cam.pr(P)-np.array([cx,cy]))*z+np.array([W/2,H/2]); u2,_=(cam.pr(P+np.array([R,0,0]))-np.array([cx,cy]))*z+np.array([W/2,H/2]); rp=abs(u2-u)
            if rp<2 or u<-rp or u>W+rp or v<-rp or v>H+rp: continue
            al=k*min(1,a/(.12*life))*(1-a/life)**1.3; n=160; M=cv2.getRotationMatrix2D((n/2,n/2),ro+w*a,rp*2/n); x0,y0=int(u-rp*1.1),int(v-rp*1.1); d=int(rp*2.2)+2; M[0,2]+=u-x0-n/2; M[1,2]+=v-y0-n/2; q=cv2.warpAffine(pufs()[i],M,(d,d),flags=cv2.INTER_LINEAR)*al; X0,Y0,X1,Y1=max(0,x0),max(0,y0),min(W,x0+d),min(H,y0+d)
            if X1<=X0 or Y1<=Y0: continue
            q=q[Y0-y0:Y1-y0,X0-x0:X1-x0,None]; r=o[Y0:Y1,X0:X1]; r[:]=r*(1-q)+q*np.array(col,'f4')
        return o
# ---------- the whole scene
class Kaza:
    """A,B: cars (Araba) ; co: touching corners in car coordinates ; adv: how far each car still drives from its photo position to the first touch ; v: speeds at the touch (m/s) ; hit: moment of the touch in the film shot"""
    def __init__(s,cam,yol,A,B,co,adv,v,hit,win,mu=.80,slow=((0,.21),(.20,.25),(.55,.72),(1.,.95)),fren=(6.5,.52),yon=(None,None),iz=True,puddle=None,seed=3,cols=None,wet=False,smoke=(.62,.63,.65),light=(1.,1.,1.),glow=None,sub=7,shutter=.5,order=None,debris=150,k=5.2e5,buhar=(),yer0=None,I=(1750.,1900.),toz_arka=False,sert=False):
        s.cam,s.c,s.hit,s.win,s.sub,s.sh,s.wet,s.glow,s.light,s.smk=cam,(A,B),hit,win,sub,shutter,wet,glow,light,smoke; s.bg=lin(yol).astype('f4'); s.iz=iz; s.order=order; s.fren=list(fren) if isinstance(fren[0],(tuple,list)) else [fren,fren]
        hd=lambda y: np.array([math.sin(y),math.cos(y)]); s.p0=[]
        for c,a in zip(s.c,adv): h=hd(c.pose0[2])*a; s.p0.append((c.pose0[0]+h[0],c.pose0[1]+h[1],c.pose0[2]))
        if yer0: s.p0=[tuple(p) for p in yer0]      # places at the first touch given directly
        s.dt=1/1920; s.t,pa,pb,s.cr,s.dm=fizik(s.p0[0],s.p0[1],v[0],v[1],co[0],co[1],mu=mu,T=3.2,k=k,I=I,sert=sert); s.post=[pa,pb]; n=int(3.2/s.dt); s.pre=[]; s.dist=[]
        for j in(0,1):      # the way to the crash, worked out backwards
            tb=np.arange(n)*s.dt; vv=v[j]+s.fren[j][0]*np.minimum(tb,s.fren[j][1]); d=np.cumsum(vv)*s.dt; yo=yon[j]; y=s.p0[j][2]+(np.array([yo(x) for x in -tb[::16]]).repeat(16)[:n] if yo else np.zeros(n)); x=s.p0[j][0]-np.cumsum(np.sin(y)*vv)*s.dt; z=s.p0[j][1]-np.cumsum(np.cos(y)*vv)*s.dt; s.pre.append(np.stack([x,z,y],1)); s.dist.append(d)
        s.post_d=[np.cumsum((np.diff(p[:,:2],axis=0,prepend=p[:1,:2])*np.stack([np.sin(p[:,2]),np.cos(p[:,2])],1)).sum(1)) for p in s.post]
        q=np.arange(0,8,1/960); sl=np.interp(q,[a for a,_ in slow],[b for _,b in slow]); s.sq=q; s.st=np.cumsum(sl)/960
        c=[np.array(s.p0[j][:2])+hd(s.p0[j][2])*co[j][0]+np.array([-math.cos(s.p0[j][2]),math.sin(s.p0[j][2])])*co[j][1] for j in(0,1)]; s.at=(c[0]+c[1])/2; vm=(hd(s.p0[0][2])*v[0]+hd(s.p0[1][2])*v[1])/2
        s.par=Parcalar(s.at,vm*.8,cols or [(.02,.02,.022),(.05,.05,.055),(.30,.30,.31)],debris,seed,wet=wet)
        r=np.random.default_rng(seed); Q=[]
        for i in range(16): a=r.uniform(0,6.28); sp=r.uniform(.5,2.2); Q.append((r.uniform(0,.05),s.at[0]+r.normal()*.2,.35+r.random()*.3,s.at[1]+r.normal()*.2,math.cos(a)*sp,r.uniform(.2,1.),math.sin(a)*sp,.16,.55,r.uniform(.7,1.5),r.uniform(.10,.26)))
        s.du=Duman(Q,seed); s.co=co; s.v=v; s.buhar=list(buhar); s.toz_arka=toz_arka
    def tau(s,t): d=t-s.hit; return d if d<0 else float(np.interp(d,s.sq,s.st))
    def pose(s,j,ta):
        if ta<0: i=min(int(-ta/s.dt),len(s.pre[j])-1); return s.pre[j][i],-s.dist[j][i]
        i=min(int(ta/s.dt),len(s.post[j])-1); return s.post[j][i],s.post_d[j][i]
    def dip(s,j,ta):
        """body on its springs: nose down while braking, thrown forward by the impact, then swings out"""
        b=s.co[j][1]
        if ta<0: return (math.radians(1.15)*float(ss(-s.fren[j][1],-s.fren[j][1]+.16,ta)),0.,0.)
        e=math.exp(-ta*3.4); f=2*math.pi*1.55*ta; p=1.15*math.exp(-ta*6)*math.cos(f)+2.7*e*math.sin(f); r=1.9*e*math.sin(f*.92)*(1 if b>0 else -1); return (math.radians(p),math.radians(r),.035*e*math.sin(f))
    def izler(s,o,vw,ta):
        """rubber on the road: grows while the tyres are locked"""
        if not s.iz: return o
        cx,cy,z=vw; m=np.zeros((H,W),'f4')
        for j in(0,1):
            T0=-s.fren[j][1]*.92
            if ta<=T0: continue
            c=s.c[j]; L_,B_=c.g.L,c.g.B; q=np.arange(T0,min(ta,1.6),.012); q=np.r_[q,min(ta,1.6)]; pz=np.array([s.pose(j,float(x))[0] for x in q])
            for a,al in((.30*L_,1.),(-.33*L_,.6)):
                for b in(-.44*B_,.44*B_):
                    for e0 in range(0,len(q)-1):
                        k=al*float(ss(T0,T0+.12,q[e0]))*(.75 if q[e0]<0 else .55); P=np.array([[a,b-.075,0],[a,b+.075,0]]); u=yer(P,pz[e0]); v=yer(P,pz[e0+1]); f=(s.cam.pr(np.array([u[0],u[1],v[1],v[0]]))-np.array([cx,cy]))*z+np.array([W/2,H/2]); t_=np.zeros((1,1)); x0,y0=np.floor(f.min(0)).astype(int)-2; x1,y1=np.ceil(f.max(0)).astype(int)+3
                        if x1<0 or y1<0 or x0>W or y0>H or x1-x0>400: continue
                        g=np.zeros((y1-y0,x1-x0),'f4'); cv2.fillConvexPoly(g,np.round((f-np.array([x0,y0]))*16).astype('i4'),k,cv2.LINE_AA,4); X0,Y0,X1,Y1=max(0,x0),max(0,y0),min(W,x1),min(H,y1); r=m[Y0:Y1,X0:X1]
                        if r.size: np.maximum(r,g[Y0-y0:Y1-y0,X0-x0:X1-x0],out=r)
        if m.max()>0:
            if not hasattr(s,'gr'): r=np.random.default_rng(2); s.gr=np.clip(.72+.28*cv2.GaussianBlur(r.normal(size=(H,W)).astype('f4'),(0,0),1.3)*2.4,.2,1.1).astype('f4')
            m=cv2.GaussianBlur(m,(0,0),1.1)*s.gr; o*=(1-(.52 if not s.wet else .18)*np.clip(m,0,1))[:,:,None]
        return o
    def doku(s,vw):
        """roughness of the wet road as the film camera sees it (kept for one picture)"""
        if s.glow is None: return None
        if getattr(s,'_dk',None)!=vw: cx,cy,z=vw; s._dk=vw; s._dt=cv2.warpAffine(s.glow.T,np.array([[1/z,0,cx-W/2/z],[0,1/z,cy-H/2/z]],'f4'),(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT_101)
        return s._dt
    def kare(s,t):
        """one film picture, linear light"""
        vw=s.win(t); cx,cy,z=vw; M=np.array([[1/z,0,cx-W/2/z],[0,1/z,cy-H/2/z]],'f4'); bg=np.clip(cv2.warpAffine(s.bg,M,(W,H),flags=(cv2.INTER_CUBIC if z>.72 else cv2.INTER_AREA)|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT_101),0,1); bg=s.izler(bg,vw,s.tau(t)); acc=np.zeros_like(bg); n=s.sub
        for i in range(n):
            ta=s.tau(t+(i+.5)/n*s.sh/60); o=bg.copy(); P=[s.pose(j,ta) for j in(0,1)]; cr=float(np.interp(max(ta,0),s.t,s.cr)) if ta>0 else 0.
            mi=min(1.,max(0.,(cr-.06)/.90))
            for j in(0,1):
                if s.c[j].isl: s.c[j].ayna(o,vw,P[j][0],s.dip(j,ta),cr,mi,s.doku(vw),s.light if not hasattr(s.light,'__len__') else 1.)
            for j in(0,1): s.c[j].golge(o,vw,P[j][0])
            if ta>0: hid=s.par.gizli(s.cam,ta,[(P[j][0],s.c[j].g.L,s.c[j].g.B,s.c[j].g.H) for j in(0,1)]); s.par.ciz(o,s.cam,vw,ta,False,s.light,hid=hid)
            od=s.order or sorted((0,1),key=lambda j: -P[j][0][1])
            for j in od:
                s.c[j].ciz(o,vw,P[j][0],s.dip(j,ta),P[j][1]/s.c[j].r,cr,min(1.,max(0.,(cr-.06)/.90)))
                for b in s.buhar:
                    if b.arka and b.j==j: b.ciz(s,o,vw,ta,s.smk)
                if ta>0 and s.toz_arka and j==od[0]: s.du.ciz(o,s.cam,vw,ta,s.smk)
            if s.glow: o=s.glow(s,o,vw,P,ta)
            if ta>0: s.par.ciz(o,s.cam,vw,ta,True,s.light,hid=hid)
            if ta>0 and not s.toz_arka: s.du.ciz(o,s.cam,vw,ta,s.smk)
            for b in s.buhar:
                if not b.arka: b.ciz(s,o,vw,ta,s.smk)
            acc+=o
        return acc/n
def ezik(L,B,Hh,sg,d,r=(.62,.55)):
    """crushed corner: sg = side (+1 left, -1 right), d = depth in metres"""
    def f(P,k):
        a,b,c=P[:,0],P[:,1]*sg,P[:,2]; w=np.exp(-((a-L/2)/r[0])**2)*(.30+.70*ss(-.55*B,.42*B,b)); o=np.zeros_like(P); o[:,0]=-d*k*w; o[:,1]=-sg*d*.22*k*w*ss(0,.5*B,b); o[:,2]=d*.30*k*np.exp(-((a-L*.36)/.34)**2)*ss(.6,.85,c)*(.35+.65*ss(-.5*B,.4*B,b)); return o
    return f
def ezik_duz(L,B,Hh,d,uc=1,r=.55,yan=0.):
    """crushed over the whole width: uc=1 front, uc=-1 tail ; yan: a little more on one side"""
    def f(P,k):
        a,b,c=P[:,0]*uc,P[:,1],P[:,2]; w=np.exp(-((a-L/2)/r)**2)*(1+yan*b/B*2); o=np.zeros_like(P); o[:,0]=-uc*d*k*w; o[:,2]=d*.34*k*np.exp(-((a-L*.36)/.34)**2)*ss(.6,.9,c); return o
    return f
def titret(t,t0,amp=16,seed=4):
    """camera shaken by the bang"""
    d=t-t0
    if d<0: return 0.,0.
    q=amp*math.exp(-d/.16); return q*(math.sin(d*61+seed)*.7+math.sin(d*37+1.3)*.5),q*(math.sin(d*53+2.1)*.7+math.sin(d*43+seed*2)*.5)
# ---------- night: head lamps, their glare and their mirror image on the wet road
def acik(cam,P,pose,g,ay=False):
    """share of the points P (world) that the camera sees past another car (body and cabin as two boxes ; ay: also past its mirror image in the wet road)"""
    C=np.array([0,cam.h,0.]); x,z,y=pose; q=lambda Q: np.stack([(Q[:,0]-x)*math.sin(y)+(Q[:,2]-z)*math.cos(y),-(Q[:,0]-x)*math.cos(y)+(Q[:,2]-z)*math.sin(y),Q[:,1]],1); a=q(C[None])[0]; d=q(P)-a; d=np.where(np.abs(d)<1e-9,1e-9,d); h=np.zeros(len(P),bool); B=[((-.47*g.L,-.45*g.B,.05),(.47*g.L,.45*g.B,.60*g.H)),((-.46*g.L,-.38*g.B,.5*g.H),(.18*g.L,.38*g.B,.95*g.H))]
    if ay: B+=[((l[0],l[1],-u[2]),(u[0],u[1],-l[2])) for l,u in B]
    for l,u in B: t0=(np.array(l)-a)/d; t1=(np.array(u)-a)/d; n=np.minimum(t0,t1).max(1); f=np.maximum(t0,t1).min(1); h|=(n<f)&(n<.985)&(f>0)
    return 1-h.mean()
class Farlar:
    """lamps: per car a list of (a,b,c,power,breaks) ; ufuk: height of the horizon in plate pixels ; col: colour of the light"""
    def __init__(s,cam,shape,lamps,col=((1.,.80,.50),(1.,.80,.50)),ufuk=1100,flare=1.,wet=1.,seed=8,dark=.10):
        s.cam,s.l,s.col,s.fl,s.wet=cam,lamps,[np.array(c,'f4') for c in col],flare,wet; h,w=shape; r=np.random.default_rng(seed); y=np.arange(h,dtype='f4'); d=np.clip((y-ufuk)/(h-ufuk),0,1); T=np.zeros((h,w),'f4'); L=[]
        for k in(1,2,4,8): q=r.normal(size=(h//k+2,w//max(1,k//2)//1+2)).astype('f4') if k>1 else r.normal(size=(h,w)).astype('f4'); q=cv2.GaussianBlur(q,(0,0),.7); q=cv2.resize(q,(w,h),interpolation=cv2.INTER_LINEAR) if q.shape!=(h,w) else q; L.append(q/q.std())
        v=np.clip(d*3.2,0,2.99); i=v.astype(int); f=(v-i)[:,None]
        for k in range(3): m=(i==k)[:,None]; T+=m*(L[k]*(1-f)+L[k+1]*f)
        T=np.exp(T*(.25+1.05*np.clip(d*2.2,0,1))[:,None]); s.T=np.clip(T/T.mean(),0,9).astype('f4'); s.dark=dark
    def __call__(s,K,o,vw,P,ta):
        cx,cy,z=vw; X0=cx-W/2/z; Y0=cy-H/2/z; to=lambda p: ((p[0]-cx)*z+W/2,(p[1]-cy)*z+H/2); T=None
        for j,(pose,_) in enumerate(P):
            hd=np.array([math.sin(pose[2]),math.cos(pose[2])]); c=np.array([pose[0],pose[1]]); vd=-c/np.linalg.norm(c); fc=float(hd@vd)
            if fc<=0: continue
            for a,b,h,pw,br in s.l[j]:
                on=pw
                if br and ta>0: on*=max(0.,1-ta/.03) if ta<.03 else 0. if ta>.17 else (.42 if .055<ta<.075 else .22 if .11<ta<.122 else .04)*(1-ta/.17)      # breaks, flickers twice weakly, dark
                if on<=0: continue
                p=yer(np.array([[a,b,h]]),pose,K.dip(j,ta))[0]; dist=math.hypot(p[0],p[2]); u,v=to(s.cam.pr(p)); dg=np.array([[i*.09*-math.cos(pose[2]),k_*.06,i*.09*math.sin(pose[2])] for i in(-1,0,1) for k_ in(-1,0,1)]); ot=K.c[1-j].g; op=P[1-j][0]; v1=acik(s.cam,p+dg,op,ot); v2=acik(s.cam,(p+dg)*np.array([1,-1,1]),op,ot,True)      # hidden behind the other car?

                if not(-400<u<W+400 and -400<v<H+400): continue
                k=on*max(0.,(fc-.35)/.65)**2.2; col=s.col[j]; pxm=s.cam.f/dist*z
                for R,I in((.10*pxm+2.6*z,2.6),(.34*pxm+9*z,.34),(1.0*pxm+46*z,.038),(3.0*pxm+150*z,.0045)):
                    x0,y0,x1,y1=max(0,int(u-3*R)),max(0,int(v-3*R)),min(W,int(u+3*R)+1),min(H,int(v+3*R)+1)
                    if x1<=x0 or y1<=y0: continue
                    q=np.exp(-((np.arange(x0,x1)-u)/R)**2)[None]*np.exp(-((np.arange(y0,y1)-v)/R)**2)[:,None]; o[y0:y1,x0:x1]+=(q*I*k*s.fl*(v1 if I>.02 else max(v1,.3)))[:,:,None].astype('f4')*col
                if s.wet:      # mirror image: under the lamp, drawn out towards the camera
                    m=to(s.cam.pr(np.array([p[0],-p[1],p[2]]))); g=to(s.cam.pr(np.array([p[0],0,p[2]]))); Ry=max(6.,(m[1]-g[1])*1.25+20*z); cyv=m[1]+Ry*.25; Rx=.135*pxm+4*z; x0,y0,x1,y1=max(0,int(u-3.2*Rx)),max(0,int(g[1])),min(W,int(u+3.2*Rx)+1),min(H,int(cyv+2.6*Ry)+1)
                    if x1<=x0 or y1<=y0: continue
                    xs=np.arange(x0,x1); ys=np.arange(y0,y1); wd=Rx*(.72+.55*np.clip((ys-g[1])/(3*Ry),0,1.4)); e=np.exp(-((xs[None]-u)/wd[:,None])**2)*np.exp(-((ys-cyv)/Ry)**2)[:,None]*np.clip((ys-g[1])/(.25*Ry),0,1)[:,None]
                    M=np.array([[1/z,0,X0+x0/z],[0,1/z,Y0+y0/z]],'f4'); t=cv2.warpAffine(s.T,M,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT_101); o[y0:y1,x0:x1]+=((e*t*.46*k*s.wet*v2)[:,:,None]*col).astype('f4')
        return o
class Buhar:
    """steam from a broken radiator / dust: puffs that leave a point of a car (index j, car coordinates) from t0 on ; arka: rises behind the car that is drawn after this one"""
    def __init__(s,j,at,t0=.10,rate=9.,T=4.,k=.10,seed=5,vy=.75,size=.16,grow=.55,arka=False): r=np.random.default_rng(seed); n=int(T*rate); s.j=j; s.arka=arka; s.at=np.array(at,float); s.q=[(t0+i/rate+r.uniform(0,.6/rate),r.normal()*.18,r.normal()*.10,vy*r.uniform(.7,1.25),r.normal()*.14,r.normal()*.10,size*r.uniform(.7,1.4),grow*r.uniform(.8,1.3),r.uniform(1.1,1.9),k*r.uniform(.6,1.3)) for i in range(n)]; s.seed=seed
    def ciz(s,K,o,vw,ta,col):
        if ta<=0: return o
        L=[]
        for b,da,db,vy,vx,vz,sz,gr,life,k in s.q:
            if b>ta or ta-b>life: L.append((1e9,0,0,0,0,0,0,sz,gr,life,k)); continue
            pose=K.pose(s.j,b)[0]; p=yer((s.at+np.array([da,db,0]))[None],pose)[0]; L.append((b,p[0],p[1],p[2],vx,vy,vz,sz,gr,life,k))
        return Duman(L,s.seed).ciz(o,K.cam,vw,ta,col)
