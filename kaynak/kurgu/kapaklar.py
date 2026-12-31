# one cover per film: same layout for a tidy profile grid (the 3:4 crop of the grid keeps y 240..1680)
import sys; sys.path.insert(0,'/opt/ad/comp')
from filmler import *
A=(-9,99)
def hd(*l,y=475,**k): return big(*A,y,*l,**k)
def tag(s): return Tag(*A,65,428,s)
def pic(n,k=1.06,dy=0,dx=0,a=.50,y1=900,fx=(),sky=None): return ph(n,k=(k,k),dx=(dx,dx),dy=(dy,dy),par=(0,0),dol=0,hand=0,fx=tuple(fx)+((SKY(sky,.72,y1+40) if sky else TOP(a,y1)),))
def dur(fn,t0):
    """one moment of a moving shot, held still"""
    return lambda t,T: fn(t0,5.)
C={
'01-tanitim':(lambda: dur(carp('1',2.5,fx=(fx_rain(.85,base=.03),TOP(.50,900))),2.62),.8,[tag('DEMİRAĞ SİGORTA ACENTELİĞİ'),hd(('KAZALAR',190)),hd(rb('HABERSİZ GELİR!',138),y=664,x=91)],1),
'02-kasko':(lambda: dur(carp('2',2.5,fx=(TOP(.40,900),)),2.8),.8,[tag('FULL KASKO SİGORTASI'),hd(('BAZEN',156)),hd(rb('FREN YETMEZ.',122),y=616,x=91)],1),
'03-konut':(lambda: pic('f3_salon'),.8,[tag('KONUT SİGORTASI'),hd(('BİR GECEDE',170)),hd(rb('HER ŞEY DEĞİŞEBİLİR.',106),y=650,x=91)],1),
'04-isyeri':(lambda: pic('f4_kepenk',dy=-52,fx=(fx_sun(150,980,amt=.16),)),.8,[tag('İŞYERİ SİGORTASI'),hd(('İŞİNİZ',180)),hd(rb('AYAKTA KALSIN.',140),y=655,x=91)],1),
'05-saglik':(lambda: pic('f5_erkek',1.08,dy=-68,sky=(.20,.26,.29)),.8,[tag('SAĞLIK SİGORTASI'),hd(('KENDİNİZ İÇİN DE,',142)),hd(rb('AİLENİZ İÇİN DE.',134),y=618,x=91)],1),
'06-26-sirket':(lambda: Z.wide(),2.35,[big(*A,392,('TEK ACENTE,',116),rb(f'TAM {Z.N} ŞİRKET',128),x=W/2,align='c',gap=1.12)],0),
'07-police-yenileme':(lambda: days(),1.55,[tag('TRAFİK VE KASKO'),hd(('POLİÇENİZ',160)),hd(rb('NE ZAMAN BİTİYOR?',118),y=640,x=91)],0),
'08-kaza-aninda':(lambda: pic('f8_ucgen',dy=-34),.8,[tag('KAYDEDİN, LAZIM OLUR'),hd(('KAZA ANINDA',170)),hd(rb('YAPMANIZ GEREKEN 5 ŞEY',94),y=650,x=91)],1),
'09-dask':(lambda: pic('f9_dagilmis',fx=(fx_dust(.20),)),.8,[tag('ZORUNLU DEPREM SİGORTASI'),hd(('DASK VAR.',180)),hd(rb('PEKİ EŞYALARINIZ?',118),y=655,x=91)],1),
'10-dogum':(lambda: pic('f10_ip',1.03,dy=-27,sky=(.20,.36,.55)),.8,[tag('GEBELİK VE DOĞUM'),hd(('DOĞUM TEMİNATI',142)),hd(rb('NE ZAMAN ALINIR?',124),y=620,x=91)],1),
'11-tup-bebek':(lambda: pic('f11_vapur',sky=(.36,.30,.33)),.8,[tag('TÜP BEBEK TEMİNATI'),hd(('TÜP BEBEK TEDAVİSİNİ',116)),hd(rb('SİGORTA KARŞILAR MI?',104),y=594,x=91)],1),
'12-hayat':(lambda: pic('f12_bisiklet',1.08,dy=-74,fx=(fx_sun(700,470,amt=.14),),sky=(.20,.27,.40)),.8,[tag('HAYAT SİGORTASI'),hd(('BUGÜN ONU',170)),hd(rb('SİZ TUTUYORSUNUZ.',118),y=648,x=91)],1),
'13-arac-tasima':(lambda: dur(yolda('f13_yan','yan13',k=(1.02,1.02),hand=0,fx=(SKY((.30,.24,.19),.72,980),)),.2),.8,[tag('ARAÇ TAŞIYAN FİRMALARA'),hd(('YÜKÜNÜZ SIFIR ARAÇ.',122)),hd(rb('RİSKİNİZ SIFIR DEĞİL.',110),y=600,x=91)],1),
'14-insaat':(lambda: dur(__import__('sahne14').yukselen(k=(1.0,1.0),dy=(-66,-66),fx=(SKY((.13,.20,.31),.68,960),)),2.36),.8,[tag('İNŞAAT ALL RISK SİGORTASI'),hd(('BİNA YÜKSELİYOR.',132)),hd(rb('RİSK DE YÜKSELİYOR.',108),y=616,x=91)],1)}
def make(n,out):
    fn,t,tx,ai=C[n]; f=Film(n,10.,[(0,10.,fn())],([AI(-9,99)] if ai else [])+tx,logo=[] if n.startswith('06') else [(-9,99,False)],grain=.004,vig=.24); o=f.frame(int(round(t*FPS)),True); cv2.imwrite(out,o[:,:,::-1],[1,95])
if __name__=='__main__':
    for n in sys.argv[2:] or C: make(n,f'{sys.argv[1]}/{n}.jpg'); print(n)
