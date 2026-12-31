# the parts of the photos that come to life: which photo, where (film pixels in the middle of the shot -> pixels of the 1188 px plate), size and length of the clip.   parca.py [names] = lines for bq.txt
#   name: (photo, film x0, film y0, W, H, pictures, (zoom start,end), (dx start,end), (dy start,end)[, seed], kb = down to which part of the height the left and right side show still background (halka in bolge.py))      the cut-out has the size it has in the film (1 clip pixel = 1.1 plate pixels)
CW,CH=1188,2112
def _p(k,x,y,W,H,T,z=(1.02,1.08),dx=(0,0),dy=(0,0),seed=11,st=4,txt=None,end=0,s=1.1,kb=(.5,.5),**e):
    kk=((1+(z[0]-1)*.6)*(1+(z[1]-1)*.6))**.5*1080/CW; cx=min(max(CW/2+sum(dx)/2,540/kk),CW-540/kk); cy=min(max(CH/2+sum(dy)/2,960/kk),CH-960/kk); X=(x-540)/kk+cx; Y=(y-960)/kk+cy
    w,h=W*s,H*s; X=min(max(X-(w-W/kk)/2,0),max(0,CW-w)); Y=min(max(Y-(h-H/kk)/2,0),max(0,CH-h)); return dict(k=k,x=round(X),y=round(Y),w=round(w,1),W=W,H=H,T=T,seed=seed,st=st,txt=txt,end=end,kb=kb,**e)      # e: bit = last picture of the clip that is used
def _q(k,x,y,W,H,T,kb,w=None,seed=11,st=4,**e): return dict(k=k,x=x,y=y,w=w or round(W*1.1,1),W=W,H=H,T=T,seed=seed,st=st,txt=None,end=0,kb=kb,**e)      # the same in pixels of the plate ; w=1188.: the whole width
P=dict(
 # replaced by f1_berberb (the straps tore off the apron when he turned): f1_berber=_p('f1_berber',350,590,480,448,57,(1.02,1.09),kb=(.6,.6),uzun=95,govde=dict(son=1440,cevre=[[(370,1015),(395,1005),(440,992),(480,975),(700,975),(735,1015),(765,1035),(785,1070),(797,1110),(801,1132),(815,1155),(832,1182),(841,1206),(844,1235),(847,1280),(841,1314),(832,1320),(800,1322),(770,1338),(742,1347),(751,1372),(753,1392),(747,1416),(758,1460),(770,1510),(775,1570),(376,1570),(384,1500),(393,1440),(376,1400),(388,1360),(398,1357),(388,1340),(380,1320),(370,1290)]])),      # he turns his chest by 60 px: straps and apron have to come along
 f1_berberb=_q('f1_berber',325,654,576,704,57,(.6,.9)),      # the same with chest, apron and folded arms inside: nothing that moves crosses the lower border
 f1_aile=_p('f1_aile',190,740,800,640,57,(1.10,1.02),kb=(.45,.6)),
 f1_araba=_p('f1_araba',632,560,448,640,57,(1.02,1.10),(-8,-76),kb=(.6,.6)),
 f2_cekici=_p('f2_cekici',340,715,704,512,57,(1.02,1.08),(16,-16),kb=(1,.48),don=dict(tepe=38,n=57)),      # later on he bows so far that the end of his sleeve leaves the clip
 f2_kedi=_q('f2_park',828,1656,512,512,97,(.9,.9),288.),      # the cat beside the parked car, made at almost twice the size (so are the two fires)
 f1_alev=_q('f1_yangin',400,200,512,480,57,(0,0,0),320.,alev=dict(sabit=[(0,375,512,480)],mer=(310,210),yari=(290,420,205,250),ic=.45,duvar=(405,130,440,300))),      # the burning pan of the strip YANGIN in film 1 ; border quite free: with a still border the fire froze
 f3_alev=_q('f3_yangin',262,271,512,512,41,(0,0,0),288.,alev=dict(sabit=[(0,440,512,512),(0,0,50,512),(440,0,512,512),(190,0,265,120)],mer=(240,300),yari=(250,330,275,300),ic=.6,duvar=(440,180,475,400))),      # the burning curtain of the strip YANGIN in film 3
 f3_aile=_q('f3_aile',0,855,1088,672,65,(.1,.1),1188.,dur=((240,1585,1010,2109),)),      # the table stands still
 f4_kepenk=_q('f4_kepenk',255,760,768,672,73,(.95,.85),gec=(0,0,0,1),don=dict(tepe=38,n=76),govde=dict(son=1960,cevre=[[(440,1335),(462,1355),(490,1382),(560,1428),(588,1440),(583,1470),(590,1560),(590,1690),(581,1725),(588,1760),(592,1800),(594,2109),(995,2109),(998,2045),(1012,2030),(1026,1980),(1031,1920),(1026,1868),(1040,1852),(1030,1830),(1008,1812),(983,1786),(965,1750),(952,1705),(944,1672),(965,1650),(973,1622),(966,1592),(950,1579),(950,1535),(961,1500),(967,1450),(973,1400),(975,1335)]])),      # with both arms and the hands on the shutter ; after picture 38 she turns to the camera and has another, younger face
 f4_duman=_q('f4_duman',185,1075,768,448,65,(0,0,0),duzle=(64.05,429.86,227.68,419.23,14.5),alev=dict(sabit=[(0,0,768,34),(0,0,22,448),(738,0,768,448),(0,436,768,448)],cam=[[(30,37),(483,46),(488,405),(24,433)],[(503,50),(724,51),(734,390),(506,400)]],on=[[(418.7,272.7),(525,270.7),(530,280.7),(566.7,333),(573,421.7),(488,421.7),(488,405.3),(460,405.3),(418.7,386)],[(527.7,269.3),(594,268.7),(600,293.3),(624,300),(650.7,328.3),(650.7,421.7),(506.7,421.7),(506.7,270.7)]])),      # the fire behind the shop window
 f4_dukkan=_q('f4_dukkan',0,822,1088,672,73,(.1,.1),1188.,gec=(0,0,0,1),durgun=[(435,606,625,672)],govde=dict(son=1830,cevre=[[(75,1390),(45,1440),(36,1480),(46,1540),(56,1600),(68,1660),(76,1700),(68,1716),(82,1727),(98,1733),(75,1790),(10,1840),(0,1870),(5,1900),(15,1960),(18,2050),(28,2058),(100,2030),(385,1920),(385,1800),(388,1720),(440,1715),(560,1715),(588,1690),(585,1660),(505,1600),(470,1605),(440,1622),(412,1630),(407,1600),(409,1565),(405,1530),(395,1500),(382,1460),(377,1420),(370,1390)],[(866,1390),(850,1440),(845,1480),(838,1530),(827,1558),(830,1578),(800,1585),(760,1590),(692,1593),(686,1640),(700,1660),(790,1695),(775,1800),(612,1795),(640,1822),(780,1838),(812,1830),(815,1900),(830,2109),(1188,2109),(1188,1390)]],yan=88,dur=[[(520,1556),(685,1556),(703,1600),(722,1640),(800,1690),(800,1845),(610,1845),(480,1800),(450,1720),(455,1640),(505,1600)]]),don=dict(tepe=44,n=74)),      # bag, hands and scales stand still, the top of the apple too ; after picture 44 he lifts his shoulder out of the clip, after 53 she throws her head back in a blur
 f5_muayene=dict(k='f5_muayene',x=0,y=690,w=1188.,W=1088,H=928,T=49,seed=11,st=4,txt=None,end=0,kb=(.1,.1),bit=41),      # from picture 42 on the hand uncovers an invented sign on the cuff; both in one picture: alone against the plain wall neither of them moved
 f5_erkek=_p('f5_erkek',304,690,448,576,41,(1.0,1.07),kb=(.55,.55)),
 f5_kadin=_p('f5_kadin',318,690,480,544,41,(1.175,1.155),(0,0),(-90,-90),kb=(.74,.74)),
 f5_cift=_p('f5_cift',240,600,672,576,41,kb=(.46,.66),bit=26),
 f5_uc=dict(k='f5_uc',x=0,y=692,w=1188.,W=1088,H=1056,T=41,seed=11,st=4,txt=None,end=0,kb=(.1,.1),bit=16,dur=((0,1858,285,2109),(0,1908,1188,2109)),sil=dict(doku=(30,812,832),
  yer=[(19,762,798,815,884),(20,767,788,845,878),(21,771,779,868,877),(22,775,770,898,877),(24,786,754,906,864),(27,800,727,926,839),(30,813,708,940,820),(34,816,707,948,812),(37,808,707,936,810)])),      # down to the table: with hands and spoon cut off at the edge nobody moved
 f5_dort=_p('f5_dort',80,655,960,864,41,kb=(.28,.22)),
 f5_kontrol=_p('f5_kontrol',110,652,864,576,73,(1.0,1.08),kb=(.6,.42)),
 f6_kapi=_q('f6_kapi',273,690,832,736,65,(.9,.9),gec=(0,0,0,1),uc=dict(x0=453,x1=479,y0=495,son=22),don=dict(tepe=24,n=48)),      # a thing with a label comes into his other hand from picture 24 on
 f7_telefon=_q('f7_telefon',0,656,1088,1120,65,(.1,.1),1188.,dur=((770,1950,1090,2109),(0,2040,1188,2109)),gec=(0,0,0,1)),      # the whole man with both hands and the phone
 f8_ucgen=_p('f8_ucgen',350,652,384,448,73,(1.02,1.09),kb=(.45,.45)),
 f8_ara112=_p('f8_ara112',285,600,448,576,65,(1.04,1.08),(-20,-72),kb=(.6,.65),don=dict(tepe=43,n=65)),      # later on the hand sinks so far that the wrist leaves the clip
 f8_acente=_p('f8_acente',230,630,576,640,65,(1.02,1.09),kb=(.85,.55),bit=56),
 f9_duzen=_q('f9_duzen',40,805,1024,768,65,(.1,.1),don=dict(tepe=60,n=83),bas=34,gec=(0,0,0,1)),      # before 34 his right arm comes up and would be cut off at the lower edge, after 58 his hand on her shoulder flies up: he turns to the camera laughing and back to her
 f10_cift=_q('f10_cift',228,761,704,544,65,(.55,.45),serbest=False,uzat=dict(son=1341,bas=(24,86),sol=(238,262),sag=(700,738),ust=[(238,1262),(320,1262),(345,1302),(738,1302)],alt=[(238,1341),(262,1496),(322,1500),(334,1400),(424,1408),(555,1424),(695,1428),(738,1341)],on=[[(328,1376),(355,1382),(424,1393),(477,1399),(555,1407),(617,1410),(695,1411),(690,1440),(690,1520),(200,1520),(213,1494),(226,1481),(240,1476.5),(262,1478),(290,1484),(306,1488)]])),      # the paper and the hands that hold it stand still
 f10_hamile=_q('f10_hamile',308,590,800,864,65,(.9,.45),dur=((0,0,322,2109),(0,0,1188,604))),
 f10_bebek=_q('f10_bebek',132,656,960,992,57,(.6,.1)),
 f11_vapur=_q('f11_vapur',0,745,1088,608,65,(.1,.1),1188.,bit=33,dur=((0,1435,295,1700),(1135,1395,1188,1700)),gec=(0,0,0,1)),      # the whole width: all of the sea moves ; after picture 33 she lifts her head fast and her hair is cut off at the shoulder: only the calm part, played slowly
 f11_masa=_q('f11_masa',0,895,1088,800,89,(.1,.1),1188.,dur=((150,1745,1190,2109),),don=dict(tepe=70,n=89)),      # both with their hands ; the table stands still
 # replaced by f11_yurub: f11_yuru=_q('f11_sahil',150,845,864,1152,73,(.6,.6),serbest=False),      # the camera stands still, the two walk away ; seen only from behind: in an earlier clip she turned her head fast and hair and cheek fell apart for a moment
 # the middle of f11_genis: f11_yurub=_q('f11_sahil',150,845,864,1152,73,(.1,.1),serbest=False),      # f11_yuru stood frozen in the middle of a step: free borders and a text that tells of the steps
 f11_genis=dict(k='f11_sahil',x=9.2,y=845,w=1161.6,W=1056,H=1152,T=73,seed=11,st=4,txt='y_f11_yurub',end=0,kb=(0,0),serbest=False,yum=14,dolu=('f11_yurub',4,1)),      # the camera walks behind them, so the ground runs towards it: f11_yurub made wider on both sides, no standing photo beside running ground
 f12_bisiklet=dict(k='f12_bisiklet',x=0,y=714,w=1188.,W=1088,H=1280,T=65,bit=54,seed=11,st=4,txt=None,end=0,kb=(0,0)),      # the way rushes past below the trees: whole width, down to the lower edge, joined to the photo only at the top
 f12_cizgi=dict(k='f12_cizgi',x=190,y=723,w=985.6,W=896,H=1024,T=65,
  # the father at the right edge turns away after a second and his mouth looks odd from behind: he keeps laughing as at the beginning
  kal=dict(kare=(0,15),cevre=[(896,496),(840,500),(790,518),(748,548),(722,592),(710,650),(700,712),(682,752),(668,796),(672,834),(694,856),(706,884),(712,934),(728,972),(762,994),(786,1006),(794,1024),(896,1024)]),
  seed=11,st=4,txt=None,end=0,kb=(1,.1)),      # with both raised hands and the pencil
 f12_sofra=dict(k='f12_sofra',x=0,y=878,w=1188.,W=1088,H=512,T=105,bit=92,seed=11,st=4,txt=None,end=0,kb=(.22,0)),
 f13_cekici2=_q('f13_cekici2',357,950,448,512,65,(.7,.7)),      # the driver: head, collar and the beginning of his shoulders ; arms and lorry stand still anyway
)
for n_ in 'f4_dukkan f5_muayene f5_dort f5_kontrol f8_ucgen f9_duzen f10_cift f10_bebek f11_vapur f11_masa f11_genis f12_bisiklet f12_sofra'.split(): P[n_]['net']=True      # scenes in which a quick movement made a face soft (netlik.py)
# quiet version of a scene: the same cut-out, but a description in which every head keeps its direction (hareket.S). A head that turned far or fast lost its face: hair and outline stayed, eyes, nose and mouth slid over it.
# What only cured a wrong movement of the old clip falls away with it (don, bit, bas, kal, net). The order fills the batches of bolge.py
#   name + s: from pure noise ; name + f: from the photo standing still (foto: how much noise is laid over it, bolge.fotodan). Where the description alone did not keep the heads still, only f helps
def sakin(n,son='s',seed=31,**e):
    q=P.pop(n); [q.pop(k_,None) for k_ in('don','bit','bas','kal','net')]; q.update(txt='y_s_'+n,seed=seed,**e); P[n+son]=q
def foton(n,s=.909375,son='f',**e): sakin(n,son,st=3,foto=s,**e)
sakin('f5_kontrol'); sakin('f5_cift',bit=26); sakin('f3_aile',bit=44)      # later on he turns to the camera ; later on she turns and looks down
foton('f8_ucgen',.975,bit=63)      # at the very end he looks down
for n_ in 'f5_dort f5_muayene f2_cekici f4_kepenk f9_duzen f10_cift'.split(): foton(n_)
# name + g: second try, another seed and mostly foto .975: with .909375 these scenes stood almost as still as the photo
foton('f5_kadin',son='g',seed=33)      # with .975 she closed her eyes for a second
foton('f1_araba',.975,'g',seed=35,bit=46)      # then a gust blows her hair about
foton('f12_cizgi',.975,'g',seed=35,bit=50)      # then the father turns away
foton('f12_sofra',.975,'g',seed=35); foton('f10_bebek',.975,'g',seed=35); foton('f11_vapur',.975,'g',seed=35)
foton('f13_cekici2',.975,'g',seed=35); foton('f11_masa',.975,'g',seed=35); foton('f4_dukkan',.975,'g',seed=35,bit=60,ters=True)      # backwards: she listens to the old man, then she begins to smile
# a small part of a finished clip that went wrong is made anew, everything around it is given (icyama.py): name -> (clip, column, row, (x0,y0,x1,y1) in cells of 32 pixels), size, seed, text
IC={f'f11_sac{i}':(('f11_yurub',0,0,(3,1,13,13)),576,544,23+i,'y_f11_yuru') for i in (1,2)}      # a lock of her hair blew over her cheek and melted: her hair hangs quietly
# f12_bisiklet: the girl turned her head to her father and then down, both fast. Only her head and her hair are made anew, she looks ahead all the time ; bicycle, way and father stay. She comes nearer: another place in every time cell
BAS_=[(x0-1,y0-2,x1-1,y1-2) for x0,y0,x1,y1 in ((10,5,19,21),(9,5,18,21),(8,5,18,21),(8,5,17,22),(7,5,17,22),(5,4,16,22),(4,4,15,22),(3,4,15,22))]
IC['f12_bas2']=(('f12_bisiklet',1,2,BAS_),704,768,42,'y_s_f12_bisiklet')
YER_=dict(f11_yurub=(150,845,1.1),f12_bisiklet=(0,714,1188/1088))      # where the clip lies on the plate: x, y, size of its pixels
for n_,(ic_,W_,H_,s_,t_) in IC.items(): x_,y_,m_=YER_[ic_[0]]; P[n_]=dict(k='-',x=round(x_+ic_[1]*32*m_,1),y=round(y_+ic_[2]*32*m_,1),w=round(W_*m_,1),W=W_,H=H_,T=73 if n_[:3]=='f11' else 65,seed=s_,st=4,txt=t_,end=0,kb=(0,0),ic=ic_)
P['f12_base']=dict(P['f12_bas2'],st=3,foto=.421875,yol='f12_basyol',seed=43)      # f12_bas2: she still turned to her father. Here the model starts from her head of the photo on her moving body (basyol.py) and only finishes it; with foto .725 a trace of the old helmet came back

# film 14: both faces with the helmets ; the driver in the cab (the arm of the machine turns in kurgu/makine14.py) ; the strips as a whole (1188 px wide plates)
P.update(f14_ekip=_q('f14_ekip',0,960,1088,608,97,(.5,.5),w=1188.),f14_sofor=_q('f14_makine',432,1424,512,512,65,(.5,.5),w=384.),
 f14_firtina=_q('f14_s_firtina',0,0,1088,512,57,(.5,.5),w=1188.),f14_yangin=_q('f14_s_yangin',0,0,1088,512,49,(.5,.5),w=1188.),f14_hirsiz=_q('f14_s_hirsiz',0,0,1088,512,33,(.5,.5),w=1188.))
for _k,_s in (('f14_firtina',2.5),('f14_yangin',1.9),('f14_hirsiz',1.3)): P[_k]['sure']=_s      # seconds the strip is in sight
P['f14_sofor'].update(bas=22,bit=64,sure=4.,serbest=False)      # before that his hands wander to the wheel and it loses its shape ; then he holds it and slowly looks up to the bucket
foton('f14_ekip',.975,'g',seed=35)
P['f14_ekiph']=dict(P.pop('f14_ekipg'),seed=52,bit=78,ters=True)      # seed 35: both looked down and stopped smiling. This one runs backwards: he listens, says something, then he begins to smile
# the three workers: both photos halves with the faces and the hands on the shoulders ; calm (starts from the photo)
P['f14_isci']=_q('f14_isci',0,720,1088,640,97,(.35,.35),w=1188.); foton('f14_isci',.975,'g',seed=35)
def satir(n):
    q=P[n]; return f"{n} {q['k']} {q['x']},{q['y']},{q['w']} {q['W']}x{q['H']}x{q['T']} {q['seed']} {q['st']} 24 {q['txt'] or 'y_'+n} {q['end']} {'/'.join('%g'%v for v in q['kb'])}"
if __name__=='__main__':
    import sys
    for n in sys.argv[1:] or P: print(satir(n))
