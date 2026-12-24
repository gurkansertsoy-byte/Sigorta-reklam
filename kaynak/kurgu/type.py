import numpy as np,cv2,math
from PIL import Image,ImageDraw,ImageFont
import fx
W,H=1080,1920
RED=(.90,.075,.10); WHT=(1.,1.,1.); INK=(.055,.05,.055)
def F(n,s): return ImageFont.truetype(f'/opt/ad/ttf/{n}.ttf',int(s))
_c={}
class Spr:
    """premultiplied RGBA float sprite with anchor offset"""
    def __init__(s,rgba,ox,oy): s.a=rgba; s.ox=ox; s.oy=oy; s.h,s.w=rgba.shape[:2]
def line_sprite(runs,size,font='BarlowCondensed-700',track=0,shadow=.55,pad=46,box=None,boxpad=(26,10,26,16)):
    """runs: [(text,color)] ; returns Spr with origin at left / baseline"""
    k=(tuple(runs),size,font,track,shadow,box,boxpad)
    if k in _c: return _c[k]
    S=2; f=F(font,size*S); asc,desc=f.getmetrics(); w=0; xs=[]
    for t,c in runs:
        for ch in (t if track else [t]): xs.append((ch,w,c)); w+=f.getlength(ch)+track*S
    w=int(w-track*S if track else w); IW,IH=w+2*pad*S,asc+desc+2*pad*S; ms={}
    for ch,x,c in xs:
        m=ms.setdefault(c,Image.new('L',(IW,IH),0)); ImageDraw.Draw(m).text((pad*S+x,pad*S+asc),ch,font=f,fill=255,anchor='ls')
    ow,oh=IW//S,IH//S; out=np.zeros((oh,ow,4),'f4'); A=np.zeros((oh,ow),'f4')
    if box:
        b=Image.new('L',(IW,IH),0); capt=int(asc-size*S*.70); ImageDraw.Draw(b).rounded_rectangle([pad*S-boxpad[0]*S,pad*S+capt-boxpad[1]*S,pad*S+w+boxpad[2]*S,pad*S+asc+boxpad[3]*S-6*S],int(6*S),fill=255); b=np.asarray(b.resize((ow,oh),Image.LANCZOS)).astype('f4')/255; out[:,:,:3]=b[:,:,None]*np.array(box,'f4'); out[:,:,3]=b
    for c,m in ms.items():
        a=np.asarray(m.resize((ow,oh),Image.LANCZOS)).astype('f4')/255; out=out*(1-a[:,:,None]); out[:,:,:3]+=a[:,:,None]*np.array(c,'f4'); out[:,:,3]+=a; A=np.maximum(A,a)
    if shadow and not box:
        sh=cv2.GaussianBlur(A,(0,0),13)*1.25+cv2.GaussianBlur(A,(0,0),4)*.55; sh=np.clip(sh,0,1)*shadow; a=out[:,:,3]; out[:,:,3]=a+sh*(1-a)
    _c[k]=Spr(out,-pad,-(pad+asc/S)); _c[k].tw=w/S; return _c[k]
def paste(img,sp,x,y,alpha=1.,clip=None,scale=1.,blur=0.):
    """x,y = position of the sprite origin; clip=(y0,y1) keeps rows inside"""
    if alpha<=.003: return img
    a=sp.a; ox,oy=sp.ox,sp.oy
    if abs(scale-1)>1e-3: a=cv2.resize(a,None,fx=scale,fy=scale,interpolation=cv2.INTER_LINEAR if scale>1 else cv2.INTER_AREA); ox*=scale; oy*=scale
    if blur>.4: a=cv2.GaussianBlur(a,(0,0),blur)
    fx_,fy_=x+ox,y+oy; ix,iy=math.floor(fx_),math.floor(fy_); dx,dy=fx_-ix,fy_-iy
    if dx>.02 or dy>.02: a=cv2.warpAffine(a,np.float32([[1,0,dx],[0,1,dy]]),(a.shape[1]+1,a.shape[0]+1),flags=cv2.INTER_LINEAR)
    h,w=a.shape[:2]; x0,y0=max(0,ix),max(0,iy); x1,y1=min(W,ix+w),min(H,iy+h)
    if clip: y0=max(y0,int(clip[0])); y1=min(y1,int(clip[1]))
    if x1<=x0 or y1<=y0: return img
    s=a[y0-iy:y1-iy,x0-ix:x1-ix]*alpha; r=img[y0:y1,x0:x1]; r*=1-s[:,:,3:]; r+=s[:,:,:3]; return img
def fit(runs,size,font,track,maxw):
    while size>20:
        s=line_sprite(runs,size,font,track,.55)
        if s.tw<=maxw: return size
        size-=2
    return size
class Text:
    """block of lines. lines: list of (runs,size[,font[,track]]) ; anim: rise|fade|punch|wipe"""
    def __init__(s,t0,t1,x,y,lines,align='l',anim='rise',gap=1.0,stag=.09,din=.42,dout=.22,shadow=.55,bar=False,maxw=940,box=None,barcol=RED,lead=None):
        s.t0,s.t1,s.x,s.y,s.align,s.anim,s.stag,s.din,s.dout,s.bar,s.barcol=t0,t1,x,y,align,anim,stag,din,dout,bar,barcol; s.L=[]; yy=y
        for i,l in enumerate(lines):
            runs,size=l[0],l[1]; font=l[2] if len(l)>2 and l[2] else 'BarlowCondensed-700'; tr=l[3] if len(l)>3 else 0; bx=l[4] if len(l)>4 else box
            if isinstance(runs,str): runs=((runs,WHT),)
            runs=tuple((a,tuple(b)) for a,b in runs); size=fit(runs,size,font,tr,maxw); sp=line_sprite(runs,size,font,tr,shadow,box=bx)
            if i>0: yy+=size*(.96 if font.startswith('BarlowCondensed') else 1.22)*gap
            else: yy+=size*.70
            s.L.append((sp,yy,size))
        s.bottom=yy
    def draw(s,img,t):
        if t<s.t0-.001 or t>s.t1: return img
        o=1. if s.t1-t>s.dout else max(0,(s.t1-t)/s.dout); o=o*o*(3-2*o)
        for i,(sp,y,size) in enumerate(s.L):
            u=(t-s.t0-i*s.stag)/s.din
            if u<=0: continue
            e=fx.ease(u,3.4); x=s.x if s.align=='l' else s.x-sp.tw/2 if s.align=='c' else s.x-sp.tw
            if s.anim=='rise': paste(img,sp,x,y+(1-e)*size*1.05,o*min(1,u*3),clip=(y-size*1.05-40,y+size*.34+46) if u<1 else None)
            elif s.anim=='fade': paste(img,sp,x,y+(1-e)*14,o*fx.easeio(u))
            elif s.anim=='punch': k=1+.38*(1-fx.ease(u*1.5,4)); paste(img,sp,(x+sp.tw/2)-(sp.tw/2)*k,y-size*.35*(1-k) if False else y,o*min(1,u*5),scale=k,blur=(1-min(1,u*2.2))*9)
            elif s.anim=='slide': paste(img,sp,x-(1-e)*70,y,o*fx.easeio(min(1,u*1.4)))
        if s.bar:
            u=fx.ease((t-s.t0-.12)/.5,3); y0=int(s.y-6); y1=int(s.bottom+6); h=(y1-y0)*u; xb=int(s.x-30)
            if h>1 and xb>0: img[y0:int(y0+h),xb:xb+9]=img[y0:int(y0+h),xb:xb+9]*(1-o)+np.array(s.barcol,'f4')*o
        return img
_logo={}
def logo_img(w,dark=False):
    k=(w,dark)
    if k not in _logo:
        l=Image.open('/opt/ad/plates/logo_%s.png'%('black' if dark else 'white')).convert('RGBA'); l=l.resize((w,int(w*l.height/l.width)),Image.LANCZOS); a=np.asarray(l).astype('f4')/255; a=cv2.copyMakeBorder(a,24,24,24,24,cv2.BORDER_CONSTANT,value=(0,0,0,0)); a[:,:,:3]*=a[:,:,3:]
        if not dark: sh=cv2.GaussianBlur(a[:,:,3],(0,0),9)*.45; a[:,:,3]=a[:,:,3]+sh*(1-a[:,:,3])
        _logo[k]=Spr(a,-24,-24)
    return _logo[k]
def logo(img,x,y,w,alpha=1.,dark=False): return paste(img,logo_img(w,dark),x,y,alpha)
def shade(img,y0,y1,a,col=(0,0,0)):
    """vertical gradient darkening between y0 (full) and y1 (none)"""
    t=np.clip((np.arange(H,dtype='f4')-y1)/(y0-y1),0,1) if y0!=y1 else 0; m=(a*t*t*(3-2*t))[:,None,None]; return img*(1-m)+np.array(col,'f4')*m
