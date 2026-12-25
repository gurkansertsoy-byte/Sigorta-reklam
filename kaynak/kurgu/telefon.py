# what the folding phone of film 8 shows: clock on the narrow outside screen, camera with the crash on the big inside screen (984 x 1092, right hand side: the round button under the thumb)
import sys; sys.path.insert(0,'/opt/ad/comp')
import numpy as np,cv2,math
from PIL import Image,ImageDraw,ImageFont
F_=lambda n,s: ImageFont.truetype(f'/opt/ad/ttf/{n}.ttf',s)
IW,IH=984,1092; CW_,CH_=540,1260; BTN=(886,560); S=2
_c={}
def _lay(key,w,h,fn):
    """drawn once in double size -> premultiplied rgba"""
    if key not in _c: m=Image.new('RGBA',(w*S,h*S),(0,0,0,0)); fn(ImageDraw.Draw(m)); a=np.asarray(m.resize((w,h),Image.LANCZOS)).astype('f4')/255; a[:,:,:3]*=a[:,:,3:]; _c[key]=a
    return _c[key]
def over(im,l,o=1.): return im*(1-l[:,:,3:]*o)+l[:,:,:3]*o
def cover(on=1.):
    """switched on outside screen: calm dark blue picture, clock, date"""
    y,x=np.mgrid[0:CH_,0:CW_].astype('f4'); u=y/CH_; g=np.exp(-(((x-CW_*.75)/260)**2+((y-CH_*.80)/330)**2)); h=np.exp(-(((x-CW_*.15)/300)**2+((y-CH_*.55)/260)**2)); im=np.stack([.020+.05*u+.10*g+.02*h,.035+.09*u+.22*g+.07*h,.09+.16*u+.42*g+.20*h],-1)
    def d(q): q.text((CW_*S/2,300*S),'14:32',font=F_('Barlow-500',128*S),fill=(255,255,255,245),anchor='ms'); q.text((CW_*S/2,356*S),'14 Kasım Cumartesi',font=F_('Barlow-500',31*S),fill=(255,255,255,225),anchor='ms'); q.rounded_rectangle([CW_*S/2-70*S,(CH_-26)*S,CW_*S/2+70*S,(CH_-20)*S],3*S,fill=(255,255,255,170))
    return (np.clip(over(im,_lay('cov',CW_,CH_,d)),0,1)*on).astype('f4')
def ui(q):
    x,y=BTN; W=255
    q.rectangle([(IW-196)*S,0,IW*S,IH*S],fill=(0,0,0,120))
    q.ellipse([(x-53)*S,(y-53)*S,(x+53)*S,(y+53)*S],outline=(W,W,W,255),width=6*S)
    for i,(t,a) in enumerate((('PORTRE',150),('FOTOĞRAF',255),('VİDEO',150),('DİĞER',150))): q.text((x*S,(770+i*52)*S),t,font=F_('Barlow-600',24*S),fill=(255,214,64,255) if a==255 else (W,W,W,a),anchor='mm')
    q.ellipse([(x-34)*S,(380-34)*S,(x+34)*S,(380+34)*S],fill=(255,255,255,46)); q.arc([(x-15)*S,(380-15)*S,(x+15)*S,(380+15)*S],200,20,fill=(W,W,W,240),width=4*S); q.arc([(x-15)*S,(380-15)*S,(x+15)*S,(380+15)*S],20,200,fill=(W,W,W,240),width=4*S)
    for i,t in enumerate(('0,5','1x','3')):
        cx=(IW-196)/2+(i-1)*76; r=30 if i==1 else 25; q.ellipse([(cx-r)*S,(IH-92-r)*S,(cx+r)*S,(IH-92+r)*S],fill=(0,0,0,130)); q.text((cx*S,(IH-92)*S),t,font=F_('Barlow-600',(26 if i==1 else 22)*S),fill=(255,214,64,255) if i==1 else (W,W,W,230),anchor='mm')
    q.text((40*S,40*S),'14:32',font=F_('Barlow-600',26*S),fill=(W,W,W,235),anchor='lm'); q.rounded_rectangle([(IW-78)*S,28*S,(IW-40)*S,46*S],5*S,outline=(W,W,W,230),width=2*S); q.rounded_rectangle([(IW-75)*S,31*S,(IW-50)*S,43*S],3*S,fill=(W,W,W,230)); q.line([(120*S,40*S),(120*S,40*S)],fill=(W,W,W,255))
    q.polygon([((IW-108)*S,46*S),((IW-90)*S,46*S),((IW-90)*S,28*S)],fill=(W,W,W,230))
def grid(q):
    w=IW-196
    for i in(1,2): q.line([(w*i/3*S,0),(w*i/3*S,IH*S)],fill=(255,255,255,70),width=S); q.line([(0,IH*i/3*S),(w*S,IH*i/3*S)],fill=(255,255,255,70),width=S)
def focus(q,cx,cy,r=62,l=22):
    for sx in(-1,1):
        for sy in(-1,1): x,y=(cx+sx*r)*S,(cy+sy*r)*S; q.line([(x,y),(x-sx*l*S,y)],fill=(255,214,64,255),width=4*S); q.line([(x,y),(x,y-sy*l*S)],fill=(255,214,64,255),width=4*S)
def inner(view,clicks=(),t=0.,press=0.,foc=None,thumb=None):
    """view: rgb picture IW x IH that the camera sees ; clicks: moments at which a photo is taken ; press 0..1: button pushed ; thumb: last photo (small picture in the round window)"""
    im=np.asarray(view,'f4').copy(); im=over(im,_lay('grid',IW,IH,grid))
    if foc:
        cx,cy,o=foc
        if o>.01: im=over(im,_lay(('f',cx,cy),IW,IH,lambda q: focus(q,cx,cy)),o)
    im=over(im,_lay('ui',IW,IH,ui)); x,y=BTN; r=43*(1-.16*press); c=(.96-.16*press,)*3
    m=np.zeros((130,130),'f4'); cv2.circle(m,(65*16,65*16),int(r*16),1.,-1,cv2.LINE_AA,4); q=im[y-65:y+65,x-65:x+65]; q[:]=q*(1-m[:,:,None])+m[:,:,None]*np.array(c,'f4')
    if thumb is not None: m=np.zeros((80,80),'f4'); cv2.circle(m,(40*16,40*16),34*16,1.,-1,cv2.LINE_AA,4); q=im[690-40:690+40,x-40:x+40]; q[:]=q*(1-m[:,:,None])+cv2.resize(thumb,(80,80),interpolation=cv2.INTER_AREA)*m[:,:,None]
    for k in clicks:
        d=t-k
        if 0<=d<.24: w=IW-196; im[:,:w]*=1-.58*min(1.,d/.012+.35)*(1. if d<.035 else math.exp(-(d-.035)/.055))      # short dark blink, the picture stays visible
    return np.clip(im,0,1).astype('f4')
if __name__=='__main__':
    v=cv2.resize(cv2.imread('/opt/ad/img/k8_bos_11.png')[400:1200,0:720,::-1].astype('f4')/255,(IW,IH)); a=inner(v,press=1.,foc=(400,560,1.),thumb=v[200:700,200:700]); c=cv2.resize(cover(),(468,1092)); cv2.imwrite('/opt/ad/out/w.jpg',(np.hstack([c,a])[:,:,::-1]*255).astype('u1'),[1,92])
