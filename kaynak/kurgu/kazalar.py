# the three crash scenes: film 8 (junction by day), film 1 (rainy evening), film 2 (ring road at night)
import sys; sys.path.insert(0,'/opt/ad/comp')
from carpis import *
from foto import yumusak
I_='/opt/ad/img/'; _k={}
def ease(u): u=min(1,max(0,u)); return u*u*(3-2*u)
def _al(n): return np.load(I_+n+'_al.npy').astype('f4')
def sec(*f): return next(x for x in f if os.path.exists(x))
def yerine(a,crop,x0,y0,m=10):
    """refined cut-out back into the whole photo, soft edge"""
    a=a.copy(); h,w=crop.shape[:2]; q=np.zeros((h,w),'f4'); q[m*2:h-m*2,m*2:w-m*2]=1; q=cv2.GaussianBlur(q,(0,0),m*.7)[:,:,None]; a[y0:y0+h,x0:x0+w]=a[y0:y0+h,x0:x0+w]*(1-q)+crop*q; return a
def kaza8(hit=1.25,**kw):
    """two cars meet corner to corner, seen from a window on the second floor"""
    if ('8',hit) in _k: return _k[('8',hit)]
    c=Kam(2*652.,math.radians(24.75),5.83,720,1280,math.radians(-.6)); base=rd(I_+'k8_iki_11_x2.png'); f=sec(I_+'k8_yol2_tam_x2.png',I_+'k8_yol2_tam.png',I_+'k8_yol_tam.png'); yol=rd(f)
    if yol.shape[1]!=1440: yol=cv2.resize(yol,(1440,2560),interpolation=cv2.INTER_CUBIC)
    im=base
    for n,x0,y0 in(('k8_mavi',112,1248),('k8_bej',780,1248)):
        if os.path.exists(I_+n+'.png'): im=yerine(im,rd(I_+n+'.png'),x0,y0)
    dA,dB=(3.91,1.62,1.52),(4.52,1.70,1.58); has=[None,None]
    for j,(n,x0,y0) in enumerate((('k8_mavi_h',112,1248),('k8_bej_h',780,1248))):
        if os.path.exists(I_+n+'.png') and os.path.exists(I_+n+'_al.npy'): has[j]=asamalar(n[:-2],im,_al(n[:-2]),yerine(im,rd(I_+n+'.png'),x0,y0),_al(n),(x0,y0,x0+608,y0+512))
    A=Araba(c,'hatch',dA,(-2.15,7.51,2.23),im,_al('k8_mavi'),yol,[dict(a=1.163,b=-.80,c=.30,rim=.205,uv=(435.4,1680)),dict(a=-1.342,b=-.80,c=.30,rim=.205,uv=(197,1521.4))],.30,has[0],ezik(*dA,1,.17))
    B=Araba(c,'hatch',dB,(2.64,7.67,4.03),im,_al('k8_bej'),yol,[dict(a=1.32,b=.82,c=.32,rim=.215,uv=(1071,1674.6)),dict(a=-1.38,b=.82,c=.32,rim=.215,uv=(1302,1502))],.32,has[1],ezik(*dB,-1,.17))
    def win(t):
        u=ease(t/(hit+.05)); z=.757*(1.22 if 0 else 1)*(1.29**u); z*=1+.035*ease((t-hit)/2.2); sx,sy=titret(t,hit,15); cx=720+4*math.sin(t*1.7); cy=1280+u*190; hw,hh=W/2/z,H/2/z; return min(max(cx,hw),1440-hw)+sx/z*(1 if hw<700 else .3),min(max(cy,hh),2560-hh)+sy/z,z
    s=Kaza(c,yol,A,B,((dA[0]/2-.30,.50),(dB[0]/2-.33,-.52)),(.62,.62),(6.0,5.6),hit,win,cols=[(.02,.02,.022),(.05,.05,.055),(.03,.10,.36),(.42,.35,.26),(.10,.10,.11)],mu=.86,buhar=[Buhar(0,(1.45,.30,.95),.10,9.,k=.075)],**kw); _k[('8',hit)]=s; return s
def ucuca(pA,pB,adv,co,don,kay=(0.,0.)):
    """places at the first touch: photo places moved along by adv, car A turned by don (so that the turning of the crash passes through the angle of its photo), car B moved so that the same corners still touch ; kay: both moved on the road"""
    yr=lambda P,k: np.array([P[0]+k[0]*math.sin(P[2])-k[1]*math.cos(P[2]),P[1]+k[0]*math.cos(P[2])+k[1]*math.sin(P[2])]); go=lambda P,a: (P[0]+a*math.sin(P[2]),P[1]+a*math.cos(P[2]),P[2]); a,b=go(pA,adv[0]),go(pB,adv[1]); n=(a[0]+kay[0],a[1]+kay[1],a[2]+don); d=yr(n,co[0])-yr(a,co[0]); return [n,(b[0]+d[0],b[1]+d[1],b[2])]
def kaza1(hit=2.5,**kw):
    """rainy evening: the white car turns out of the side street on the left, the red one comes from the right"""
    if ('1',hit) in _k: return _k[('1',hit)]
    c=Kam(2*696.,math.radians(7.0),2.73,720,1280,math.radians(.26)); im=rd(sec(I_+'k1_iki_11_x2.png')); yol=rd(sec(I_+'k1_yol_tam_x2.png',I_+'k1_yol_tam.png')); 
    if yol.shape[1]!=1440: yol=cv2.resize(yol,(1440,2560),interpolation=cv2.INTER_CUBIC)
    for n,x0,y0 in(('k1_beyaz',144,1264),('k1_kirmizi',784,1248)):
        if os.path.exists(I_+n+'.png'): im=yerine(im,rd(I_+n+'.png'),x0,y0)
    dA,dB=(4.43,1.92,1.59),(3.85,1.62,1.47); has=[None,None]; pA,pB=(-1.691,7.547,2.606),(2.327,8.766,3.993); al=[_al('k1_beyaz'),_al('k1_kirmizi')]
    for j,(n,x0,y0) in enumerate((('k1_beyaz_h',144,1264),('k1_kirmizi_h',784,1248))):
        if os.path.exists(I_+n+'.png') and os.path.exists(I_+n+'_al.npy'): J=rd(I_+n+'.png'); has[j]=asamalar(n[:-2],im,al[j],yerine(im,J,x0,y0),_al(n),(x0,y0,x0+J.shape[1],y0+J.shape[0]))
    A=Araba(c,'sedan',dA,pA,im,al[0],yol,[dict(a=1.32,b=-.94,c=.33,rim=.215,uv=(302,1659.4)),dict(a=-1.262,b=-.94,c=.33,rim=.215,uv=(191,1507))],.33,has[0],ezik(*dA,1,.17),golge='islak')
    B=Araba(c,'hatch',dB,pB,im,al[1],yol,[dict(a=1.146,b=.79,c=.30,rim=.205,uv=(1087,1560)),dict(a=-1.321,b=.79,c=.30,rim=.205,uv=(1293,1481.4))],.30,has[1],ezik(*dB,-1,.16),golge='islak')
    L=Farlar(c,(2560,1440),[[(2.05,-.70,.70,1.,False),(2.05,.70,.70,1.,True)],[(1.72,-.60,.68,.9,True),(1.72,.60,.68,.9,False)]],col=((1.,.80,.47),(1.,.80,.50)),ufuk=1110)
    def win(t):
        u=ease((t-1.0)/(hit-.85)); z=.80*(1.42**u); z*=1+.045*ease((t-hit)/2.4); sx,sy=titret(t,hit,17); w=t*.9; cx=676+u*96+5*math.sin(w*1.3)*u; cy=1230+u*150+3*math.sin(w*1.9+1); hw,hh=W/2/z,H/2/z; return min(max(cx,hw),1440-hw)+sx/z*(1 if hw<700 else .3),min(max(cy,hh),2560-hh)+sy/z,z
    turn=lambda x: math.radians(-4.)*(1-float(ss(-1.5,.10,x)))      # comes out of the side street on the left and turns towards us; like this the camera sees it all the time from the side it was photographed
    co=((dA[0]/2-.10,.70),(dB[0]/2-.10,-.30)); yer0=ucuca(pA,pB,(-1.20,1.34),co,math.radians(-6.),(1.10,1.42))
    s=Kaza(c,yol,A,B,co,(0,0),(5.6,6.6),hit,win,yer0=yer0,cols=[(.02,.02,.022),(.05,.05,.055),(.72,.72,.74),(.42,.03,.035),(.34,.34,.35)],mu=1.0,k=2.6e5,I=(15000.,4600.),yon=(turn,None),wet=True,glow=L,light=(.55,.52,.50),smoke=(.36,.34,.33),fren=((4.7,.60),(6.2,.45)),buhar=[Buhar(0,(1.7,.35,.95),.12,10.,k=.085)],**kw); _k[('1',hit)]=s; return s
def kaza2(hit=2.5,**kw):
    """wet ring road at night: the navy car is almost standing in the queue, the grey one behind it cannot stop in time"""
    if ('2',hit) in _k: return _k[('2',hit)]
    c=Kam(2*717.,math.radians(12.92),2.88,720,1280,math.radians(-.30)); im=rd(sec(I_+'k2_iki_11_x2.png')); yol=rd(sec(I_+'k2_yol2_tam_x2.png',I_+'k2_yol2_tam.png',I_+'k2_yol_tam_x2.png',I_+'k2_yol_tam.png')); lac=rd(sec(I_+'k2_lac_tam_x2.png',I_+'k2_lac_tam.png'))
    yol,lac=[a if a.shape[1]==1440 else cv2.resize(a,(1440,2560),interpolation=cv2.INTER_CUBIC) for a in(yol,lac)]
    if os.path.exists(I_+'k2_suv.png'): im=yerine(im,rd(I_+'k2_suv.png'),432,1184)
    if os.path.exists(I_+'k2_lac2.png'): lac=yerine(lac,rd(I_+'k2_lac2.png'),80,1120)
    dA,dB=(3.95,1.62,1.60),(4.49,1.74,1.74); pA,pB=(-1.227,7.769,3.748),(1.049,5.419,3.799); al=[_al('k2_lac2'),_al('k2_suv')]; has=[None,None]
    for j,(n,b,x0,y0) in enumerate((('k2_lac2_h',lac,80,1120),('k2_suv_h',im,432,1184))):
        if os.path.exists(I_+n+'.png') and os.path.exists(I_+n+'_al.npy'): J=rd(I_+n+'.png'); has[j]=asamalar(n[:-2],b,al[j],yerine(b,J,x0,y0),_al(n),(x0,y0,x0+J.shape[1],y0+J.shape[0]))
    A=Araba(c,'hatch',dA,pA,lac,al[0],yol,TEK2[0],.31,has[0],ezik_duz(*dA,.13,-1),golge='islak')
    B=Araba(c,'suv',dB,pB,im,al[1],yol,TEK2[1],.36,has[1],ezik_duz(*dB,.13,1),golge='islak')
    L=Farlar(c,(2560,1440),[[(1.80,-.58,.72,.9,False),(1.80,.58,.72,.9,False)],[(2.08,-.66,.86,1.,True),(2.08,.66,.86,1.,False)]],col=((1.,.86,.66),(1.,.90,.74)),ufuk=950)
    yo=math.radians(216.); d2=(math.sin(math.radians(36.)),math.cos(math.radians(36.))); m2=(dA[0]+dB[0])/2; a2=(-1.227+2.35*d2[0],7.769+2.35*d2[1]); pos=[(a2[0],a2[1],yo),(a2[0]+m2*d2[0],a2[1]+m2*d2[1],yo)]      # both in the left lane, one behind the other
    def win(t):
        u=ease((t-.5)/(hit+.2)); z=.757*(1.24**u); z*=1+.02*ease((t-hit)/2.4); sx,sy=titret(t,hit,16); w=t*.9; cx=722-u*82-70*ease((t-hit)/1.3)+5*math.sin(w*1.3); cy=1272+u*128+3*math.sin(w*1.9+1); hw,hh=W/2/z,H/2/z; return yumusak(cx,hw,1440)+sx/z*(1 if hw<700 else .3),yumusak(cy,hh,2560)+sy/z,z      # begins inside the photo: started outside, the camera ran along the edge and then turned round within one picture
    s=Kaza(c,yol,A,B,((-dA[0]/2,.05),(dB[0]/2,-.05)),(0,0),(.7,8.5),hit,win,cols=[(.02,.02,.022),(.05,.05,.055),(.02,.03,.08),(.30,.31,.33),(.10,.10,.11)],mu=1.02,wet=True,glow=L,light=(.50,.42,.34),smoke=(.36,.30,.25),fren=((.35,2.3),(5.5,.86)),yer0=pos,buhar=[Buhar(1,(1.60,.0,1.12),.12,11.,k=.10,arka=True)],toz_arka=True,sert=True,**kw); _k[('2',hit)]=s; return s
TEK2=[(dict(a=1.163,b=.78,c=.32,rim=.244,uv=(456.9,1507.7)),dict(a=-1.394,b=.78,c=.32,rim=.262,uv=(761.3,1393.4))),(dict(a=1.31,b=.86,c=.36,rim=.256,uv=(1032.2,1808.6),st=.05),dict(a=-1.37,b=.86,c=.36,rim=.255,uv=(1292,1524.4)))]
def carp(n,hit,fx=(),t0=0.):
    """crash scene n as a film shot"""
    def fn(t,T):
        o=gam(np.clip(globals()[f'kaza{n}'](hit).kare(t+t0),0,1)).astype('f4')
        for f in fx: o=f(o,t,T,None)
        return np.ascontiguousarray(o.astype('f4'))
    return fn
if __name__=='__main__':
    import time; s=globals()['kaza'+sys.argv[1]](); T=time.time(); ts=[float(x) for x in sys.argv[2].split(',')]; R=[]
    for t in ts: R.append((gam(np.clip(s.kare(t),0,1))*255).astype('u1')[:,:,::-1])
    k=float(sys.argv[3]) if len(sys.argv)>3 else .4; cr=[int(v) for v in sys.argv[5].split(',')] if len(sys.argv)>5 else None; R=[r[cr[1]:cr[3],cr[0]:cr[2]] for r in R] if cr else R; R=[cv2.resize(r,None,fx=k,fy=k,interpolation=cv2.INTER_AREA) for r in R]; n=int(sys.argv[4]) if len(sys.argv)>4 else 5; o=[np.hstack((R[i:i+n]+[np.zeros_like(R[0])]*n)[:n]) for i in range(0,len(R),n)]; cv2.imwrite('/opt/ad/out/w.jpg',np.vstack(o),[1,90]); print('%.1fs per picture'%((time.time()-T)/len(ts)))
