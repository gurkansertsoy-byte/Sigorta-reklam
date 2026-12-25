# the parts of the photos that come to life: which photo, where (film pixels in the middle of the shot -> pixels of the 1188 px plate), size and length of the clip.   parca.py [names] = lines for bq.txt
#   name: (photo, film x0, film y0, W, H, pictures, (zoom start,end), (dx start,end), (dy start,end)[, seed])      the cut-out has the size it has in the film (1 clip pixel = 1.1 plate pixels)
CW,CH=1188,2112
def _p(k,x,y,W,H,T,z=(1.02,1.08),dx=(0,0),dy=(0,0),seed=11,st=6,txt=None,end=1,s=1.1):
    kk=((1+(z[0]-1)*.6)*(1+(z[1]-1)*.6))**.5*1080/CW; cx=min(max(CW/2+sum(dx)/2,540/kk),CW-540/kk); cy=min(max(CH/2+sum(dy)/2,960/kk),CH-960/kk); X=(x-540)/kk+cx; Y=(y-960)/kk+cy
    w,h=W*s,H*s; X=min(max(X-(w-W/kk)/2,0),max(0,CW-w)); Y=min(max(Y-(h-H/kk)/2,0),max(0,CH-h)); return dict(k=k,x=round(X),y=round(Y),w=round(w,1),W=W,H=H,T=T,seed=seed,st=st,txt=txt,end=end)
P=dict(
 f1_berber=_p('f1_berber',350,600,480,640,57,(1.02,1.09)),
 f1_aile=_p('f1_aile',190,740,800,640,57,(1.10,1.02)),
 f1_araba=_p('f1_araba',632,560,448,640,57,(1.02,1.10),(-8,-76)),
 f2_cekici=_p('f2_cekici',380,760,640,480,57,(1.02,1.08),(16,-16)),
 f3_aile=_p('f3_aile',120,830,864,608,65,(1.02,1.09)),
 f4_kepenk=_p('f4_kepenk',560,800,448,512,73,(1.08,1.0)),
 f4_dukkana=_p('f4_dukkan',0,880,384,480,73),
 f4_dukkanb=_p('f4_dukkan',620,770,448,480,73),
 f5_muayenea=_p('f5_muayene',0,690,448,544,49),
 f5_muayeneb=_p('f5_muayene',664,700,416,512,49),
 f5_erkek=_p('f5_erkek',304,690,448,576,41,(1.0,1.07)),
 f5_kadin=_p('f5_kadin',290,700,448,544,41,(1.175,1.155),(0,0),(-90,-90)),
 f5_cift=_p('f5_cift',330,600,640,576,41),
 f5_uc=_p('f5_uc',130,660,896,608,41,(1.07,1.01)),
 f5_dort=_p('f5_dort',80,680,960,576,41),
 f5_kontrol=_p('f5_kontrol',110,700,864,576,73,(1.0,1.08)),
 f6_kapi=_p('f6_kapi',380,680,544,544,57,(1.0,1.14)),
 f7_telefona=_p('f7_telefon',330,640,480,608,65),
 f7_telefonb=_p('f7_telefon',60,1300,448,448,65),
 f8_ucgen=_p('f8_ucgen',350,700,384,448,73,(1.02,1.09)),
 f8_ara112=_p('f8_ara112',340,600,448,576,65,(1.04,1.08),(-20,-72)),
 f8_acente=_p('f8_acente',230,630,576,640,65,(1.02,1.09)),
 f9_duzena=_p('f9_duzen',80,920,384,448,73,(1.02,1.09)),
 f9_duzenb=_p('f9_duzen',560,720,352,448,73,(1.02,1.09)),
 f10_cift=_p('f10_cift',300,730,576,480,65),
 f10_hamile=_p('f10_hamile',420,590,480,576,65,(1.0,1.05),(0,0),(-58,-58)),
 f10_el=_p('f10_el',440,780,512,544,49,(1.02,1.10)),
 f11_vapur=_p('f11_vapur',190,710,640,576,65,(1.0,1.07),(-16,16)),
 f11_masaa=_p('f11_masa',60,860,384,480,89,(1.0,1.09)),
 f11_masab=_p('f11_masa',640,840,384,448,89,(1.0,1.09)),
 f11_sahil=_p('f11_sahil',0,0,640,1136,73,(1.10,1.16),(-40,-40),end=0,s=1188/640),
 f12_bisiklet=dict(k='f12_bisiklet',x=0,y=714,w=1188.,W=1088,H=1280,T=65,seed=11,st=6,txt=None,end=0),      # the way rushes past below the trees: whole width, down to the lower edge, joined to the photo only at the top
 f12_cizgi=_p('f12_cizgi',400,830,672,864,65,(1.02,1.08)),
 f12_sofra=_p('f12_sofra',20,880,1024,448,105,(1.0,1.10)),
)
def satir(n):
    q=P[n]; return f"{n} {q['k']} {q['x']},{q['y']},{q['w']} {q['W']}x{q['H']}x{q['T']} {q['seed']} {q['st']} 24 {q['txt'] or 'y_'+n} {q['end']}"
if __name__=='__main__':
    import sys
    for n in sys.argv[1:] or P: print(satir(n))
