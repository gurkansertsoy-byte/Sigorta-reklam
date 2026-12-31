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
def hizala(e,a,P,ad='',tip=cv2.MOTION_HOMOGRAPHY):
    """edit e laid over the photo a ; P: outlines of the unchanged parts"""
    m=np.zeros(a.shape[:2],'u1'); [cv2.fillPoly(m,[np.array(p,'i4')],255) for p in P]; A,E=kenar(a),kenar(e); M=np.eye(3,dtype='f4') if tip==cv2.MOTION_HOMOGRAPHY else np.eye(2,3,dtype='f4')
    for s in(9,5,3,1):
        try: c,M=cv2.findTransformECC(A,E,M,tip,(3,200,1e-7),m,s)
        except cv2.error as x: print(ad,'no match',s,str(x)[:60])
    M=np.vstack([M,[0,0,1]]).astype('f4') if len(M)==2 else M; k=np.array([[[0,560],[719,560],[0,960],[719,960],[275,90]]],'f4'); print(ad,'match %.3f moved by'%c,np.round(cv2.perspectiveTransform(k,M)-k,1)[0].tolist(),flush=True)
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
def yum(u): u=np.clip(u,0,1); return u*u*(3-2*u)
def cok_kat(b,n=4):
    """the building behind the two people gets n more storeys, so that it is the same large house as in the other scenes: the storey below its open top floor is repeated upwards. On a flat front "one storey higher" is a shift that changes evenly from column to column."""
    h,w=b.shape[:2]; R=1130; X=np.arange(w,dtype='f4'); y2=np.where(X>=176,701+.41*(X-176),701+.348*(176-X)).astype('f4'); De=np.where(X>=178,227-.133*(X-178),227+.04*(178-X)).astype('f4'); q=b[:R]; Y=np.arange(R,dtype='f4')[:,None]
    ust=np.interp(X,(0,60,110,290,480,740,905,930,1187),(640,640,555,515,620,745,845,960,990)); u,v=np.meshgrid(X/594-1,Y[:,0]/560-1); T=np.stack([u**i*v**j for i in range(5) for j in range(5) if i+j<=5],-1); m=Y<ust[None]-14; g=np.zeros_like(q); r=np.random.default_rng(3)
    for c in range(3):
        yy,xx=np.where(m); i=r.choice(len(yy),60000,False); yy,xx=yy[i],xx[i]; k=np.linalg.lstsq(T[yy,xx],q[yy,xx,c],rcond=None)[0]; g[:,:,c]=T@k
    print('  sky fits to %.4f'%np.abs(q-g)[m].mean(),flush=True); d=cv2.GaussianBlur(np.abs(q-g).max(2),(0,0),.8); al=np.clip((d-.035)/.10,0,1)*(1-np.clip((cv2.GaussianBlur((q-g).min(2),(0,0),1.)+.07)/.04,0,1))*np.clip((Y-ust[None]+14)/14,0,1)*np.clip((922-X)/6,0,1); al=al*(1-yum((Y-y2[None]-17)/9)*yum((X-845)/14)); F=np.clip(q-g*(1-al[:,:,None]),0,1)*(al[:,:,None]>0)
    kask=np.interp(X,(770,785,800,820,850,880,905,940),(1130,1110,1080,1056,1036,1023,1018,1014)).astype('f4')      # what lies lower is the helmet of the man ; beyond the last pillar the slabs end free in the air
    def yukari(e):
        k=np.clip(np.ceil((y2[None]-Y)/De[None]+e/De[None]),0,n); s=Y+k*De[None]; s=np.where((s>kask[None])&(X[None]>770)&(X[None]<=859),kask[None]-(s-kask[None])*np.clip((846-X)/50,0,.25),s).astype('f4'); M=np.repeat(X[None],R,0); return [cv2.remap(z.astype('f4'),M,s,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE) for z in (F,al)]
    P=[yukari(e) for e in (-4.,-1.5,1.5,4.)]; F2=np.mean([p_[0] for p_ in P],0); a2=np.clip(np.mean([p_[1] for p_ in P],0),0,1)[:,:,None]; no=cv2.GaussianBlur(r.normal(0,1,q.shape[:2]).astype('f4'),(0,0),.8); no=no/no.std()*float((q-cv2.GaussianBlur(q,(0,0),2))[40:400,100:1000].std())
    eski=np.clip(cv2.GaussianBlur(cv2.dilate((al>.02).astype('f4'),np.ones((25,25),'u1')),(0,0),6),0,1)[:,:,None]; S=q*(1-eski)+(g+no[:,:,None])*eski; o=S*(1-a2)+F2; w_=(np.clip((y2[None]-Y)/3+.5,0,1)*yum((960-X)/28))[:,:,None]; o=q*(1-w_)+o*w_; c=b.copy(); c[:R]=np.clip(o,0,1); return c
def renk2():
    """the upper floors of the finished house are drawn, the lower ones are the photo: which colour of the drawing has which colour in the photo (walls and glass where no tree stands in front of them)"""
    r=SETS+'f14_b_renk2.npy'; os.path.exists(r) and os.remove(r); import sahne14 as S; C,A=S.bina('f_gun'); F=S.kat('b')[0][S.Y0:S.Y1]; on=np.load(SETS+'f14_b_on.npy').astype('f4')[S.Y0:S.Y1]; Y,X=np.mgrid[0:A.shape[0],0:PW]; y,x=(Y+S.Y0-80)*.909,X*.909
    m=(A[:,:,0]>.99)&(on>.98)&(((x>440)&(x<600)&(y<1610))|((x>768)&(x<806)&(y<1610))|((y<1310)&(x>90))); c,g=[cv2.GaussianBlur(z,(0,0),2.2)[m] for z in (C,F)]; i=np.random.default_rng(1).choice(len(c),min(60000,len(c)),False); c,g=c[i],g[i]; P=S.kare(c); w=np.ones(len(c))
    for _ in range(8): M=np.linalg.solve((P*w[:,None]).T@P+1e-3*len(c)*np.diag([0,.02,.02,.02]+[.2]*6),(P*w[:,None]).T@g); w=1/np.maximum(np.abs(P@M-g).mean(1),.02)
    np.save(r,M.astype('f4')); print('  colours of the drawn floors: %.3f -> %.3f off the photo'%(np.abs(c-g).mean(),np.abs(P@M-g).mean()),flush=True)
def islak(F,gun):
    """storm: the picture model had turned the sheet-metal fence into a railing. The fence is the one of the day photo, seen in the dim blue light and wet ; and the puddles in front of the house show the house, not the windows of the town behind it"""
    x=np.arange(PW)/1.65; yc=np.interp(x,(0,360,720),(787.,792.,796.))*1.65+D; Y,X=np.mgrid[0:PH,0:PW].astype('f4'); q=cv2.imread('/opt/ad/out/bina/s10_firtina.png',-1).astype('f4')/65535.; al=np.clip(q[:,:,3],0,1); ev=(al>.97)&(q[:,:,:3].max(2)>.012); ev[:1700]=ev[1700:1701]; c=q[:,:,2::-1]*al[:,:,None]
    yb=np.array([np.where(ev[:,i])[0].max() if ev[:,i].any() else 0 for i in range(PW)],'f4'); k=yb>1820; yb=np.interp(np.arange(PW),np.where(k)[0],cv2.medianBlur(yb[k][:,None],5)[:,0]); en=np.zeros(PW,'f4'); en[k]=1; en=cv2.GaussianBlur(en[None],(0,0),12)[0]
    dal=1.6*np.sin(Y*.9+np.sin(X*.05)*2)+1.2*np.sin(Y*.37+X*.02); R=cv2.remap(np.ascontiguousarray(c),(X+dal).astype('f4'),(2*yb[None]-Y).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT); R=cv2.GaussianBlur(R,(0,0),sigmaX=.8,sigmaY=2.2)*np.array((.80,.95,1.12),'f4')*1.25
    l=cv2.GaussianBlur(F.mean(2),(0,0),1.5); su=np.clip((l-.055)/.05,0,1)*np.clip((Y-yb[None]-2)/14,0,1)*en[None]; su=su[:,:,None]; F=F*(1-su*.86)+R*su*.95
    m=np.clip(Y-yc[None]+.5,0,1)[:,:,None]; g=gun.mean(2,keepdims=True); w=(g*.62+gun*.38)*.40+.012; r=np.random.default_rng(4); iz=cv2.GaussianBlur(cv2.resize(r.normal(0,1,(40,PW)).astype('f4'),(PW,PH),interpolation=cv2.INTER_CUBIC),(0,0),.9)[:,:,None]; w=w*(1+.16*np.clip(iz,-1.5,2.5))*np.array((.58,.76,1.02),'f4'); parla=np.exp(-((Y-yc[None]-3)/3.)**2)[:,:,None]*.10*np.array((.7,.85,1.),'f4')
    return np.clip(F*(1-m)+(w+parla)*m,0,1)
def grenli(F,A,s=.012): g=cv2.GaussianBlur(np.random.default_rng(13).normal(0,1,(PH,PW)).astype('f4'),(0,0),.8)*s; return np.clip(F+g[:,:,None]*(1-A),0,1)
SERIT=dict(f14_s_yangin2=(0,0,1088,512,True,12),f14_s_hirsiz=(0,0,1088,512,True))      # cut-out x,y,w,h of the picture ; mirrored, because the label stands on the left ; number of the photo (11 if none)
YAMA=dict(f14_s_yangin2=((318,319,391,337,67,-3.6),(286,330,309,342,103,-5.6)))      # chalk marks on a burnt beam that look like letters: x0,y0,x1,y1 is covered with a clean piece of the same beam dx,dy further on
def serit(n):
    """wide picture for one of the four strips: 1188 px wide"""
    import sr; q=SERIT.get(n); a=oku(n+'_%d.png'%(q[5] if q and len(q)>5 else 11)); x,y,w,h,f=q[:5] if q else (0,0,a.shape[1],a.shape[0],False)
    for x0,y0,x1,y1,dx,dy in YAMA.get(n,()): m=np.zeros(a.shape[:2],'f4'); m[y0:y1,x0:x1]=1; m=cv2.GaussianBlur(m,(0,0),1.6)[:,:,None]; a=(a*(1-m)+cv2.warpAffine(a,np.array([[1,0,-dx],[0,1,-dy]],'f4'),(a.shape[1],a.shape[0]),borderMode=cv2.BORDER_REPLICATE)*m).astype('f4')
    a=np.ascontiguousarray(a[y:y+h,x:x+w][:,::-1] if f else a[y:y+h,x:x+w]); h=round(a.shape[0]*W/a.shape[1]); l=cv2.resize(a,(W,h),interpolation=cv2.INTER_LANCZOS4); l=l+np.clip(l-cv2.GaussianBlur(l,(0,0),1.6),-.10,.10)*.7; u=sr.up(a,W,h)*.30+l*.70; g=cv2.GaussianBlur(np.random.default_rng(13).normal(0,1,(h,W)).astype('f4'),(0,0),.8)*.010; np.save(SETS+n+'.npy',np.clip(u+g[:,:,None],0,1).astype('f2')); print(n,u.shape,flush=True)
# yellow helmets for the three workers (on Turkish sites white is the engineer, yellow the worker).  The outline of each shell in the photo: rough outside, sure inside, and the rims with their undersides point by point
BARET=[([(74,940),(78,905),(104,868),(120,830),(165,790),(222,778),(262,768),(308,784),(328,816),(358,850),(376,900),(379,936),(392,962),(380,992),(350,1004),(347,972),(318,936),(270,914),(200,902),(140,908),(118,930),(108,968),(92,972)],
        [(118,885),(135,840),(175,802),(235,790),(290,786),(315,820),(345,858),(360,905),(362,926),(330,914),(280,898),(200,889),(145,890)],
        [[(118,880),(109,880),(102,890),(90,905),(82,915),(79.5,925),(80,940),(84,950),(90,958),(97,966),(103,955),(105,949),(101,938),(98,928),(97,919),(104,911),(112,906),(122,902),(135,899),(152,897.6),(168,896),(184,896),(202,897.6),(222,900.6),(222,885)],
         [(320,905),(368,894),(372.4,920),(374,930),(375.6,937),(379.4,938),(380,950),(383.4,957),(382.6,964),(381,972),(378,980),(373,988),(367,994),(360,998),(355,1000),(353,994),(351,988),(352,978),(354.4,970),(355,958),(354.4,947),(352,943.6),(344,938),(332,932),(320,927)]]),
       ([(450,945),(458,900),(470,868),(490,820),(520,785),(552,768),(575,756),(620,754),(655,768),(690,790),(720,830),(740,885),(754,920),(758,950),(735,975),(716,968),(712,930),(690,916),(600,909),(520,916),(498,935),(494,968),(478,968)],
        [(488,890),(500,835),(530,795),(575,770),(620,766),(660,782),(700,825),(724,880),(728,905),(690,897),(600,891),(520,898)],
        [[(490,872),(480,872),(478,893),(471,895),(468.6,904),(467,917),(461,922),(457.4,930),(457.4,938),(460,947),(467,957),(477,964),(486,969),(487.4,966),(487,950),(485,946),(484,930),(482,922.4),(492,919),(505,913),(525,907),(545,904),(565,902.4),(595,901.6),(595,885)],
         [(690,890),(735.6,890),(737,899),(741,903),(743,917),(748,922),(752,932),(753.4,940),(752.4,950),(748,958),(740,966),(731,971),(724,975),(725,968),(725.6,958),(725,948),(724,936),(723,925),(715,922),(712,917),(702,911),(690,907)]]),
       ([(786,992),(800,962),(806,930),(818,880),(850,830),(880,800),(925,786),(975,792),(1025,820),(1065,865),(1090,910),(1100,935),(1120,960),(1118,985),(1095,1004),(1086,975),(1070,948),(1035,938),(960,938),(880,952),(836,970),(832,1006),(815,1004)],
        [(820,940),(830,885),(860,835),(895,805),(930,796),(975,802),(1020,830),(1055,875),(1080,922),(1085,930),(1040,921),(960,922),(880,936)],
        [[(840,905),(818,906),(814,930),(814,945),(808,951),(808,962),(807.6,968),(806,973.5),(798.5,978),(791.5,985),(789.5,990.5),(797,997),(808,1001.5),(820,1006.5),(831,1012.5),(833,1006),(832,990),(828,986),(824,978),(825,972),(840,965),(860,957),(880,950),(900,944),(930,940),(930,920)],
         [(1040,905),(1087,903),(1094,926),(1106,936),(1114,950),(1116,964),(1113,976),(1106,984),(1100,990),(1093,995),(1088,980),(1084,960),(1076,944),(1066,934),(1060,929.6),(1040,928)]])]
def _dol(sekil,P,x0,y0,k=8): m=np.zeros((sekil[0]*k,sekil[1]*k),'u1'); cv2.fillPoly(m,[np.round((np.array(P,'f4')-(x0,y0)+.5)*k).astype('i4')],1); return cv2.resize(m.astype('f4'),(sekil[1],sekil[0]),interpolation=cv2.INTER_AREA)
def sari_baret(b):
    lin=lambda s:np.where(s<=.04045,s/12.92,((np.maximum(s,.04045)+.055)/1.055)**2.4).astype('f4'); srgb=lambda l:np.where(l<=.0031308,l*12.92,1.055*np.maximum(l,.0031308)**(1/2.4)-.055).astype('f4'); G=cv2.GaussianBlur; b=b.copy()
    for d,ic,kenar in BARET:
        x0,y0=(np.min(d,0)-34).astype(int); x1,y1=(np.max(d,0)+34).astype(int); x0=max(x0,0); q=b[y0:y1,x0:x1]; u=(np.clip(q,0,1)[:,:,::-1]*255).astype('u1'); S=q.shape[:2]; g=np.full(S,cv2.GC_BGD,'u1'); g[_dol(S,d,x0,y0)>.5]=cv2.GC_PR_BGD
        g[(u.min(2)>150)&(g==cv2.GC_PR_BGD)]=cv2.GC_PR_FGD; g[_dol(S,ic,x0,y0)>.5]=cv2.GC_FGD; cv2.grabCut(u,g,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK); m=((g==1)|(g==3)).astype('u1'); n,L,s,_=cv2.connectedComponentsWithStats(m); m=(L==1+np.argmax(s[1:,4])).astype('f4')
        m=np.maximum.reduce([m]+[_dol(S,P,x0,y0) for P in kenar]); hole=(m<.5).astype('u1'); n,L,s,_=cv2.connectedComponentsWithStats(hole)
        for k in range(1,n):
            if s[k,4]<60: m[L==k]=1
        m=G(cv2.dilate(m,np.ones((3,3),'u1')),(0,0),.7); l=lin(np.clip(q,0,1)); Y=(l@np.array((.30,.59,.11),'f4'))[:,:,None]
        # at the edge a pixel is part helmet, part background: its share follows from the two pure colours next to it
        K=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)); I=cv2.erode((m>.5).astype('u1'),K).astype('f4'); O=1-cv2.dilate((m>.5).astype('u1'),K).astype('f4'); fil=lambda w:np.dstack([G(l[:,:,c]*w,(0,0),2.6) for c in range(3)])/np.maximum(G(w,(0,0),2.6),1e-4)[:,:,None]
        h,a=np.nan_to_num(fil(I)),np.nan_to_num(fil(O)); v=h-a; f=(v*v).sum(2); al=((l-a)*v).sum(2)/np.maximum(f,1e-4); guven=np.clip((np.sqrt(f)-.10)/.20,0,1); band=(1-I)*(1-O); al=np.where(band>0,np.clip(al,0,1)*guven+m*(1-guven),m); al=np.where(I>0,1.,np.where(O>0,0.,al)).astype('f4')[:,:,None]
        saf=np.where(I[:,:,None]>0,l,np.where(al>.3,np.clip((l-(1-al)*a)/np.maximum(al,.3),0,1.1),h)); Ys=(saf@np.array((.30,.59,.11),'f4'))[:,:,None]; ton=(np.maximum(saf,1e-4)/np.maximum(Ys,.01))**.35; ton=ton/(ton@np.array((.30,.59,.11),'f4'))[:,:,None]      # less of the colour that the vests and faces throw on the white
        r=Ys*ton*(np.clip(Ys,.02,1)/.86)**.22*np.array((1.04,.63,.028),'f4')+np.clip((Ys-.88)/.12,0,1)**2*np.array((.06,.13,.20),'f4')+.008*Ys      # yellow plastic, its shadows, its gloss
        b[y0:y1,x0:x1]=np.where(al>0,srgb(np.clip(l+al*(r-saf),0,1)),q)
    return b
if __name__=='__main__':
    for n in [q for q in sys.argv[1:] if q[:6]=='f14_s_']: serit(n)
    if 'f14_ekip' in sys.argv[1:]:
        f=SETS+'f14_ekip_foto.npy'; os.path.exists(f) or np.save(f,np.load(SETS+'f14_ekip.npy')); np.save(SETS+'f14_ekip.npy',cok_kat(np.load(f).astype('f4')).astype('f2')); print('f14_ekip',flush=True)
    if 'f14_isci' in sys.argv[1:]:      # the three workers stand 300 rows lower in the film than in their photo: above their heads is the place for the text. The evening sky goes on upwards
        b=np.load(SETS+'f14_isci.npy').astype('f4'); k=300
        if b.shape[0]==H and not os.path.exists(SETS+'f14_isci_foto.npy'): np.save(SETS+'f14_isci_foto.npy',b.astype('f2'))
        b=sari_baret(np.load(SETS+'f14_isci_foto.npy').astype('f4')); t=np.array([b[y:y+6].mean(0) for y in (3,15)]); t=np.stack([cv2.GaussianBlur(q[None],(0,0),40)[0] for q in t]); d=(t[0]-t[1])/12.; r=np.arange(k,0,-1,dtype='f4')[:,None,None]
        d=np.repeat(d.mean(0)[None],W,0); g=cv2.GaussianBlur(np.random.default_rng(5).normal(0,1,(k,W)).astype('f4'),(0,0),.8)*.013; s=np.clip(t[0][None]+d[None]*np.minimum(r,160+(r-160).clip(0)*.4)*.8+g[:,:,None],0,1); o=np.vstack([s,b[:H-k]]); w=np.linspace(0,1,24)[:,None,None]; o[k:k+24]=np.repeat(s[-1:],24,0)*(1-w)+o[k:k+24]*w
        np.save(SETS+'f14_isci.npy',o.astype('f2')); print('f14_isci',o.shape,flush=True)
    for n in [q for q in sys.argv[1:] if q[:5]=='m_gok']:      # the clouds: only their own soft shapes, without the grain of the picture model (enlarged it looks like dirt)
        a=cv2.imread(IMG+n+'_11.png'); b=cv2.fastNlMeansDenoisingColored(a,None,5,7,7,25).astype('f4'); b=cv2.GaussianBlur(b,(0,0),1.1); np.save(SETS+n+'.npy',np.clip(b[:,:,::-1]/255.,0,1).astype('f2')); print(n,a.shape,'grain %.2f -> %.2f'%tuple((z.astype('f4')-cv2.GaussianBlur(z.astype('f4'),(0,0),4))[60:260,300:900].std() for z in (a,b)),flush=True)
    for n in [q for q in sys.argv[1:] if q in KAT]:
        e=oku(KAT[n])
        if n=='f': e=hizala(e,oku(ANA),[[(0,545),(719,545),(719,704),(0,704)]],n,cv2.MOTION_AFFINE)      # the empty plot in the storm: town and far fence stand where they stood
        if n=='b': e=hizala(e,oku('k14_bitmis.png'),[[(55,250),(275,80),(640,255),(640,560),(55,470)]],n)      # the garden: the house is the same
        o=yerlestir(buyut(e)) if '--hizli' not in sys.argv else yerlestir(cv2.resize(e,(W,H),interpolation=cv2.INTER_CUBIC))
        if n=='f':      # the outline of the town is the one of the day ; dark clouds are no even gradient
            z=np.load(SETS+'f14_d_m.npz'); A=z['A'].astype('f4'); u=cv2.GaussianBlur((A>.98).astype('f4'),(0,0),9); bul=np.stack([cv2.GaussianBlur(o[:,:,c]*(A[:,:,0]>.98),(0,0),9) for c in range(3)],-1)/np.maximum(u,1e-3)[:,:,None]; F=np.clip(o-bul*A,0,1)*(A<.995); F=islak(F,z['F'].astype('f4'))
        else: F,A=gok(o)
        if n=='b':      # above the fifth storey stands the drawn house (it is sharper), below it the house of this picture with the trees in front of it
            y=(np.arange(PH,dtype='f4')-D)/1.65; on=np.clip((y-415)/48,0,1); on=(on*on*(3-2*on))[:,None]*np.ones((1,PW),'f4'); ev=cv2.imread('/opt/ad/out/bina/f_gun.png',-1)[:,:,3]>9000; ev=cv2.dilate(ev.astype('u1'),np.ones((11,11),'u1')); ev[int(D+463*1.65):]=0; ev=cv2.GaussianBlur(ev.astype('f4'),(0,0),1.)[:,:,None]*(1-on[:,:,None]); F=F*(1-ev); A=A*(1-ev)+ev; np.save(SETS+'f14_b_on.npy',on.astype('f2')); np.save(SETS+'f14_b_renk.npy',renk(o))
        np.savez(SETS+f'f14_{n}_m.npz',F=grenli(F,A).astype('f2'),A=A.astype('f2')); print(n,F.shape,'sky %.1f %%'%(100*A.mean()),flush=True)
        if n=='b': renk2()
