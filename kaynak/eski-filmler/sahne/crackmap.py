# crackmap.py : wall crack texture. R = crack core, G = arrival time (0..1 s), B = plaster that broke away. covers x -1.9..1.9, z .70..2.37
import numpy as np,cv2,math
S=1078; W,H=int(3.8*S),int(1.67*S); rng=np.random.default_rng(21); core=np.zeros((H,W),'f4'); tm=np.full((H,W),9.,'f4'); mainm=np.zeros((H,W),'u1')
P=lambda x,z:np.array(((x+1.9)*S,(2.37-z)*S),'f8')
def rough(a,b,amp,n):
    if n==0: return [a,b]
    m=(a+b)/2; d=b-a; L=math.hypot(*d); m=m+np.array((-d[1],d[0]))/max(L,1e-6)*rng.normal(0,amp*L); return rough(a,m,amp*.92,n-1)[:-1]+rough(m,b,amp*.92,n-1)
def crack(pts,w,t0,v,alpha=1.,main=False,taper=(1.,.25)):
    path=[]
    for a,b in zip(pts,pts[1:]): path+=rough(np.array(a,'f8'),np.array(b,'f8'),.13,5)[:-1]
    path.append(np.array(pts[-1],'f8')); n=len(path); t=t0; wn=np.interp(np.arange(n),np.arange(0,n+12,6),np.clip(rng.normal(1,.45,len(np.arange(0,n+12,6))),.25,2.1)); lay=np.zeros((H,W),'f4')
    for i,(a,b) in enumerate(zip(path,path[1:])):
        u=i/n; ww=max(.8,w*(taper[0]*(1-u)+taper[1]*u)*wn[i]); t+=math.hypot(*(b-a))/v; k=16; cv2.line(lay,tuple(int(round(q*k)) for q in a),tuple(int(round(q*k)) for q in b),1.,max(1,int(round(ww))),cv2.LINE_AA,4)
        x0,y0=np.maximum(0,(np.minimum(a,b)-12).astype(int)); x1,y1=np.minimum((W,H),(np.maximum(a,b)+12).astype(int))
        if x1>x0 and y1>y0: r=tm[y0:y1,x0:x1]; r[:]=np.minimum(r,t)
        if main: cv2.line(mainm,tuple(int(q) for q in a),tuple(int(q) for q in b),255,3)
    np.maximum(core,lay*alpha,core); return path
m=crack([P(.30,2.40),P(.13,2.17),P(-.02,2.10),P(-.17,1.83),P(-.40,1.74),P(-.50,1.52),P(-.74,1.41),P(-.83,1.18),P(-1.12,1.02)],10,.0,5200,main=True)
m2=crack([P(.30,2.40),P(.44,2.20),P(.66,2.13),P(.80,1.95),P(1.06,1.88),P(1.17,1.70),P(1.38,1.60),P(1.60,1.35)],7.5,.05,4600,main=True)
for i,(q,w,t0) in {len(m)//5:((-.30,.02,-.20,-.15),3.2,.09),len(m)//2:((.15,-.22,.10,-.20),3.0,.20),int(len(m)*.72):((-.26,.05,-.20,.09),2.4,.27)}.items(): a=m[i]; b=a+np.array((q[0],-q[1]))*S; crack([a,b,b+np.array((q[2],-q[3]))*S],w,t0,3600,.95)
for i,(q,w,t0) in {len(m2)//3:((-.04,-.22,.10,-.16),2.8,.15),int(len(m2)*.62):((.24,.05,.18,.12),2.6,.24)}.items(): a=m2[i]; b=a+np.array((q[0],-q[1]))*S; crack([a,b,b+np.array((q[2],-q[3]))*S],w,t0,3600,.95)
crack([P(-1.95,2.06),P(-1.62,1.98),P(-1.44,1.80)],3.0,.18,3200)
for _ in range(9):   # hairlines
    a=(m if rng.random()<.6 else m2)[rng.integers(6,110)]; an=rng.uniform(0,6.28); L=rng.uniform(60,190); b=a+L*np.array((math.cos(an),math.sin(an))); crack([a,b],1.1,.25,3000,.55,taper=(1,.6))
_,lab=cv2.distanceTransformWithLabels((tm>8).astype('u1'),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); lut=np.zeros(lab.max()+1,'f4'); lut[lab[tm<8]]=tm[tm<8]; T=np.clip(lut[lab],0,1)
def noise(s): return cv2.resize(rng.standard_normal((int(H/s)+3,int(W/s)+3)).astype('f4'),(W,H),interpolation=cv2.INTER_CUBIC)
# broken-away plaster: facetted voronoi pieces around the main cracks
sd=np.full((H,W),255,'u1'); N=5200; sx,sy=rng.integers(0,W,N),rng.integers(0,H,N); sd[sy,sx]=0; _,vl=cv2.distanceTransformWithLabels(sd,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); dm=cv2.distanceTransform(255-mainm,cv2.DIST_L2,5); big=noise(330)*.8+noise(120)*.35; r_=np.clip((big+.05)*105,0,150); cid=vl[sy,sx]; ok=np.zeros(vl.max()+1,bool); ok[cid]=dm[sy,sx]<r_[sy,sx]; fl=ok[vl].astype('f4')
gx=np.arange(W,dtype='f4')[None,:]+noise(14)*2.6+noise(5)*1.1; gy=np.arange(H,dtype='f4')[:,None]+noise(14)*2.6+noise(5)*1.1; fl=cv2.remap(fl,gx,gy,cv2.INTER_LINEAR); fl=cv2.GaussianBlur(fl,(0,0),.9); core=cv2.remap(np.clip(core,0,1),gx,gy,cv2.INTER_LINEAR); core*=1-.8*fl
im=np.dstack([core,T,fl]); cv2.imwrite('/opt/ad/r/crack.png',(np.clip(im[:,:,::-1],0,1)*65535+.5).astype(np.uint16))
v=np.full((H,W,3),(200,215,222),'f4'); v=v*(1-fl[:,:,None])+np.array((95,120,170),'f4')*fl[:,:,None]; v=v*(1-core[:,:,None]); cv2.imwrite('/opt/ad/out/crack.jpg',cv2.resize(v,(1400,int(1400*H/W)),interpolation=cv2.INTER_AREA).astype('u1')); print('CRACK OK',im.shape,round(float(core.mean()),4),round(float(fl.mean()),4))
