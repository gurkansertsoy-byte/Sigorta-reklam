import sys; sys.path.insert(0,'/opt/ad/comp')
from parts import *
from afet import strips   # realistic disaster strips
import roomart
INKT=(.10,.085,.085)
L=lambda *a,**k: Text(*a,**k)
def one(txt,size,col=WHT,font=None,tr=0): return (((txt,col),),size,font or BC7,tr)
def big(t0,t1,y,*lines,x=65,align='l',**k): return Text(t0,t1,x,y,[one(*l) if isinstance(l[0],str) else l for l in lines],align=align,**k)
sm=lambda f:(lambda t,T:f)
def rb(txt,size,tr=0): return (((txt,WHT),),size,BC7,tr,RED)   # white on a red label
# ---------- shared 3D shots
def head(t_on=.28,off=None,rate=1.,start=0,bright=1.):
    b=(lambda t,T: flick(t,t_on)) if off is None else (lambda t,T: flickoff(t,off))
    amb=(lambda t,T:.42+.50*easeio((t-t_on)/.5)) if off is None else (lambda t,T:.90-.62*easeio((t-off-.25)/.4))
    return cg('head',{'a':amb,'b':b},exp=.35,bl=.075,fl=.045,flthr=9.,start=start,rate=rate,lin=rainlin(.45,.012))
def tail(t_on=.55): return cg('tail',{'a':.95,'b':lambda t,T:.05+.40*easeio((t-t_on)/.05)},exp=.35,bl=.07,lin=rainlin(.55,.012),cam=lambda t,T:(1.10,0,96,0))
def rig(rate=1.): return cg('rig',exp=.75,bl=.06,rate=rate,lin=rainlin(.6,.015))
def hero(start=20,rate=1.): return cg('hero',exp=.45,bl=.09,fl=.018,flthr=7.,start=start,rate=rate,lin=rainlin(.55,.012))
def orbit(name='orbitL',start=0,rate=1.,dy=70,z=1.04): return cg(name,exp=.30,bl=.06,start=start,rate=rate,cam=lambda t,T:(z+.02*t/T,0,dy,0))
def tri(): return topshade(cg('tri',{'a':.85,'b':lambda t,T:(1. if (t%.625)<.32 else 0.)*min(1,(t%.625)/.04+.2)},exp=.05,bl=.05,lin=rainlin(.4,.01)),.72,300,1000)
def phone(n,dy=170,z=1.):
    # the phone sits lower than rendered: the strip above the plate is its own soft, darker reflection
    def lin(x,t,T):
        o=xform(x,z,0,dy,0); h=dy+200; m=np.clip((dy+20-YY[:h])/110,0,1)[:,:,None]; m=m*m*(3-2*m); o[:h]=o[:h]*(1-m)+gb(o[:h],24)*m; return o
    return cg(n,exp=.55,bl=.05,lin=lin,post=lambda o,t,T: shade(o,-60,dy+190,.62))
_pm={}
def pcam(t_sh=1.55,z=.80,dy=338):
    def lin(x,t,T):
        # shrink the plate, fill the outside with its own soft backdrop so no edge shows
        if 'm' not in _pm: m=np.zeros((H,W),'f4'); m[90:-90,90:-90]=1; _pm['m']=xform(gb(m,38),z,0,dy,0,bm=cv2.BORDER_CONSTANT)[:,:,None]
        bg=gb(cv2.resize(x[:, :],(W,H)),90); y=xform(x,z,0,dy,0,bm=cv2.BORDER_REPLICATE); return y*_pm['m']+bg*(1-_pm['m'])
    def post(o,t,T): d=t-t_sh; return shade(o*(1-.75*math.exp(-abs(d)/.022))+(.55*math.exp(-d/.07) if d>0 else 0),240,760,.38)
    return cg('phone_cam',exp=.15,bl=.03,lin=lin,post=post)
def form(): return topshade(cg('form',exp=.10,bl=.03),.86,300,1000)
def count(start=4,land=2.5):
    def post(o,t,T): d=t-land; return o*(1+.35*math.exp(-d/.16)) if d>0 else o
    return cg('count26',start=start,exp=.40,bl=.06,post=post,cam=lambda t,T:(1+(.05*math.exp(-(t-land)/.14)+.012*(t-land) if t>land else 0),0,118,0))
def room(t_off=1.35,fl=()): return cg('room',{'a':lambda t,T:flickoff(t,t_off),'b':lambda t,T:.95+2.35*easeio((t-t_off)/.8)+4.5*lightning(t,fl)},exp=.45,bl=.06,lin=roomart.dress)
def days(): return cg('days',exp=.40,bl=.06,cam=lambda t,T:(1+.045*t/T+(.05*math.exp(-(t-2.667)/.14) if t>2.667 else 0),0,118,0),tint=lambda t,T:(1.,1.-.25*easeio((t-2.667)/.3),1.-.25*easeio((t-2.667)/.3)))
def ted(n,start=0,rate=1.,cam=None,exp=.0): return cg(n,exp=exp,start=start,rate=rate,bl=.035,cam=cam)
def endteddy(d1=716,split=520):
    # the camera tilts up from the teddy: he slides to the bottom edge, the curtains stretch to fill
    def lin(x,t,T):
        u=easeio(min(1,t/1.0)); d=d1*u+12*max(0,t-1.)/4; Y=np.where(YY<split+d,YY*split/(split+d),YY-d).astype('f4'); o=cv2.remap(x,(XX-79*u).astype('f4'),Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
        if u>.01: m=np.clip((split+d-40-YY)/220,0,1)[:,:,None]*u; o=o*(1-m)+gb(o,26)*m
        return o
    def post(o,t,T): return shade(o,260,1330,.66*easeio(min(1,t/1.0)),(1.,.985,.965))
    return cg('tedwideL',exp=.0,start=108,rate=0.,bl=.035,cam=lambda t,T:(1.05,0,40,0),lin=lin,post=post)
def dom(n): return cg(n,exp=-.05 if n=='domtop' else -.25,bl=.05)
def cardb(): return cg('cardback2',exp=.35,bl=.04)
def cardf(): return cg('cardflip',exp=.45,bl=.05,start=-9,cam=lambda t,T:(1.+.010*t,0,0,0))
# ---------- shared photo shots
def villa_storm(fl=((.12,1.),(1.55,.8)),dark=1.): return houseshot('villa','villa_skyB',1784,lambda t,T:(648,1100-14*t,.87+.012*t),on=sm(0.) and (lambda t,T,g:0.),storm=1.,flash=lambda t:lightning(t,fl),rainamt=1.,groups=VG,exposure=.92*dark)
def villa_dusk(t_on=.05,dt=.22): return houseshot('villa','villa_skyA',1784,lambda t,T:(648,1100-14*t,.87+.014*t),on=lambda t,T,g:flick(t,t_on+dt*g),storm=lambda t,T:.35*(1-easeio((t-t_on)/.7)),groups=VG)
def villa_change(t_on=1.5,fl=((.10,1.),)): return houseshot('villa','villa_skyA',1784,lambda t,T:(648,1095-6*t,.865+.007*t),on=lambda t,T,g:flick(t,t_on+.4*g),storm=lambda t,T:1-easeio((t-t_on)/1.6),sky2='villa_skyB',skymix=lambda t,T:easeio((t-t_on-.1)/1.9),flash=lambda t:lightning(t,fl),rainamt=lambda t,T:1-easeio((t-t_on+.3)/1.3),groups=VG,drift=lambda t,T:6*t+210*easeio((t-t_on+.2)/2.4))
def band(fn,y,sg,a):
    g=1-a*np.exp(-.5*((np.arange(H,dtype="f4")-y)/sg)**2)[:,None,None]; return lambda t,T: fn(t,T)*g   # soft dark band behind one line of text
def office_close(): return band(topshade(houseshot('office','office_skyA',1744,lambda t,T:(560+14*t,1150-6*t,1.20+.020*t),on=sm(1.) and (lambda t,T,g:1.),storm=0.,groups=OG),.42,240,860),690,95,.40)
def villa_close(): return topshade(houseshot('villa','villa_skyA',1784,lambda t,T:(560+10*t,1190-6*t,1.16+.020*t),on=lambda t,T,g:1.,storm=0.,groups=VG,drift=lambda t,T:216+6*(t+5)),.34,240,860)
def office(t_on=.05,dt=.20,cam=None,storm0=.35): return houseshot('office','office_skyA',1744,cam or (lambda t,T:(640+8*t,1000+5*t,.87+.012*t)),on=lambda t,T,g:flick(t,t_on+dt*g),storm=lambda t,T:storm0*(1-easeio((t-t_on)/.8)),groups=OG)
crashs=lambda a=.42,**k: topshade(crash(**k),a,240,900)
def F1():
    e=23.75; sh=[(0,1.25,head()),(1.25,2.5,rig()),(2.5,5.,crash(),('flash',.20)),(5.,7.5,villa_storm(),('black',.10)),(7.5,10.,strips(.625)),(10.,12.5,villa_dusk(),('x',.35)),(12.5,15.,office()),(15.,17.5,ted('tedframe',10,1.35),('x',.30)),(17.5,20.,orbit('orbitL',10,1.2),('x',.25)),(20.,23.75,count()),(23.75,28.75,endshot(),('x',.30))]
    tx=[big(.30,2.44,400,('KAZALAR',200)),big(1.02,2.44,590,rb('HABERSİZ GELİR!',138),x=91),big(5.30,7.40,400,('YA EVİNİZ?',230)),
        Tag(10.25,12.4,65,432,'KONUT SİGORTASI'),big(10.35,12.4,475,('EVİNİZ GÜVENDE',165)),Tag(12.65,14.9,65,432,'İŞYERİ SİGORTASI'),big(12.75,14.9,475,('İŞYERİNİZ GÜVENDE',150)),
        big(16.05,17.42,300,('ÇOCUKLARINIZIN SAĞLIĞI',92,INKT),('BİZİM GÜVENCEMİZDE!',104,DRED),x=1015,align='r',shadow=0),Tag(17.7,19.9,65,432,'FULL KASKO SİGORTASI'),big(17.8,19.9,475,('ARACINIZ GÜVENDE',150)),
        big(22.52,23.68,400,('TEK ACENTE,',104),rb('TAM 26 ŞİRKET',128),x=W/2,align='c',anim='punch',stag=.12,gap=1.12)]+endcard(e,28.75,['Güvenle Yarınlara Birlikte…'])
    return Film('01-tanitim',28.75,sh,tx,logo=[(.3,2.45,False),(5.25,7.45,False),(10.1,15.0,False),(17.6,20.,False)])
def F2():
    e=12.5; sh=[(0,1.25,tail(.55)),(1.25,2.5,rig()),(2.5,5.,crashs(),('flash',.20)),(5.,7.5,hero(22),('black',.12)),(7.5,12.5,orbit(dy=138),('x',.25)),(e,17.5,endshot(),('x',.30))]
    it=['Çarpma – Çarpışma','Hırsızlık ve Anahtar Kaybı','Dolu, Sel, Fırtına, Deprem','Limitsiz İMM','Cam Kırılması ve Mini Onarım','7/24 Yol Yardım ve Çekici','15 Güne Kadar İkame Araç']
    tx=[big(.12,2.44,400,('BAZEN',200)),big(.86,2.44,590,rb('FREN YETMEZ.',156),x=91),big(3.12,4.94,400,('KAZA ANINDA DEĞİL,',118)),big(3.70,4.94,530,rb('ÖNCEDEN GÜVENCEDE OLUN!',92),x=91),Tag(5.20,7.42,65,432,'FULL KASKO SİGORTASI'),big(5.32,7.42,475,('ARACINIZI VE',124),('BÜTÇENİZİ KORUYUN.',124)),big(7.62,12.42,400,('FULL KASKO',150)),Items(8.05,12.42,65,596,it,size=54,row=59,dt=.5)]+endcard(e,17.5,['Kaza Anında Değil,','Önceden Güvencede Olun!'])
    return Film('02-kasko',17.5,sh,tx,logo=[(.3,2.45,False),(2.9,4.98,False),(5.1,12.5,False)])
def F3():
    e=14.25; sh=[(0,3.75,room(1.42,((2.25,.5),))),(3.75,6.75,strips(.75),('black',.10)),(6.75,11.25,villa_change(1.5)),(11.25,14.25,villa_close()),(e,19.,endshot(),('x',.35))]
    it=['Deprem','Yangın','Sel / Su Baskını','Dolu, Fırtına, Kar','Cam Kırılması','Elektronik Cihaz']
    tx=[big(.15,2.05,400,('BİR GECEDE',120),('HER ŞEY DEĞİŞEBİLİR.',128)),big(2.25,3.68,400,('EVİNİZ HAZIR MI?',164)),big(8.55,14.15,400,('KONUT SİGORTASI İLE',84),((('EVİNİZ ',WHT),('GÜVENDE',WHT)),168,BC7)),Ticker(9.75,65,718,it,dt=.75,size=84,align='l')]+endcard(e,19.,['Konut Sigortası ile','Eviniz Güvende'])
    return Film('03-konut',19.,sh,tx,logo=[(.3,3.7,False),(8.3,14.2,False)])
def F4():
    e=12.5; sh=[(0,2.5,dom('domtop')),(2.5,5.,dom('domfront')),(5.,8.75,office(.25,.35,storm0=1.),('x',.30)),(8.75,12.5,office_close()),(e,17.5,endshot(),('x',.30))]
    it=['Bina','Yangın ve Doğal Afetler','Hırsızlık ve Terör','Elektronik Cihazlar','Emtia ve Stok','3. Şahıs Mali Sorumluluk']
    tx=[big(.12,2.42,300,('TEK BİR',130),('AKSİLİK',130),x=1015,align='r'),big(.95,2.42,585,rb('HER ŞEYİ',92),rb('DEVİREBİLİR.',92),x=989,align='r',gap=1.22),big(2.75,4.9,400,('İŞİNİZ',130),('AYAKTA KALSIN.',150),x=W/2,align='c'),Tag(5.75,12.4,65,432,'İŞYERİ SİGORTASI'),big(5.85,12.4,475,('İŞYERİNİZ GÜVENDE',150)),Ticker(6.875,65,700,it,dt=.9375,size=84,align='l')]+endcard(e,17.5,['İşinizi güvence altına alın,','içiniz rahat çalışın!'],size=74)
    return Film('04-isyeri',17.5,sh,tx,logo=[(5.4,12.4,False)])
def F5():
    e=11.25; sh=[(0,3.,ted('tedclose',cam=lambda t,T:(1.,0,130,0))),(3.,6.75,ted('tedframe',0,1.15),('x',.35)),(6.75,11.25,ted('tedwideL',cam=lambda t,T:(1.05,0,40,0)),('x',.35)),(e,15.75,endteddy())]
    it=['Doktor Muayeneleri','Tahlil ve Tetkikler','Yatarak Tedavi','Acil Sağlık Hizmetleri','İlaç ve Tıbbi Malzemeler']
    tx=[big(.15,2.85,392,('ONLARIN TEK DERDİ',112,INKT),('OYUN OLSUN.',132,DRED),shadow=0),big(4.60,6.66,300,('ÇOCUKLARINIZIN SAĞLIĞI',92,INKT),('BİZİM GÜVENCEMİZDE!',104,DRED),x=1015,align='r',shadow=0),Tag(7.0,11.1,65,428,'KAPSAMDA NELER VAR?'),Ticker(7.5,65,565,it,dt=.75,size=92,align='l',col=INKT,ico=DRED,shadow=0)]+endlight(e,15.75,['Sağlıklı bir gelecek için','doğru adım şimdi.'],size=78)
    return Film('05-cocuk-sagligi',15.75,sh,tx,logo=[(.3,2.95,True),(6.9,11.2,True)],vig=.10)
def F6():
    e=10.; sh=[(0,3.75,count()),(3.75,7.5,cardb(),('x',.25)),(7.5,10.,cardf(),('x',.25)),(e,15.,endshot(),('x',.30))]
    tx=[big(.12,2.38,400,('KAÇ ŞİRKETTEN',120),('TEKLİF ALDINIZ?',120),x=W/2,align='c'),big(2.52,3.66,392,('TEK ACENTE,',116),rb('TAM 26 ŞİRKET',128),x=W/2,align='c',anim='punch',stag=.12,gap=1.12),big(3.98,5.55,400,('GENİŞ',130),('ŞİRKET SEÇENEĞİ',130)),big(5.72,7.38,400,('KARŞILAŞTIRMALI',130),('FİYAT',130)),big(8.42,9.9,400,('İHTİYACINIZA',130),('UYGUN TEKLİF',130))]+endcard(e,15.,['Tek Acente, Tam 26 Şirket'])
    return Film('06-26-sirket',15.,sh,tx,logo=[(.3,3.6,False),(3.95,9.95,False)])
B7=13/24.
def F7():
    a,b,e=7*B7,12*B7,18*B7; sh=[(0,a,days()),(a,b,head(off=.65),('x',.2)),(b,e,phone('phone_call',210,1.04),('x',.25)),(e,e+9*B7,endshot(),('x',.30))]
    tx=[big(.10,2.60,400,('POLİÇENİZ',130),('NE ZAMAN BİTİYOR?',130),x=W/2,align='c'),big(a+.35,b-.06,400,('SÜRE BİTERSE',130)),big(a+.95,b-.06,540,rb('GÜVENCE DE BİTER.',124),x=91),big(b+.25,e-.08,400,('SON GÜNE BIRAKMAYIN,',108)),big(b+.80,e-.08,508,rb('ŞİMDİ ARAYIN.',118),x=91)]+endcard(e,e+9*B7,['Yenilemeden Önce','26 Şirketi Karşılaştırın'],size=78)
    return Film('07-police-yenileme',e+9*B7,sh,tx,logo=[(.3,2.6,False),(a+.2,e-.05,False)])
def F8():
    ts=[2.5,6.25,9.375,12.5,15.625,18.75]; e=ts[-1]; sh=[(0,2.5,crashs(.5)),(2.5,ts[1],tri(),('whip',.22)),(ts[1],ts[2],phone('phone_112',215),('whip',.22)),(ts[2],ts[3],pcam(1.5625),('whip',.22)),(ts[3],ts[4],form(),('whip',.22)),(ts[4],e,phone('phone_call',215),('whip',.22)),(e,e+5.,endshot(),('x',.30))]
    tx=[big(.12,2.38,400,('KAZA YAPTINIZ.',150)),big(.82,2.38,545,rb('İLK NE YAPMALISINIZ?',112),x=91),Steps(2.6,e-.05,ts),
        Step(2.72,ts[1]-.12,1,['DÖRTLÜLERİ YAKIN,','REFLEKTÖRÜ KOYUN.'],'Önce kendi güvenliğiniz.',size=100),Step(ts[1]+.2,ts[2]-.12,2,['YARALI VARSA','HEMEN 112’Yİ ARAYIN.'],size=100),Step(ts[2]+.2,ts[3]-.12,3,['ARAÇLARI ÇEKMEDEN','FOTOĞRAF ÇEKİN.'],size=100),Step(ts[3]+.2,ts[4]-.12,4,['TUTANAĞI DOLDURUN,','İKİ TARAF DA İMZALASIN.'],size=100),Step(ts[4]+.2,e-.12,5,['SİGORTA ACENTENİZİ','ARAYIN.'],size=100)]+endcard(e,e+5.,['Kaydedin, Lazım Olur.'],cta='7/24 DESTEK')
    return Film('08-kaza-aninda',e+5.,sh,tx,logo=[(.3,2.4,False),(2.75,e-.05,False)])
ALL=dict(f1=F1,f2=F2,f3=F3,f4=F4,f5=F5,f6=F6,f7=F7,f8=F8)
if __name__=='__main__':
    m,n=sys.argv[1:3]; f=ALL[n]()
    if m=='sheet': 
        ts=[float(x) for x in sys.argv[4].split(',')] if len(sys.argv)>4 else list(np.linspace(.4,f.dur-.1,18)); sheet(f,ts,sys.argv[3],cols=6)
    if m=='frame': cv2.imwrite(sys.argv[3],f.frame(int(round(float(sys.argv[4])*FPS)),len(sys.argv)<6)[:,:,::-1],[1,94])
    if m=='render': run(f,sys.argv[3],audio=sys.argv[4] if len(sys.argv)>4 and sys.argv[4]!='-' else None,procs=int(sys.argv[5]) if len(sys.argv)>5 else 4,crf=int(sys.argv[6]) if len(sys.argv)>6 else 17)
