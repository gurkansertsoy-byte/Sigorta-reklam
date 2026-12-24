import sys; sys.path.insert(0,'/opt/ad/comp')
from films import *
# one still per film: same layout for a tidy profile grid (3:4 crop keeps y 240..1680)
A=(-9,99)
def hd(*l,y=475,**k): return big(*A,y,*l,**k)
def tag(s): return Tag(*A,65,428,s)
def lower(fn,z,dy): return lambda t,T: camx(fn(t,T),z,0,dy,0)      # zoom in and move the picture down, clear of the headline
C={
'01-tanitim':(crashs(.55),1.1,[tag('DEMİRAĞ SİGORTA ACENTELİĞİ'),hd(('KAZALAR',190)),hd(rb('HABERSİZ GELİR!',138),y=664,x=91)],False),
'02-kasko':(orbit('orbitL',0),.8,[tag('FULL KASKO SİGORTASI'),hd(('BAZEN',190)),hd(rb('FREN YETMEZ.',156),y=664,x=91)],False),
'03-konut':(topshade(lower(room(9.),1.2,190),.30,300,860),1.0,[tag('KONUT SİGORTASI'),hd(('BİR GECEDE',170)),hd(rb('HER ŞEY DEĞİŞEBİLİR.',106),y=650,x=91)],False),
'04-isyeri':(dom('domtop'),1.55,[big(*A,300,('TEK BİR',130),('AKSİLİK',130),x=1015,align='r'),big(*A,585,rb('HER ŞEYİ',92),rb('DEVİREBİLİR.',92),x=989,align='r',gap=1.22)],False),
'05-cocuk-sagligi':(ted('tedclose',cam=lambda t,T:(1.,0,130,0)),1.6,[big(*A,392,('ONLARIN TEK DERDİ',112,INKT),('OYUN OLSUN.',132,DRED),shadow=0)],True),
'06-26-sirket':(count(),3.0,[big(*A,392,('TEK ACENTE,',116),rb('TAM 26 ŞİRKET',128),x=W/2,align='c',gap=1.12)],False),
'07-police-yenileme':(days(),1.3,[big(*A,400,('POLİÇENİZ',130),('NE ZAMAN BİTİYOR?',130),x=W/2,align='c')],False),
'08-kaza-aninda':(tri(),.75,[tag('KAYDEDİN, LAZIM OLUR'),hd(('KAZA ANINDA',170)),hd(rb('YAPMANIZ GEREKEN 5 ŞEY',94),y=650,x=91)],False)}
def make(n,out):
    fn,t,tx,dark=C[n]; f=Film(n,10.,[(0,10.,fn)],tx,logo=[(-9,99,dark)],grain=.004,vig=.10 if dark else .30); o=f.frame(int(round(t*FPS)),True); cv2.imwrite(out,o[:,:,::-1],[1,95])
if __name__=='__main__':
    for n in sys.argv[2:]: make(n,f'{sys.argv[1]}/{n}.jpg'); print(n)
