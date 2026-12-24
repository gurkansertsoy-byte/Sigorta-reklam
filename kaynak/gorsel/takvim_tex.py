# tear-off calendar pages for film 7: "5 GÜN KALDI" ... "BUGÜN BİTİYOR"
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np,cv2
W,H=1200,1640; F=lambda n,s: ImageFont.truetype(f'/opt/ad/ttf/{n}.ttf',s); RED=(196,16,26); INK=(26,24,26); GR=(120,114,110)
def page(k):
    r=np.random.default_rng(k+3); base=np.full((H,W,3),(243,238,226),'f4'); n=r.normal(0,1,(H,W)).astype('f4'); n=cv2.GaussianBlur(n,(0,0),1.2); m=cv2.resize(r.normal(0,1,(H//40,W//40)).astype('f4'),(W,H),interpolation=cv2.INTER_CUBIC); base+=(n*4.5+m*2.2)[:,:,None]; im=Image.fromarray(np.clip(base,0,255).astype('u1')); d=ImageDraw.Draw(im)
    for x in range(20,W,34): d.ellipse([x,10,x+12,22],fill=(188,182,170))          # perforation
    d.rectangle([0,58,W,238],fill=RED); d.text((W/2,196),'POLİÇE TAKVİMİ',font=F('BarlowCondensed-700',132),fill=(250,246,238),anchor='ms')
    if k>0:
        d.text((W/2,1130),str(k),font=F('BarlowCondensed-800',1080),fill=INK if k>1 else RED,anchor='ms'); d.text((W/2,1410),'GÜN KALDI',font=F('BarlowCondensed-700',246),fill=INK,anchor='ms')
        d.line([(150,1490),(W-150,1490)],fill=GR,width=4); d.text((W/2,1570),'Yenilemeyi unutmayın',font=F('Barlow-500',62),fill=GR,anchor='ms')
    else:
        d.text((W/2,700),'BUGÜN',font=F('BarlowCondensed-800',430),fill=RED,anchor='ms'); d.text((W/2,1090),'BİTİYOR',font=F('BarlowCondensed-800',368),fill=RED,anchor='ms'); d.line([(150,1200),(W-150,1200)],fill=GR,width=4)
        d.text((W/2,1330),'Poliçenizin son günü',font=F('Barlow-600',92),fill=INK,anchor='ms')
    im.save(f'/opt/ad/tex/tak_{k}.png'); return im
p=[page(k) for k in range(5,-1,-1)]; s=Image.new('RGB',(6*300,410)); [s.paste(q.resize((300,410),Image.LANCZOS),(i*300,0)) for i,q in enumerate(p)]; s.save('/opt/ad/out/tak_prev.png')
