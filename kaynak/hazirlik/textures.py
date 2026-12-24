import os
import numpy as np,cv2,json
from PIL import Image,ImageDraw,ImageFont,ImageFilter
F=lambda n,s: ImageFont.truetype(f'/opt/ad/ttf/{n}.ttf',s); O='/opt/ad/tex/'
def tw(d,t,f,tr=0): return sum(d.textlength(c,font=f) for c in t)+tr*(len(t)-1) if tr else d.textlength(t,font=f)
def text(d,xy,t,f,fill,anchor='la',tr=0):
    if not tr: d.text(xy,t,font=f,fill=fill,anchor=anchor); return
    w=tw(d,t,f,tr); x=xy[0]-(w/2 if anchor[0]=='m' else w if anchor[0]=='r' else 0)
    for c in t: d.text((x,xy[1]),c,font=f,fill=fill,anchor='l'+anchor[1]); x+=d.textlength(c,font=f)+tr
# digits atlas 10 x (400x640)
im=Image.new('RGB',(4000,640),(9,9,10)); d=ImageDraw.Draw(im); f=F('BarlowCondensed-600',640)
for i in range(10): d.text((i*400+200,322),str(i),font=f,fill=(238,236,230),anchor='mm')
im.save(O+'digits.png')
for n,t in dict(lbl_sirket='ŞİRKET',lbl_gun='GÜN KALDI').items():
    im=Image.new('L',(1600,200),0); text(ImageDraw.Draw(im),(800,100),t,F('BarlowCondensed-600',150),255,'mm',26); im.save(O+n+'.png')
# domino labels
for i,t in enumerate(['YANGIN','DEPREM','SEL','FIRTINA','HIRSIZLIK','SU BASKINI','CAM KIRILMASI']):
    im=Image.new('L',(1000,2000),0); f=F('BarlowCondensed-600',190 if len(t)<10 else 140); text(ImageDraw.Draw(im),(500,330),t,f,235,'mm',8); im.save(O+f'dom_{i}.png')
lw=Image.open('/opt/ad/plates/logo_white.png'); W=860; l=lw.resize((W,int(W*lw.height/lw.width)),Image.LANCZOS); im=Image.new('RGBA',(1000,2000),(0,0,0,0)); 
a=np.array(l).astype(float); mk=np.array(im); 
wh=np.zeros((2000,1000),'uint8'); g=np.array(l); white=((g[:,:,1]>128)&(g[:,:,3]>128)).astype('uint8')*255; white=np.where(g[:,:,1]>30,(g[:,:,1].astype(float)*g[:,:,3]/255).astype('uint8'),0); y0=560; wh[y0:y0+white.shape[0],70:70+W]=white; Image.fromarray(wh).save(O+'dom_logo.png')
# business card back: sharp logos, original pixels for the tiny lines
c4=cv2.imread('/opt/ad/plates/card_x4.png'); src=cv2.imread('/root/.claude/uploads/9e27faab-0ecf-5940-ae3f-f78c1d94b912/8809e72e-image.jpg'); bc=cv2.resize(src,(c4.shape[1],c4.shape[0]),interpolation=cv2.INTER_CUBIC)
y0,y1,x0,x1=1284,2436,42,1906; A=c4[y0:y1,x0:x1].copy(); B=bc[y0:y1,x0:x1]
def r(x,y,w,h): 
    yy=y-14; xx=x-4; A[yy:yy+h,xx:xx+w]=B[yy:yy+h,xx:xx+w]
for q in [(380,190,115,30),(520,176,275,30),(655,358,115,26),(1185,362,230,42),(1580,545,205,75),(1130,735,225,62),(1530,732,255,42),(725,905,335,26),(1160,903,185,58),(1670,1040,140,40),(390,868,225,34)]: r(*q)
A=A.astype('f4'); A=np.clip((A-10)/(247-10),0,1)*255; A=cv2.resize(A,(2550,1650),interpolation=cv2.INTER_CUBIC); cv2.imwrite(O+'card_back.png',np.clip(A,0,255).astype('uint8'))
# business card front re-typeset at print resolution (same design)
K=2550/1874.; im=Image.new('RGB',(2550*2,1650*2),(255,255,255)); d=ImageDraw.Draw(im); X=lambda x:(x-38)*K*2; Y=lambda y:(y+0)*K*2*1650/(1158*K)
P=lambda ps:[(X(a),Y(b)) for a,b in ps]; RED=(236,28,36); BLK=(6,4,6); DRK=(44,8,12)
d.polygon(P([(1330,-4),(1915,-4),(1915,1162),(1312,1162),(1105,600)]),fill=BLK); d.polygon(P([(1326,-4),(1566,-4),(1105,600),(1256,100)]),fill=DRK); d.polygon(P([(1256,100),(1105,602),(907,588)]),fill=RED); d.polygon(P([(1256,100),(1105,602),(1103,625),(907,592)]),fill=RED)
d.polygon(P([(907,592),(1103,620),(1130,700)]),fill=DRK); d.polygon(P([(907,592),(1130,700),(1312,1162),(1280,1162)]),fill=RED); d.polygon(P([(907,592),(1130,702),(1103,622)]),fill=DRK); d.polygon(P([(1105,600),(1130,700),(1312,1162),(1500,1162),(1300,600)]),fill=BLK)
d.polygon(P([(1248,-4),(1308,-4),(1078,316)]),fill=BLK); d.polygon(P([(992,768),(1282,1162),(1222,1162)]),fill=DRK); d.rectangle(P([(174,-4),(206,369)]),fill=RED)
S=lambda s:int(s*K*2); text(d,(X(234),Y(272)),'Yeşim ',F('Quicksand-700',S(84)),BLK,'ls'); w=d.textlength('Yeşim ',font=F('Quicksand-700',S(84))); text(d,(X(234)+w,Y(272)),'SERTSOY',F('Quicksand-600',S(84)),BLK,'ls'); text(d,(X(234),Y(358)),'Uzman',F('Quicksand-700',S(58)),BLK,'ls')
for y,t,c in((743,'0 541 198 02 98',RED),(847,os.environ.get('KART_EPOSTA','ornek@ornek.com'),BLK),(951,'www.demiragsigorta.com',RED)):
    d.ellipse([X(144),Y(y)-S(37),X(144)+S(74),Y(y)+S(37)],fill=c); text(d,(X(238),Y(y)+S(2)),t,F('Quicksand-700',S(54)),BLK,'lm')
cx=X(181); cy=Y(743); d.rounded_rectangle([cx-S(13),cy-S(20),cx+S(13),cy+S(20)],S(5),outline=(255,255,255),width=S(5)); cy=Y(847); d.rectangle([cx-S(20),cy-S(14),cx+S(20),cy+S(14)],fill=(255,255,255)); d.line([cx-S(20),cy-S(14),cx,cy+S(3),cx+S(20),cy-S(14)],fill=BLK,width=S(4)); cy=Y(951)
d.ellipse([cx-S(20),cy-S(20),cx+S(20),cy+S(20)],outline=(255,255,255),width=S(4)); d.ellipse([cx-S(9),cy-S(20),cx+S(9),cy+S(20)],outline=(255,255,255),width=S(4)); d.line([cx-S(20),cy,cx+S(20),cy],fill=(255,255,255),width=S(4))
h=S(212); l=lw.resize((int(h*lw.width/lw.height),h),Image.LANCZOS); im.paste(l,(int(X(1163)),int(Y(591)-h/2)),l); im=im.resize((2550,1650),Image.LANCZOS); im.save(O+'card_front.png')
im.resize((1275,825)).save('/opt/ad/out/cardf.png'); Image.open(O+'card_back.png').resize((1275,825),Image.LANCZOS).save('/opt/ad/out/cardb.png')
