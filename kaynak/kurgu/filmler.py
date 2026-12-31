import sys; sys.path.insert(0,'/opt/ad/comp')
from foto import *
import zilsahne as Z
from kazalar import carp
from sahne8 import fold,tutanak
import kivilcim
INKT=(.10,.085,.085)
def one(txt,size,col=WHT,font=None,tr=0): return (((txt,col),),size,font or BC7,tr)
def big(t0,t1,y,*lines,x=65,align='l',**k): return Text(t0,t1,x,y,[one(*l) if isinstance(l[0],str) else l for l in lines],align=align,**k)
def rb(txt,size,tr=0): return (((txt,WHT),),size,BC7,tr,RED)   # white on a red label
def small(t0,t1,y,txt,size=44,x=65,align='l',col=SOFT,**k): return Text(t0,t1,x,y,[(((txt,col),),size,B6)],align=align,anim='fade',shadow=.8,**k)
TOP=lambda a=.50,y1=900: fx_shade(a,240,y1)
SKY=lambda col,a=.70,y1=920: fx_shade(a,240,y1,col)      # a bright sky darkens towards its own colour, not towards grey
# parts of the strip photos that move by themselves (0..1 of the photo): water surfaces, leaves ; second list: what stays still inside them
SU1=([[(.30,.71),(.68,.71),(.70,.80),(.84,.97),(.84,1),(.17,1),(.18,.86)]],[[(.46,.68),(.53,.68),(.522,.845),(.472,.845)]]); SU3=([[(0,.87),(.155,.805),(.20,.81),(.37,.73),(.40,.67),(.48,.65),(.50,.70),(.585,.675),(.735,.745),(.78,.80),(1,.94),(1,1),(0,1)]],[[(.166,.70),(.192,.70),(.192,.835),(.166,.835)],[(.366,.68),(.384,.68),(.384,.735),(.366,.735)],[(.722,.60),(.85,.60),(.85,.84),(.722,.80)],[(.652,.80),(.70,.80),(.70,.895),(.652,.895)],[(.472,.715),(.527,.715),(.527,.78),(.472,.78)],[(.345,.855),(.422,.855),(.422,.94),(.345,.94)]])
SD1=((.488,.17,.705,.0),(.507,.19,.71,.31),(.447,.16,.80,.15),(.548,.17,.79,.47),(.415,.14,.84,.40),(.582,.13,.86,.08),(.372,.10,.80,.55)); SY3=[[(.588,.165),(.737,.075),(.737,.715),(.588,.655)]]
AG3=([[(.735,.43),(.725,.36),(.765,.30),(.805,.24),(.85,.205),(.90,.205),(.95,.19),(.985,.17),(1,.2),(1,.64),(.94,.62),(.87,.60),(.82,.58),(.73,.57),(.70,.52),(.72,.46)],[(0,.54),(.04,.55),(.06,.62),(.065,.72),(.07,.78),(0,.80)]],)
# ---------- 1 tanitim
APT=dict(k=(1.03,1.09),par=(10,0),dol=.05,hand=.8)
def apt_off(t0=.95,fl=((.10,1.),(1.62,.85))):   # storm, then the power fails
    return ph('f1_apartman',**APT,mix=lambda t,T:(lambda v:(('f1_apartman',v),('f1_apt_off',1-v)))(flickoff(t,t0)),fx=(fx_flash(fl,.55),fx_rain(1.,1500,60,.35),TOP(.52)))
def apt_on(t0=.12): return ph('f1_apartman',**dict(APT,k=(1.09,1.03)),mix=lambda t,T:(lambda v:(('f1_apt_ok',v),('f1_apt_off',(1-v)*.8)))(flick(t,t0)),fx=(TOP(.42),))
def F1():
    e=23.75; st=strips((('DEPREM','f1_deprem',s_quake,(.5,.5),15),('YANGIN','f1_yangin',s_alev('f1_alev',(540,285,668,425)),(.5,.60)),('SU BASKINI','f1_su2',s_water(SU1,None,SD1),(.5,.74)),('HASTALIK','f1_hasta',s_breath,(.45,.5))),.625)
    sh=[(0,5.,carp('1',2.5,fx=(fx_rain(.85,base=.03),TOP(.40,820)))),(5.,7.5,apt_off(),('black',.10)),(7.5,10.,st),(10.,12.5,apt_on(),('x',.30)),
        (12.5,15.,live('f1_berber',k=(1.02,1.09),par=(14,0),fx=(TOP(.42),))),(15.,17.5,live('f1_aile',k=(1.10,1.02),par=(12,0),dol=.16,fx=(SKY((.22,.33,.47),.70),)),('x',.25)),(17.5,20.,live('f1_araba',k=(1.02,1.10),dx=(-8,-76),par=(18,0),fx=(TOP(.42),)),('x',.25)),(20.,e,Z.wide(),('x',.25)),(e,28.75,endshot(),('x',.30))]
    tx=[AI(.0,20.),big(.30,2.44,400,('KAZALAR',200)),big(1.02,2.44,590,rb('HABERSİZ GELİR!',138),x=91),big(5.95,7.40,400,('YA EVİNİZ?',230)),
        Tag(10.25,12.4,65,432,'KONUT SİGORTASI'),big(10.35,12.4,475,('EVİNİZ GÜVENDE',165)),Tag(12.65,14.9,65,432,'İŞYERİ SİGORTASI'),big(12.75,14.9,475,('İŞYERİNİZ GÜVENDE',150)),
        Tag(15.2,17.4,65,432,'SAĞLIK SİGORTASI'),big(15.3,17.4,475,('AİLENİZ GÜVENDE',160)),Tag(17.7,19.9,65,432,'FULL KASKO SİGORTASI'),big(17.8,19.9,475,('ARACINIZ',148),('GÜVENDE',148)),
        big(22.0,23.68,400,('TEK ACENTE,',104),rb(f'TAM {Z.N} ŞİRKET',128),x=W/2,align='c',anim='punch',stag=.12,gap=1.12)]+endcard(e,28.75,['Güvenle Yarınlara Birlikte…'])
    return Film('01-tanitim',28.75,sh,tx,logo=[(.3,7.45,False),(10.1,20.,False)])
# ---------- 2 kasko
IT2=['Çarpma – Çarpışma','Hırsızlık ve Anahtar Kaybı','Dolu, Sel, Fırtına, Deprem','Limitsiz İMM','Cam Kırılması ve Mini Onarım','7/24 Yol Yardım ve Çekici','15 Güne Kadar İkame Araç']
def F2():
    e=12.5; sh=[(0,5.,carp('2',2.5,fx=(fx_rain(.55,base=.02),TOP(.42,820)))),(5.,7.5,live('f2_cekici',k=(1.02,1.08),dx=(5,-16),fx=(SKY((.12,.19,.28),.66,860),)),('black',.12)),(7.5,e,live('f2_park',k=(1.0,1.09),dx=(0,14),par=(22,0),fx=(fx_shade(.58,560,1240),)),('x',.25)),(e,17.5,endshot(),('x',.30))]
    tx=[AI(0,e),big(.12,2.44,400,('BAZEN',200)),big(.86,2.44,590,rb('FREN YETMEZ.',156),x=91),big(3.12,4.94,400,('KAZA ANINDA DEĞİL,',118)),big(3.70,4.94,530,rb('ÖNCEDEN GÜVENCEDE OLUN!',88),x=91),Tag(5.20,7.42,65,432,'FULL KASKO SİGORTASI'),big(5.32,7.42,475,('ARACINIZI VE',124),('BÜTÇENİZİ KORUYUN.',124)),big(7.62,12.42,400,('FULL KASKO',150)),Items(8.05,12.42,65,596,IT2,size=54,row=59,dt=.5)]+endcard(e,17.5,['Kaza Anında Değil,','Önceden Güvencede Olun!'])
    return Film('02-kasko',17.5,sh,tx,logo=[(.3,2.45,False),(2.7,12.5,False)])
# ---------- 3 konut
SAL=dict(k=(1.0,1.07),par=(12,0),dol=.10,hand=.7)
def salon(t0=1.42,fl=((2.42,.6),)): return ph('f3_salon',**SAL,mix=lambda t,T:(lambda v:(('f3_salon',v),('f3_salon_off',1-v)))(flickoff(t,t0)),fx=(fx_flash(fl,.35),TOP(.35)))
def ev(t0=1.5): return ph('f3_ev',k=(1.0,1.07),par=(12,0),dol=.10,hand=.7,mix=lambda t,T:(lambda v,s:(('f3_ev',v*s),('f3_ev_off',1-v*s)))(flick(t,t0),.55+.45*easeio((t-t0)/1.4)),fx=(fx_flash(((.10,1.),),.5),fx_rain(lambda t,T:1-easeio((t-t0+.3)/1.3),1500,50,.3),TOP(.44)))
IT3=['Deprem','Yangın','Sel / Su Baskını','Dolu, Fırtına, Kar','Cam Kırılması','Elektronik Cihaz']
def F3():
    e=14.25; st=strips((('DEPREM','f3_deprem',s_quake,(.5,.5),15),('SEL','f3_sel',s_water(SU3,SY3),(.5,.6)),('YANGIN','f3_yangin',s_alev('f3_alev',(290,340,515,520)),(.38,.76)),('FIRTINA','f3_firtina',s_storm(AG3),(.5,.5),7)),.75)
    sh=[(0,3.75,salon()),(3.75,6.75,st,('black',.10)),(6.75,11.25,ev()),(11.25,e,live('f3_aile',k=(1.02,1.09),par=(14,0),fx=(TOP(.50,960),)),('x',.30)),(e,19.,endshot(),('x',.35))]
    tx=[AI(0,e),big(.15,2.05,400,('BİR GECEDE',120),('HER ŞEY DEĞİŞEBİLİR.',128)),big(2.25,3.68,400,('EVİNİZ HAZIR MI?',164)),big(8.55,14.15,400,('KONUT SİGORTASI İLE',84),((('EVİNİZ ',WHT),('GÜVENDE',WHT)),168,BC7)),Ticker(9.75,65,718,IT3,dt=.75,size=84,align='l')]+endcard(e,19.,['Konut Sigortası ile','Eviniz Güvende'])
    return Film('03-konut',19.,sh,tx,logo=[(.3,3.7,False),(8.3,14.2,False)])
# ---------- 4 isyeri
IT4=['Bina','Yangın ve Doğal Afetler','Hırsızlık ve Terör','Elektronik Cihazlar','Emtia ve Stok','3. Şahıs Mali Sorumluluk']
def F4():
    e=12.5
    sh=[(0,2.5,ph('f4_kivilcim_t',k=(1.0,1.12),par=(8,0),dol=.16,fx=(kivilcim.fx_dumanciz,kivilcim.fx_kivilcim,TOP(.40)))),(2.5,5.,live('f4_duman',k=(1.02,1.10),par=(8,0),fx=(fx_yansi('f4_duman',(540,1265,640,1360),lambda: np.maximum(ell(581,1660,110,170,50),.45*ell(581,1730,420,270,120)),1.1),TOP(.40))),('x',.20)),(5.,8.75,live('f4_kepenk',k=(1.08,1.0),par=(12,0),fx=(fx_sun(150,980,amt=.16),SKY((.17,.12,.08),.60,980))),('x',.25)),(8.75,e,live('f4_dukkan',k=(1.02,1.08),par=(14,0),fx=(TOP(.52,960),)),('x',.25)),(e,17.5,endshot(),('x',.30))]
    tx=[AI(0,e),big(.12,2.42,400,('TEK BİR KIVILCIM',146)),big(.95,2.42,540,rb('HER ŞEYİ DEĞİŞTİREBİLİR.',96),x=91),big(2.75,4.9,400,('İŞİNİZ',150),('AYAKTA KALSIN.',150)),Tag(5.30,12.4,65,432,'İŞYERİ SİGORTASI'),big(5.42,12.4,475,('İŞYERİNİZ GÜVENDE',150)),Ticker(6.875,65,700,IT4,dt=.9375,size=84,align='l')]+endcard(e,17.5,['İşinizi güvence altına alın,','içiniz rahat çalışın!'],size=74)
    return Film('04-isyeri',17.5,sh,tx,logo=[(.3,12.4,False)])
# ---------- 5 saglik
IT5=['Doktor Muayeneleri','Tahlil ve Tetkikler','Yatarak Tedavi','Acil Sağlık Hizmetleri','İlaç ve Tıbbi Malzemeler']
def F5():
    e=13.5; ts=(0,2.25,3.75,5.25,6.75,8.25,9.75); s=lambda n,a=.44,**k: live(n,**dict(dict(k=(1.02,1.08),par=(14,0),fx=(TOP(a),)),**k))
    sh=[(0,2.25,s('f5_muayene',fx=(SKY((.15,.24,.18),.60),))),(ts[1],ts[2],s('f5_erkek',k=(1.0,1.07),fx=(SKY((.20,.26,.29),.66),)),('x',.18)),(ts[2],ts[3],s('f5_kadin',k=(1.175,1.155),dy=(-90,-90),fx=(SKY((.20,.34,.50),.74),)),('x',.18)),(ts[3],ts[4],s('f5_cift',fx=(SKY((.25,.31,.37),.68),)),('x',.18)),(ts[4],ts[5],s('f5_uc',k=(1.07,1.01),fx=(SKY((.21,.17,.14),.76,990),)),('x',.18)),(ts[5],ts[6],s('f5_dort'),('x',.18)),(ts[6],e,s('f5_kontrol',k=(1.0,1.08),fx=(SKY((.24,.20,.18),.66,960),)),('x',.30)),(e,18.,endphoto('f5_dort'),('x',.35))]
    tx=[AI(0,e),big(.12,2.16,400,('SAĞLIK SİGORTASI',140)),big(.72,2.16,540,rb('HEPİNİZ İÇİN.',150),x=91),Tag(2.34,9.67,65,432,'SAĞLIK SİGORTASI'),big(2.42,5.17,475,('KENDİNİZ İÇİN DE,',150)),big(5.42,6.67,475,('EŞİNİZ İÇİN DE,',160)),big(6.92,8.17,475,('ÇOCUKLARINIZ İÇİN DE,',122)),big(8.42,9.67,475,('AİLENİZ İÇİN DE.',160)),Tag(9.95,13.4,65,432,'KAPSAMDA NELER OLABİLİR?'),Ticker(9.75+.375*0+.0,65,580,IT5,dt=.75,size=92,align='l'),small(10.6,13.4,652,'Aile indirimini sorun.',52,col=WHT)]+endlight(e,18.,['Herkesin sağlığı','güvencede olsun.'],size=84)
    return Film('05-saglik',18.,sh,tx,logo=[(.3,e-.05,False)],vig=.22)
_ep={}
def endphoto(n,tint=(1.,.985,.965),w=.74):
    """bright, strongly blurred last picture behind the daylight end card"""
    def fn(t,T):
        USED.add(n)
        if n not in _ep: a=np.clip(sset(n),0,1); a=cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA); _ep[n]=np.clip(gb(a,46)*(1-w)*1.15+np.array(tint,'f4')*w,0,1)
        return xform(_ep[n],1.06+.012*t,6*math.sin(t*.5),0).astype('f4')
    return fn
# ---------- 6 all companies, one bell each
B6_=5/12
def F6():
    t0=6*B6_; t1=t0+Z.N*B6_; e=t1+6*B6_; D=e+5.
    sh=[(0,t0,live('f6_kapi',k=(1.0,1.14),par=(12,0),dol=.14,fx=(TOP(.45),))),(t0,t1,Z.glide(Z.N*B6_,B6_),('x',.20)),(t1,e,Z.reveal(),('flash',.16)),(e,D,endshot(),('x',.30))]
    tx=[AI(0,t0),big(.12,t0-.08,400,('TEKLİF İÇİN',150)),big(.80,t0-.08,548,rb(f'{Z.N} ZİLE BASMAYIN.',128),x=91),Z.Names(t0,t1,B6_),big(t1+2*B6_,e-.06,400,('TEK ACENTE,',116),rb(f'TAM {Z.N} ŞİRKET',136),x=W/2,align='c',anim='punch',stag=.12,gap=1.12)]+endcard(e,D,[f'Tek Acente, Tam {Z.N} Şirket'])
    return Film('06-26-sirket',D,sh,tx,logo=[(.3,t0,False)])
# ---------- 7 yenileme
B7=13/24.
def days():
    def cam(t,T): return (1.022+.036*t/T+(.04*math.exp(-(t-2.90)/.14) if t>2.90 else 0),9-18*t/T,0,0)
    return cg('takvim',exp=.0,bl=.03,cam=cam)
LED={'3':'11110 00001 00001 01110 00001 00001 11110','2':'01110 10001 00001 00010 00100 01000 11111','1':'00100 01100 00100 00100 00100 00100 01110'}
def fx_sayac(cx,cy,h,ts):
    """red countdown of small lamps in the lower glass of a traffic light: ts = seconds at which 3, 2 and 1 light up"""
    def dots(d):
        q=h/7.; o=np.zeros((CH,CW),'f4'); S=4; n=int(h*2); b=np.zeros((n*S,n*S),'f4')
        for r,row in enumerate(LED[d].split()):
            for c,on in enumerate(row):
                if on=='1': cv2.circle(b,(int(round((n/2+(c-2)*q*.96)*S)),int(round((n/2+(r-3)*q)*S))),int(round(q*.47*S)),1.,-1,cv2.LINE_AA)
        b=cv2.resize(b,(n,n),interpolation=cv2.INTER_AREA); y,x=int(cy-n/2),int(cx-n/2); o[y:y+n,x:x+n]=b; return o
    def f(o,t,T,v):
        k=max([i for i,q in enumerate(ts) if t>=q] or [0]); d='321'[k]; a=ss(0,.05,t-ts[k]) if k or t>0 else 1.; m=v.get(mask(('led',d,cx),lambda: dots(d)))[:,:,None]*a; g=v.get(mask(('ledg',d,cx),lambda: np.clip(gb(dots(d),9)*2.2,0,1)))[:,:,None]*a; return 1-(1-np.clip(o*(1-m*.5),0,1))*(1-np.clip(np.clip(m*1.6,0,1)*np.array((1.,.34,.24),'f4')+g*np.array((1.,.07,.05),'f4')*.62,0,1))
    return f
def F7():
    a,b,e=7*B7,12*B7,18*B7; sh=[(0,a,days()),(a,b,live('f7_araba',k=(1.12,1.15),dy=(-110,-96),par=(10,0),dol=.14,fx=(fx_sayac(279,772,56,(0,.85,1.60)),TOP(.42))),('x',.2)),(b,e,live('f7_telefon',k=(1.02,1.08),par=(14,0),fx=(TOP(.45),)),('x',.25)),(e,e+9*B7,endshot(),('x',.30))]
    tx=[AI(a,e),big(.10,a-.10,400,('POLİÇENİZ',130),('NE ZAMAN BİTİYOR?',130)),big(a+.25,b-.06,566,('SÜRE BİTERSE',136),x=336),big(a+.85,b-.06,684,rb('GÜVENCE DE BİTER.',92),x=358),big(b+.25,e-.08,400,('SON GÜNE BIRAKMAYIN,',108)),big(b+.80,e-.08,508,rb('ŞİMDİ ARAYIN.',128),x=91)]+endcard(e,e+9*B7,['Yenilemeden Önce',f'{Z.N} Şirketi Karşılaştırın'],size=78)
    return Film('07-police-yenileme',e+9*B7,sh,tx,logo=[(.3,e-.05,False)])
# ---------- 8 kaza aninda
def F8():      # crash seen coming (bang at 1.25) ; step 3: the phone is unfolded, then two photos ; step 4: the report is really filled in
    ts=[3.75,7.5,10.625,15.,18.75,21.875]; e=ts[-1]; s=lambda n,a=.55,**k: live(n,**dict(dict(k=(1.02,1.09),par=(14,0),fx=(TOP(a,960),)),**k))
    sh=[(0,3.75,carp('8',1.25,fx=(TOP(.42),))),(ts[0],ts[1],s('f8_ucgen',fx=(fx_dortlu('f8_ucgen',((276,950,392,1040),(830,935,1026,1026))),TOP(.55,960))),('x',.18)),(ts[1],ts[2],s('f8_ara112',k=(1.04,1.08),dx=(-20,-72),fx=(SKY((.17,.19,.21),.80,700),TOP(.40,900))),('x',.18)),(ts[2],ts[3],fold(),('x',.18)),(ts[3],ts[4],tutanak(),('x',.18)),(ts[4],e,s('f8_acente'),('x',.18)),(e,e+5.,endshot(),('x',.30))]
    tx=[AI(0,e),big(1.50,3.62,400,('KAZA YAPTINIZ.',150)),big(2.20,3.62,545,rb('İLK NE YAPMALISINIZ?',112),x=91),Steps(3.85,e-.05,ts,y=256),
        Step(3.97,ts[1]-.12,1,['DÖRTLÜLERİ YAKIN,','REFLEKTÖRÜ KOYUN.'],'Önce kendi güvenliğiniz.',size=100),Step(ts[1]+.2,ts[2]-.12,2,['YARALI VARSA','HEMEN 112’Yİ ARAYIN.'],size=100),Step(ts[2]+.2,ts[3]-.12,3,['ARAÇLARI ÇEKMEDEN','FOTOĞRAF ÇEKİN.'],size=100),Step(ts[3]+.2,ts[4]-.12,4,['TUTANAĞI DOLDURUN,','İKİ TARAF DA İMZALASIN.'],size=100),Step(ts[4]+.2,e-.12,5,['SİGORTA ACENTENİZİ','ARAYIN.'],size=100)]+endcard(e,e+5.,['Kaydedin, Lazım Olur.'],cta='7/24 DESTEK')
    return Film('08-kaza-aninda',e+5.,sh,tx,logo=[(.3,3.65,False),(4.,e-.05,False)])
# ---------- 9 dask
def F9():
    e=12.5
    def quake(t,T,v): q=.4+.6*math.exp(-t/1.2); sx,sy,_=shake(t*2.2,9*q,3,3.); return sx,sy
    sh=[(0,2.5,ph('f9_avize_bos',k=(1.04,1.12),par=(8,0),fx=(fx_avize(quake),fx_band(1070,170,.45),fx_gain(1.10)),disp=quake)),(2.5,5.,ph('f9_bina',k=(1.0,1.07),par=(12,0),fx=(TOP(.42),)),('black',.14)),(5.,8.75,ph('f9_dagilmis',k=(1.0,1.09),par=(14,0),fx=(fx_dust(.20),TOP(.60,1080))),('x',.25)),(8.75,e,live('f9_duzen',k=(1.0,1.07),par=(14,0),fx=(TOP(.56,820),)),('x',.30)),(e,17.5,endshot(),('x',.30))]
    tx=[AI(0,e),big(.12,2.42,895,('DEPREM',210)),big(.80,2.42,1090,rb('HABER VERMEZ.',146),x=91),Tag(2.70,4.92,65,432,'ZORUNLU DEPREM SİGORTASI'),big(2.80,4.92,475,('DASK',150),('BİNANIZI KORUR.',150)),big(5.25,8.66,400,('PEKİ YA',130)),big(5.75,8.66,524,rb('EŞYALARINIZ?',150),x=91),small(6.75,8.66,696,'DASK, evin içindeki eşyayı kapsamaz.',52,col=WHT),big(8.95,12.42,400,('EŞYALARINIZ İÇİN',120)),big(9.45,12.42,514,('DEPREM TEMİNATLI',120),('KONUT SİGORTASI.',120))]+endcard(e,17.5,['Binanız da eşyanız da','güvencede olsun.'],size=80)
    return Film('09-dask',17.5,sh,tx,logo=[(.3,e-.05,False)])
SWP=(566,300)       # where the rod of the lamp hangs in the ceiling plate
def LAMP(ne='salla'):
    """outline of the lamp: where the room with the lamp differs from the empty room ; 'salla': rod, ring and globes, 'tabla': the plate at the ceiling, which stays still, 'isik': the glow around the globes"""
    a,b=(np.clip(sset(n),0,1).astype('f4')[:CH] for n in('f9_avize','f9_avize_bos')); g=poly([(480,190),(650,190),(650,303),(480,303)],2) if ne=='tabla' else poly([(546,297),(588,297),(586,530),(700,570),(790,690),(780,830),(650,905),(400,900),(318,790),(318,650),(440,540),(540,530)],3); d=np.clip(a-b,0,1).max(2) if ne=='isik' else np.abs(a-b).max(2)
    if ne=='isik': return gb(d,3)*np.clip(gb(ell(556,720,270,235,1),30),0,1)
    m=(np.clip((gb(d,1.2)-.06)*14,0,1)*g>.5).astype('u1'); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5),'u1')); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),'u1')); return gb(cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5))).astype('f4'),1.5)
def fx_avize(quake,ang=6.,hz=.62,ph0=.4,decay=.16):
    """the lamp is its own layer: it swings around its hook in front of the empty room, the lines of the room and the plate at the ceiling stay still"""
    def f(o,t,T,v):
        sx,sy=quake(t,T,v); a=math.radians(ang)*math.sin(2*math.pi*hz*t+ph0)*math.exp(-decay*t); c,q=math.cos(a),math.sin(a); X=v.X+sx-SWP[0]; Y=v.Y+sy-SWP[1]; dX=(c*X+q*Y+SWP[0]-v.X).astype('f4'); dY=(c*Y-q*X+SWP[1]-v.Y).astype('f4'); A=np.clip(sset('f9_avize'),0,1)
        m=np.clip(v.get(mask('lamp',LAMP),dX,dY),0,1)[:,:,None]; h=v.get(mask('lampi',lambda: LAMP('isik')),dX,dY)[:,:,None]*np.array((1.,.93,.80),'f4'); o=(o+h*(1-m))*(1-m)+np.clip(v.get(A,dX,dY),0,1)*m
        m=np.clip(v.get(mask('lampt',lambda: LAMP('tabla')),sx,sy),0,1)[:,:,None]; return o*(1-m)+np.clip(v.get(A,sx,sy),0,1)*m
    return f
# ---------- 10: the washing line. Only the baby clothes swing in the breeze, each round its own peg: every piece is its own layer in front of a clean background, nothing behind it bends
class Ip:
    """put(a,i): picture i (60 a second) of the washing line, drawn into the plate a"""
    R=(12,1040,1180,1764)      # x0,y0,x1,y1 of the part that moves (pixels of the plate)
    # outline, foot of the peg, length down to the hem, swing in degrees, phase
    L=dict(beyaz=([(39,1142),(125,1083),(194,1062),(220,1074),(248,1075),(310,1063),(374,1083),(456,1149),(402,1238),(377,1230),(366,1245),(376,1400),(380,1455),(389,1478),(360,1520),(324,1600),(310,1606),(185,1613),(177,1607),(140,1520),(109,1485),(119,1463),(125,1440),(132,1240),(128,1230),(98,1239)],(231,1104),510,2.5,0.),
           corap=([(506,1120),(588,1108),(616,1108),(665,1102),(673,1145),(671,1300),(693,1362),(675,1410),(650,1436),(625,1440),(600,1430),(585,1455),(560,1475),(535,1478),(508,1465),(490,1425),(495,1395),(520,1335),(524,1300),(518,1170)],(604,1116),360,3.6,.9),
           sari=([(741,1157),(820,1095),(890,1067),(918,1082),(982,1080),(1002,1067),(1073,1090),(1156,1160),(1106,1253),(1067,1250),(1066,1400),(1070,1500),(1082,1588),(1055,1630),(1036,1705),(1020,1711),(850,1711),(832,1700),(815,1630),(795,1590),(805,1560),(833,1280),(826,1246),(795,1255),(770,1200)],(970,1094),610,2.3,1.7))
    M=([(212,1030),(251,1030),(250,1078),(243,1112),(219,1112)],[(588,1030),(617,1030),(616,1122),(592,1122)],[(952,1030),(988,1030),(981,1101),(957,1101),(946,1083)])      # feet of the pegs, in front of the cloth
    def __init__(s,n='f10_ip'):
        a=np.asarray(sset(n)[:CH],'f4'); x0,y0,x1,y1=s.R; q=np.clip(a[y0:y1,x0:x1],0,1); h,w=q.shape[:2]; u8=(q[:,:,::-1]*255).astype('u1'); s.X,s.Y=np.meshgrid(np.arange(w,dtype='f4')+x0,np.arange(h,dtype='f4')+y0); s.K=[]; t=np.zeros((h,w),'u1')
        cok=lambda P: cv2.fillPoly(np.zeros((h,w),'u1'),[np.array([(x-x0,y-y0) for x,y in P],'i4')],1); e=lambda k: cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k))
        for P,piv,uz,ac,faz in s.L.values():
            c=cok(P); m=np.where(cv2.erode(c,e(15))>0,1,np.where(c>0,3,np.where(cv2.dilate(c,e(17))>0,2,0))).astype('u1'); cv2.grabCut(u8,m,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK); m=((m==1)|(m==3)).astype('u1'); m=cv2.morphologyEx(cv2.morphologyEx(m,cv2.MORPH_OPEN,e(5)),cv2.MORPH_CLOSE,e(9)); t|=m; s.K.append((cv2.GaussianBlur(m.astype('f4'),(0,0),.9),piv,uz,ac,faz))
        d=cv2.dilate(t,e(13)); [cv2.circle(d,(x-x0,y-y0),9,1,-1) for x,y in((682,1136),(758,1199))]; z=cv2.inpaint(cv2.resize(u8,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA),cv2.resize(d,None,fx=.25,fy=.25,interpolation=cv2.INTER_NEAREST),9,cv2.INPAINT_TELEA); z=cv2.resize(cv2.GaussianBlur(z,(0,0),2),(w,h),interpolation=cv2.INTER_CUBIC)[:,:,::-1].astype('f4')/255; r=np.random.default_rng(3).normal(0,.006,(h,w,1)).astype('f4')
        g=cv2.GaussianBlur(d.astype('f4'),(0,0),2.)[:,:,None]; s.z=q*(1-g)+(z+r)*g; s.q=q; f=np.maximum.reduce([cok(P) for P in s.M]).astype('f4'); s.m=cv2.GaussianBlur(f,(0,0),.7)[:,:,None]
    def put(s,a,i):
        t=i/60; x0,y0,x1,y1=s.R; o=s.z.copy(); es=lambda t,f: .42+.40*np.sin(1.45*t+f)+.24*np.sin(2.9*t+1.7*f+1.)      # the breeze: always a little from the left, in gusts
        for m,(px,py),uz,ac,f in s.K:
            U,V=s.X-px,s.Y-py; d=np.clip(V/uz,0,1.2); th=np.radians(ac)*es(t-.30*d,f); en=1-.030*(1+math.sin(1.15*t+1.3*f))/2; w=5.*d**1.4*np.sin(d*4.6-3.3*t+U*.006+f); c,n=np.cos(th),np.sin(th)
            X=((U*c-V*n)/en-w+px-x0).astype('f4'); Y=((U*n+V*c)+py-y0).astype('f4'); B=dict(borderMode=cv2.BORDER_CONSTANT); M=cv2.remap(m,X,Y,cv2.INTER_LINEAR,**B)[:,:,None]; k=1+.030*np.cos(d*4.6-3.3*t+U*.006+f)*d; o=o*(1-M)+cv2.remap(s.q,X,Y,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101)*k[:,:,None]*M
        a[y0:y1,x0:x1]=o*(1-s.m)+s.q*s.m
def ipli(**k):
    """film 10, first shot: see Ip"""
    def f(t,T):
        import foto
        if 'ip10' not in foto._b: foto._b['ip10']=Ip()
        return canli('f10_ip',['ip10'],**k)(t,T)
    return f
# ---------- 10 dogum
def F10():
    e=11.25; sh=[(0,3.,ipli(k=(1.0,1.045),fx=(SKY((.20,.36,.55),.72,900),))),(3.,6.,live('f10_cift',k=(1.02,1.08),par=(12,0),fx=(SKY((.15,.26,.22),.66,960),)),('x',.35)),(6.,9.,live('f10_hamile',k=(1.0,1.05),dy=(-58,-58),par=(12,0),fx=(TOP(.40),)),('x',.35)),(9.,e,live('f10_bebek',k=(1.02,1.09),par=(10,0),fx=(TOP(.46),)),('x',.35)),(e,16.,endphoto('f10_bebek'),('x',.40))]
    tx=[AI(0,e),big(.15,2.90,400,('DOĞUM TEMİNATI',146),('NE ZAMAN ALINIR?',138)),Tag(3.25,5.90,65,432,'GEBELİK VE DOĞUM'),big(3.35,5.90,475,('HAMİLELİKTEN ÖNCE',124)),big(3.95,5.90,592,rb('KONUŞALIM.',136),x=91),big(6.25,8.90,400,('BEKLEME SÜRESİ',128),('ÜRÜNE GÖRE DEĞİŞİR.',108)),big(9.25,e-.08,400,('DOĞRU ZAMANI',138),('BİRLİKTE BULALIM.',124))]+endlight(e,16.,['Yeni hayata','hazırlıklı başlayın.'],size=84,legal='')
    return Film('10-dogum',16.,sh,tx,logo=[(.3,e-.05,False)],vig=.20)
# ---------- 11 tup bebek
DZ=([(0,1396),(0,1543),(100,1518),(200,1495),(277,1481),(281,1470),(262,1440),(240,1420),(235,1396)],[(0,1642),(150,1607),(266,1575),(260,1640),(238,1680),(227,1720),(225,1878),(150,1911),(0,1973)],[(0,2037),(150,1987),(222,1953),(220,2084),(198,2099),(160,2112),(0,2112)])      # the sea behind the railing, below the moving cut-out
def fx_deniz(key,P,amp=5.):
    """only the marked water moves: wide low waves that drift and roll ; railing and people stay whole"""
    def dalga(sd,cell): return cv2.resize(noise2(sd,cell,(H+1200)//1,W//3,2),(W,H+1200),interpolation=cv2.INTER_CUBIC)-.5
    n={}
    def f(o,t,T,v):
        if not n: n.update(a=dalga(101,46),b=dalga(102,26))
        M=v.get(mask(('dz',key),lambda: np.clip(sum(poly(p,2.5) for p in P),0,1))); s1=int(t*34); s2=1150-int(t*52); A=n['a'][s1:s1+H]; B=n['b'][s2:s2+H]; sw=math.sin(t*1.9)
        return cv2.remap(np.ascontiguousarray(o),(XX+(A*1.6+B)*amp*M+sw*1.2*M).astype('f4'),(YY+(A*2.4+B*1.2)*amp*M).astype('f4'),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101)
    return f
def F11():
    e=11.25; sh=[(0,3.,live('f11_vapur',k=(1.0,1.07),dx=(0,16),par=(16,0),fx=(fx_deniz('f11',DZ),SKY((.36,.30,.33),.68)))),(3.,7.5,live('f11_masa',k=(1.0,1.09),par=(12,0),fx=(TOP(.56,1040),)),('x',.35)),(7.5,e,live('f11_sahil',k=(1.10,1.16),dx=(0,0),par=(10,0),fx=(SKY((.40,.30,.24),.72,980),)),('x',.35)),(e,16.,endphoto('f11_sahil'),('x',.40))]
    tx=[AI(0,e),big(.15,2.90,400,('TÜP BEBEK TEDAVİSİNİ',118),('SİGORTA KARŞILAR MI?',118)),Tag(3.25,7.40,65,432,'TÜP BEBEK TEMİNATI'),big(3.35,7.40,475,('BAZI SAĞLIK',130),('SİGORTALARINA',130),('EKLENEBİLİR.',130),stag=.35),big(7.75,e-.08,400,('ŞARTLARI VE',128),('BEKLEME SÜRESİNİ',128)),big(8.65,e-.08,660,rb('SİZİN İÇİN SORALIM.',116),x=91)]+endlight(e,16.,['Sorularınızı','birlikte yanıtlayalım.'],size=84,legal='')
    return Film('11-tup-bebek',16.,sh,tx,logo=[(.3,e-.05,False)],vig=.20)
# ---------- 12 hayat
IT12=['Vefat teminatı','İsteğe bağlı: Maluliyet','İsteğe bağlı: Tehlikeli hastalıklar']
def F12():
    e=12.; sh=[(0,3.,live('f12_bisiklet',k=(1.0,1.09),dx=(0,14),par=(16,0),fx=(fx_sun(700,470,amt=.14),SKY((.20,.27,.40),.72,900)))),(3.,6.,live('f12_cizgi',k=(1.02,1.08),par=(12,0),fx=(SKY((.26,.25,.20),.66,900),)),('x',.35)),(6.,e,live('f12_sofra',k=(1.0,1.10),par=(14,0),fx=(TOP(.52,980),)),('x',.35)),(e,16.5,endphoto('f12_bisiklet',(1.,.975,.94)),('x',.40))]
    tx=[AI(0,e),big(.15,2.90,400,('BUGÜN ONU',150),('SİZ TUTUYORSUNUZ.',130)),big(3.25,5.90,400,('YARIN DA DESTEĞİNİZ',118),('YANINDA OLSUN.',138)),Tag(6.25,11.9,65,432,'HAYAT SİGORTASI'),big(6.35,11.9,475,('SEVDİKLERİNİZE',130),('GÜVENCE BIRAKIN.',130)),Ticker(7.5,65,826,IT12,dt=1.125,size=68,align='l'),big(10.875,11.9,758,rb('KİMİN ALACAĞINI SİZ BELİRLERSİNİZ.',62),x=91)]+endlight(e,16.5,['Sevdikleriniz için','bugünden düşünün.'],size=84)
    return Film('12-hayat',16.5,sh,tx,logo=[(.3,e-.05,False)],vig=.22)
# ---------- 13 arac tasima: the lorry itself is the photo, everything it drives past is drawn anew for every picture (sahne13.py, akis.py)
def yolda(n,fn,k=(1.0,1.04),dx=(0,0),dy=(0,0),hand=.8,fx=(),seed=1):
    def f(t,T):
        import foto
        if fn not in foto._b: import sahne13,akis; foto._b[fn]=akis.Sahne(*getattr(sahne13,fn)(np.clip(np.array(sset(n)[:CH],'f4'),0,1)))
        u=t/T; kk=max(PAY,k[0])*(max(PAY,k[1])/max(PAY,k[0]))**u; sx,sy,_=shake(t+seed*7.3,2.6*hand,seed,.42); a=np.array(sset(n)[:CH],'f4'); h=a.shape[0]; foto._b[fn].put(a,t*60); z=kk*K0
        v=V(None,yumusak(CX+dx[0]+(dx[1]-dx[0])*u+sx,W/2/z,CW),yumusak(h/2+dy[0]+(dy[1]-dy[0])*u+sy,H/2/z,h),kk); o=np.clip(v.get(a),0,1)
        for g in fx: o=g(o,t,T,v)
        return np.ascontiguousarray(o.astype('f4'))
    return f
def F13():
    e=17.5; ts=[2.5,5.,7.5,10.,13.75]; G=(.27,.34,.44)
    sh=[(0,2.5,yolda('f13_yol2','yol13',k=(1.0,1.07),dy=(0,10),fx=(SKY(G,.72,820),))),(2.5,5.,yolda('f13_on2','on13',k=(1.0,1.06),fx=(SKY(G,.76,760),)),('x',.18)),(5.,7.5,live('f13_cekici2',k=(1.02,1.07),par=(12,0),fx=(SKY(G,.66,900),)),('x',.25)),
        (7.5,10.,yolda('f13_dorse3','dorse13',k=(1.0,1.05),fx=(SKY(G,.76,800),)),('x',.25)),(10.,13.75,yolda('f13_araclar','arac13',k=(1.0,1.08),fx=(SKY(G,.72,900),)),('x',.25)),(13.75,e,yolda('f13_yan','yan13',k=(1.0,1.05),fx=(SKY((.30,.24,.19),.66,960),)),('x',.25)),(e,22.5,endshot(),('x',.30))]
    tx=[AI(0,e),big(.12,2.42,428,('YÜKÜNÜZ',172)),big(.80,2.42,600,('SIFIR ARAÇ.',172)),big(2.65,4.92,424,('RİSKİNİZ',128)),big(3.30,4.92,552,rb('SIFIR DEĞİL.',114),x=91),
        Tag(5.18,7.42,65,432,'ÇEKİCİ'),big(5.28,7.42,475,('ÇEKİCİNİZ GÜVENDE',146)),Items(5.75,7.42,65,650,['Trafik Sigortası','Kasko'],size=62,row=70,dt=.625),Tag(7.68,9.92,65,432,'DORSE'),big(7.78,9.92,475,('DORSENİZ GÜVENDE',152)),Items(8.25,9.92,540,655,['Dorse Kaskosu'],size=62,row=70,dt=.5),
        Tag(10.18,13.67,65,432,'TAŞINAN ARAÇLAR'),big(10.28,13.67,475,('YÜKÜNÜZ DE GÜVENDE',140)),small(11.0,13.67,588,'Sıfır ya da ikinci el, fark etmez.',50,col=WHT),Items(11.875,13.67,65,716,['Nakliyat Sigortası','Taşıyıcı Sorumluluk Sigortası'],size=58,row=68,dt=.625),
        big(13.90,17.42,428,('ÜÇÜ İÇİN',160)),big(14.0,17.42,592,rb('TEK ACENTE.',156),x=91),Items(14.375,17.42,65,784,['Çekici','Dorse','Taşınan araçlar'],size=58,row=64,dt=.625)]+endcard(e,22.5,['Çekici, dorse ve','taşınan araçlar için…'],size=80)
    return Film('13-arac-tasima',22.5,sh,tx,logo=[(.3,e-.05,False)],vig=.24)
# ---------- 14 insaat: one big building, one view: ten storeys grow on the empty plot, a storm passes over them, the house is finished ; sahne14.py
def F14():
    import sahne14 as S, makine14 as M
    e=22.5; G=(.13,.20,.31); st=strips((('FIRTINA','f14_s_firtina',S.s_klip('f14_firtina'),(.5,.5)),('YANGIN','f14_s_yangin2',S.s_klip('f14_yangin2',s_fire()),(.5,.5)),('HIRSIZLIK','f14_s_hirsiz',S.s_klip('f14_hirsiz'),(.5,.5)),('SU BASKINI','f14_s_sel',S.s_sel,(.5,.56))),.625)
    sh=[(0,2.5,S.yukselen(k=(1.0,1.03),dy=(80,-80),fx=(SKY(G,.60,760),))),(2.5,5.,S.firtinada(k=(1.03,1.08),dy=(-80,-70),fx=(fx_rain(1.,2000,60,.4),TOP(.40)))),(5.,7.5,st),
        (7.5,11.25,live('f14_ekip',k=(1.02,1.08),fx=(SKY(G,.72,1010),)),('x',.25)),(11.25,15.,live('f14_isci',k=(1.0,1.06),fx=(SKY(G,.72,900),)),('x',.25)),(15.,18.75,M.makine(k=(1.0,1.05),fx=(SKY(G,.66,900),)),('x',.25)),(18.75,e,S.bitiyor(k=(1.0,1.03),dy=(-80,-60),fx=(SKY(G,.60,760),)),('x',.25)),(e,27.5,endshot(),('x',.30))]
    tx=[AI(0,e),big(.12,2.42,414,('BİNA',170)),big(.45,2.42,579,('YÜKSELİYOR.',150)),big(2.65,4.92,414,('RİSK DE',170)),big(3.10,4.92,589,rb('YÜKSELİYOR.',140),x=91),
        Tag(7.75,11.17,65,432,'İNŞAAT ALL RISK SİGORTASI'),big(7.85,11.17,475,('İNŞAATINIZ GÜVENDE',146)),Items(8.125,11.17,65,650,['Yangın, sel ve fırtına','Hırsızlık','Deprem','Dikkatsizlik ve insan hatası'],size=60,row=70,dt=.625),
        Tag(11.45,14.92,65,432,'İŞ KAZALARI'),big(11.55,14.92,475,('İŞÇİLERİNİZ DE GÜVENDE',128)),small(12.0,14.92,588,'Yüksek teminatlarla eklenebilir.',50,col=WHT),Items(12.5,14.92,65,1330,['Yaralanma ve can kaybı','İşçilerin birbirine verdiği zarar'],size=60,row=72,dt=.625),
        Tag(15.2,18.67,65,432,'EK TEMİNATLARLA'),Items(15.625,18.67,65,510,['İş makineleri ve ekipman','Üçüncü kişilere verilen zarar','Enkaz kaldırma masrafları'],size=60,row=72,dt=.625),
        big(18.95,22.42,400,('TEMELDEN',150)),big(19.35,22.42,555,rb('ANAHTAR TESLİMİNE.',118),x=91)]+endcard(e,27.5,['Temelden anahtar teslimine,','inşaatınız güvencede.'],size=74)
    return Film('14-insaat',27.5,sh,tx,logo=[(.3,4.95,False),(7.6,e-.05,False)],vig=.24)
ALL={f'f{i}':globals()[f'F{i}'] for i in range(1,15)}
if __name__=='__main__':
    m,n=sys.argv[1:3]; f=ALL[n]()
    if m=='sheet':
        ts=[float(x) for x in sys.argv[4].split(',')] if len(sys.argv)>4 else list(np.linspace(.4,f.dur-.1,18)); sheet(f,ts,sys.argv[3],cols=6)
    if m=='frame': cv2.imwrite(sys.argv[3],f.frame(int(round(float(sys.argv[4])*FPS)),len(sys.argv)<6)[:,:,::-1],[1,94])
    if m=='render': run(f,sys.argv[3],audio=sys.argv[4] if len(sys.argv)>4 and sys.argv[4]!='-' else None,procs=int(sys.argv[5]) if len(sys.argv)>5 else 4,crf=int(sys.argv[6]) if len(sys.argv)>6 else 17)
