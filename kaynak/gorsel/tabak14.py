"""plates of film 14: the photo of the empty plot and its edits (stormy evening, garden around the finished house). The picture model moves everything by a pixel or two when it edits: every edit is first laid exactly over the photo. Then the plates are enlarged, set to the measures of the 3D camera (kurgu/olcu14.py) and freed from their sky: behind the town moves another one.
tabak14.py d f b f14_s_... m_gok14...      -> sets/f14_{d,f,b}_m.npz: F = picture without its sky (already multiplied), A = share of sky"""
import sys,os; sys.path[:0]=['/opt/ad/src','/opt/ad/comp']
import numpy as np,cv2
from olcu14 import PW,PH,CY,UFUK
IMG,SETS='/opt/ad/img/','/opt/ad/sets/'; W,H=1188,2112; D=int(round(CY-UFUK*1.65))      # row of the plate in which the photo begins
ANA='f14_arsa_11.png'
KAT={'d':ANA,'f':'e14_arsa_firtina_21.png','b':'e14_bahce_21.png'}
oku=lambda f: cv2.imread(IMG+f)[:,:,::-1].astype('f4')/255
def kenar(a):
    g=cv2.GaussianBlur(a.mean(2),(0,0),1.); g=g/np.maximum(cv2.GaussianBlur(g,(0,0),18),.04); e=np.hypot(cv2.Sobel(g,cv2.CV_32F,1,0),cv2.Sobel(g,cv2.CV_32F,0,1)); return cv2.GaussianBlur(np.minimum(e,1.2),(0,0),.8)
def hizala(e,a,P,ad=''):
    """edit e laid over the photo a ; P: outlines of the unchanged parts"""
    m=np.zeros(a.shape[:2],'u1'); [cv2.fillPoly(m,[np.array(p,'i4')],255) for p in P]; A,E=kenar(a),kenar(e); M=np.eye(3,dtype='f4')
    for s in(9,5,3,1):
        try: c,M=cv2.findTransformECC(A,E,M,cv2.MOTION_HOMOGRAPHY,(3,200,1e-7),m,s)
        except cv2.error as x: print(ad,'no match',s,str(x)[:60])
    k=np.array([[[0,560],[719,560],[0,960],[719,960],[275,90]]],'f4'); print(ad,'match %.3f moved by'%c,np.round(cv2.perspectiveTransform(k,M)-k,1)[0].tolist(),flush=True)
    return cv2.warpPerspective(e,M,(a.shape[1],a.shape[0]),flags=cv2.INTER_LANCZOS4|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE).clip(0,1)
def buyut(a):
    import sr; l=cv2.resize(a,(W,H),interpolation=cv2.INTER_LANCZOS4); l=l+np.clip(l-cv2.GaussianBlur(l,(0,0),1.6),-.10,.10)*.85; return np.clip(sr.up(a,W,H)*.30+l*.70,0,1)
def yerlestir(u):
    """the enlarged photo in the plate of the 3D camera ; above it its first row goes on (sky)"""
    o=np.empty((PH,PW,3),'f4'); o[D:]=u[:PH-D]; o[:D]=u[4:12].mean(0)[None]; return o
def gok(o,lo=.030,hi=.13):
    """share of sky of every pixel. The sky of the photo is one even gradient: it is filled from the upper edge as long as the colour hardly changes from one pixel to the next (windows are blue, too, but they do not hang together with it) ; what differs from the gradient is not sky"""
    h=D+int(690*1.65); q=o[D:h]; Y,X=np.mgrid[0:q.shape[0],0:W].astype('f4'); u,v=X/594.-1,Y/600.-1; B=np.stack([np.ones_like(u),u,v,u*v,u*u,v*v,v**3,u*u*v,v**4,u*v*v,u**4],-1); r=np.random.default_rng(1)
    g=cv2.GaussianBlur(q,(0,0),2.); e=np.sqrt((np.gradient(g,axis=0)**2+np.gradient(g,axis=1)**2).sum(2)); n,l=cv2.connectedComponents((e<.0085).astype('u1'),connectivity=4); ust=np.unique(l[4]); ok=np.isin(l,ust[ust>0]); ok&=(q[:,:,2]>q[:,:,0]+.02)
    for i in range(6): yy,xx=np.where(ok); s=r.choice(len(yy),min(40000,len(yy)),False); c=np.linalg.lstsq(B[yy[s],xx[s]],q[yy[s],xx[s]],rcond=None)[0]; P=(B@c).astype('f4'); d=np.sqrt(((q-P)**2).sum(2)); ok&=d<(.16 if i<2 else .09)
    d=cv2.GaussianBlur(d,(0,0),.6); b=((d<.055)&(cv2.dilate(ok.astype('u1'),np.ones((9,9),'u1'))>0)).astype('u1'); b=cv2.dilate(cv2.morphologyEx(b,cv2.MORPH_CLOSE,np.ones((3,3),'u1')),np.ones((5,5),'u1')); al=np.clip(1-(d-lo)/(hi-lo),0,1)*b
    print('  sky: gradient fits to %.3f'%d[ok].mean(),flush=True); A=np.zeros((PH,PW,1),'f4'); A[:D]=1; A[D:h,:,0]=al; F=o.copy(); F[:D]=0; F[D:h]=np.clip(q-P*al[:,:,None],0,1); return F,A
def renk(e):
    """how the drawn house has to be graded so that it has the light of the garden photo: a curve through its brightness steps (outside the trees) and a factor per colour"""
    q=cv2.imread('/opt/ad/out/bina/f_gun.png',-1).astype('f4')/65535.; m=(q[:,:,3]>.99); Y,X=np.mgrid[0:PH,0:PW]; y=(Y-D)/1.65; m&=(y>250)&(y<455)&(X>150); c=q[:,:,2::-1][m]; g=e[m]; K=[]
    S=[3,10,20,30,40,50,60,70,80,90,97]; w=np.array((.30,.55,.15),'f4'); p=np.percentile(c@w,S); z=np.percentile(g@w,S); p=np.concatenate([[0.],p,[1.]]); z=np.concatenate([[0.],z,[min(1.,z[-1]+(1-p[-2])*.9)]]); y=c@w; b=c*(np.interp(y,p,z)/np.maximum(y,1e-3))[:,None]; d=(np.median(g,0)/np.median(b,0)); print('  light',np.round(p,2).tolist(),'->',np.round(z,2).tolist(),'colours',np.round(d,3),flush=True)
    return np.stack([p,z,np.concatenate([d,np.zeros(len(p)-3)])]).astype('f4')
def grenli(F,A,s=.012): g=cv2.GaussianBlur(np.random.default_rng(13).normal(0,1,(PH,PW)).astype('f4'),(0,0),.8)*s; return np.clip(F+g[:,:,None]*(1-A),0,1)
SERIT=dict(f14_s_yangin=(70,52,890,419,True),f14_s_hirsiz=(0,0,1088,512,True))      # cut-out x,y,w,h of the picture ; mirrored, because the label stands on the left
def serit(n):
    """wide picture for one of the four strips: 1188 px wide"""
    import sr; a=oku(n+'_11.png'); x,y,w,h,f=SERIT.get(n,(0,0,a.shape[1],a.shape[0],False)); a=np.ascontiguousarray(a[y:y+h,x:x+w][:,::-1] if f else a[y:y+h,x:x+w]); h=round(a.shape[0]*W/a.shape[1]); l=cv2.resize(a,(W,h),interpolation=cv2.INTER_LANCZOS4); l=l+np.clip(l-cv2.GaussianBlur(l,(0,0),1.6),-.10,.10)*.7; u=sr.up(a,W,h)*.30+l*.70; g=cv2.GaussianBlur(np.random.default_rng(13).normal(0,1,(h,W)).astype('f4'),(0,0),.8)*.010; np.save(SETS+n+'.npy',np.clip(u+g[:,:,None],0,1).astype('f2')); print(n,u.shape,flush=True)
if __name__=='__main__':
    for n in [q for q in sys.argv[1:] if q[:6]=='f14_s_']: serit(n)
    for n in [q for q in sys.argv[1:] if q[:5]=='m_gok']:      # the clouds: only their own soft shapes, without the grain of the picture model (enlarged it looks like dirt)
        a=cv2.imread(IMG+n+'_11.png'); b=cv2.fastNlMeansDenoisingColored(a,None,5,7,7,25).astype('f4'); b=cv2.GaussianBlur(b,(0,0),1.1); np.save(SETS+n+'.npy',np.clip(b[:,:,::-1]/255.,0,1).astype('f2')); print(n,a.shape,'grain %.2f -> %.2f'%tuple((z.astype('f4')-cv2.GaussianBlur(z.astype('f4'),(0,0),4))[60:260,300:900].std() for z in (a,b)),flush=True)
    for n in [q for q in sys.argv[1:] if q in KAT]:
        e=oku(KAT[n])
        if n=='f': e=hizala(e,oku(ANA),[[(0,540),(719,540),(719,935),(0,935)]],n)      # the empty plot in the storm: everything stands where it stood
        if n=='b': e=hizala(e,oku('k14_bitmis.png'),[[(55,250),(275,80),(640,255),(640,560),(55,470)]],n)      # the garden: the house is the same
        o=yerlestir(buyut(e)) if '--hizli' not in sys.argv else yerlestir(cv2.resize(e,(W,H),interpolation=cv2.INTER_CUBIC))
        if n=='f':      # the outline of the town is the one of the day ; dark clouds are no even gradient
            A=np.load(SETS+'f14_d_m.npz')['A'].astype('f4'); u=cv2.GaussianBlur((A>.98).astype('f4'),(0,0),9); bul=np.stack([cv2.GaussianBlur(o[:,:,c]*(A[:,:,0]>.98),(0,0),9) for c in range(3)],-1)/np.maximum(u,1e-3)[:,:,None]; F=np.clip(o-bul*A,0,1)*(A<.995)
        else: F,A=gok(o)
        if n=='b':      # above the fifth storey stands the drawn house (it is sharper), below it the house of this picture with the trees in front of it
            y=(np.arange(PH,dtype='f4')-D)/1.65; on=np.clip((y-415)/48,0,1); on=(on*on*(3-2*on))[:,None]*np.ones((1,PW),'f4'); ev=cv2.imread('/opt/ad/out/bina/f_gun.png',-1)[:,:,3]>9000; ev=cv2.dilate(ev.astype('u1'),np.ones((11,11),'u1')); ev[int(D+463*1.65):]=0; ev=cv2.GaussianBlur(ev.astype('f4'),(0,0),1.)[:,:,None]*(1-on[:,:,None]); F=F*(1-ev); A=A*(1-ev)+ev; np.save(SETS+'f14_b_on.npy',on.astype('f2')); np.save(SETS+'f14_b_renk.npy',renk(o))
        np.savez(SETS+f'f14_{n}_m.npz',F=grenli(F,A).astype('f2'),A=A.astype('f2')); print(n,F.shape,'sky %.1f %%'%(100*A.mean()),flush=True)
