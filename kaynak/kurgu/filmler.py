import sys; sys.path.insert(0,'/opt/ad/comp')
from foto import *
import zilsahne as Z
INKT=(.10,.085,.085); N27=27
def one(txt,size,col=WHT,font=None,tr=0): return (((txt,col),),size,font or BC7,tr)
def big(t0,t1,y,*lines,x=65,align='l',**k): return Text(t0,t1,x,y,[one(*l) if isinstance(l[0],str) else l for l in lines],align=align,**k)
def rb(txt,size,tr=0): return (((txt,WHT),),size,BC7,tr,RED)   # white on a red label
def small(t0,t1,y,txt,size=44,x=65,align='l',col=SOFT,**k): return Text(t0,t1,x,y,[(((txt,col),),size,B6)],align=align,anim='fade',shadow=.8,**k)
TOP=lambda a=.50,y1=900: fx_shade(a,240,y1)
SKY=lambda col,a=.70,y1=920: fx_shade(a,240,y1,col)      # a bright sky darkens towards its own colour, not towards grey
# ---------- 1 tanitim
APT=dict(k=(1.03,1.09),par=(10,0),dol=.05,hand=.8)
def apt_off(t0=.95,fl=((.10,1.),(1.62,.85))):   # storm, then the power fails
    return ph('f1_apartman',**APT,mix=lambda t,T:(lambda v:(('f1_apartman',v),('f1_apt_off',1-v)))(flickoff(t,t0)),fx=(fx_flash(fl,.55),fx_rain(1.,1500,60,.35),TOP(.52)))
def apt_on(t0=.12): return ph('f1_apartman',**dict(APT,k=(1.09,1.03)),mix=lambda t,T:(lambda v:(('f1_apt_ok',v),('f1_apt_off',(1-v)*.8)))(flick(t,t0)),fx=(TOP(.42),))
def crash(n,k=(1.10,1.20),dx=(0,0),dy=(0,0),par=(14,0),fx=(),imp=1.):
    base=ph(n,k=k,dx=dx,dy=dy,par=par,dol=.10,hand=1.2,fx=fx)
    def fn(t,T):
        q=math.exp(-t/.20)*imp; sx,sy,r=shake(t,40*q,4,3.); o=base(t,T)
        if q>.03: o=xform(o,1+.05*math.exp(-t/.11)*imp,sx,sy,r*6*q)
        if q>.14: k_=.006*q; o=np.dstack([xform(o[:,:,0],1+k_),o[:,:,1],xform(o[:,:,2],1-k_)])
        return np.ascontiguousarray(o.astype('f4'))
    return fn
def F1():
    e=23.75; st=strips((('DEPREM','f1_deprem',s_quake,(.5,.5),15),('YANGIN','f1_yangin',s_fire(),(.5,.60)),('SU BASKINI','f1_su2',s_water,(.5,.74)),('HASTALIK','f1_hasta',s_breath,(.45,.5))),.625)
    sh=[(0,2.5,live('f1_far',k=(1.0,1.20),par=(8,0),dol=.22,fx=(fx_rain(1.,1300,70,.4),TOP(.45)))),(2.5,5.,crash('f1_kaza3',k=(1.0,1.09),fx=(fx_smoke('f1k',lambda: ell(625,985,150,230,60),.34,lit=lambda t,T:(.60,.72,.86)),fx_rain(.8,1250,60,.35),fx_gain(1.10),TOP(.46,700))),('flash',.20)),(5.,7.5,apt_off(),('black',.10)),(7.5,10.,st),(10.,12.5,apt_on(),('x',.30)),
        (12.5,15.,live('f1_berber',k=(1.02,1.09),par=(14,0),fx=(TOP(.42),))),(15.,17.5,live('f1_aile',k=(1.10,1.02),par=(12,0),dol=.16,fx=(SKY((.22,.33,.47),.70),)),('x',.25)),(17.5,20.,live('f1_araba',k=(1.02,1.10),dx=(-8,-76),par=(18,0),fx=(TOP(.42),)),('x',.25)),(20.,e,Z.wide(),('x',.25)),(e,28.75,endshot(),('x',.30))]
    tx=[AI(.0,20.),big(.30,2.44,400,('KAZALAR',200)),big(1.02,2.44,590,rb('HABERSİZ GELİR!',138),x=91),big(5.95,7.40,400,('YA EVİNİZ?',230)),
        Tag(10.25,12.4,65,432,'KONUT SİGORTASI'),big(10.35,12.4,475,('EVİNİZ GÜVENDE',165)),Tag(12.65,14.9,65,432,'İŞYERİ SİGORTASI'),big(12.75,14.9,475,('İŞYERİNİZ GÜVENDE',150)),
        Tag(15.2,17.4,65,432,'SAĞLIK SİGORTASI'),big(15.3,17.4,475,('AİLENİZ GÜVENDE',160)),Tag(17.7,19.9,65,432,'FULL KASKO SİGORTASI'),big(17.8,19.9,475,('ARACINIZ',148),('GÜVENDE',148)),
        big(22.0,23.68,400,('TEK ACENTE,',104),rb('TAM 27 ŞİRKET',128),x=W/2,align='c',anim='punch',stag=.12,gap=1.12)]+endcard(e,28.75,['Güvenle Yarınlara Birlikte…'])
    return Film('01-tanitim',28.75,sh,tx,logo=[(.3,7.45,False),(10.1,20.,False)])
# ---------- 2 kasko
IT2=['Çarpma – Çarpışma','Hırsızlık ve Anahtar Kaybı','Dolu, Sel, Fırtına, Deprem','Limitsiz İMM','Cam Kırılması ve Mini Onarım','7/24 Yol Yardım ve Çekici','15 Güne Kadar İkame Araç']
def F2():
    e=12.5; sh=[(0,2.5,live('f2_cam',k=(1.02,1.24),par=(6,0),dol=.30,hand=2.2,fx=(fx_rain(.45),TOP(.45)))),(2.5,5.,crash('f2_kaza2',dx=(14,-14),fx=(fx_smoke('f2k',lambda: ell(840,770,250,190,70),.40,lit=lambda t,T:(1.,.70,.50)),TOP(.40))),('flash',.20)),(5.,7.5,live('f2_cekici',k=(1.02,1.08),dx=(16,-16),fx=(SKY((.12,.19,.28),.66,860),)),('black',.12)),(7.5,e,ph('f2_park',k=(1.0,1.07),dx=(-24,24),par=(22,0),fx=(fx_shade(.58,560,1240),)),('x',.25)),(e,17.5,endshot(),('x',.30))]
    tx=[AI(0,e),big(.12,2.44,400,('BAZEN',200)),big(.86,2.44,590,rb('FREN YETMEZ.',156),x=91),big(3.12,4.94,400,('KAZA ANINDA DEĞİL,',118)),big(3.70,4.94,530,rb('ÖNCEDEN GÜVENCEDE OLUN!',88),x=91),Tag(5.20,7.42,65,432,'FULL KASKO SİGORTASI'),big(5.32,7.42,475,('ARACINIZI VE',124),('BÜTÇENİZİ KORUYUN.',124)),big(7.62,12.42,400,('FULL KASKO',150)),Items(8.05,12.42,65,596,IT2,size=54,row=59,dt=.5)]+endcard(e,17.5,['Kaza Anında Değil,','Önceden Güvencede Olun!'])
    return Film('02-kasko',17.5,sh,tx,logo=[(.3,2.45,False),(2.7,12.5,False)])
# ---------- 3 konut
SAL=dict(k=(1.0,1.07),par=(12,0),dol=.10,hand=.7)
def salon(t0=1.42,fl=((2.42,.6),)): return ph('f3_salon',**SAL,mix=lambda t,T:(lambda v:(('f3_salon',v),('f3_salon_off',1-v)))(flickoff(t,t0)),fx=(fx_flash(fl,.35),TOP(.35)))
def ev(t0=1.5): return ph('f3_ev',k=(1.0,1.07),par=(12,0),dol=.10,hand=.7,mix=lambda t,T:(lambda v,s:(('f3_ev',v*s),('f3_ev_off',1-v*s)))(flick(t,t0),.55+.45*easeio((t-t0)/1.4)),fx=(fx_flash(((.10,1.),),.5),fx_rain(lambda t,T:1-easeio((t-t0+.3)/1.3),1500,50,.3),TOP(.44)))
IT3=['Deprem','Yangın','Sel / Su Baskını','Dolu, Fırtına, Kar','Cam Kırılması','Elektronik Cihaz']
def F3():
    e=14.25; st=strips((('DEPREM','f3_deprem',s_quake,(.5,.5),15),('SEL','f3_sel',s_water,(.5,.6)),('YANGIN','f3_yangin',s_fire(),(.38,.76)),('FIRTINA','f3_firtina',s_storm(),(.5,.5),7)),.75)
    sh=[(0,3.75,salon()),(3.75,6.75,st,('black',.10)),(6.75,11.25,ev()),(11.25,e,live('f3_aile',k=(1.02,1.09),par=(14,0),fx=(TOP(.50,960),)),('x',.30)),(e,19.,endshot(),('x',.35))]
    tx=[AI(0,e),big(.15,2.05,400,('BİR GECEDE',120),('HER ŞEY DEĞİŞEBİLİR.',128)),big(2.25,3.68,400,('EVİNİZ HAZIR MI?',164)),big(8.55,14.15,400,('KONUT SİGORTASI İLE',84),((('EVİNİZ ',WHT),('GÜVENDE',WHT)),168,BC7)),Ticker(9.75,65,718,IT3,dt=.75,size=84,align='l')]+endcard(e,19.,['Konut Sigortası ile','Eviniz Güvende'])
    return Film('03-konut',19.,sh,tx,logo=[(.3,3.7,False),(8.3,14.2,False)])
# ---------- 4 isyeri
IT4=['Bina','Yangın ve Doğal Afetler','Hırsızlık ve Terör','Elektronik Cihazlar','Emtia ve Stok','3. Şahıs Mali Sorumluluk']
SPK=((.42,.5),(.62,.35),(1.18,1.),(1.38,.6),(1.95,.9),(2.15,.5))
def F4():
    e=12.5
    def sparks(o,t,T,v):
        L=min(1.2,lightning(t*1.,[(a,b) for a,b in SPK])); return o*(1+.35*L)+np.exp(-(((XX-W*.5)**2+(YY-H*.66)**2)/(2*330**2)))[:,:,None]*L*.20*np.array((1.,.55,.20),'f4')
    sh=[(0,2.5,ph('f4_kivilcim',k=(1.0,1.12),par=(8,0),dol=.16,fx=(sparks,fx_embers((1100,1500),.55,40,300),TOP(.40)))),(2.5,5.,ph('f4_duman',k=(1.02,1.08),par=(8,0),disp=d_flame('f4a',lambda: ell(955,1310,62,66,18),11.,46,300),fx=(fx_glow('f4g',lambda: ell(CW*.50,CH*.625,430,230,80),(1.,.42,.10),lambda t,T: .55+.25*math.sin(t*19)+.20*math.sin(t*31+1),.13),fx_smoke('f4d',lambda: ell(CW*.5,CH*.62,330,360,70),.42,lit=lambda t,T:(.95,.62,.38)),TOP(.40))),('x',.20)),(5.,8.75,live('f4_kepenk',k=(1.08,1.0),par=(12,0),fx=(fx_sun(150,980,amt=.16),SKY((.17,.12,.08),.60,980))),('x',.25)),(8.75,e,live('f4_dukkan',k=(1.02,1.08),par=(14,0),fx=(TOP(.52,960),)),('x',.25)),(e,17.5,endshot(),('x',.30))]
    tx=[AI(0,e),big(.12,2.42,400,('TEK BİR KIVILCIM',146)),big(.95,2.42,540,rb('HER ŞEYİ DEĞİŞTİREBİLİR.',96),x=91),big(2.75,4.9,400,('İŞİNİZ',150),('AYAKTA KALSIN.',150)),Tag(5.30,12.4,65,432,'İŞYERİ SİGORTASI'),big(5.42,12.4,475,('İŞYERİNİZ GÜVENDE',150)),Ticker(6.875,65,700,IT4,dt=.9375,size=84,align='l')]+endcard(e,17.5,['İşinizi güvence altına alın,','içiniz rahat çalışın!'],size=74)
    return Film('04-isyeri',17.5,sh,tx,logo=[(.3,12.4,False)])
# ---------- 5 saglik
IT5=['Doktor Muayeneleri','Tahlil ve Tetkikler','Yatarak Tedavi','Acil Sağlık Hizmetleri','İlaç ve Tıbbi Malzemeler']
def F5():
    e=13.5; ts=(0,2.25,3.75,5.25,6.75,8.25,9.75); s=lambda n,a=.44,**k: live(n,**dict(dict(k=(1.02,1.08),par=(14,0),fx=(TOP(a),)),**k))
    sh=[(0,2.25,s('f5_muayene',fx=(SKY((.15,.24,.18),.60),))),(ts[1],ts[2],s('f5_erkek',k=(1.0,1.07),fx=(SKY((.20,.26,.29),.66),)),('whip',.20)),(ts[2],ts[3],s('f5_kadin',k=(1.175,1.155),dy=(-90,-90),fx=(SKY((.20,.34,.50),.74),)),('whip',.20,-1)),(ts[3],ts[4],s('f5_cift',fx=(SKY((.25,.31,.37),.68),)),('whip',.20)),(ts[4],ts[5],s('f5_uc',k=(1.07,1.01),fx=(SKY((.21,.17,.14),.76,990),)),('whip',.20,-1)),(ts[5],ts[6],s('f5_dort'),('whip',.20)),(ts[6],e,s('f5_kontrol',k=(1.0,1.08),fx=(SKY((.24,.20,.18),.66,960),)),('x',.30)),(e,18.,endphoto('f5_dort'),('x',.35))]
    tx=[AI(0,e),big(.12,2.16,400,('SAĞLIK SİGORTASI',140)),big(.72,2.16,540,rb('SADECE ÇOCUKLAR İÇİN DEĞİL.',84),x=91),big(2.42,5.17,400,('KENDİNİZ İÇİN',168)),big(5.42,6.67,400,('EŞİNİZ İÇİN',190)),big(6.92,8.17,400,('3 KİŞİLİK',150),('AİLENİZ İÇİN',150)),big(8.42,9.67,400,('4 KİŞİLİK',150),('AİLENİZ İÇİN',150)),Tag(9.95,13.4,65,432,'KAPSAMDA NELER OLABİLİR?'),Ticker(9.75+.375*0+.0,65,580,IT5,dt=.75,size=92,align='l'),small(10.6,13.4,652,'Aile indirimini sorun.',52,col=WHT)]+endlight(e,18.,['Herkesin sağlığı','güvencede olsun.'],size=84)
    return Film('05-saglik',18.,sh,tx,logo=[(.3,e-.05,False)],vig=.22)
_ep={}
def endphoto(n,tint=(1.,.985,.965),w=.74):
    """bright, strongly blurred last picture behind the daylight end card"""
    def fn(t,T):
        USED.add(n)
        if n not in _ep: a=np.clip(sset(n),0,1); a=cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA); _ep[n]=np.clip(gb(a,46)*(1-w)*1.15+np.array(tint,'f4')*w,0,1)
        return xform(_ep[n],1.06+.012*t,6*math.sin(t*.5),0).astype('f4')
    return fn
# ---------- 6 27 sirket
B6_=5/12
def F6():
    t0=6*B6_; t1=t0+27*B6_; e=t1+6*B6_; D=e+5.
    sh=[(0,t0,live('f6_kapi',k=(1.0,1.14),par=(12,0),dol=.14,fx=(TOP(.45),))),(t0,t1,Z.glide(27*B6_,B6_),('x',.20)),(t1,e,Z.reveal(),('flash',.16)),(e,D,endshot(),('x',.30))]
    tx=[AI(0,t0),big(.12,t0-.08,400,('TEKLİF İÇİN',150)),big(.80,t0-.08,548,rb('27 ZİLE BASMAYIN.',128),x=91),Z.Names(t0,t1,B6_),big(t1+.02,e-.06,400,('TEK ACENTE,',116),rb('TAM 27 ŞİRKET',136),x=W/2,align='c',anim='punch',stag=.12,gap=1.12)]+endcard(e,D,['Tek Acente, Tam 27 Şirket'])
    return Film('06-27-sirket',D,sh,tx,logo=[(.3,t0,False)])
# ---------- 7 yenileme
B7=13/24.
def days():
    def cam(t,T): return (1+.035*t/T+(.04*math.exp(-(t-2.90)/.14) if t>2.90 else 0),0,0,0)
    return cg('takvim',exp=.0,bl=.03,cam=cam)
def F7():
    a,b,e=7*B7,12*B7,18*B7; sh=[(0,a,days()),(a,b,live('f7_araba',k=(1.225,1.25),dy=(80,80),par=(10,0),dol=.14,fx=(TOP(.42),)),('x',.2)),(b,e,live('f7_telefon',k=(1.02,1.08),par=(14,0),fx=(TOP(.45),)),('x',.25)),(e,e+9*B7,endshot(),('x',.30))]
    tx=[AI(a,e),big(.10,a-.10,400,('POLİÇENİZ',130),('NE ZAMAN BİTİYOR?',130)),big(a+.25,b-.06,676,('SÜRE BİTERSE',138)),big(a+.85,b-.06,808,rb('GÜVENCE DE BİTER.',116),x=91),big(b+.25,e-.08,400,('SON GÜNE BIRAKMAYIN,',108)),big(b+.80,e-.08,508,rb('ŞİMDİ ARAYIN.',128),x=91)]+endcard(e,e+9*B7,['Yenilemeden Önce','27 Şirketi Karşılaştırın'],size=78)
    return Film('07-police-yenileme',e+9*B7,sh,tx,logo=[(.3,e-.05,False)])
# ---------- 8 kaza aninda
def F8():
    ts=[2.5,6.25,9.375,12.5,15.625,18.75]; e=ts[-1]; s=lambda n,a=.55,**k: live(n,**dict(dict(k=(1.02,1.09),par=(14,0),fx=(TOP(a,960),)),**k)); sh_t=1.5625
    def shot3(t,T):
        o=s('f8_foto',k=(1.0,1.08))(t,T); d=t-sh_t; return o*(1-.75*math.exp(-abs(d)/.022))+(.55*math.exp(-d/.07) if d>0 else 0)
    sh=[(0,2.5,crash('f8_kaza',k=(1.0,1.08),fx=(TOP(.42),),imp=.7),('flash',.16)),(2.5,ts[1],s('f8_ucgen'),('whip',.22)),(ts[1],ts[2],s('f8_ara112',k=(1.04,1.08),dx=(-20,-72),fx=(SKY((.17,.19,.21),.80,700),TOP(.40,900))),('whip',.22)),(ts[2],ts[3],shot3,('whip',.22)),(ts[3],ts[4],s('f8_tutanak2',k=(1.0,1.07)),('whip',.22)),(ts[4],e,s('f8_acente'),('whip',.22)),(e,e+5.,endshot(),('x',.30))]
    tx=[AI(0,e),big(.12,2.38,400,('KAZA YAPTINIZ.',150)),big(.82,2.38,545,rb('İLK NE YAPMALISINIZ?',112),x=91),Steps(2.6,e-.05,ts,y=256),
        Step(2.72,ts[1]-.12,1,['DÖRTLÜLERİ YAKIN,','REFLEKTÖRÜ KOYUN.'],'Önce kendi güvenliğiniz.',size=100),Step(ts[1]+.2,ts[2]-.12,2,['YARALI VARSA','HEMEN 112’Yİ ARAYIN.'],size=100),Step(ts[2]+.2,ts[3]-.12,3,['ARAÇLARI ÇEKMEDEN','FOTOĞRAF ÇEKİN.'],size=100),Step(ts[3]+.2,ts[4]-.12,4,['TUTANAĞI DOLDURUN,','İKİ TARAF DA İMZALASIN.'],size=100),Step(ts[4]+.2,e-.12,5,['SİGORTA ACENTENİZİ','ARAYIN.'],size=100)]+endcard(e,e+5.,['Kaydedin, Lazım Olur.'],cta='7/24 DESTEK')
    return Film('08-kaza-aninda',e+5.,sh,tx,logo=[(.3,2.4,False),(2.75,e-.05,False)])
# ---------- 9 dask
def F9():
    e=12.5
    def quake(t,T,v): q=.4+.6*math.exp(-t/1.2); sx,sy,_=shake(t*2.2,9*q,3,3.); return sx,sy
    sh=[(0,2.5,ph('f9_avize_bos',k=(1.04,1.12),par=(8,0),fx=(fx_avize(quake),fx_band(1070,170,.45),fx_gain(1.10)),disp=quake)),(2.5,5.,ph('f9_bina',k=(1.0,1.07),par=(12,0),fx=(TOP(.42),)),('black',.14)),(5.,8.75,ph('f9_dagilmis',k=(1.0,1.09),par=(14,0),fx=(fx_dust(.20),TOP(.60,1080))),('x',.25)),(8.75,e,live('f9_duzen',k=(1.02,1.09),par=(14,0),fx=(TOP(.52,980),)),('x',.30)),(e,17.5,endshot(),('x',.30))]
    tx=[AI(0,e),big(.12,2.42,895,('DEPREM',210)),big(.80,2.42,1090,rb('HABER VERMEZ.',146),x=91),Tag(2.70,4.92,65,432,'ZORUNLU DEPREM SİGORTASI'),big(2.80,4.92,475,('DASK',150),('BİNANIZI KORUR.',150)),big(5.25,8.66,400,('PEKİ YA',130)),big(5.75,8.66,524,rb('EŞYALARINIZ?',150),x=91),small(6.75,8.66,696,'DASK, evin içindeki eşyayı kapsamaz.',52,col=WHT),big(8.95,12.42,400,('EŞYALARINIZ İÇİN',120)),big(9.45,12.42,514,('DEPREM TEMİNATLI',120),('KONUT SİGORTASI.',120))]+endcard(e,17.5,['Binanız da eşyanız da','güvencede olsun.'],size=80)
    return Film('09-dask',17.5,sh,tx,logo=[(.3,e-.05,False)])
SWP=(564,312)       # hook of the lamp in the plate
def LAMP():
    """outline of lamp and rod: where the room with the lamp differs from the empty room"""
    a,b=(np.clip(sset(n),0,1).astype('f4') for n in('f9_avize','f9_avize_bos')); g=poly([(470,205),(660,205),(660,312),(590,330),(600,545),(812,600),(812,830),(660,930),(420,915),(296,800),(296,620),(520,545),(538,330),(470,312)],3); m=(np.clip((gb(np.abs(a-b).max(2),1.5)-.05)*14,0,1)*g>.5).astype('u1'); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9),'u1')); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((7,7),'u1')); return gb(cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9))).astype('f4'),2.5)
def fx_avize(quake,ang=4.6,hz=.62,ph0=.4,decay=.16):
    """the lamp is its own layer: it swings around its hook in front of the empty room, the lines of the room stay straight"""
    def f(o,t,T,v):
        sx,sy=quake(t,T,v); a=math.radians(ang)*math.sin(2*math.pi*hz*t+ph0)*math.exp(-decay*t); c,q=math.cos(a),math.sin(a); X=v.X+sx-SWP[0]; Y=v.Y+sy-SWP[1]; dX=(c*X+q*Y+SWP[0]-v.X).astype('f4'); dY=(c*Y-q*X+SWP[1]-v.Y).astype('f4'); m=np.clip(v.get(mask('lamp',LAMP),dX,dY),0,1)[:,:,None]; return o*(1-m)+np.clip(v.get(sset('f9_avize'),dX,dY),0,1)*m
    return f
# ---------- 10 dogum
def F10():
    e=11.25; sh=[(0,3.,live('f10_ip',k=(1.0,1.07),par=(10,0),fx=(SKY((.20,.36,.55),.72,900),),disp=d_wave('f10',lambda: box(0,CH*.36,CW,CH*.80,120),6.))),(3.,6.,live('f10_cift',k=(1.02,1.08),par=(12,0),fx=(SKY((.15,.26,.22),.66,960),)),('x',.35)),(6.,9.,live('f10_hamile',k=(1.0,1.05),dy=(-58,-58),par=(12,0),fx=(TOP(.40),)),('x',.35)),(9.,e,live('f10_el',k=(1.02,1.10),par=(6,0),fx=(TOP(.42),)),('x',.35)),(e,16.,endphoto('f10_el'),('x',.40))]
    tx=[AI(0,e),big(.15,2.90,400,('DOĞUM TEMİNATI',146),('NE ZAMAN ALINIR?',138)),Tag(3.25,5.90,65,432,'GEBELİK VE DOĞUM'),big(3.35,5.90,475,('HAMİLELİKTEN ÖNCE',124)),big(3.95,5.90,592,rb('KONUŞALIM.',136),x=91),big(6.25,8.90,400,('BEKLEME SÜRESİ',128),('ÜRÜNE GÖRE DEĞİŞİR.',108)),big(9.25,e-.08,400,('DOĞRU ZAMANI',138),('BİRLİKTE BULALIM.',124))]+endlight(e,16.,['Yeni hayata','hazırlıklı başlayın.'],size=84,legal='Doğum teminatı her üründe yoktur; şartlar poliçeye göre değişir.')
    return Film('10-dogum',16.,sh,tx,logo=[(.3,e-.05,False)],vig=.20)
# ---------- 11 tup bebek
def F11():
    e=11.25; sh=[(0,3.,live('f11_vapur',k=(1.0,1.07),dx=(-16,16),par=(16,0),fx=(SKY((.36,.30,.33),.68),))),(3.,7.5,live('f11_masa',k=(1.0,1.09),par=(12,0),fx=(TOP(.56,1040),)),('x',.35)),(7.5,e,live('f11_sahil',k=(1.10,1.16),dx=(-40,-40),par=(10,0),fx=(SKY((.40,.30,.24),.72,980),)),('x',.35)),(e,16.,endphoto('f11_sahil'),('x',.40))]
    tx=[AI(0,e),big(.15,2.90,400,('TÜP BEBEK TEDAVİSİNİ',118),('SİGORTA KARŞILAR MI?',118)),Tag(3.25,7.40,65,432,'TÜP BEBEK TEMİNATI'),big(3.35,7.40,475,('BAZI SAĞLIK',130),('SİGORTALARINA',130),('EKLENEBİLİR.',130),stag=.35),big(7.75,e-.08,400,('ŞARTLARI VE',128),('BEKLEME SÜRESİNİ',128)),big(8.65,e-.08,660,rb('SİZİN İÇİN SORALIM.',116),x=91)]+endlight(e,16.,['Sorularınızı','birlikte yanıtlayalım.'],size=84,legal='Her üründe yoktur; ek prim, bekleme süresi ve kurum şartı olabilir.')
    return Film('11-tup-bebek',16.,sh,tx,logo=[(.3,e-.05,False)],vig=.20)
# ---------- 12 hayat
IT12=['Vefat teminatı','İsteğe bağlı: Maluliyet','İsteğe bağlı: Tehlikeli hastalıklar']
def F12():
    e=12.; sh=[(0,3.,live('f12_bisiklet',k=(1.0,1.09),dx=(-14,14),par=(16,0),fx=(fx_sun(700,470,amt=.14),SKY((.20,.27,.40),.72,900)))),(3.,6.,live('f12_cizgi',k=(1.02,1.08),par=(12,0),fx=(SKY((.26,.25,.20),.66,900),)),('x',.35)),(6.,e,live('f12_sofra',k=(1.0,1.10),par=(14,0),fx=(TOP(.52,980),)),('x',.35)),(e,16.5,endphoto('f12_bisiklet',(1.,.975,.94)),('x',.40))]
    tx=[AI(0,e),big(.15,2.90,400,('BUGÜN ONU',150),('SİZ TUTUYORSUNUZ.',130)),big(3.25,5.90,400,('YARIN DA DESTEĞİNİZ',118),('YANINDA OLSUN.',138)),Tag(6.25,11.9,65,432,'HAYAT SİGORTASI'),big(6.35,11.9,475,('SEVDİKLERİNİZE',130),('GÜVENCE BIRAKIN.',130)),Ticker(7.5,65,826,IT12,dt=1.125,size=68,align='l'),big(10.875,11.9,758,rb('KİMİN ALACAĞINI SİZ BELİRLERSİNİZ.',62),x=91)]+endlight(e,16.5,['Sevdikleriniz için','bugünden düşünün.'],size=84)
    return Film('12-hayat',16.5,sh,tx,logo=[(.3,e-.05,False)],vig=.22)
ALL={f'f{i}':globals()[f'F{i}'] for i in range(1,13)}
if __name__=='__main__':
    m,n=sys.argv[1:3]; f=ALL[n]()
    if m=='sheet':
        ts=[float(x) for x in sys.argv[4].split(',')] if len(sys.argv)>4 else list(np.linspace(.4,f.dur-.1,18)); sheet(f,ts,sys.argv[3],cols=6)
    if m=='frame': cv2.imwrite(sys.argv[3],f.frame(int(round(float(sys.argv[4])*FPS)),len(sys.argv)<6)[:,:,::-1],[1,94])
    if m=='render': run(f,sys.argv[3],audio=sys.argv[4] if len(sys.argv)>4 and sys.argv[4]!='-' else None,procs=int(sys.argv[5]) if len(sys.argv)>5 else 4,crf=int(sys.argv[6]) if len(sys.argv)>6 else 17)
