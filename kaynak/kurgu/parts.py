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
# ---------- end card
AILINE='Görüntüler yapay zekâ ile oluşturulmuştur.'; LEGAL='Teminatlar, seçilen ürüne ve poliçe şartlarına göre değişir.'; DIM=(.62,.59,.59)
def small_print(legal,col): return ([] if legal=='' else [(((legal or LEGAL,col),),27,B5)])+[(((AILINE,col),),24,B5)]      # legal='': only the line about the pictures
class BigLogo:
    def __init__(s,t0,t1,w=790,y=300,dark=True): s.t0,s.t1,s.w,s.y,s.d=t0,t1,w,y,dark
    def draw(s,img,t):
        if t<s.t0 or t>s.t1: return img
        u=min(1,(t-s.t0)/.55); return logo(img,W/2-s.w/2,s.y+(1-ease(u,3))*26,s.w,easeio(u),s.d)
def endlight(t0,t1,slogan,size=80,cta='HEMEN TEKLİF ALIN',ink=(.10,.085,.085),red=(.72,.02,.05),legal=None):
    """daylight version of the end card for the children's film"""
    a=t0+.75; M=(.30,.27,.27); G=(.40,.37,.37); T1=Text(a,t1+9,W/2,630,[(((l,ink),),size) for l in slogan],align='c',anim='rise',maxw=930,shadow=0); yb=T1.bottom
    return [BigLogo(t0+.42,t1+9),T1,Text(a+.35,t1+9,W/2,yb+40,[(((PHONE,red),),160,BC7,2)],align='c',anim='punch',maxw=950,shadow=0),Text(a+.64,t1+9,W/2,yb+206,[(((cta,WHT),),60,BC7,2,RED)],align='c',anim='fade',shadow=0),Text(a+.85,t1+9,W/2,yb+298,[((('Yeşim Sertsoy',ink),(', Uzman',M)),42,B5),((('Demirağ Sigorta Acenteliği',M),),36,B5)],align='c',anim='fade',shadow=0),Text(a+1.02,t1+9,W/2,yb+298+106,small_print(legal,G),align='c',anim='fade',shadow=0)]
def endcard(t0,t1,slogan,size=86,cta='HEMEN TEKLİF ALIN',y=752,legal=None):
    """slogan [] : no line above the number ; the number moves up into the gap, and everything comes one step earlier, so that it still falls on the three notes of the music"""
    a=t0+.55; Z=[a,a+.40,a+.72,a+.95,a+1.15]; sl=[(l if not isinstance(l,str) else ((l,WHT),),size) for l in slogan]; L=[]; yb=y+20
    if sl: L=[Text(Z.pop(0),t1+9,W/2,y,sl,align='c',anim='rise',maxw=930)]; yb=L[0].bottom
    return L+[Text(Z[0],t1+9,W/2,yb+44,[(((PHONE,WHT),),160,BC7,2)],align='c',anim='punch',maxw=950),Text(Z[1],t1+9,W/2,yb+212,[(((cta,WHT),),60,BC7,2,RED)],align='c',anim='fade',shadow=0),Text(Z[2],t1+9,W/2,yb+306,[((('Yeşim Sertsoy',WHT),(', Uzman',SOFT)),42,B5),((('Demirağ Sigorta Acenteliği',SOFT),),36,B5)],align='c',anim='fade'),Text(Z[3],t1+9,W/2,yb+306+112,small_print(legal,DIM),align='c',anim='fade',shadow=0)]
_em=None
LOGO_N=52      # sahne/shot_logo.py: every second one of 104 pictures ; what lies between is worked out along the motion
def endshot(rate=1.,exp=.72):
    def lin(x,t,T):
        global _em
        if _em is None: y=np.arange(H,dtype='f4'); m=np.interp(y,[0,694,735,790,860,1000,1150],[1,1,.34,.10,.03,.012,0.]); g=np.exp(-((YY-1960)/560)**2)*np.exp(-((XX-540)/700)**2); _em=(m[:,None,None].astype('f4'),g[:,:,None]*np.array((.060,.0022,.0030),'f4'))
        return xform(x*_em[0]+_em[1],1.,0,-86)
    def post(o,t,T):
        # AgX rolls the white enamel off to light grey: lift only the bright neutral parts so the logo reads as white
        mn=o.min(2,keepdims=True); st=1-mn/np.maximum(o.max(2,keepdims=True),1e-4); a=np.clip((mn-.40)/.26,0,1); b=np.clip((st-.10)/.22,0,1); return o+.175*(a*a*(3-2*a))*(1-b*b*(3-2*b))
    g=cg('logo',exp=exp,bl=.06,rate=rate,lin=lin,post=post,src=LOGO_N/5)      # LOGO_N pictures for the 5 seconds
    def fn(t,T):      # the same for all films: every picture is worked out once and kept (16 bit)
        i=int(round(t*FPS)); f=f'/opt/ad/conf/bitis/{i:04d}.png'
        if not os.path.exists(f): os.makedirs(os.path.dirname(f),exist_ok=True); q=f+f'.{os.getpid()}.png'; cv2.imwrite(q,(np.clip(g(i/FPS,T),0,1)[:,:,::-1]*65535+.5).astype('u2'),[cv2.IMWRITE_PNG_COMPRESSION,1]); os.replace(q,f)
        return cv2.imread(f,-1)[:,:,::-1].astype('f4')/65535
    return fn
def topshade(fn,a=.45,y0=240,y1=860,col=(0,0,0)): return lambda t,T: shade(fn(t,T),y0,y1,a,col)
