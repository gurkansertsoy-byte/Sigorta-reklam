from engine import *
from PIL import Image,ImageDraw
BC7='BarlowCondensed-700'; BC6='BarlowCondensed-600'; B5='Barlow-500'; B6='Barlow-600'
SOFT=(.84,.84,.86); DRED=(.78,.03,.06)
# ---------- small vector sprites
_ic={}
def icon(kind,s,col=RED,fg=(1,1,1)):
    k=(kind,s,col,fg)
    if k in _ic: return _ic[k]
    S=4; n=s*S; m=Image.new('L',(n,n),0); d=ImageDraw.Draw(m); g=Image.new('L',(n,n),0); e=ImageDraw.Draw(g)
    if kind=='check': d.ellipse([0,0,n-1,n-1],fill=255); e.line([(n*.27,n*.53),(n*.44,n*.69),(n*.74,n*.34)],fill=255,width=int(n*.115),joint='curve'); [e.ellipse([x*n-n*.057,y*n-n*.057,x*n+n*.057,y*n+n*.057],fill=255) for x,y in((.27,.53),(.44,.69),(.74,.34))]
    if kind=='box': d.rounded_rectangle([0,0,n-1,n-1],int(n*.16),fill=255)
    a=np.asarray(m.resize((s,s),Image.LANCZOS)).astype('f4')/255; b=np.asarray(g.resize((s,s),Image.LANCZOS)).astype('f4')/255; p=24; o=np.zeros((s+2*p,s+2*p,4),'f4'); q=o[p:p+s,p:p+s]; q[:,:,:3]=a[:,:,None]*np.array(col,'f4'); q[:,:,3]=a; q[:]=q*(1-b[:,:,None]); q[:,:,:3]+=b[:,:,None]*np.array(fg,'f4'); q[:,:,3]+=b
    sh=cv2.GaussianBlur(o[:,:,3],(0,0),8)*.45; A=o[:,:,3].copy(); o[:,:,3]=A+sh*(1-A); _ic[k]=Spr(o,-p,-p); return _ic[k]
class Items:
    """check-marked list that builds up, one row every dt"""
    def __init__(s,t0,t1,x,y,items,size=56,row=66,dt=.6,col=WHT,ico=RED,font=BC6,shadow=.6,times=None):
        s.t0,s.t1,s.x,s.y,s.row,s.dt=t0,t1,x,y,row,dt; s.sp=[line_sprite(((i,tuple(col)),),size,font,0,shadow) for i in items]; s.ic=icon('check',int(size*.80),tuple(ico)); s.size=size; s.times=times or [t0+i*dt for i in range(len(items))]
    def draw(s,img,t):
        if t<s.t0 or t>s.t1: return img
        o=easeio((s.t1-t)/.22) if s.t1-t<.22 else 1.
        for i,(sp,ti) in enumerate(zip(s.sp,s.times)):
            u=(t-ti)/.38
            if u<=0: continue
            e=ease(u,3.4); y=s.y+i*s.row; k=.4+.6*ease(u*1.3,4); r=s.size*.80; paste(img,s.ic,s.x+r/2*(1-k),y-s.size*.70+r/2*(1-k)-s.size*.05,o*min(1,u*3),scale=k); paste(img,sp,s.x+s.size*1.16-(1-e)*46,y,o*min(1,u*2.2))
        return img
class Ticker:
    """one coverage at a time, on the beat"""
    def __init__(s,t0,x,y,items,dt=.625,size=92,align='c',col=WHT,ico=RED,font=BC7,shadow=.55,hold_last=0.):
        s.t0,s.x,s.y,s.dt,s.size,s.align,s.hold=t0,x,y,dt,size,align,hold_last; s.sp=[line_sprite(((i,tuple(col)),),fit(((i,col),),size,font,0,800),font,0,shadow) for i in items]; s.ic=icon('check',int(size*.74),tuple(ico)); s.n=len(items)
    def draw(s,img,t):
        i=int((t-s.t0)/s.dt)
        if t<s.t0: return img
        last=i>=s.n-1; i=min(i,s.n-1); tl=t-s.t0-i*s.dt; D=s.dt+(s.hold if i==s.n-1 else 0)
        if tl>D: return img
        sp=s.sp[i]; r=s.size*.74; w=r+s.size*.30+sp.tw; x=s.x-w/2 if s.align=='c' else s.x; u=min(1,tl/.24); e=ease(u,3.5); q=(D-tl)/.10; o=min(1,u*2.5)*(easeio(q) if q<1 else 1); y=s.y+(1-e)*52-(0 if q>=1 else (1-q)*26); paste(img,s.ic,x,y-s.size*.70+s.size*.0-3,o); paste(img,sp,x+r+s.size*.30,y,o); return img
class Tag:
    """small red label"""
    def __init__(s,t0,t1,x,y,text,size=44,align='l',col=RED,fg=(1,1,1)): s.t0,s.t1,s.x,s.y,s.align=t0,t1,x,y,align; s.sp=line_sprite(((text,fg),),size,BC7,2,0,box=col,boxpad=(20,12,20,13)); s.pad=20
    def draw(s,img,t):
        if t<s.t0 or t>s.t1: return img
        u=(t-s.t0)/.32; e=ease(u,3.5); o=min(1,u*3)*(easeio((s.t1-t)/.2) if s.t1-t<.2 else 1); x=s.x+s.pad if s.align=='l' else s.x-s.sp.tw/2 if s.align=='c' else s.x-s.sp.tw-s.pad; return paste(img,s.sp,x-(1-e)*40,s.y,o)
class Steps:
    """story-style progress bar"""
    def __init__(s,t0,t1,times,y=246,n=None): s.t0,s.t1,s.times,s.y=t0,t1,times,y; s.n=n or len(times)-1
    def draw(s,img,t):
        if t<s.t0 or t>s.t1: return img
        o=min(1,(t-s.t0)/.3,(s.t1-t)/.2); o=max(0,o); x0,x1,g=65,1015,12; w=(x1-x0-g*(s.n-1))/s.n
        for i in range(s.n):
            a=int(x0+i*(w+g)); b=int(a+w); f=min(1,max(0,(t-s.times[i])/(s.times[i+1]-s.times[i]))); r=img[s.y:s.y+8,a:b]; r[:]=r*(1-.38*o)+.38*o*.85; c=int(a+w*f)
            if c>a: q=img[s.y:s.y+8,a:c]; q[:]=q*(1-o)+np.array(RED,'f4')*o
        return img
class Step:
    """numbered instruction: red number block + headline + detail"""
    def __init__(s,t0,t1,num,lines,detail=None,x=65,y=400,size=104,col=WHT,dcol=SOFT):
        s.t0,s.t1,s.x,s.y=t0,t1,x,y; s.bx=icon('box',150,RED); s.nm=line_sprite(((str(num),WHT),),150,BC7,0,0); s.tx=Text(t0+.08,t1,x+180,y,[(((l,col),) if isinstance(l,str) else l,size) for l in lines],maxw=780,stag=.10); s.dt=Text(t0+.38,t1,x+183,s.tx.bottom+40,[(((detail,dcol),),46,B6)],anim='fade',maxw=770,shadow=.75) if detail else None
    def draw(s,img,t):
        if t<s.t0 or t>s.t1: return img
        u=(t-s.t0)/.36; k=.55+.45*ease(u,4.5); o=min(1,u*3)*(easeio((s.t1-t)/.2) if s.t1-t<.2 else 1); c=75*(1-k); paste(img,s.bx,s.x+c,s.y-6+c,o,scale=k); paste(img,s.nm,s.x+75-s.nm.tw/2*k,s.y-6+75+150*.352*k,o,scale=k); img=s.tx.draw(img,t); return s.dt.draw(img,t) if s.dt else img
# ---------- light helpers
def lightning(t,ts):
    v=0.
    for t0,a in ts:
        d=t-t0
        if 0<=d<.9: v+=a*(1. if d<.045 else .25 if d<.085 else .85 if d<.135 else .85*math.exp(-(d-.135)/.13))
    return v
def flick(t,t0,seq=((0,.55),(.05,.04),(.13,.7),(.17,.1),(.26,1.)),tail=.12):
    """lamp switching on: 0 -> flicker -> 1"""
    if t<t0: return 0.
    v=0.
    for a,b in seq:
        if t-t0>=a: v=b
    return v
def flickoff(t,t0,seq=((0,.25),(.06,.9),(.14,.3),(.19,.75),(.30,.12),(.36,.45),(.42,0.))):
    if t<t0: return 1.
    v=1.
    for a,b in seq:
        if t-t0>=a: v=b
    return v
# ---------- houses
import street
_wm={}
def winmask(n):
    if n not in _wm:
        f=sset(n+'_fg'); c=f[:,:,:3]; l=luma(c); m=np.clip((c[:,:,0]-c[:,:,2]-.10)*3.2,0,1)*np.clip((l-.30)*3.,0,1)*f[:,:,3]; m=cv2.GaussianBlur(m,(0,0),1.6); hal=np.clip(gb(m,60)*2.2,0,1); _wm[n]=(m,hal)
    return _wm[n]
def houseshot(n,sky,yb,cam,on=1.,storm=0.,sky2=None,skymix=None,flash=None,rainamt=0.,groups=None,drift=6.,k=.55,exposure=1.,dusk=None):
    """on(t,T,g)->0..1 window light per group g ; storm(t,T) 0..1 dark cold grade ; skymix(t,T)->0..1 storm sky -> dusk sky"""
    def fn(t,T):
        F_,A,Sk=house(n,sky,yb); cx,cy,z=cam(t,T); bgz=1+(z-.86)*.45; dr=drift(t,T) if callable(drift) else drift*t; s=crop(Sk,Sk.shape[1]/2+(cx-648)*.35+dr,cy*.9+60,bgz); st=val(storm,t,T); L=flash(t) if flash else 0.
        if sky2:
            u=val(skymix,t,T)
            if u<1:
                Sb=house(n,sky2,yb)[2]; b=crop(Sb,Sb.shape[1]/2+(cx-648)*.35+dr*1.3,cy*.9+60,bgz)*.55
                w=np.clip((u*1.7-.35*(1-XX/W)-.35*(YY/H)),0,1); w=(w*w*(3-2*w))[:,:,None]; s=b*(1-w)+s*w
        a=crop(A,cx,cy,z)[:,:,None]; f=crop(F_,cx,cy,z)
        if st>0 or callable(on) or on<1:
            m,hal=winmask(n); M=crop(m,cx,cy,z); Hh=crop(hal,cx,cy,z); g=np.ones((H,W),'f4')
            if callable(on):
                yy=(YY-H/2)/z+cy; xx=(XX-W/2)/z+cx; g=np.zeros((H,W),'f4')
                for (x0,y0,x1,y1),i in groups: q=((xx>=x0)&(xx<x1)&(yy>=y0)&(yy<y1)); g=np.where(q,on(t,T,i),g).astype('f4')
                gs=gb(g,26)
            else: gs=g=np.full((H,W),float(on),'f4')
            l=luma(f)[:,:,None]; cold=(f*.35+l*.65)*np.array((.30,.36,.47),'f4')*(1-Hh[:,:,None]*.45); off=cold*(1-M[:,:,None]*.80); amb=np.clip(1-st,0,1); warm=Hh*gs; G=np.clip(np.maximum(M*g,warm*.75)+amb*(1-M)*(.35+.65*gs),0,1)[:,:,None]; f=off*(1-G)+f*G
        if L: s=s*(1+.75*L)+luma(s)[:,:,None]*L*.62*np.array((1.02,.96,1.10),'f4'); f=f*(1+1.1*L)+luma(f)[:,:,None]*L*.55*np.array((.7,.85,1.15),'f4')
        o=(s*(1-a)+f*a)*val(exposure,t,T); y=int((yb-cy)*z+H/2)
        if y<H-4:
            gm=float(np.mean([on(t,T,i) for _,i in groups])) if callable(on) else float(on); sk=street.lin(s[:max(8,y-240):12,::12]).reshape(-1,3).mean(0); o=street.put(o,n,cx,cy,z,min(1.,gm),sk,L)
        r=val(rainamt,t,T)
        if r>0: R=rain(t+2.2,1.); Lm=gb(luma(o),60); o=o+(R*(.05+Lm*.42+.25*L)*r)[:,:,None]*np.array((.86,.95,1.08),'f4'); o=splashes(np.ascontiguousarray(o),t,y+30,H,60,.34*r)
        return o
    return fn
import engine as _e
_floor_=_e._floor
VG=(((0,0,1296,1180),1),((0,1180,1296,2304),0))   # villa : upper floor / ground floor
OG=(((0,0,1296,1130),2),((0,1130,1296,1420),1),((0,1420,1296,2304),0))
# ---------- disaster strips
SY=((0,440),(440,800),(800,1160),(1160,1920)); SN=(('deprem','DEPREM'),('sel','SEL'),('yangin','YANGIN'),('firtina','FIRTINA'))
SC=dict(deprem=(600,335),sel=(560,330),yangin=(560,390),firtina=(640,410))
def strips(dt=.625,flash=True,size=128,out=None):
    lab=[line_sprite(((l,WHT),),size,BC7,3,.7) for _,l in SN]
    def fn(t,T):
        o=np.zeros((H,W,3),'f4')+.012; cur=min(3,int(t/dt))
        for i,((y0,y1),(n,l)) in enumerate(zip(SY,SN)):
            tl=t-i*dt
            if tl<0: continue
            c=sset(n); h=y1-y0-(6 if i<3 else 0); e=ease(tl/.26,3.6); zf=max(1.0,h/ (c.shape[0]-14)); z=zf*(1.05+.035*tl/max(.1,dt)); cx,cy=SC[n]; dx=(1-e)*(W*1.02)*(1 if i%2 else -1); sx=sy=0
            if n=='deprem': q=max(0,1-tl/1.6); sx,sy,_=shake(tl*2.4,15*q+2,3,3.2)
            X=(XX[:h]-W/2-dx+sx)/z+cx; Y=(YY[:h]-h/2+sy)/z+cy
            if n=='sel': w=np.clip((YY[:h]-h*.66)/(h*.2),0,1); X=X+w*(3.2*np.sin(Y*.22+t*5)+1.6*np.sin(Y*.47-t*7)); 
            p=cv2.remap(c,X.astype('f4'),Y.astype('f4'),cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT,borderValue=(.012,.012,.012))
            if n=='yangin': p=p*(1+.10*math.sin(t*19)+.07*math.sin(t*31+1)); 
            if n=='firtina': v=lightning(tl,((.16,1.),(.95,.7))); p=p*(1+.9*v)+v*.07
            if n in('sel','firtina'): p=p+(rain(t+i,1.)[y0:y0+h]*(.10+luma(p)*.25))[:,:,None]
            if tl<.12: p=p+(1-tl/.12)*.5
            if cur>i and t<4*dt-.02: f=min(1,(t-(i+1)*dt)/.2); p=(p*(1-f)+(sat(p,.45)*.52)*f)
            elif cur==3 and i<3: f=min(1,max(0,(t-3*dt)/.2)); p=p*(1-f)+sat(p,.45)*.52*f
            o[y0:y0+h]=np.clip(p,0,1.6)
        o=np.ascontiguousarray(o)
        if t>2*dt: g=np.zeros((H,W,3),'f4'); g=embers(g,t,46,.8,box=(800,1160),up=260); o[800:1154]+=g[800:1154]
        for i,(y0,y1) in enumerate(SY):
            tl=t-i*dt-.05
            if tl<0: continue
            b=415 if i==0 else y0+130 if i==3 else y1-46; f=1. if cur==i else .8; e=ease(tl/.3,3.5); o[y0:y1]=_ls(o,y0,y1,b,min(1,tl/.2)); paste(o,lab[i],65-(1-e)*60,b,min(1,tl*8)*f)
        return o
    return fn
def _ls(o,y0,y1,b,a):
    r=o[y0:y1]; g=np.exp(-((YY[y0:y1]-(b-44))/86)**2)*np.exp(-np.clip(XX[y0:y1]-120,0,None)/420)*.42*a; return r*(1-g[:,:,None])
# ---------- crash
def crash(cam=None,t_imp=0.,dark=1.):
    """impact frame then slow drift; light of the ambulance pulses"""
    cam=cam or (lambda t,T:(925+10*t,1085,.90+.022*t))
    def fn(t,T):
        c=sset('crash'); cx,cy,z=cam(t,T); q=math.exp(-t/.20); sx,sy,r=shake(t,46*q,4,3.); z=z*(1+.11*math.exp(-t/.11)); par=(14-9*t,0); o=crop(c,cx-sx,cy-sy,z,sset('crash_d'),par); o=xform(o,1.,0,0,r*7*q)
        X=(XX-W/2)/z+cx; Y=(YY-H/2)/z+cy; p=.5+.5*math.sin(t*11); g=np.exp(-(((X-1025)/70)**2+((Y-1052)/30)**2))*p; hz=1. if (t*1.45)%1<.5 else 0.; g2=np.exp(-(((X-150)/60)**2+((Y-525)/40)**2)); o=o*(1+(g*.9+g2*(hz*.9-.55))[:,:,None]); o=o+(gb(g,40)*.35)[:,:,None]*np.array((1,.15,.1),'f4')+(g2*hz*.25)[:,:,None]*np.array((1,.5,.1),'f4')
        R=rain(t+1.3,1.); Lm=gb(luma(o),50); o=o+(R*(.04+Lm*.40))[:,:,None]*np.array((.9,.97,1.05),'f4'); y=int((1614-cy)*z+H/2); o=splashes(np.ascontiguousarray(o),t,max(0,y-40),H,64,.30)
        if q>.12: k=.006*q; o=np.dstack([xform(o[:,:,0],1+k),o[:,:,1],xform(o[:,:,2],1-k)])
        return o*dark
    return fn
# ---------- end card
AILINE='Görüntüler yapay zekâ ile oluşturulmuştur.'; LEGAL='Teminatlar, seçilen ürüne ve poliçe şartlarına göre değişir.'; DIM=(.62,.59,.59)
class BigLogo:
    def __init__(s,t0,t1,w=790,y=300,dark=True): s.t0,s.t1,s.w,s.y,s.d=t0,t1,w,y,dark
    def draw(s,img,t):
        if t<s.t0 or t>s.t1: return img
        u=min(1,(t-s.t0)/.55); return logo(img,W/2-s.w/2,s.y+(1-ease(u,3))*26,s.w,easeio(u),s.d)
def endlight(t0,t1,slogan,size=80,cta='HEMEN TEKLİF ALIN',ink=(.10,.085,.085),red=(.72,.02,.05),legal=None):
    """daylight version of the end card for the children's film"""
    a=t0+.75; M=(.30,.27,.27); G=(.40,.37,.37); T1=Text(a,t1+9,W/2,630,[(((l,ink),),size) for l in slogan],align='c',anim='rise',maxw=930,shadow=0); yb=T1.bottom
    return [BigLogo(t0+.42,t1+9),T1,Text(a+.35,t1+9,W/2,yb+40,[(((PHONE,red),),160,BC7,2)],align='c',anim='punch',maxw=950,shadow=0),Text(a+.64,t1+9,W/2,yb+206,[(((cta,WHT),),60,BC7,2,RED)],align='c',anim='fade',shadow=0),Text(a+.85,t1+9,W/2,yb+298,[((('Yeşim Sertsoy',ink),(', Uzman',M)),42,B5),((('Demirağ Sigorta Acenteliği',M),),36,B5)],align='c',anim='fade',shadow=0),Text(a+1.02,t1+9,W/2,yb+298+106,[(((legal or LEGAL,G),),27,B5),(((AILINE,G),),24,B5)],align='c',anim='fade',shadow=0)]
def endcard(t0,t1,slogan,size=86,cta='HEMEN TEKLİF ALIN',y=752,legal=None):
    a=t0+.55; sl=[(l if not isinstance(l,str) else ((l,WHT),),size) for l in slogan]; T1=Text(a,t1+9,W/2,y,sl,align='c',anim='rise',maxw=930); yb=T1.bottom
    return [T1,Text(a+.40,t1+9,W/2,yb+44,[(((PHONE,WHT),),160,BC7,2)],align='c',anim='punch',maxw=950),Text(a+.72,t1+9,W/2,yb+212,[(((cta,WHT),),60,BC7,2,RED)],align='c',anim='fade',shadow=0),Text(a+.95,t1+9,W/2,yb+306,[((('Yeşim Sertsoy',WHT),(', Uzman',SOFT)),42,B5),((('Demirağ Sigorta Acenteliği',SOFT),),36,B5)],align='c',anim='fade'),Text(a+1.15,t1+9,W/2,yb+306+112,[(((legal or LEGAL,DIM),),27,B5),(((AILINE,DIM),),24,B5)],align='c',anim='fade',shadow=0)]
_em=None
def endshot(rate=1.,exp=.72):
    def lin(x,t,T):
        global _em
        if _em is None: y=np.arange(H,dtype='f4'); m=np.interp(y,[0,700,745,830,1150,1250],[1,1,.46,.10,.04,0.]); g=np.exp(-((YY-1960)/560)**2)*np.exp(-((XX-540)/700)**2); _em=(m[:,None,None].astype('f4'),g[:,:,None]*np.array((.060,.0022,.0030),'f4'))
        return xform(x*_em[0]+_em[1],1.,0,-86)
    def post(o,t,T):
        # AgX rolls the white enamel off to light grey: lift only the bright neutral parts so the logo reads as white
        mn=o.min(2,keepdims=True); st=1-mn/np.maximum(o.max(2,keepdims=True),1e-4); a=np.clip((mn-.40)/.26,0,1); b=np.clip((st-.10)/.22,0,1); return o+.175*(a*a*(3-2*a))*(1-b*b*(3-2*b))
    return cg('logo',exp=exp,bl=.06,rate=rate,lin=lin,post=post)
def topshade(fn,a=.45,y0=240,y1=860,col=(0,0,0)): return lambda t,T: shade(fn(t,T),y0,y1,a,col)
