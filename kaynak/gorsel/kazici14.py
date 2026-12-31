# film 14, the excavator: cuts the photo f14_kazici_y (exact side view, arm and bucket as on the real machine) into its rigid parts -- boom, stick, bucket, rods -- so that kurgu/makine14.py can turn them in their joints.
#   kazici14.py parca        parts -> sets/f14_kazici_p.npz (photo pixels, colour times opacity)
#   kazici14.py zemin        plate without the arm: sky upwards, ground towards the camera -> sets/f14_kazici_z.npy (needs the changed photos e14_kazici_bos_21, e14_kazici_zemin_21)
import sys,os,cv2,numpy as np; sys.path[:0]=['/opt/ad/src','/opt/ad/comp']
IMG,SETS='/opt/ad/img/','/opt/ad/sets/'; G=cv2.GaussianBlur
oku=lambda n: cv2.imread(IMG+n)[:,:,::-1].astype('f4')/255.
def gokyuzu(a):
    """the sky of this photo is a smooth gradient: a polynomial fitted where nothing stands in front of it"""
    h,w=a.shape[:2]; Y,X=np.mgrid[0:h,0:w].astype('f4'); x=X/w*2-1; y=Y/420*2-1; T=np.stack([x**i*y**j for i in range(4) for j in range(4) if i+j<=4],-1); m=np.zeros((h,w),bool); m[4:360,4:w-4]=True
    z=np.zeros((h,w),'u1'); cv2.fillPoly(z,[np.array([(270,480),(320,300),(420,200),(700,50),(800,55),(900,200),(1030,340),(1030,470),(880,470),(870,380),(720,200),(470,330),(480,480)])],1); m&=cv2.dilate(z,np.ones((15,15)))==0
    for _ in range(4): c=[np.linalg.lstsq(T[m],a[:,:,k][m],rcond=None)[0] for k in range(3)]; f=np.stack([T@q for q in c],-1).astype('f4'); m&=np.abs(a-f).max(2)<.03
    return f,c
def dol(L,sh,ic=()):
    m=np.zeros(sh[:2],'f4'); [cv2.fillPoly(m,[np.round(np.array(l,'f4')*16).astype('i4')],v,cv2.LINE_AA,4) for l,v in [(L,1.)]+[(q,0.) for q in ic]]; return m
def daire(c,r,sh): m=np.zeros(sh[:2],'f4'); cv2.circle(m,(int(round(c[0]*16)),int(round(c[1]*16))),int(round(r*16)),1.,-1,cv2.LINE_AA,4); return m
# outlines in photo pixels. Where a part ends at the sky the line may run outside: there the sky itself decides (saydam)
ROD=[(913,270),(922,264.2),(939.6,286.8),(958.3,308.4),(952,313),(932.7,290.4)]      # chrome rod of the bucket cylinder, with the pipe beside it
SILINDIR=[(841,181),(847,171),(852,166),(930,254),(930,266),(918,276),(908,276),(903,267),(881.5,242.5),(866.5,224),(857,211.5)]      # its barrel
CUBUK=[(916,318),(955,305),(960,322),(924,336),(916,332)]      # thin rod between stick and joint
BAG1=[(950,306),(958,300),(974,300),(984,318),(1004,346),(1004,354),(978,354),(952,322)]      # from the upper joint down to the link
BAG2=[(984,360),(1013,358),(1008,394),(982,394)]      # link down to the bucket
KULISE=[(920,357),(927.5,354.6),(934,355.8),(938,355.2),(979.3,349.8),(1002.1,347.2),(1008,346.4),(1013,349.5),(1014.8,356.4),(1012,363),(1006.4,365.2),(999.3,363.4),(977.9,364.6),(942.1,369.3),(934,371.6),(927,373.2),(920.5,370.6),(917.6,364.3)]      # rocker
KEPCE=[(911.0,404),(914,398),(919,394),(926.5,391),(932,391.5),(944,391.2),(985,389.8),(999,388.5),(1005,390.5),(1008.6,396),(1010,404),(1008.4,411.5),(1006,416),(1008.6,424),(1006,430),(1003.5,434),(1003.6,446),(1007,448.4),(1012,452),(1018,458),(1024,464.2),(1030,472),(1036,482),(1040,494),(1043,506),(1044.2,520),(1043.4,536),(1041,550),(1036,564),(1030,575),(1020,586),(1012,594),(1004,600.2),(996,604.6),(984,609),(972,612.4),(960,614.8),(948,616),(938.8,615.4),(938.2,621),(932.2,626.6),(927.2,620),(925,615.2),(916,616.4),(910,620),(906,625.6),(901,628.2),(897.4,626),(899,620.2),(892,621),(884,620),(876,617),(869,616),(863.5,612.6),(868,610),(876,604),(885,598),(890,593.2),(896,588),(903,581),(908,575),(912.6,569),(916.2,561.6),(920.2,554),(924,545),(928,533),(931.4,520),(932.8,508),(932.4,498),(930,488),(926,479.6),(920,474),(912,468),(903,461.6),(897.4,458.2),(902.4,452),(904.8,442),(908,440.8),(918,440.6),(920.4,436),(920.2,426),(917.4,419),(913,413)]
SAP=[(700,50),(760,50),(806,90),(852,150),(857,165),(851.5,170),(844.6,171.2),(837.5,176.5),(846,193.5),(857,210.5),(869.5,231),(893,274),(918.5,318.5),(925.5,331),(937.9,355),(955,390),(957.5,398),(956,407),(949,415),(939,418),(931,413.5),(925,405),(918,395.5),(905,388),(760,190),(753,177),(750,169),(751,150),(756,139),(757.4,131.5),(755.6,126),(748.5,119.8),(740,118.2),(723.3,122.3),(716,124),(712,110),(704,102),(700,86)]      # stick ; its lower end is hidden behind the bucket and is painted on
SAP_IC=[(728,72),(745,72),(766,82),(800,130),(823,165),(850,215),(905,320),(938,385),(925,385),(880,320),(800,206),(772,172),(766,140),(757,118),(728,112)]      # its plate: here nothing shines through
BOM=[(706.5,129.3),(723.3,122.3),(740,118.2),(748.5,119.8),(755.6,126),(757.4,131.5),(755.6,139.5),(751,150),(750,169.2),(738,177),(722,181.4),(716,188),(620,236),(520,290),(470,330),(442,340),(424,354),(415,368),(404,388),(392.4,407),(385.2,423.3),(381.4,440),(375.7,455.7),(367.1,477.1),(358.6,497.1),(352.9,511.4),(350.7,520),(350,533),(345,537),(330,534),(306,522),(304.3,513.6),(304.5,505),(309.5,491),(316.5,472),(321,456),(322.5,445),(327,425),(331.5,400),(337,370),(342,340),(346,320),(360,280),(392,236),(440,196),(484,176),(502,170),(622,112),(648,98),(664,126),(660,133),(664,136),(690,120)]      # boom with its hoses and the barrel of the upper cylinder
ROD2=[(655,110),(708,81.5),(714,82),(714,92),(709.3,93.8),(657.8,119.8)]      # rod of the upper cylinder: polished steel, as bright as the sky
SIL3=[(419.5,268),(426.5,269),(425.2,276),(417.5,322),(413,352),(422.1,361.4),(418.6,375.7),(412.6,411.4),(407.9,424.5),(404.3,440),(395.7,471.4),(388.6,501.4),(376.4,543.5),(362,541.5),(370,508.6),(381.4,461.4),(385.7,440),(392.4,421),(391.2,407.9),(392.4,404.3),(401,392.4),(400.7,383),(407,340),(415,292)]      # cylinder that lifts the boom
GOVDE=[(270,496),(290,507.9),(306.4,513.6),(312.9,515.7),(337.1,526.4),(350,530.7),(360,538.6),(361.4,540.4),(372,542.6),(377.4,546.4),(388.6,554.3),(388.6,590),(270,590)]      # body of the machine in front of the foot of the boom
PIM3=(423.5,262.),11.      # head of the bolt that holds the lifting cylinder
def main():
    a=oku('f14_kazici_y_11.png'); sh=a.shape; h,w=sh[:2]; f,_=gokyuzu(a); d=np.abs(a-f).max(2); Y,X=np.mgrid[0:h,0:w].astype('f4')
    # opacity in front of the sky: how far a pixel has left the colour of the sky, measured against its surroundings
    dm=G(cv2.dilate(d,np.ones((7,7),'u1')),(0,0),1.5); sa=np.clip((d-.022)/np.maximum(dm*.80-.022,.05),0,1); sa=np.where(dm<.06,0,sa)
    b=a.copy()      # colours without the light of the sky at the edges
    q=np.clip(sa,.25,1)[:,:,None]; b=np.clip((a-f*(1-q))/q,0,1)
    # labels and stamps: covered with the paint around them
    m=np.zeros(sh[:2],'u1'); [cv2.fillPoly(m,[np.array(p,'f4').round().astype('i4')],1) for p in ([(813,221),(834,210),(848,234),(828,247)],[(650,158),(676,148),(684,172),(658,184)])]; b8=(b*255+.5).astype('u1'); t=cv2.inpaint(b8,m,5,cv2.INPAINT_TELEA).astype('f4')/255; r=np.random.default_rng(3); g=G(r.normal(0,1,sh[:2]).astype('f4'),(0,0),1.1)*.012; mm=G(m.astype('f4'),(0,0),1.2)[:,:,None]; b=b*(1-mm)+(t+g[:,:,None])*mm
    return a,b,f,sa
def parcalar():
    a,b,f,sa=main(); sh=a.shape; Y,X=np.mgrid[0:sh[0],0:sh[1]].astype('f4'); ust=np.where(Y<452,sa,1.); q={}
    ekle=lambda n,m,c=None: q.__setitem__(n,(m.astype('f4'),(b if c is None else c)))
    ekle('rod',dol(ROD,sh),a); ekle('silindir',dol(SILINDIR,sh)*sa); ekle('cubuk',dol(CUBUK,sh)*sa); ekle('bag1',dol(BAG1,sh)*sa); ekle('bag2',dol(BAG2,sh)*sa); ekle('kulise',dol(KULISE,sh)*sa); ekle('rod2',dol(ROD2,sh),a)
    ekle('kepce',dol(KEPCE,sh)*np.where((Y<450)&((X<1000)|(X>1002)),sa,1.))
    # stick: under the rocker, the end of the boom and the bucket it goes on
    c=b.copy(); m=dol(SAP,sh); r=np.random.default_rng(6); yama=((dol(KULISE,sh)>0)|(dol(ROD,sh)>0)|(dol(CUBUK,sh)>0)).astype('u1')*(m>0); yama=cv2.dilate(yama,np.ones((3,3),'u1'))
    k=27.; alt=cv2.remap(b,(X-.57*k).astype('f4'),(Y-.82*k).astype('f4'),cv2.INTER_LINEAR); w=np.clip((Y+.35*(X-930)-388)/5,0,1)[:,:,None]; c=c*(1-w)+alt*w*.86; w0=(((sa<.6)&(dol(SAP_IC,sh)<.5))|(yama>0))&(Y<390)&(m>0); c8=(c*255+.5).clip(0,255).astype('u1'); c=np.where(w0[:,:,None],cv2.inpaint(c8,w0.astype('u1'),4,cv2.INPAINT_TELEA).astype('f4')/255,c)
    ekle('sap',m*np.where((Y>384)&(X>np.interp(Y,(380,395.7,405,418),(907.6,919.,925,933))),1.,np.maximum(sa,dol(SAP_IC,sh))),c)
    # boom: under the lifting cylinder its paint goes on
    m=dol(BOM,sh); s3=cv2.dilate((dol(SIL3,sh)>0).astype('u1'),np.ones((5,5),'u1'))*(np.hypot(X-PIM3[0][0],Y-PIM3[0][1])>PIM3[1]-1); c8=(b*255+.5).clip(0,255).astype('u1'); c=np.where(s3[:,:,None]>0,cv2.inpaint(c8,s3,5,cv2.INPAINT_TELEA).astype('f4')/255,b); alt=(Y>dolcizgi(X)-1.5)&(X>300)&(X<354); c8=(c*255+.5).clip(0,255).astype('u1'); c=np.where(alt[:,:,None],cv2.inpaint(c8,(alt&(Y<545)).astype('u1'),4,cv2.INPAINT_TELEA).astype('f4')/255,c)
    ekle('bom',m*np.where(Y<374,np.maximum(sa,(s3>0)*(X<np.interp(Y,(330,345,368,407),(440,426,409,390)))),1.),c); ekle('sil3',dol(SIL3,sh),a); ekle('pim3',daire(*PIM3,sh),a); ekle('govde',dol(GOVDE,sh),a)
    return q,f
def dolcizgi(X): return np.interp(X,(300,306.4,312.9,337.1,350,360),(511,513.6,515.7,526.4,530.7,538.6))
# the earth that lies in the bucket: from the front edge of its near side plate outwards ; "sira" says how full the bucket must be before a grain is seen (0..1)
ICK=[(947.6,482),(948,500),(946,520),(941,540),(934,556),(926,574),(920,587),(908,598),(888,616.5)]; DIK=[(934,483),(924,494),(918.5,510),(914,526),(910,541),(905,556),(899,570),(892,581),(882,594),(869,608.5)]
def dolu(a):
    """texture from the heap of the photo, turned so that it lies right when the bucket is closed -> colour, order"""
    sh=a.shape; Y,X=np.mgrid[0:sh[0],0:sh[1]].astype('f4'); m=np.zeros(sh[:2],'u1'); cv2.fillPoly(m,[np.round(np.array(ICK+DIK[::-1])).astype('i4')],1); uzk=lambda L: cv2.distanceTransform(1-cv2.polylines(np.zeros(sh[:2],'u1'),[np.round(np.array(L)).astype('i4')],False,1),cv2.DIST_L2,5)
    d1,d2=uzk(ICK),uzk(DIK); ic=np.where(m>0,1.,np.where(d1<d2,-1.,1.)); u=np.where(m>0,d1/(d1+d2+1e-3),np.where(d1<d2,-d1/14.,1+d2/14.)); r=np.random.default_rng(12); no=G(r.normal(0,1,sh[:2]).astype('f4'),(0,0),2.2); no/=no.std(); n2=G(r.normal(0,1,sh[:2]).astype('f4'),(0,0),.9); n2/=n2.std(); u=u+np.where(u>.12,(no*.075+n2*.03)*np.clip((u-.12)*4,0,1),0)
    w=np.radians(-58.); cx,cy=905.,545.; dx,dy=X-cx,Y-cy; tx=1000+np.cos(w)*dx-np.sin(w)*dy; ty=712+np.sin(w)*dx+np.cos(w)*dy; c=cv2.remap(a,tx.astype('f4'),ty.astype('f4'),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT); isik=.60+.62*np.clip(u,0,1)+.05*no      # deep in the bucket it is dark
    v=((m>0)|((d2<1.6)&(d2<d1)&(X>874))).astype('f4'); return np.clip(c*isik[:,:,None],0,1).astype('f4'),u.astype('f4'),v
PW=1188; OLCEK=PW/1088.; UST=880      # width of the plate, size of the photo on it, row of the plate where the photo begins
def buyuk(n):
    """photo n in the size of the plate, as sharp as the strips (once, kept in sets/k14_<n>.npy: the enlarging network needs its time)"""
    p=SETS+'k14_'+n+'.npy'; q=IMG+n+'.png'
    if os.path.exists(p) and os.path.getmtime(p)>os.path.getmtime(q): return np.load(p)
    import sr; c=oku(n+'.png'); w=round(c.shape[1]*OLCEK); h=round(c.shape[0]*w/c.shape[1]); l=cv2.resize(c,(w,h),interpolation=cv2.INTER_LANCZOS4); l=l+np.clip(l-G(l,(0,0),1.4),-.09,.09)*.6; u=np.clip(sr.up(c,w,h)*.30+l*.70,0,1).astype('f4'); np.save(p,u); return u
def enbuyuk(n,c):
    """the photo n with changed colours c: where nothing was changed the enlarged photo (a slow colour change is added), where something else stands now c itself"""
    u=buyuk(n); a=oku(n+'.png'); g=(u.shape[1],u.shape[0]); d=c-a; w=G(cv2.dilate((np.abs(d-G(d,(0,0),9)).max(2)>.035).astype('f4'),np.ones((7,7),'u1')),(0,0),1.5); w=np.clip(cv2.resize(w,g),0,1)[:,:,None]; l=cv2.resize(c.astype('f4'),g,interpolation=cv2.INTER_LANCZOS4); l=l+np.clip(l-G(l,(0,0),1.4),-.09,.09)*.6
    return np.clip((u+cv2.resize(d.astype('f4'),g,interpolation=cv2.INTER_CUBIC))*(1-w)+l*w,0,1).astype('f4')
def buyut(c): return enbuyuk('f14_kazici_y_11',c)
def yaz(q):
    """every part cut to its rectangle, colour times opacity"""
    o={}; B={}
    for n,(m,c) in q.items():
        if id(c) not in B: B[id(c)]=buyut(c)
        C=B[id(c)]; m=np.clip(cv2.resize(m,(C.shape[1],C.shape[0]),interpolation=cv2.INTER_CUBIC),0,1); y,x=np.where(m>.004); x0,x1,y0,y1=max(0,x.min()-3),x.max()+4,max(0,y.min()-3),y.max()+4; o[n]=np.dstack([C[y0:y1,x0:x1]*m[y0:y1,x0:x1,None],m[y0:y1,x0:x1]]).astype('f4'); o[n+'_yer']=np.array((x0,y0+UST))
    c,u,v=dolu(oku('f14_kazici_y_11.png')); C=buyut(c); u,v=(cv2.resize(q_,(C.shape[1],C.shape[0]),interpolation=cv2.INTER_LINEAR) for q_ in (u,v)); x0,x1,y0,y1=930,1050,510,690; o['dolu']=np.dstack([C[y0:y1,x0:x1],u[y0:y1,x0:x1],v[y0:y1,x0:x1]]).astype('f4'); o['dolu_yer']=np.array((x0,y0+UST))
    np.savez(SETS+'f14_kazici_p.npz',**o); print('parts',{n:q_.shape[:2] for n,q_ in o.items() if n[-4:]!='_yer'},flush=True)
def uydur(e,a,m,s=38):
    """colours of the changed photo e like those of the photo a: soft local factor, measured where the weight m is 1"""
    w=G(m,(0,0),s)[:,:,None]+1e-4; return np.clip(e*np.clip((G(a*m[:,:,None],(0,0),s)/w+.02)/(G(e*m[:,:,None],(0,0),s)/w+.02),.75,1.33),0,1)
def yigin(b):
    """upper edge of the heap of earth: for every column the first row where the grey fence ends"""
    h,w=b.shape[:2]; k=G(b,(0,0),1.2); br=((k[:,:,0]-k[:,:,2])>.075)&(k.mean(2)<.62); y=np.full(w,900.,'f4')
    for x in range(676,w):
        c=np.where(br[572:790,x]&br[575:793,x]&br[580:798,x])[0]
        if len(c): y[x]=572+c[0]
    y[676:]=cv2.medianBlur(y[676:][None],5)[0]; return y
def bos():
    """the photo without the arm: from the changed photo, in which only a rest of the arm was left"""
    a,b,f,sa=main(); sh=a.shape; h,w=sh[:2]; Y,X=np.mgrid[0:h,0:w].astype('f4'); e=oku('e14_kazici_bos_21.png'); fe,_=gokyuzu(e); q,_=parcalar(); kol=np.max([q[n][0] for n in q if n!='govde'],0); de=np.abs(e-fe).max(2)
    m=1-np.clip(G(cv2.dilate((kol>.02).astype('f4'),np.ones((13,13),'u1')),(0,0),2)*1.5,0,1); m[:,860:1052]*=np.clip((Y[:,860:1052]-700)/30,0,1)+(Y[:,860:1052]<330); m[405:520,372:450]=0; e=uydur(e,a,m); fe=uydur(fe,f,np.ones((h,w),'f4'))
    # the hook that was left hanging: trees and fence from beside it
    al=G(dol([(155,688),(182,688),(182,714),(155,714)],sh),(0,0),1.6)[:,:,None]; o=cv2.warpAffine(e,np.array([[1,0,-29],[0,1,0]],'f4'),(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); e=e*(1-al)+o*al      # a cast emblem on the track frame
    al=G(dol([(945,424),(960,404),(1010,404),(1012,470),(1010,524),(958,526),(946,500)],sh),(0,0),2.2)[:,:,None]; o=cv2.remap(e,(898+(X-944)*.72).astype('f4'),Y,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); e=e*(1-al)+o*al; de=np.abs(e-fe).max(2)
    # the whole sky becomes the smooth gradient, so that no trace of the arm is left in it
    top=np.interp(np.arange(w),(0,300,303,366,372,414,440,470,498,503,900,945,1012,1087),(300,300,372,372,374,374,374,378,392,440,440,436,436,436)); ark=cv2.dilate(((kol>.02)|((de>.045)&(X>366)&(Y<top[None]))).astype('u1'),np.ones((9,9),'u1'))>0; no=G(np.random.default_rng(9).normal(0,1,(h,w)).astype('f4'),(0,0),.8)*.006
    dm=G(cv2.dilate(de,np.ones((7,7),'u1')),(0,0),1.5); se=np.clip((de-.06)/np.maximum(dm*.80-.06,.05),0,1)*np.clip((dm-.09)/.05,0,1); se=np.where((Y<300)|(ark&(Y<top[None]+2)),0,se); se=np.where(Y>468,1,se)[:,:,None]; e=np.clip((e-fe*(1-np.clip(se,.25,1)))/np.clip(se,.25,1),0,1)*se+(fe+no[:,:,None])*(1-se)
    # in front of the cab: only the stripes beside the boom and the cylinder come into sight, a few pixels wide
    z=((dol(BOM,sh)>.02)|(cv2.dilate((q['sil3'][0]>.02).astype('u1'),np.ones((3,3),'u1'))>0))
    # the head of the driver stands in the changed photo in front of the cylinder: it stays ; behind the cylinder the roof of the cab goes on
    TAVAN=[(396,373),(428,373),(428,414),(411,420),(404,417),(397,416),(390,420.5),(380,424)]; al=G(dol(TAVAN,sh),(0,0),.8)[:,:,None]; o=cv2.remap(e,(426+(426-X)*.3).astype('f4'),Y,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); e=np.where(X[:,:,None]<427,e*(1-al)+o*al,e)
    al=G(dol([(433,360),(505,360),(524,380),(560,400),(560,470),(433,470)],sh),(0,0),1.6)[:,:,None]; e=e*(1-al)+a*al      # here nothing of the arm was in the way
    z&=~((dol(TAVAN,sh)>.5)|(dol([(383,437),(386,429),(391,420.5),(397,416.5),(404,417),(411,421),(430,424),(430,456),(404,456),(398,452),(383,452)],sh)>.5)); return e,z&(Y>=366),kol
PH=2272
def yorgan(W0,V,H,seed=14,P=60,O=20):
    """fills the rows V..H below a strip of earth with patches of this strip: chosen at random among those that fit, sewn together where both are alike"""
    r=np.random.default_rng(seed); w=W0.shape[1]; E=W0[4:176].copy(); eh=E.shape[0]; S=P-O; W=np.zeros((H,w+2*S,3),'f4'); W[:V,S:S+w]=W0[:V]; W[:V,:S]=W0[:V,:S][:,::-1]; W[:V,S+w:]=W0[:V,-S:][:,::-1]; kn=np.zeros((H,w+2*S),'f4'); kn[:V]=1
    kut=lambda m: cv2.boxFilter(m.astype('f4'),-1,(P,P),anchor=(0,0),borderType=cv2.BORDER_REPLICATE)[:eh-P+1,:w-P+1]; koyu=kut(E.mean(2)<62); parlak=kut(E.min(2)>150); kul=np.zeros_like(koyu); Eb=G(E,(0,0),1.2); yy,xx=np.ogrid[:koyu.shape[0],:koyu.shape[1]]
    for y in range(V-O,H,S):
        for x in range(0,w+2*S-P+1,S):
            h=min(H,y+P)-y; k=kn[y:y+h,x:x+P]
            if k.min()>0 or h<8: continue
            T=np.zeros((P,P,3),'f4'); M=np.zeros((P,P),'f4'); T[:h]=W[y:y+h,x:x+P]; M[:h]=k; c=cv2.matchTemplate(Eb,G(T,(0,0),1.2)*M[:,:,None],cv2.TM_SQDIFF,mask=np.repeat(M[:,:,None],3,2))/(M.sum()*3+1); c=c*(1+1.6*koyu+14*parlak)+kul*260+koyu*1800
            i=np.argpartition(c.ravel(),12)[:12]; a,b=divmod(int(r.choice(i)),c.shape[1]); p=E[a:a+P,b:b+P]; kul+=np.exp(-((yy-a)**2/900.+(xx-b)**2/2500.))*1.2; kul*=.985; d=((T-p)**2).sum(2)*M; al=np.ones((P,P),'f4')
            for ax in (0,1):
                z,km=(d[:O].T,M[:O].T) if ax==0 else (d[:,:O],M[:,:O])
                if km.mean()<.98: continue
                C=z.copy()
                for q in range(1,P): C[q]+=np.minimum(C[q-1],np.minimum(np.r_[1e18,C[q-1,:-1]],np.r_[C[q-1,1:],1e18]))
                n=np.zeros(P,int); n[-1]=C[-1].argmin()
                for q in range(P-2,-1,-1): lo=max(0,n[q+1]-1); n[q]=lo+C[q,lo:n[q+1]+2].argmin()
                m=np.clip((np.arange(O)[None]-n[:,None])/2.4+.5,0,1).astype('f4')
                if ax==0: al[:O]*=m.T
                else: al[:,:O]*=m
            al=np.where(M>0,al,1.)[:h,:,None]; W[y:y+h,x:x+P]=W[y:y+h,x:x+P]*(1-al)+p[:h]*al; kn[y:y+h,x:x+P]=1
    return W[:,S:S+w]
TUMSEK=[(-5,641),(20,638),(42,629),(62,617),(80,605),(110,601),(160,597),(181,588),(200,581),(212,587),(225,597),(245,605),(262,617),(274,626),(283,623),(290,613),(299,603),(308,599),(319,604),(327,613),(339,629),(351,641),(364,656),(379,669),(389,677),(394,667),(402,665),(412,670),(423,681),(436,683),(443,691),(448,704),(454,717),(456,728),(462,739),(469,753),(473,770),(475,785),(479,797),(488,812),(496,826),(501,840),(-5,840)]      # the small mound at the front left of the lower photo
def on():
    """ground towards the camera, rows of the plate from ONUST on, and its small mound. The picture model drew sunny earth with the marks of the tracks, but also a dark pit in which the stones hang upside down (it had been shown the mirrored photo): there and further down the good earth is continued."""
    f=SETS+'f14_kazici_on.npy'; q=IMG+'e14_kazici_zemin_21.png'
    if os.path.exists(f) and os.path.getmtime(f)>os.path.getmtime(q): return np.load(f)
    a=cv2.imread(q); c=a[383:].copy(); w=c.shape[1]; m=np.full(c.shape[:2],255,'u1'); cv2.fillPoly(m,[np.array([(-5,215),(60,215),(150,190),(200,178),(260,190),(330,205),(420,225),(480,205),(620,175),(700,150),(790,135),(815,80),(850,52),(900,38),(1000,40),(1093,20),(1093,460),(-5,460)])],0); [cv2.ellipse(m,z,(32,21),0,0,360,0,-1) for z in ((26,22),(62,62),(102,20))]
    o=np.zeros_like(c); cv2.xphoto.inpaint(cv2.cvtColor(c,cv2.COLOR_BGR2Lab),m,o,cv2.xphoto.INPAINT_SHIFTMAP); W=yorgan(cv2.cvtColor(o,cv2.COLOR_Lab2BGR).astype('f4')[:215],150,380); W=W[:,:,::-1]/255.
    import sr; h=PH-ONUST; u2=np.clip(sr.up(W[:366],w*2,366*2)*.45+cv2.resize(W[:366],(w*2,366*2),interpolation=cv2.INTER_LANCZOS4)*.55,0,1).astype('f4')      # the grains grow towards the camera
    Y,X=np.mgrid[0:h,0:PW].astype('f4'); y=Y/OLCEK; n=h/OLCEK; s0,s1=.80,2.; v=n/(s1-s0)*np.log(1+(s1/s0-1)*y/n); s=1.+.65*y/n; u=w/2+(X/OLCEK-w/2)/s; g=cv2.remap(u2,u*2+.5,v*2+.5,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101)
    d=round((ONUST-UST)/OLCEK)-452; t=cv2.warpAffine(a[:,:,::-1].astype('f4')/255.,np.array([[OLCEK,0,0],[0,OLCEK,-d*OLCEK]],'f4'),(PW,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); al=G(dol([(x*OLCEK,(z-d)*OLCEK) for x,z in TUMSEK],(h,PW)),(0,0),1.5)[:,:,None]
    o=np.concatenate([np.clip(g*(1-al)+t*al,0,1),al],2).astype('f2'); np.save(f,o); return o
ONUST=1750      # plate row where the lower ground begins (the photo ends at 1788)
def zemin(hizli=False):
    """the whole plate: sky, photo without the arm, ground towards the camera ; and the row where the heap begins for every column"""
    e,z,_=bos(); z8=cv2.dilate(z.astype('u1'),np.ones((3,3),'u1')); z8[:366]=0; e=np.where(z8[:,:,None]>0,cv2.inpaint((e*255+.5).astype('u1'),z8,4,cv2.INPAINT_TELEA).astype('f4')/255,e); hy=yigin(e)
    if hizli: u=cv2.resize(e,(PW,round(e.shape[0]*OLCEK)),interpolation=cv2.INTER_LANCZOS4)
    else: u=enbuyuk('e14_kazici_bos_21',e)
    h=u.shape[0]; o=np.zeros((PH,PW,3),'f4'); o[UST:UST+h]=np.clip(u,0,1)[:PH-UST]; r=np.random.default_rng(21); no=G(r.normal(0,1,(PH,PW)).astype('f4'),(0,0),.8)[:,:,None]*.006
    # sky upwards: the gradient goes on, slower and slower
    t=G(u[2:40],(0,0),6); t0=t.mean(0); eg=(u[4:24].mean(0)-u[104:124].mean(0))/100.; eg=np.repeat(eg.mean(0)[None],PW,0); t0=cv2.GaussianBlur(t0[None],(0,0),60)[0]; R=np.arange(UST,0,-1,dtype='f4')[:,None,None]; g=t0[None]+eg[None]*260*(1-np.exp(-R/260)); w=np.clip((np.arange(UST,UST+60)-UST)/60.,0,1)[:,None,None]; o[:UST]=g; o[UST:UST+60]=(t0[None]*(1-w)+o[UST:UST+60]*w); o[:UST+30]+=no[:UST+30]
    # ground towards the camera: it takes over in an uneven line, in the same colour and at first as calm as the earth beside it
    if os.path.exists(IMG+'e14_kazici_zemin_21.png'):
        q=on().astype('f4'); al=q[:,:,3:]; q=q[:,:,:3]; n=q.shape[0]; e=UST+round(832*OLCEK)-ONUST; bl=lambda z: G(z,(0,0),40).mean(0); a0=bl(o[ONUST-40:ONUST+e]); b0=bl(q[:90]); f=cv2.GaussianBlur(np.clip((a0+.01)/(b0+.01),.5,1.8)[None],(0,0),120)[0]; fl=(f@np.array((.30,.59,.11),'f4'))[:,None]; f=fl*(f/fl)**.40
        y=np.arange(n,dtype='f4')[:,None,None]; yk=np.clip(y/260,0,1); fm=f.mean(0); fm=fm/fm.mean()*min(fm.mean(),1.); k=q*(f[None]*(1-yk)+fm[None,None]*yk); l=G(k,(0,0),14); k=np.clip(l+(k-l)*(.60+.28*np.clip(y/200,0,1)),0,1); print('colour of the lower ground x',fm.round(2),flush=True)
        gr=lambda s_,z: (lambda v: v/v.std())(cv2.resize(r.normal(0,1,(max(2,int(n/z)),int(PW/s_))).astype('f4'),(PW,n),interpolation=cv2.INTER_CUBIC)); w=np.clip((np.arange(n)[:,None]-e*.55+gr(60,14)*6+gr(14,6)*4)/5.+.5,0,1); w=np.where(np.arange(n)[:,None]>=e-3,1.,w)[:,:,None].astype('f4'); w[:3]=0
        o[ONUST:ONUST+e]=o[ONUST:ONUST+e]*(1-w[:e])+k[:e]*w[:e]; o[ONUST+e:]=k[e:]
    np.save(SETS+'f14_kazici_z.npy',np.clip(o,0,1).astype('f2')); x=(np.arange(PW)+.5)/OLCEK-.5; Y=np.interp(x,np.arange(1088),hy)*OLCEK+UST; np.save(SETS+'f14_kazici_yig.npy',Y.astype('f4')); print('plate',o.shape,flush=True); return o
if __name__=='__main__':
    if 'buyuk' in sys.argv: buyuk(sys.argv[2])
    if 'parca' in sys.argv: yaz(parcalar()[0])
    if 'zemin' in sys.argv: zemin('--hizli' in sys.argv)
    if 'dene' in sys.argv:
        q,f=parcalar(); K=[]
        for g in (('bom','rod2'),('sap',),('rod','silindir','cubuk','bag2','bag1','kulise','kepce','sil3','pim3','govde')):
            o=np.zeros(f.shape,'f4')+np.array((.9,.1,.8),'f4')
            for n in g: m,c=q[n]; o=o*(1-m[:,:,None])+c*m[:,:,None]
            K.append((o[40:640,290:1060,::-1]*255).clip(0,255).astype('u1'))
        cv2.imwrite('/opt/ad/out/inc/p1.png',np.vstack(K[:2])); cv2.imwrite('/opt/ad/out/inc/p2.png',K[2])
    if 'bosdene' in sys.argv:
        e,z,kol=bos(); cv2.imwrite('/opt/ad/out/inc/p1.png',(e[:,:,::-1]*255).clip(0,255).astype('u1')); y=yigin(e); print(y[680::30].round())
