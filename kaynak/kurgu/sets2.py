import sys; sys.path[:0]=['/opt/ad/comp','/opt/ad']
import numpy as np,cv2,color,skyproj as S,fx,os
from imgtools import up4
O='/opt/ad/sets/'; CW,CH=1296,2304
def rd(p): return cv2.imread(p)[:,:,::-1].astype('f4')/255
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def polym(shape,ps,soft=1.):
    m=np.zeros(shape[:2],'uint8'); cv2.fillPoly(m,[np.round(np.array(ps)*8).astype('i4')],255,cv2.LINE_AA,3); m=m.astype('f4')/255; return cv2.GaussianBlur(m,(0,0),soft) if soft else m
def ground(img,yb,seed=1,k=.55,rip=1.,tint=(.92,.97,1.05),dry=.018):
    """fill below yb with a wet floor reflection of what is above"""
    H,W=img.shape[:2]; n=H-yb; Y,X=np.mgrid[0:n,0:W].astype('f4'); r=np.random.default_rng(seed); u=Y/n
    d=sum(a*np.sin(X*fx_+Y*fy_+p) for a,fx_,fy_,p in((5,.011,.11,1.),(3.4,-.017,.23,2.),(2.2,.031,.41,.4)))*rip*(.25+u*1.5); q=cv2.resize(r.normal(0,1,(n//14+2,W//60+2)).astype('f4'),(W,n),interpolation=cv2.INTER_CUBIC)*7*rip*(.3+u)
    sy=yb-3-Y*1.0+q; src=img[:yb]; ref=cv2.remap(src,X+d,np.clip(sy,0,yb-1).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
    b1=cv2.GaussianBlur(ref,(0,0),sigmaX=2.5,sigmaY=9); b2=cv2.GaussianBlur(ref,(0,0),sigmaX=7,sigmaY=30); uu=np.clip(u*2.2,0,1)[:,:,None]; ref=(b1*(1-uu)+b2*uu); fr=(k*(1-.62*u))[:,:,None]; tex=cv2.GaussianBlur(r.normal(0,1,(n,W)).astype('f4'),(0,0),1.1)*.5; pud=cv2.resize(r.random((max(3,n//170),max(3,W//230))).astype('f4'),(W,n),interpolation=cv2.INTER_CUBIC); fr=fr*(.62+.55*ss(.35,.65,pud))[:,:,None]
    g=ref*fr*np.array(tint,'f4')+dry*(1+tex[:,:,None]*.6); o=img.copy(); o[yb:]=g; w=26; t=ss(0,1,np.linspace(0,1,w))[:,None,None]; o[yb-w:yb]=o[yb-w:yb]*(1-t*.75)+ (img[yb-w:yb]*k)*t*.75; return o
def sky_srgb(n,yaw,pitch,fov,ex,h=1700,w=CW+200,tint=(1,1,1),sat=1.,look='AgX - Medium High Contrast',pct=80):
    a=S.persp(n,yaw,pitch,fov,w,h); a=a/np.percentile(a,pct)*.45; a=color.agx(a*np.array(tint,'f4'),ex,look); return fx.sat(a,sat)
def villa():
    f=1296/554; img=cv2.imread(O+'villa_x4.png')[:,470*4:1024*4].astype('f4')/255; img=cv2.resize(img[:,:,::-1],(CW,int(513*f)),interpolation=cv2.INTER_AREA); h=img.shape[0]; C=lambda x,y:((x/1.8+460-470)*f,y/1.8*f)
    Y,X=np.mgrid[0:h,0:CW].astype('f4'); l=fx.luma(img); body=polym(img.shape,[C(*p) for p in((196,396),(203,386),(490,235),(500,235),(560,290),(812,376),(862,361),(905,392),(1020,440),(1020,930),(250,930),(250,642),(203,626),(203,592),(214,588),(214,519),(303,515),(303,440),(214,414))],.9)
    R,G,B=[img[:,:,i] for i in range(3)]; dark=1-ss(.30,.47,l+np.clip(B-G,0,1)*.45); # leaves are dark and not blue
    yl=C(0,585)[1]; low=ss(C(0,740)[1],C(0,830)[1],Y); treebox=np.maximum(np.maximum(ss(C(655,0)[0],C(670,0)[0],X)*(1-ss(C(838,0)[0],C(850,0)[0],X))*ss(C(0,236)[1],C(0,246)[1],Y),ss(C(880,0)[0],C(890,0)[0],X)*ss(C(0,322)[1],C(0,345)[1],Y)),(1-ss(C(300,0)[0],C(306,0)[0],X))*ss(C(0,420)[1],C(0,440)[1],Y))
    rail=polym(img.shape,[C(*p) for p in((212,515),(305,512),(305,592),(212,594))],1); al=np.maximum(np.maximum(body*(1-rail),rail*np.maximum(dark,.0)),np.maximum(dark*treebox,low)); al=np.clip(al,0,1)
    # soften the white haze on the left garden
    hz=(1-ss(C(20,0)[0],C(250,0)[0],X))*ss(C(0,560)[1],C(0,700)[1],Y); img=img*(1-.62*hz[:,:,None]); 
    top=CH-520-h; fgc=np.zeros((CH,CW,4),'f4'); fgc[top:top+h,:,:3]=img; fgc[top:top+h,:,3]=al; dec=fgc[:,:,:3]; 
    # decontaminate the blue rim
    e=(al*(1-al)*4)[:,:,None]; dec[top:top+h]=dec[top:top+h]*(1-e*.45)
    np.save(O+'villa_fg.npy',fgc.astype('f2')); yb=top+h; print('villa',top,yb)
    skyA=sky_srgb('the_sky_is_on_fire',8,34,64,.15,h=yb+0,sat=1.0,tint=(.86,.92,1.12)); skyB=sky_srgb('cloudy_cliffside_road',300,46,58,-1.5,h=yb,tint=(.62,.80,1.18),sat=.9); skyB=fx.contrast(skyB,1.7,.16)
    np.save(O+'villa_skyA.npy',skyA.astype('f2')); np.save(O+'villa_skyB.npy',np.clip(skyB,0,1).astype('f2')); return yb
def office():
    f=1296/560; img=cv2.imread(O+'office_x4.png')[:,464*4:1024*4].astype('f4')/255; img=cv2.resize(img[:,:,::-1],(CW,int(652*f)),interpolation=cv2.INTER_AREA); h=img.shape[0]; C=lambda x,y:((x/1.5+430-464)*f,y/1.5*f)
    Y,X=np.mgrid[0:h,0:CW].astype('f4'); l=fx.luma(img); body=polym(img.shape,[C(*p) for p in((163,900),(163,468),(174,463),(174,444),(400,239),(404,239),(608,318),(895,437),(895,990),(0,990),(0,905))],.8); canopy=polym(img.shape,[C(*p) for p in((74,767),(162,739),(162,900),(114,900),(114,781),(76,780))],.8)
    key=1-ss(.72,.84,l); al=np.maximum(np.maximum(body,canopy),key*ss(C(0,640)[1],C(0,650)[1],Y)*(1-ss(C(162,0)[0],C(168,0)[0],X))); al=np.maximum(al,ss(C(0,872)[1],C(0,890)[1],Y))
    top=CH-560-h; fgc=np.zeros((CH,CW,4),'f4'); fgc[top:top+h,:,:3]=img; fgc[top:top+h,:,3]=al; np.save(O+'office_fg.npy',fgc.astype('f2')); yb=top+h; print('office',top,yb)
    skyA=sky_srgb('industrial_sunset',95,30,60,-.35,h=yb,tint=(1.02,.95,1.0),sat=1.15); np.save(O+'office_skyA.npy',skyA.astype('f2'))
def crash():
    p=O+'crash2_x4.png'
    if not os.path.exists(p): cv2.imwrite(p,up4(cv2.imread('/opt/ad/plates/crash2.png')))
    f=1.80; a=rd(p); w=int(1024*f); h=int(858*f); a=cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA); H=2304; top=70; o=np.zeros((H,w,3),'f4'); o[top:top+h]=a; o[:top]=cv2.GaussianBlur(a[:top][::-1],(0,0),6); yb=top+h
    # vignette the top a little so that the type reads, then floor
    o=ground(o,yb,3,k=.62); np.save(O+'crash.npy',o.astype('f2'))
    pm=lambda ps,s=7:polym((858,1024),ps,s); L=pm([(-20,276),(90,277),(190,284),(262,300),(308,330),(338,385),(368,450),(392,497),(425,480),(500,478),(508,500),(440,540),(470,640),(466,760),(440,870),(-20,870)]); Rr=pm([(1040,298),(940,330),(860,372),(760,430),(690,508),(628,505),(626,545),(668,560),(676,590),(600,640),(566,700),(572,790),(600,850),(690,870),(1040,870)]); Y=np.mgrid[0:858,0:1024][0].astype('f4'); d=ss(560,858,Y)*.8; d=np.maximum(d,np.maximum(L*.95,Rr*.80)); d=cv2.resize(d,(w,h)); D=np.zeros((H,w),'f4'); D[top:yb]=d; D[yb:]=1.0; D=cv2.GaussianBlur(D,(0,0),5); np.save(O+'crash_d.npy',D.astype('f2')); print('crash',o.shape,yb)
def kids():
    a=rd('/opt/ad/plates/kids.png'); print('kids',a.shape); cv2.imwrite('/opt/ad/tex/kids_photo.png',(a[8:478,512:1024]*255).astype('uint8')[:,:,::-1])
def strips():
    for n in('deprem','sel','yangin','firtina'):
        p=O+n+'_x4.png'; 
        if not os.path.exists(p): cv2.imwrite(p,up4(cv2.imread(f'/opt/ad/plates/{n}.png')))
        a=rd(p); print(n,a.shape); np.save(O+n+'.npy',cv2.resize(a,(1240,int(a.shape[0]*1240/a.shape[1])),interpolation=cv2.INTER_CUBIC).clip(0,1).astype('f2'))
if __name__=='__main__':
    for n in sys.argv[1:]: globals()[n]()
