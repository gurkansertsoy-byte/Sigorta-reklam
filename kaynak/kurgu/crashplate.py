# joins the crash photo and the ray-traced wet road into one plate: crashplate.py prefix out.npy
import sys; sys.path[:0]=['/opt/ad/comp']
import numpy as np,cv2,exr
P,OUT=sys.argv[1:3]; J=sys.argv[3] if len(sys.argv)>3 else '/opt/ad/out/crp.jpg'; PW,PH,SEAM=1843,2304,1614
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
oetf=lambda x:np.where(x<=.0031308,x*12.92,1.055*np.clip(x,1e-6,None)**(1/2.4)-.055)
def full(p):
    a=exr.read4(p).astype('f4')
    if a.shape[:2]!=(PH,PW): a=cv2.resize(a,(PW,PH),interpolation=cv2.INTER_CUBIC)
    return np.clip(a,0,None)
a=cv2.imread('/opt/ad/sets/crash2_x4.png')[:,:,::-1].astype('f4')/255; a=cv2.resize(a,(PW,1544),interpolation=cv2.INTER_AREA); o=np.zeros((PH,PW,3),'f4'); o[70:SEAM]=a; o[:70]=cv2.GaussianBlur(a[:70][::-1],(0,0),6)
g=full(P+'_a.exr'); m=np.clip(full(P+'_m.exr')[:,:,3],0,1)
if len(sys.argv)>4:      # outside the full-size window use the small render (never on screen)
    g2_=full(sys.argv[4]+'_a.exr'); m2=np.clip(full(sys.argv[4]+'_m.exr')[:,:,3],0,1); k=np.zeros((PH,PW),'f4'); k[1506:2224,246:1614]=1; k=cv2.GaussianBlur(k,(0,0),2); k[1512:2218,252:1608]=1; g=g*k[:,:,None]+g2_*(1-k[:,:,None]); m=m*k+m2*(1-k)
ga=np.clip(g[:,:,3:],1e-3,1); road=np.clip(oetf(np.clip(g[:,:,:3]/ga,0,1)),0,1).astype('f4')
Y,X=np.mgrid[0:PH,0:PW].astype('f4'); r=np.random.default_rng(5); n=sum(cv2.resize(r.random((int(PH/c)+3,int(PW/(c*2.2))+3)).astype('f4'),(PW,PH),interpolation=cv2.INTER_CUBIC)*w for c,w in((34,.5),(13,.3),(5,.2)))
# the photo's own road between the cars melts into the new road along an uneven edge; the cars stay untouched
gap=ss(838,866,X-(SEAM-Y)*.16)*(1-ss(1052,1082,X+(SEAM-Y)*.45)); e=SEAM-5-gap*(4+34*n); w=np.where(Y>=SEAM-1,1.,ss(0,1,(Y-e)/(4+9*gap))*np.where(gap>.02,1.,0.)); sill=1550+(X-1225)*.234+9; g2=ss(1226,1244,X)*(1-ss(1470,1492,X)); e2=np.maximum(sill,SEAM-6-30*n); w=np.maximum(w,g2*ss(0,1,(Y-e2)/10)); w=np.clip(w,0,1).astype('f4')[:,:,None]
o=o*(1-w)+road*w; m=np.where(Y<SEAM-120,0,m)[:,:,None]; o=o*(1-m)+road*m
# a sliver of light between the two stand-in boxes under the white car: heal it from its dark surroundings
x0,x1,y0,y1=1120,1270,1570,1700; q=(np.clip(o[y0:y1,x0:x1],0,1)*255).round().astype('u1'); k=np.zeros(q.shape[:2],'u1'); k[1612-y0:1646-y0,1174-x0:1218-x0]=255; h=cv2.inpaint(q,k,5,cv2.INPAINT_TELEA).astype('f4')/255; kk=cv2.GaussianBlur(k.astype('f4')/255,(0,0),2)[:,:,None]; o[y0:y1,x0:x1]=o[y0:y1,x0:x1]*(1-kk)+h*kk
np.save(OUT,np.clip(o,0,1).astype('f2')); im=(np.clip(o,0,1)[:,:,::-1]*255).astype('u1'); cv2.imwrite(J,im[1300:2160,300:1560],[1,93]); print('plate ok',float(o.min()),float(o.max()))
