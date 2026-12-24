import cv2,numpy as np
from scipy.interpolate import CubicSpline
A=cv2.imread('/opt/ad/plates/crash.png').astype('f4'); H,W=A.shape[:2]; Y,X=np.mgrid[0:H,0:W].astype('f4'); rng=np.random.default_rng(4)
def poly(ps,soft=1.2):
    S=4; m=np.zeros((H*S,W*S),'uint8'); cv2.fillPoly(m,[np.round(np.array(ps)*S).astype('i4')],255); m=cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA).astype('f4')/255; return cv2.GaussianBlur(m,(0,0),soft)[:,:,None] if soft else m[:,:,None]
def curve(ps,n=80):
    ps=np.array(ps,'f8'); t=np.r_[0,np.cumsum(np.hypot(*np.diff(ps,axis=0).T))]; s=np.linspace(0,t[-1],n); return np.stack([CubicSpline(t,ps[:,0])(s),CubicSpline(t,ps[:,1])(s)],1)
# roof + A pillar outer line
outer=curve([(-30,276),(90,277),(190,284),(262,300),(308,330),(338,385),(368,450),(392,497)])
inner=curve([(-30,297),(90,298),(180,304),(246,318),(286,344),(314,395),(343,455),(366,492)])
car=np.vstack([outer,[(392,520),(-30,520)]]); carm=poly(car,1.0)
# --- sky: smooth field from trusted sky pixels + cloud detail from the right hand sky
valid=np.zeros((H,W),'f4'); valid[0:300,470:900]=1; valid[196:262,0:25]=0; valid[205:262,150:230]=.5; valid[330:420,470:560]=1
yy=Y; dark=(A.mean(2)<95); valid[dark]=0
num=np.zeros_like(A); den=np.zeros((H,W),'f4')
for s in(200,120,70,40):
    w=cv2.GaussianBlur(valid,(0,0),s); f=cv2.GaussianBlur(A*valid[:,:,None],(0,0),s)/np.maximum(w,1e-6)[:,:,None]; k=np.clip(w*3,0,1)[:,:,None]; num=f if s==200 else num*(1-k)+f*k
src=A[0:420,470:1000]; hp=src-cv2.GaussianBlur(src,(0,0),46); hp[(A[0:420,470:1000].mean(2)<120)]=0; hp=cv2.GaussianBlur(np.clip(hp,-9,9),(0,0),5); det=np.zeros_like(A); m=hp[:,::-1]; det[0:420,40:570]=m; e=np.zeros((H,W),'f4'); e[10:330,70:540]=1; e=cv2.GaussianBlur(e,(0,0),30)[:,:,None]
n1=cv2.resize(rng.normal(0,1,(9,11)).astype('f4'),(W,H),interpolation=cv2.INTER_CUBIC); n2=cv2.resize(rng.normal(0,1,(22,26)).astype('f4'),(W,H),interpolation=cv2.INTER_CUBIC); cl=(n1*6+n2*2.6)[:,:,None]*np.array([1.05,1,.95]); top=np.clip(1-Y/520,0,1)[:,:,None]
sky=num*(1-.10*top)+det*e*.9+cl
sk=np.zeros((H,W),'f4'); sk[0:372,0:470]=1; sk[372:430,390:440]=0; sk=cv2.GaussianBlur(sk,(0,0),14); sk[:, :]=np.where((Y>372+40),0,sk); sk[0:330,0:430]=np.maximum(sk[0:330,0:430],1)
lamp=np.exp(-(np.maximum(0,np.abs(X-66)-62)/16)**2-(np.maximum(0,np.abs(Y-240)-28)/14)**2); sk=sk*(1-lamp); B=A*(1-sk[:,:,None])+sky*sk[:,:,None]
# distant left background under lamp line: keep post
# --- glass
gl_src=A[395:470,20:330]; ref=np.vstack([np.roll(gl_src,90,1)[:,::-1],np.roll(gl_src,170,1),np.roll(gl_src,40,1)[:,::-1],gl_src]);  G=np.zeros_like(A); h=ref.shape[0]; y0=470-h; G[max(0,y0):470,20:330]=ref[max(0,-y0):]; G[:, :20]=G[:,20:40][:,::-1]; G[:,330:430]=G[:,230:330][:,::-1]
Gh=np.clip(G-cv2.GaussianBlur(G,(0,0),7),-26,34); u=np.clip((Y-296)/(470-296),0,1)[:,:,None]; base=np.array([96,88,74],'f4')*(1-u)+cv2.GaussianBlur(A[430:470,40:320],(0,0),9).mean((0,1))*u; tree=cv2.GaussianBlur(cv2.resize(rng.normal(0,1,(12,30)).astype('f4'),(W,H),interpolation=cv2.INTER_CUBIC),(0,0),5)[:,:,None]; glass=base*(1+.10*tree*(1-u*.6))+Gh*1.0
diag=np.exp(-((X+ (Y-300)*.7-150)/70)**2)[:,:,None]*18*(1-u*.7); glass+=diag
gk=np.clip((452-Y)/46,0,1)[:,:,None]; im=poly(np.vstack([inner,[(366,520),(-30,520)]]),.8); C=B*(1-carm)+carm*(A*(1-gk)+glass*gk) if False else B.copy()
body=np.array([34,31,29],'f4')+0*A; # body colour (B,G,R)
C=B*(1-carm)+carm*np.where((Y<500)[:,:,None],body,A); C=C*(1-im)+im*(A*(1-gk)+glass*gk)
low=poly([(-30,462),(420,462),(420,560),(-30,560)],10); C=C*(1-low)+A*low
# rim light on the roof edge, seal line under the roof, droplets on the roof
def stroke(ps,off,th,col,a):
    global C
    m=np.zeros((H*4,W*4),'uint8'); cv2.polylines(m,[np.round((ps+np.array(off))*4).astype('i4')],False,255,int(th*4),cv2.LINE_AA); m=cv2.GaussianBlur(cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA).astype('f4')/255,(0,0),.7)[:,:,None]*a; C=C*(1-m)+np.array(col,'f4')*m
stroke(outer[:74],(0,2.2),2.6,(196,188,182),.75); stroke(outer[:74],(-1,7),3,(92,86,82),.5); stroke(inner[:72],(1,0),3.0,(14,13,12),.9); stroke(inner[:72],(-3,3),1.5,(120,112,96),.35)
for _ in range(150):
    t=rng.random(); i=int(t*70); p=outer[i]*(1-(r:=rng.random()))+inner[min(i,79)]*r; cv2.circle(C,(int(p[0]),int(p[1])),1,tuple(float(v) for v in rng.uniform(46,86)*np.array([1.04,1,.96])),-1,cv2.LINE_AA)
rb=(carm*(1-im)*(Y<470)[:,:,None]); C=C*(1-rb*.8)+cv2.GaussianBlur(C,(0,0),.8)*rb*.8; C+=rng.normal(0,1.6,(H,W,1))*sk[:,:,None]; C[862:,:]=C[855:863,:].mean(0) if False else C[862:,:]
C=np.clip(C,0,255).astype('uint8'); cv2.imwrite('/opt/ad/plates/crash2.png',C[:858]); cv2.imwrite('/opt/ad/out/cr.jpg',C[:640],[1,92])
