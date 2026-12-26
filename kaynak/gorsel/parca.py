# the parts of the photos that come to life: which photo, where (film pixels in the middle of the shot -> pixels of the 1188 px plate), size and length of the clip.   parca.py [names] = lines for bq.txt
#   name: (photo, film x0, film y0, W, H, pictures, (zoom start,end), (dx start,end), (dy start,end)[, seed], kb = down to which part of the height the left and right side show still background (halka in bolge.py))      the cut-out has the size it has in the film (1 clip pixel = 1.1 plate pixels)
CW,CH=1188,2112
def _p(k,x,y,W,H,T,z=(1.02,1.08),dx=(0,0),dy=(0,0),seed=11,st=4,txt=None,end=0,s=1.1,kb=(.5,.5),**e):
    kk=((1+(z[0]-1)*.6)*(1+(z[1]-1)*.6))**.5*1080/CW; cx=min(max(CW/2+sum(dx)/2,540/kk),CW-540/kk); cy=min(max(CH/2+sum(dy)/2,960/kk),CH-960/kk); X=(x-540)/kk+cx; Y=(y-960)/kk+cy
    w,h=W*s,H*s; X=min(max(X-(w-W/kk)/2,0),max(0,CW-w)); Y=min(max(Y-(h-H/kk)/2,0),max(0,CH-h)); return dict(k=k,x=round(X),y=round(Y),w=round(w,1),W=W,H=H,T=T,seed=seed,st=st,txt=txt,end=end,kb=kb,**e)      # e: bit = last picture of the clip that is used
def _q(k,x,y,W,H,T,kb,w=None,seed=11,st=4,**e): return dict(k=k,x=x,y=y,w=w or round(W*1.1,1),W=W,H=H,T=T,seed=seed,st=st,txt=None,end=0,kb=kb,**e)      # the same in pixels of the plate ; w=1188.: the whole width
P=dict(
 f1_berber=_p('f1_berber',350,590,480,448,57,(1.02,1.09),kb=(.6,.6)),
 f1_aile=_p('f1_aile',190,740,800,640,57,(1.10,1.02),kb=(.45,.6)),
 f1_araba=_p('f1_araba',632,560,448,640,57,(1.02,1.10),(-8,-76),kb=(.6,.6)),
 f2_cekici=_p('f2_cekici',340,715,704,512,57,(1.02,1.08),(16,-16),kb=(1,.48)),
 f3_aile=_p('f3_aile',120,830,864,608,65,(1.02,1.09),kb=(.5,.35)),
 f4_kepenk=_p('f4_kepenk',560,800,448,512,73,(1.08,1.0),kb=(0,.9)),
 f4_dukkana=_p('f4_dukkan',0,880,384,480,73,kb=(.4,.95)),
 f4_dukkanb=_p('f4_dukkan',620,770,448,480,73,kb=(1,.5)),
 f5_muayene=dict(k='f5_muayene',x=0,y=690,w=1188.,W=1088,H=928,T=49,seed=11,st=4,txt=None,end=0,kb=(.1,.1)),      # both in one picture: alone against the plain wall neither of them moved
 f5_erkek=_p('f5_erkek',304,690,448,576,41,(1.0,1.07),kb=(.55,.55)),
 f5_kadin=_p('f5_kadin',318,690,480,544,41,(1.175,1.155),(0,0),(-90,-90),kb=(.74,.74)),
 f5_cift=_p('f5_cift',240,600,672,576,41,kb=(.46,.66),bit=26),
 f5_uc=dict(k='f5_uc',x=0,y=692,w=1188.,W=1088,H=1056,T=41,seed=11,st=4,txt=None,end=0,kb=(.1,.1)),      # down to the table: with hands and spoon cut off at the edge nobody moved
 f5_dort=_p('f5_dort',80,655,960,864,41,kb=(.28,.22)),
 f5_kontrol=_p('f5_kontrol',110,652,864,576,73,(1.0,1.08),kb=(.6,.42)),
 f6_kapi=_p('f6_kapi',380,680,544,544,57,(1.0,1.14),kb=(.45,1)),
 f7_telefona=_p('f7_telefon',330,640,480,608,65,kb=(.75,.75)),
 f7_telefonb=_p('f7_telefon',60,1300,448,448,65,kb=(.2,1)),
 f8_ucgen=_p('f8_ucgen',350,652,384,448,73,(1.02,1.09),kb=(.45,.45)),
 f8_ara112=_p('f8_ara112',285,600,448,576,65,(1.04,1.08),(-20,-72),kb=(.6,.65)),
 f8_acente=_p('f8_acente',230,630,576,640,65,(1.02,1.09),kb=(.85,.55),bit=56),
 f9_duzena=_p('f9_duzen',80,920,384,448,73,(1.02,1.09),kb=(.7,.8)),
 f9_duzenb=_p('f9_duzen',560,720,352,448,73,(1.02,1.09),kb=(1,.5)),
 f10_cift=_q('f10_cift',228,761,704,544,65,(.55,.45)),
 f10_hamile=_q('f10_hamile',340,528,704,672,65,(.9,.7)),
 f10_el=_p('f10_el',440,780,512,544,49,(1.02,1.10),kb=(0,0,0)),
 f11_vapur=_q('f11_vapur',0,745,1088,608,65,(.1,.1),1188.),      # the whole width: all of the sea moves
 f11_masa=_q('f11_masa',0,832,1088,608,89,(.1,.1),1188.),
 f11_sahil=_p('f11_sahil',0,0,640,1120,73,(1.10,1.16),(-40,-40),end=0,s=1188/640),
 f12_bisiklet=dict(k='f12_bisiklet',x=0,y=714,w=1188.,W=1088,H=1280,T=65,seed=11,st=4,txt=None,end=0,kb=(0,0)),      # the way rushes past below the trees: whole width, down to the lower edge, joined to the photo only at the top
 f12_cizgi=dict(k='f12_cizgi',x=190,y=723,w=985.6,W=896,H=1024,T=65,seed=11,st=4,txt=None,end=0,kb=(1,.1)),      # with both raised hands and the pencil
 f12_sofra=dict(k='f12_sofra',x=0,y=878,w=1188.,W=1088,H=512,T=105,seed=11,st=4,txt=None,end=0,kb=(.22,0)),
)
def satir(n):
    q=P[n]; return f"{n} {q['k']} {q['x']},{q['y']},{q['w']} {q['W']}x{q['H']}x{q['T']} {q['seed']} {q['st']} 24 {q['txt'] or 'y_'+n} {q['end']} {'/'.join('%g'%v for v in q['kb'])}"
if __name__=='__main__':
    import sys
    for n in sys.argv[1:] or P: print(satir(n))
