# bell-panel name plates: one tall texture, 27 rows; dark ink on white
from PIL import Image,ImageDraw,ImageFont
import json
SIR=['Neova Sigorta','AXA Sigorta','Acıbadem Sigorta','Aksigorta','VHV Sigorta','Hepiyi Sigorta','Ankara Sigorta','Fiba Emeklilik','Mapfre Sigorta','Şeker Sigorta','HDI Sigorta','Magdeburger Sigorta','Sompo Japan Sigorta','Türkiye Katılım Sigorta','Ray Sigorta','Zurich Sigorta','Ana Sigorta','Doğa Sigorta','Prive Sigorta','Unico Sigorta','Corpus Sigorta','Bereket Sigorta','Allianz','Quick Sigorta','Anadolu Sigorta','Garanti BBVA Emeklilik','Referans Sigorta']
assert len(SIR)==27 and len(set(SIR))==27
json.dump(SIR,open('/opt/ad/tex/sirketler.json','w'),ensure_ascii=False)
RW,RH=2000,360; im=Image.new('L',(RW,RH*27),255); d=ImageDraw.Draw(im); f=ImageFont.truetype('/opt/ad/ttf/BarlowCondensed-600.ttf',236); g=ImageFont.truetype('/opt/ad/ttf/Barlow-600.ttf',92)
for i,s in enumerate(SIR):
    y=RH*i; d.text((120,y+RH/2+34),str(i+1),font=g,fill=120,anchor='ms'); d.line([(222,y+82),(222,y+RH-82)],fill=175,width=5)
    ff=f; k=236
    while ff.getlength(s)>RW-222-70-70: k-=4; ff=ImageFont.truetype('/opt/ad/ttf/BarlowCondensed-600.ttf',k)
    d.text((222+70,y+RH/2+k*.345),s,font=ff,fill=14,anchor='ls')
im.save('/opt/ad/tex/zil_isim.png'); print(im.size)
im.crop((0,0,RW,RH*27)).resize((RW//5,RH*27//5)).save('/opt/ad/tex/zil_prev.png')
