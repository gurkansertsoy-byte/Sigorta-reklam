"""plates of film 14: one photo of a building site and the edits of this photo (empty plot, formwork, storm, finished house). The picture model moves everything by a pixel or two when it edits: every edit is first laid exactly over the photo, then enlarged like the plates of film 13.   tabak14.py [name...]"""
import sys,os; sys.path[:0]=['/opt/ad/src','/opt/ad/comp']
import numpy as np,cv2
IMG,SETS='/opt/ad/img/','/opt/ad/sets/'; KAY=248; W,H=1188,2112
ANA='f14_iskelet_12.png'
KAT={'f14_a':ANA,'f14_b':'e14_bos_21.png','f14_c':'e14_kalip_21.png','f14_f':'e14_bitmis_21.png','f14_s':'e14_firtina_21.png'}
# what is the same in the photo and in the edit (720 x 1280): the neighbouring houses, for the building itself its own corner and ends
KOMSU=[[(0,540),(128,575),(128,700),(0,690)],[(612,575),(719,535),(719,735),(612,720)]]
CIT=[[(0,945),(160,945),(170,1090),(0,1020)],[(170,945),(560,945),(560,1100),(380,1140),(170,1090)]]
BINA=[[(125,250),(610,250),(610,880),(125,880)]]
ORT={'f14_b':KOMSU+CIT,'f14_c':KOMSU+CIT,'f14_f':KOMSU,'f14_s':KOMSU+BINA}
oku=lambda f: cv2.imread(IMG+f)[:,:,::-1].astype('f4')/255
def kenar(a):
    g=cv2.GaussianBlur(a.mean(2),(0,0),1.); g=g/np.maximum(cv2.GaussianBlur(g,(0,0),18),.04); e=np.hypot(cv2.Sobel(g,cv2.CV_32F,1,0),cv2.Sobel(g,cv2.CV_32F,0,1)); return cv2.GaussianBlur(np.minimum(e,1.2),(0,0),.8)
def hizala(e,a,P,ad=''):
    """edit e laid over the photo a ; P: outlines of the unchanged parts"""
    m=np.zeros(a.shape[:2],'u1'); [cv2.fillPoly(m,[np.array(p,'i4')],255) for p in P]; A,E=kenar(a),kenar(e); M=np.eye(2,3,dtype='f4')
    for s in(9,5,1):
        try: _,M=cv2.findTransformECC(A,E,M,cv2.MOTION_AFFINE,(3,150,1e-6),m,s)
        except cv2.error as x: print(ad,'no match',s,str(x)[:60])
    k=np.array([[0,0,1],[719,0,1],[0,1279,1],[719,1279,1],[360,250,1],[130,850,1],[600,850,1]],'f4'); d=k@M.T-k[:,:2]; print(ad,'moved by',np.round(d,1).tolist(),flush=True)
    return cv2.warpAffine(e,M,(a.shape[1],a.shape[0]),flags=cv2.INTER_LANCZOS4|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE).clip(0,1),m
def renk(e,a,m):
    """same light as in the photo, judged by the unchanged parts"""
    q=m>0; f=lambda z: np.percentile(z[q],[5,25,50,75,95],axis=0); x,y=f(e),f(a); o=np.empty_like(e)
    for c in range(3): k=np.polyfit(x[:,c],y[:,c],1); o[:,:,c]=e[:,:,c]*k[0]+k[1]
    print('  light',np.round((y-x).mean(0),3)); return o.clip(0,1)
def buyut(a,kay=KAY):
    import sr; l=cv2.resize(a,(W,H),interpolation=cv2.INTER_LANCZOS4); l=l+np.clip(l-cv2.GaussianBlur(l,(0,0),1.6),-.10,.10)*.85; u=sr.up(a,W,H)*.30+l*.70
    t=np.array([u[y:y+8].mean(0) for y in range(0,240,8)]); t=cv2.GaussianBlur(t,(0,0),sigmaX=60,sigmaY=3); y=np.arange(kay)-kay; d=(t[0]-t[-1])/232.; sky=np.clip(t[0][None]+(-y)[:,None,None]*d[None]*np.linspace(.5,1,kay)[:,None,None],0,1).astype('f4'); b=np.vstack([sky,u[:H-kay]]); q=60; w=np.linspace(0,1,q)[:,None,None]; b[kay:kay+q]=b[kay:kay+q]*w+np.repeat(sky[-1:],q,0)*(1-w); return b
def yagmursuz(a,alt=935):
    """the picture model painted falling rain into the storm: thin, bright, nearly upright lines that would stand still in the film. They are replaced by what lies beside them (the rain of the film is a moving one) ; alt: below this row is the wet road with its rings"""
    a=a*255; g=a.mean(2); yan=lambda z,n: np.median(np.stack([np.roll(z,k,1) for k in range(-n,n+1)]),0); d=g-yan(g,5); ince=(d>7).astype('f4'); b=np.zeros_like(g)
    for e in np.arange(-.35,.36,.1): k=np.zeros((25,25),'f4'); k[np.arange(25),np.round(12+e*(np.arange(25)-12)).astype(int)]=1/25; b=np.maximum(b,cv2.filter2D(ince,-1,k))
    m=(b>.62)&(d>4); m[alt:]=False; m=cv2.GaussianBlur(cv2.dilate(m.astype('u1'),np.ones((3,3),'u1')).astype('f4'),(0,0),.7)[:,:,None]; return ((a*(1-m)+np.stack([yan(a[:,:,c],6) for c in range(3)],-1)*m)/255).astype('f4')
def firtina_temiz(e):
    """storm: less grain on the wet concrete ; a white label and a red patch come off the fence"""
    q=(e[:,:,::-1]*255+.5).astype('u1'); d=cv2.fastNlMeansDenoisingColored(q,None,6,6,5,15); e=.15*e+.85*d[:,:,::-1].astype('f4')/255; Y,X=np.mgrid[0:e.shape[0],0:e.shape[1]].astype('f4')
    r=lambda x0,y0,x1,y1,f: (np.clip((X-x0)/f+.5,0,1)*np.clip((x1-X)/f+.5,0,1)*np.clip((Y-y0)/f+.5,0,1)*np.clip((y1-Y)/f+.5,0,1))[:,:,None]
    m=r(336,884,353,908,2.); e=e*(1-m)+np.roll(e,(-1,19),(0,1))*m; m=r(290,898,342,940,8.); c=e[900:930,245:285].reshape(-1,3).mean(0); g=e.mean(2,keepdims=True); return (e*(1-m)+g*(c/c.mean())*m).astype('f4')
def kolsuz():
    """what lies behind the arm of the excavator: the photo once more without the arm, laid exactly over the photo ; the light is matched in kurgu/makine14.py, which uses only the parts behind the arm"""
    import subprocess; a,e=oku('f14_makine_11.png'),oku('e14_kolsuz_21.png'); e,_=hizala(e,a,[[(0,520),(120,560),(120,900),(0,900)],[(585,430),(719,330),(719,1000),(480,1000),(480,700)],[(0,1000),(719,1000),(719,1200),(0,1200)]],'f14_kolsuz'); cv2.imwrite(IMG+'e14_kolsuz_ham.png',(e[:,:,::-1]*255+.5).astype('u1')); subprocess.run([sys.executable,'/opt/ad/src/tabak13.py','f14_kolsuz',IMG+'e14_kolsuz_ham.png','kay=170'],check=True)
SERIT=dict(f14_s_yangin=(70,52,890,419,True),f14_s_hirsiz=(0,0,1088,512,True))      # cut-out x,y,w,h of the picture ; mirrored, because the label stands on the left
def serit(n):
    """wide picture for one of the four strips: 1188 px wide"""
    import sr; a=oku(n+'_11.png'); x,y,w,h,f=SERIT.get(n,(0,0,a.shape[1],a.shape[0],False)); a=np.ascontiguousarray(a[y:y+h,x:x+w][:,::-1] if f else a[y:y+h,x:x+w]); h=round(a.shape[0]*W/a.shape[1]); l=cv2.resize(a,(W,h),interpolation=cv2.INTER_LANCZOS4); l=l+np.clip(l-cv2.GaussianBlur(l,(0,0),1.6),-.10,.10)*.7; u=sr.up(a,W,h)*.30+l*.70; g=cv2.GaussianBlur(np.random.default_rng(13).normal(0,1,(h,W)).astype('f4'),(0,0),.8)*.010; np.save(SETS+n+'.npy',np.clip(u+g[:,:,None],0,1).astype('f2')); print(n,u.shape,flush=True)
if __name__=='__main__':
    if 'f14_kolsuz' in sys.argv: kolsuz(); sys.exit()
    for n in [q for q in sys.argv[1:] if q[:6]=='f14_s_']: serit(n)
    if any(q[:6]=='f14_s_' for q in sys.argv[1:]): sys.exit()
    a=oku(ANA); r=np.random.default_rng(13); g=cv2.GaussianBlur(r.normal(0,1,(H,W)).astype('f4'),(0,0),.8)*.013
    for n in sys.argv[1:] or KAT:
        f=IMG+KAT[n]
        if not os.path.exists(f): print('missing',f); continue
        e=oku(KAT[n])
        if n!='f14_a':
            if n=='f14_s': e=yagmursuz(e)
            e,m=hizala(e,a,ORT[n],n)
            if n!='f14_s': e=renk(e,a,m)
            else: e=firtina_temiz(e)
            cv2.imwrite(IMG+n+'_hiza.png',(e[:,:,::-1]*255+.5).astype('u1'))
        u=buyut(e); np.save(SETS+n+'.npy',np.clip(u+g[:,:,None],0,1).astype('f2')); print(n,u.shape,flush=True)
