import os
import numpy as np,cv2,math,random
from PIL import Image,ImageDraw,ImageFont,ImageFilter
F=lambda n,s: ImageFont.truetype(f'/opt/ad/ttf/{n}.ttf',int(s)); O='/opt/ad/tex/'
# ---- business card front: fit each line to the width measured on the original card
exec(open('/opt/ad/textures.py').read().split("# business card front")[0].split("# digits atlas")[0])
lw=Image.open('/opt/ad/plates/logo_white.png')
K=2550/1874.; im=Image.new('RGB',(5100,3300),(255,255,255)); d=ImageDraw.Draw(im); X=lambda x:(x-38)*K*2; Y=lambda y:(y+0)*K*2*1650/(1158*K); S=lambda s:int(s*K*2)
P=lambda ps:[(X(a),Y(b)) for a,b in ps]; RED=(236,28,36); BLK=(6,4,6); DRK=(44,8,12)
d.polygon(P([(1330,-4),(1915,-4),(1915,1162),(1312,1162),(1105,600)]),fill=BLK); d.polygon(P([(1326,-4),(1566,-4),(1105,600),(1256,100)]),fill=DRK); d.polygon(P([(1256,100),(1105,602),(907,588)]),fill=RED); d.polygon(P([(1256,100),(1105,602),(1103,625),(907,592)]),fill=RED)
d.polygon(P([(907,592),(1103,620),(1130,700)]),fill=DRK); d.polygon(P([(907,592),(1130,700),(1312,1162),(1280,1162)]),fill=RED); d.polygon(P([(907,592),(1130,702),(1103,622)]),fill=DRK); d.polygon(P([(1105,600),(1130,700),(1312,1162),(1500,1162),(1300,600)]),fill=BLK)
d.polygon(P([(1248,-4),(1308,-4),(1078,316)]),fill=BLK); d.polygon(P([(992,768),(1282,1162),(1222,1162)]),fill=DRK); d.rectangle(P([(174,-4),(206,369)]),fill=RED)
def fit(parts,x,base,h,w): # parts [(text,font)], x left px, baseline y, size, target width
    sz=S(h); W=int(sum(d.textlength(t,font=F(f,sz)) for t,f in parts))+20; l=Image.new('L',(W,int(sz*1.7)),0); q=ImageDraw.Draw(l); cx=0
    for t,f in parts: ff=F(f,sz); q.text((cx,int(sz*1.2)),t,font=ff,fill=255,anchor='ls'); cx+=q.textlength(t,font=ff)
    l=l.crop((0,0,int(cx),l.height)).resize((int(w),l.height),Image.LANCZOS); im.paste(BLK,(int(x),int(base-sz*1.2)),l)
CWp=5100; fit([('Yeşim ','Quicksand-700'),('SERTSOY','Quicksand-600')],X(234),Y(272),84,CWp*.312); fit([('Uzman','Quicksand-700')],X(234),Y(358),58,CWp*.092)
for y,t,c,w in((743,'0 541 198 02 98',RED,.197),(847,os.environ.get('KART_EPOSTA','ornek@ornek.com'),BLK,.412),(951,'www.demiragsigorta.com',RED,.296)):
    d.ellipse([X(144),Y(y)-S(37),X(144)+S(74),Y(y)+S(37)],fill=c); fit([(t,'Quicksand-700')],X(238),Y(y)+S(19),54,CWp*w)
cx=X(181); cy=Y(743); d.rounded_rectangle([cx-S(13),cy-S(20),cx+S(13),cy+S(20)],S(5),outline=(255,255,255),width=S(5)); cy=Y(847); d.rectangle([cx-S(20),cy-S(14),cx+S(20),cy+S(14)],fill=(255,255,255)); d.line([cx-S(20),cy-S(14),cx,cy+S(3),cx+S(20),cy-S(14)],fill=BLK,width=S(4)); cy=Y(951)
d.ellipse([cx-S(20),cy-S(20),cx+S(20),cy+S(20)],outline=(255,255,255),width=S(4)); d.ellipse([cx-S(9),cy-S(20),cx+S(9),cy+S(20)],outline=(255,255,255),width=S(4)); d.line([cx-S(20),cy,cx+S(20),cy],fill=(255,255,255),width=S(4))
h=S(212); l=lw.resize((int(h*lw.width/lw.height),h),Image.LANCZOS); im.paste(l,(int(X(1163)),int(Y(591)-h/2)),l); im=im.resize((2550,1650),Image.LANCZOS); im.save(O+'card_front.png')
# ---- phone screens 1080x2340
def handset(sz,col,ang=0,bg=None):
    s4=sz*4; m=Image.new('L',(s4,s4),0); q=ImageDraw.Draw(m); c=s4/2; r=s4*.34; q.arc([c-r,c-r*1.05-s4*.02,c+r,c+r*.95-s4*.02],20,160,fill=255,width=int(s4*.13))
    for a in(20,160):
        x=c+r*.94*math.cos(math.radians(a)); y=c-s4*.02+r*.94*math.sin(math.radians(a)); t=Image.new('L',(s4,s4),0); ImageDraw.Draw(t).rounded_rectangle([c-s4*.105,c-s4*.13,c+s4*.105,c+s4*.09],s4*.05,fill=255); t=t.rotate(-(a-90)*.9,center=(c,c)); m.paste(255,(int(x-c),int(y-c)),t)
    m=m.rotate(ang,center=(c,c)).resize((sz,sz),Image.LANCZOS); o=Image.new('RGBA',(sz,sz),(*col,0)); o.putalpha(m); return o
def status(d,col=(255,255,255)):
    d.text((90,62),'21:47',font=F('Inter-600',44),fill=col,anchor='lm'); x=930; d.rounded_rectangle([x,46,x+62,78],9,outline=col,width=3); d.rounded_rectangle([x+6,52,x+48,72],4,fill=col); d.rectangle([x+65,56,x+69,68],fill=col)
    for i in range(4): d.rounded_rectangle([x-150+i*14,76-10-i*7,x-141+i*14,78],2,fill=col)
    for i,r in enumerate((10,20,30)): d.arc([x-60-r,72-r,x-60+r,72+r],225,315,fill=col,width=6)
def call(name,sub1,sub2,out,top=(70,10,14),bot=(10,8,10),logo=None):
    a=np.linspace(0,1,2340)[:,None,None]; g=(np.array(top)*(1-a)+np.array(bot)*a)*np.ones((1,1080,1)); im=Image.fromarray(g.astype('uint8')); d=ImageDraw.Draw(im); status(d)
    if logo: L=Image.open('/opt/ad/plates/logo_white.png'); L=L.resize((int(600),int(600*L.height/L.width)),Image.LANCZOS); im.paste(L,(240,330),L)
    d.text((540,650 if logo else 520),name,font=F('Inter-600',92 if logo else 240),fill=(255,255,255),anchor='mm'); d.text((540,765 if logo else 735),sub1,font=F('Inter-400',60),fill=(235,225,225),anchor='mm'); d.text((540,860 if logo else 840),sub2,font=F('Inter-400',50),fill=(200,180,180),anchor='mm')
    for i,(t,ic) in enumerate((('sessiz','mic'),('tuşlar','pad'),('hoparlör','spk'))):
        cx=540+(i-1)*300; cy=1540; d.ellipse([cx-100,cy-100,cx+100,cy+100],fill=(74,54,56)); d.text((cx,cy+150),t,font=F('Inter-400',40),fill=(235,225,225),anchor='mm')
        if ic=='pad': [d.ellipse([cx-44+k*36,cy-44+j*36,cx-28+k*36,cy-28+j*36],fill=(255,255,255)) for k in range(3) for j in range(3)]
        if ic=='mic': d.rounded_rectangle([cx-17,cy-52,cx+17,cy+12],17,fill=(255,255,255)); d.arc([cx-34,cy-34,cx+34,cy+30],0,180,fill=(255,255,255),width=8); d.line([cx,cy+30,cx,cy+50],fill=(255,255,255),width=8); d.line([cx-46,cy-46,cx+46,cy+48],fill=(255,255,255),width=8)
        if ic=='spk': d.polygon([(cx-46,cy-16),(cx-24,cy-16),(cx+2,cy-42),(cx+2,cy+42),(cx-24,cy+16),(cx-46,cy+16)],fill=(255,255,255)); [d.arc([cx-6-r,cy-r,cx-6+r,cy+r],-45,45,fill=(255,255,255),width=8) for r in(28,48)]
    d.ellipse([540-115,1960-115,540+115,1960+115],fill=(232,38,40)); h=handset(150,(255,255,255),180); im.paste(h,(540-75,1960-75),h); d.rounded_rectangle([370,2290,710,2302],6,fill=(255,255,255)); im.save(O+out)
call('Demirağ Sigorta','0541 198 02 98','aranıyor…','ph_call.png',logo=True); call('112','Acil Çağrı Merkezi','aranıyor…','ph_112.png',top=(26,28,34),bot=(8,8,10))
im=Image.new('RGB',(1080,2340),(0,0,0)); d=ImageDraw.Draw(im); c=Image.open('/opt/ad/plates/crash2.png').convert('RGB'); w,h=c.size; ar=1080/1500; cw=int(h*ar); x0=int(w*.5-cw/2); c=c.crop((x0,0,x0+cw,h)).resize((1080,1500),Image.LANCZOS); im.paste(c,(0,300)); status(d)
for x in(360,720): d.line([x,300,x,1800],fill=(210,210,210),width=2)
for y in(800,1300): d.line([0,y,1080,y],fill=(210,210,210),width=2)
for cx,cy,sx,sy in((330,840,1,1),(750,840,-1,1),(330,1260,1,-1),(750,1260,-1,-1)): d.line([cx,cy,cx+sx*70,cy],fill=(255,214,60),width=6); d.line([cx,cy,cx,cy+sy*70],fill=(255,214,60),width=6)
d.text((540,1880),'FOTOĞRAF',font=F('Inter-600',44),fill=(255,214,60),anchor='mm'); d.text((270,1880),'VİDEO',font=F('Inter-500',44),fill=(255,255,255),anchor='mm'); d.text((820,1880),'GECE',font=F('Inter-500',44),fill=(255,255,255),anchor='mm')
d.ellipse([540-105,2080-105,540+105,2080+105],outline=(255,255,255),width=12); d.ellipse([540-84,2080-84,540+84,2080+84],fill=(255,255,255)); t=c.resize((130,180)).crop((0,20,130,150)); im.paste(t,(130,2015)); d.ellipse([880,2015,1010,2145],fill=(50,50,52)); d.arc([912,2047,978,2113],30,330,fill=(255,255,255),width=8); im.save(O+'ph_cam.png')
# ---- accident report form (own simplified layout) A4 1654x2339 x1.5
W,H=2480,3508; im=Image.new('RGB',(W,H),(250,249,246)); d=ImageDraw.Draw(im); I=(28,30,38); lin=lambda *a,w=4: d.line(a,fill=I,width=w); T=lambda x,y,t,s=40,f='Barlow-500',a='la',c=I: d.text((x,y),t,font=F(f,s),fill=c,anchor=a)
T(W/2,150,'TRAFİK KAZASI TESPİT TUTANAĞI',104,'BarlowCondensed-700','mm'); T(W/2,240,'Maddi hasarlı kazalarda taraflarca doldurulur ve birlikte imzalanır',46,'Barlow-500','mm')
def cell(x0,y0,x1,y1,t,s=38): d.rectangle([x0,y0,x1,y1],outline=I,width=4); T(x0+18,y0+12,t,s)
L,Rr=140,W-140; cell(L,320,900,460,'1  Kaza tarihi'); cell(900,320,1420,460,'Saati'); cell(1420,320,Rr,460,'2  Kaza yeri (il / ilçe / cadde)'); cell(L,460,1240,600,'3  Tanık bilgileri'); cell(1240,460,Rr,600,'4  Yaralı var mı?         Yok           Var'); d.rectangle([1556,478,1584,506],outline=I,width=4); d.rectangle([1700,478,1728,506],outline=I,width=4)
for k,(x0,x1,n) in enumerate(((L,1240,'A'),(1240,Rr,'B'))):
    d.rectangle([x0,640,x1,730],fill=(200,24,30) if k==0 else (30,34,44)); T((x0+x1)/2,685,f'{n} ARACI',62,'BarlowCondensed-700','mm',(255,255,255))
    for j,t in enumerate(('Sürücü adı soyadı','T.C. kimlik no / telefon','Araç plakası','Marka / model','Sigorta şirketi','Poliçe no','Acente adı / telefon')): cell(x0,730+j*132,x1,862+j*132,t)
y=1700; cell(L,y,Rr,y+980,'5  Kaza krokisi (araçların çarpışma anındaki konumu)')
for yy in(y+330,y+690): d.line([L+60,yy,Rr-60,yy],fill=(60,62,70),width=6)
for xx in range(L+90,Rr-120,170): d.line([xx,y+510,xx+90,y+510],fill=(120,122,130),width=8)
def carbox(cx,cy,ang,n,col):
    t=Image.new('RGBA',(520,520),(0,0,0,0)); q=ImageDraw.Draw(t); q.rounded_rectangle([70,160,450,360],54,outline=(*col,255),width=9); q.rounded_rectangle([150,185,350,335],30,outline=(*col,255),width=6); q.text((250,260),n,font=F('BarlowCondensed-700',110),fill=(*col,255),anchor='mm'); t=t.rotate(ang,Image.BICUBIC); im.paste(t,(int(cx-260),int(cy-260)),t)
carbox(980,y+600,8,'A',(24,60,160)); carbox(1390,y+520,-24,'B',(24,60,160))
def arrow(x0,y0,x1,y1): d.line([x0,y0,x1,y1],fill=(24,60,160),width=9); a=math.atan2(y1-y0,x1-x0); [d.line([x1,y1,x1-60*math.cos(a+s),y1-60*math.sin(a+s)],fill=(24,60,160),width=9) for s in(.5,-.5)]
arrow(420,y+612,730,y+602); arrow(2010,y+290,1640,y+420)
cell(L,2720,1240,3060,'6  A sürücüsünün beyanı'); cell(1240,2720,Rr,3060,'7  B sürücüsünün beyanı'); cell(L,3090,1240,3380,'8  İmza (A sürücüsü)'); cell(1240,3090,Rr,3380,'9  İmza (B sürücüsü)')
def sign(x,y,sd,w=560):
    r=np.random.default_rng(sd); n=11; px=np.linspace(0,w,n)+r.normal(0,24,n); py=r.normal(0,62,n)*np.linspace(1.3,.5,n); t=np.linspace(0,n-1,900); from_=np.arange(n); 
    from scipy.interpolate import CubicSpline
    a=CubicSpline(from_,px)(t); b=CubicSpline(from_,py)(t); wd=7+3*np.sin(t*2.1+sd)
    for i in range(899): d.line([x+a[i],y+b[i],x+a[i+1],y+b[i+1]],fill=(18,42,150),width=int(wd[i]))
    d.line([x-20,y+96,x+w*.92,y+70],fill=(18,42,150),width=6)
sign(430,3250,3); sign(1540,3250,11); im=im.filter(ImageFilter.GaussianBlur(.8)); im.save(O+'form.png')
sh=Image.new('RGB',(1900,760),(120,120,120)); 
for i,n in enumerate(('ph_call','ph_112','ph_cam')): sh.paste(Image.open(O+n+'.png').resize((340,737)),(10+i*350,10))
sh.paste(im.resize((520,737)),(1070,10)); sh.save('/opt/ad/out/tex2.png'); Image.open(O+'card_front.png').resize((1000,647)).save('/opt/ad/out/cardf.png')
