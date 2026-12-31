# scores of the twelve films (music + effects), one function per film
import sys; sys.path.insert(0,'/opt/ad/audio')
from music import *
from snd2 import *
from scores import stabs,lamps
def bed(m,t,d,c,pd=1.,st_=66,cut=1250,a=.12,r=.35):
    r_,v=CH[c]; m.pad(t,d,v,pd,cut,a,r).ch('str',t,d+.1,[v[0],v[1],v[2]+12],st_,0); return r_,v
def ticks(f,ts,g=.18): [f.add(click(3000,.02,50+i,900),t,g) for i,t in enumerate(ts)]
def A1():
    D=28.75; m=Mu(D); f=Mix(D); b=.625
    f.add(rain(2.55,1,.4),0,.60).add(road(2.5),0,.42).add(road(1.3,82),1.2,.60); f.add(heart(),0.02,.75).add(heart(),1.27,.85).add(riser(1.25,14),1.25,.50).add(skid(.62),1.88,.80)
    m.pad(0,2.4,(38,45,50,53),1.,520,.05,.2); [m.n('piz',k*b/2,.25,(62,62,65,62,64,62,61,62)[k],52+k*5) for k in range(8)]; m.ch('trm',0,2.4,(50,57),58)
    f.add(crash(),2.5,1.05).add(rain(2.6,7,.6),2.5,.75).add(tone(93,2.2,.4,.018),2.6).add(heart(),4.2,.5); m.n('pno',3.75,1.6,69,56).n('pno',4.375,1.4,65,54).pad(3.4,1.6,(38,50,57),.8,480,.7,.3)
    f.add(rain(2.55,9,.5),5.,.70).add(thunder(3.3,3,.8),5.14,.95).add(thunder(2.2,12,.3),6.62,.5).add(riser(1.15,15),6.33,.40)
    for d in(.95,1.01,1.09,1.14,1.25,1.31): f.add(relay(False),5+d,.34).add(buzz(.09),5+d,.30)
    f.add(powerdown(1.),6.36,.65)
    m.pad(5.,2.4,(50,57,62,65),1.,760,.2,.2).ch('str',5.,2.4,(50,57,62),60).n('pno',5.3,1.2,74,76).n('pno',5.3,2.,50,74).n('pno',5.95,1.2,77,74).n('pno',6.55,1.2,76,72)
    stabs(m,f,7.5,b); f.add(shelffall(),7.5,.60).add(rumble(b*1.5),7.5,1.25).add(fire(b*1.6),7.5+b,1.25).add(water(b*1.4,8),7.5+2*b,2.6).add(rain(b*1.3,5,.6),7.5+2*b,.55).add(heart(),7.5+3*b,1.15)
    f.add(whoosh(.9,250,6000,21,.75),9.42,.50); lamps(f,[10.12],.55); f.add(ding(1174.7,1.8),10.16,.18)
    for t,d,c in [(10.,2.5,'D'),(12.5,2.5,'Bm'),(15.,2.5,'G'),(17.5,2.5,'A'),(20.,1.25,'G'),(21.25,1.25,'As'),(22.5,1.25,'D')]:
        r,v=bed(m,t,d,c); q=d/2.5; m.bass(t,d*.48,r,.9).bass(t+d*.5,d*.23,r,.8).bass(t+d*.75,d*.23,r+7 if r<44 else r-5,.8); m.arp('pno',t,2.5 if d>2 else 1.25,v,(0,1,2,3,2,1,2,3) if d>2 else (0,1,2,3),72,12,8 if d>2 else 4)
    for t,p in((10.05,78),(11.25,81),(12.5,83),(13.75,81),(15.,79),(16.25,83),(17.5,81),(18.75,85)): m.n('vib',t,1.2,p-12,66).n('pno',t,1.3,p,80)
    m.beat(12.5,1,2.5,kp=(0,2),cp=(),hats=8,g=.62).beat(15.,2,2.5,g=.85); [m.kick(20+k*b,.7) for k in range(4)]; [m.add(clap(9),20+k*b/2,.18+.05*k) for k in range(4,8)]
    f.add(birds(2.4,12,2.),12.5,.55).add(birds(4.9,14,2.6),15.,.60).add(whoosh(.6,300,4800,31),12.2,.22).add(whoosh(.6,300,4800,32),14.72,.18).add(whoosh(.7,250,5600,33),17.15,.28).add(relay(True),18.05,.5).add(whoosh(1.7,250,4200,35,.8),20.05,.22)
    for i in range(26): t=20.10+i*(1.95*.92)/26; f.add(relay(True),t,.20+.010*i); m.n('mar',t,.3,(67,71,74,79,83,86,91)[i*7//26]+(0,4,7)[i%3]-5,50+i,0)
    f.add(riser(1.3,16),20.6,.30).add(impact(2.2,90,38,18,.5),21.95,.55); m.ch('pno',21.95,1.7,(50,57,62,66,69,74),96,0); f.add(ding(1567.98,1.8),21.97,.16)
    end(m,f,23.75,D,'D'); return finish('01-tanitim',m,f,1.,1.,[(2.42,3.7,.12)],auto=[(0,2.47,.66),(5.,7.46,.80)])
def A2():
    D=17.5; m=Mu(D); f=Mix(D); b=.625
    f.add(rain(2.55,1,.4),0,.62).add(road(1.3),0,.38).add(road(1.35,83),1.18,.75).add(heart(),0.02,.75).add(sub(.9,33),.55,.45).add(riser(1.25,14),1.25,.50).add(skid(.88),1.62,.85); [f.add(whoosh(.5,200,1500,70+i,.5),.25+i*.85,.22) for i in range(3)]
    m.pad(0,2.4,(38,45,50,53),1.,520,.05,.2); [m.n('piz',k*b/2,.25,(62,62,65,62,64,62,61,62)[k],52+k*5) for k in range(8)]; m.ch('trm',0,2.4,(50,57),58)
    f.add(crash(24),2.5,1.05).add(rain(2.6,7,.6),2.5,.45).add(tone(93,2.,.4,.018),2.6).add(riser(1.0,17),4.0,.36); m.n('pno',3.125,1.8,69,70).n('pno',3.125,2.,50,70).n('pno',3.75,1.4,74,78).n('pno',3.75,1.4,57,66).pad(3.2,1.75,(50,57,62,65),1.,800,1.2,.12).ch('str',3.7,1.25,(50,57,62),64)
    for t,d,c in [(5.,2.5,'Dm'),(7.5,2.5,'Bb'),(10.,1.25,'F'),(11.25,1.25,'C')]:
        r,v=bed(m,t,d,c,st_=70,a=.10,r=.3)
        for k in range(int(round(d/(b/2)))): m.bass(t+k*b/2,b/2*.86,r if r>35 else r+12,.80 if k%4 else 1.)
        for k in range(int(round(d/(b/4)))): m.syn.add(pluck(v[(0,2,1,3,2,1,3,2)[k%8]]+12,.36,1.+.04*k,(-.4 if k%2 else .4)),t+k*b/4,.30)
        m.ch('pno',t,d,[r+12]+list(v),76,0)
    m.beat(5.,1,2.5,g=.85).beat(7.5,2,2.5,g=1.); f.add(whoosh(.7,250,5200,33),4.62,.40).add(street(2.5),5.,.5).add(buzz(.8),5.6,.10).add(whoosh(.6,300,6000,34),7.2,.40).add(impact(1.6,85,40,19,.3),7.5,.35).add(birds(4.5,31,1.6),7.7,.4)
    for i,p in enumerate((70,72,74,77,79,81,84)): t=8.05+.5*i; m.n('mar',t,.5,p,88,0).n('vib',t,.8,p,62,0); f.add(click(3000,.02,50+i,900),t,.18)
    f.add(riser(1.2,16),11.3,.30); end(m,f,12.5,D,'D'); return finish('02-kasko',m,f,1.,1.,[(2.42,3.1,.10)],auto=[(0,2.47,.66)])
def A3():
    D=19.; m=Mu(D); f=Mix(D); b=.75
    f.add(lp(rain(3.8,2,.7),1100),0,1.7).add(clink(),.55,.22)
    for d,g in((1.42,.5),(1.48,.7),(1.56,.5),(1.61,.7),(1.72,.4),(1.78,.6)): f.add(relay(False),d,g*.6).add(buzz(.10),d,.35)
    f.add(relay(False),1.84,.8).add(powerdown(1.),1.84,.55).add(thunder(2.6,9,.35),2.42,.75)
    m.pad(0,3.7,(38,50,57,62),1.,640,.2,.3).n('pno',.15,2.,69,66).n('pno',.15,2.6,50,62).n('pno',.9,2.,67,60).n('pno',1.65,2.,65,58).n('pno',2.25,1.4,74,74).n('pno',2.625,1.4,76,72).n('pno',2.25,1.6,57,62).ch('trm',1.9,1.8,(50,57,62),52); f.add(heart(),2.25,.6).add(riser(.9,15),2.82,.34)
    stabs(m,f,3.75,b); f.add(shelffall(),3.75,.62).add(rumble(b*1.5),3.75,1.25).add(water(b*1.4,8),4.5,2.6).add(rain(b*1.3,5,.6),4.5,.55).add(fire(b*1.5),5.25,1.25).add(thunder(3.,6,1.),6.10,1.05).add(wind(1.2,14,700),5.95,1.1)
    f.add(rain(2.6,9,.6),6.7,.80).add(thunder(3.,3,.8),6.86,.95).add(heart(),7.5,.55); m.pad(6.75,1.5,(38,50,57,65),1.,600,.1,.3).n('pno',7.5,1.,69,60)
    lamps(f,[8.25],.7); f.add(whoosh(1.1,220,5600,21,.7),7.75,.42).add(ding(1396.9,1.8),8.3,.18).add(swell(1.5,65),6.95,.55)
    for t,d,c in [(8.25,2.25,'F'),(10.5,1.5,'Dm'),(12.,1.5,'Bb'),(13.5,.75,'C')]:
        r,v=bed(m,t,d,c,1.05,68,1300,.10); m.bass(t,d*.95,r if r>34 else r+12,.85); k=int(round(d/.375)); m.arp('pno',t,d,v,(0,1,2,3,2,1)[:k] if k<=6 else (0,1,2,3,2,1),72,12,k if k<=6 else 6)
    for t,p in((8.3,81),(9.,84),(9.75,82),(10.5,81),(11.25,77),(12.,82),(12.75,81),(13.5,79)): m.n('pno',t,1.3,p,78)
    m.beat(9.75,1,3.,kp=(0,2),cp=(1,3),hats=8,g=.70); m.kick(12.75,.7).kick(14.0,.45); m.add(clap(3),13.5,.5); [m.add(hat(k),12.75+k*.375,.8) for k in range(4)]
    for i,p in enumerate((69,72,74,77,79,81)): t=9.75+.75*i; m.n('cel',t,.8,p,84,0).n('mar',t,.5,p,78,0); f.add(click(3000,.02,50+i,900),t,.16)
    f.add(clink(2600),11.5,.26).add(clink(3100),12.4,.18); end(m,f,14.25,D,'F'); return finish('03-konut',m,f,auto=[(0,3.72,.80),(6.78,8.2,.85)])
def A4():
    D=17.5; m=Mu(D); f=Mix(D); b=.625
    f.add(buzz(2.4)*.5,0,.35)
    for t,g in((.42,.6),(.62,.45),(1.18,1.),(1.38,.7),(1.95,1.),(2.15,.6)): f.add(spark(.5,int(t*100)),t,.55*g)
    m.pad(0,2.4,(38,45,50,53),1.,560,.05,.12).ch('trm',0,2.4,(50,57),60); [m.n('piz',k*b/2,.25,(62,65,64,62,69,65,64,61)[k%8],58+k*4) for k in range(8)]; f.add(riser(1.2,14),1.28,.40).add(heart(),.02,.6).add(heart(),1.27,.7)
    f.add(impact(2.4,88,36,27,.45),2.5,.80).add(fire(2.6),2.5,1.0).add(whoosh(1.1,180,2600,30,.35),2.45,.55); m.pad(2.5,2.4,(38,50,57,62),1.,760,.2,.3).n('pno',2.75,1.6,74,78).n('pno',3.43,1.4,77,78).n('pno',4.06,1.2,76,76).n('pno',2.75,2.2,50,72).ch('str',2.5,2.4,(50,57,65),62); f.add(riser(.9,16),4.05,.26)
    f.add(kepenk(1.7),4.85,.75).add(birds(3.6,41,2.4),5.1,.6).add(ding(1174.7,1.6),6.6,.12)
    for t,d,c in [(5.,2.5,'G'),(7.5,1.25,'Em'),(8.75,1.25,'C'),(10.,1.25,'G'),(11.25,1.25,'D')]:
        r,v=bed(m,t,d,c,st_=68,a=.10)
        for k in range(int(round(d/b))): m.bass(t+k*b,b*.8,r,.95 if k%2==0 else .75)
        m.arp('pno',t,d,v,(0,1,2,3,2,1,2,3) if d>2 else (0,1,2,3),72,12,8 if d>2 else 4)
    m.beat(5.,1,2.5,kp=(0,2),cp=(),g=.7).beat(7.5,2,2.5,g=.9)
    for i,p in enumerate((67,71,72,74,76,78)): t=6.875+.9375*i; m.n('mar',t,.5,p,88,0).n('vib',t,.9,p,64,0); f.add(click(3000,.02,50+i,900),t,.18)
    for t,p in((5.,83),(6.25,79),(7.5,76),(8.75,79),(10.,83),(11.25,81)): m.n('pno',t,1.2,p,78)
    f.add(street(3.7,45),8.75,.35).add(ding(2093,.9),9.3,.12); end(m,f,12.5,D,'G'); return finish('04-isyeri',m,f,auto=[(0,2.47,.80)])
def A5():
    D=18.; m=Mu(D); f=Mix(D); q=.375; ts=(0,2.25,3.75,5.25,6.75,8.25,9.75)
    for t,d,c in [(0,2.25,'F'),(2.25,1.5,'Dm'),(3.75,1.5,'Bb'),(5.25,1.5,'F'),(6.75,1.5,'C'),(8.25,1.5,'Dm'),(9.75,1.5,'Bb'),(11.25,1.5,'Gm'),(12.75,.75,'C')]:
        r,v=bed(m,t,d,c,.8,58,1100,.06 if not t else .12,.35); r=r if r>34 else r+12; k=int(round(d/q)); m.arp('gtr',t,d,v,((0,2,1,3,2,1,3,2)*2)[:k],70,12,k); m.n('pno',t,d,r+12,66).bass(t,q*1.8,r,.8).bass(t+2*q,q*1.8 if d>1 else q*.9,r,.65)
    for t,p in((.375,72),(.75,77),(1.5,81),(2.25,81),(3.,77),(3.75,82),(4.5,81),(5.25,84),(6.,81),(6.75,79),(7.5,84),(8.25,81),(9.,86),(9.75,82),(11.25,82),(12.75,79)): m.n('pno',t,1.1,p,78).n('cel',t,.9,p,56)
    m.beat(2.25,2,3.,kp=(0,2),cp=(1,3),hats=8,g=.72).beat(8.25,1,3.,g=.78); m.kick(11.25,.7).kick(12.,.6).kick(12.75,.6); m.add(clap(4),12.,.45); [m.add(shaker(k),k*q,.45) for k in range(1,6)]
    for i,t in enumerate(ts[1:6]): f.add(whoosh(.38,320,5200,80+i,.55),t-.18,.34); m.n('mar',t+.06,.6,(74,77,79,81,84)[i],92,0)
    f.add(birds(1.5,51,2.6),2.3,.5).add(street(1.5,52),3.75,.5).add(gull(5),5.35,.30).add(sea(1.5,53),5.25,.35).add(clink(2700),7.0,.30).add(birds(1.5,54,3.),8.25,.6)
    ticks(f,[9.75+.75*i for i in range(5)],.14); [m.n('mar',9.75+.75*i,.5,p,82,0).n('vib',9.75+.75*i,.8,p,58,0) for i,p in enumerate((70,74,77,79,84))]
    end(m,f,13.5,D,'F'); return finish('05-saglik',m,f)
def A6():
    b=5/12; t0=6*b; t1=32*b; e=38*b; D=e+5.; m=Mu(D); f=Mix(D)
    f.add(street(2.6,61),0,.5)
    for t,k in((.30,1.),(.85,.94),(1.32,1.06),(1.70,.98),(1.98,1.03),(2.20,.96)): f.add(zil(.30 if t<1.2 else .20,112*k,int(t*50)),t,.85).add(relay(True),t,.35)
    m.pad(0,2.45,(38,50,57,62),1.,680,.05,.1); [m.n('piz',k*b/2,.2,(62,65,62,69,62,65,70,69,62,74,73,69)[k],56+k*3) for k in range(12)]; f.add(riser(1.1,14),1.38,.36).add(impact(1.8,84,40,18,.4),t0,.55)
    seq=[('G',4),('Em',4),('C',4),('D',4),('G',4),('C',4),('D',2)]; t=t0; n=0
    for j,(c,k) in enumerate(seq):
        d=k*b; r,v=bed(m,t,d,c,.85+.03*j,60+2*j,1000+110*j,.08,.25)
        for i in range(k*2): m.bass(t+i*b/2,b/2*.84,r,.9 if i%2==0 else .62)
        for i in range(k*2): m.syn.add(pluck(v[(0,2,1,3,2,1,3,2)[i%8]]+12,.34,1.+.06*j,(-.4 if i%2 else .4)),t+i*b/2,.26)
        for i in range(k):
            tt=t+i*b; f.add(relay(True),tt,.62); p=v[(0,1,2,3)[i]]+(12 if n<16 else 24); m.n('mar',tt,.45,p,84+n//3,0).n('vib',tt,.7,p,60+n//2,0); n+=1
            if j or i%2==0: m.kick(tt,.55+.04*j)
            if j>=2 and i%2: m.add(clap(i),tt,.42+.03*j)
            m.add(hat(n),tt+b/2,.55+.05*j)
        t+=d
    f.add(riser(1.9,16),t1-1.95,.40).add(impact(2.6,92,38,18,.55),t1,.85).add(whoosh(.9,250,6500,31,.7),t1-.02,.55).add(ding(1567.98,2.),t1+.75,.26).add(boom(2.2,48),t1+.75,.5)
    m.ch('pno',t1,2.4,(43,55,62,67,71,74),104,0).ch('str',t1,2.45,(55,62,71,79),86,0).ch('hrn',t1,2.2,(55,62),84,0).pad(t1,2.45,CH['G'][1],1.1,1500,.03,.3); [m.n('vib',t1+.75+i*b/2,1.2,p,80-3*i,0).n('cel',t1+.75+i*b/2,1.2,p,70,0) for i,p in enumerate((79,83,86,91))]
    end(m,f,e,D,'G'); return finish('06-26-sirket',m,f)
def A7():
    B=13/24; D=27*B; m=Mu(D); f=Mix(D); a,bb,e=7*B,12*B,18*B; hit=.5+4*B+.44
    [f.add(tick(k%2==0),max(0.,.5-B/2+k*B/2),.50 if k%2==0 else .30) for k in range(12)]
    for i in range(5): t=.5+B*i; f.add(paper(.42,33+i),t+.02,.75).add(flap(i+3),t+.40,.55).add(sub(.7,33),t+.40,.16+.05*i); m.n('pno',t,.9,(57,60,57,60,56)[i],64+i*6,0).n('piz',t,.3,(69,72,69,72,68)[i],70+i*5,0).n('piz',t+B/2,.3,64,56,0)
    m.pad(0,a-.1,(45,52,57,60),1.,620,.05,.3).ch('trm',.5,3.2,(57,64),54); f.add(riser(1.0,14),hit-1.05,.30).add(impact(2.4,82,33,17,.35),hit,.80).add(boom(2.6,40),hit,.5)
    m.pad(a,5*B-.05,(41,53,57,60),1.,560,.2,.4).ch('str',a,5*B,(53,57,60),56).n('pno',a+.25,1.4,72,68).n('pno',a+.85,1.4,69,70).n('pno',a+.85,1.8,41,66).n('pno',a+1.6,1.,68,62)
    f.add(street(5*B,71),a,.75).add(road(1.6,73)*np.linspace(1,.2,n_(1.6))[:,None],a,.30).add(relay(True),a+.05,.5).add(relay(False),a+.85,.7).add(powerdown(1.),a+.85,.50).add(whoosh(.7,250,5000,21,.7),bb-.45,.32)
    [f.add(tick(True),a+q,g) for q,g in ((.02,.42),(.85,.30),(1.60,.46),(2.08,.30),(2.34,.34))]      # the countdown in the traffic light: 3, 2, 1
    f.add(ringback(.9),bb+.10,.38).add(clink(2800),bb+1.2,.16).add(pen(.7,46),bb+1.9,.55)
    for t,d,c in((bb,3*B,'Fa'),(bb+3*B,3*B,'G')):
        r,v=bed(m,t,d,c,cut=1200); [m.bass(t+k*B,B*.8,r,.9 if k%2==0 else .75) for k in range(3)]; m.arp('pno',t,d,v,(0,1,2,3,2,1),70,12,6); [m.kick(t+k*B,.6 if k else .8) for k in range(3)]; m.add(clap(1),t+B,.5)
    m.n('pno',bb+.25,1.2,81,76).n('pno',bb+.80,1.2,84,80).n('pno',bb+3*B,1.2,83,78).n('pno',bb+4.5*B,.9,86,80); f.add(riser(.8,16),e-.85,.24); end(m,f,e,D,'C'); return finish('07-police-yenileme',m,f,auto=[(0,hit-.03,.80)])
def A8():      # the crash is seen coming: engines, tyres, bang at 1.25 ; the phone of step 3 unfolds before the first photo
    D=26.875; m=Mu(D); f=Mix(D); b=.625; ts=[3.75,7.5,10.625,15.,18.75,21.875]; X=1.25
    f.add(street(21.8,81),0.,.55).add(whoosh(1.15,180,1500,51,.8),.02,.50).add(whoosh(.95,240,2100,52,.7),.22,.42).add(skid(.52,53) if 'skid' in globals() else whoosh(.5,900,2600,53,.5),X-.50,.62).add(crash(25),X,.92).add(tone(93,2.,.3,.014),X+.1).add(sub(1.1,30,1.),X,.42); m.pad(X+.3,2.1,(38,50,57,62),1.,620,.5,.2).n('pno',X+.625,1.5,69,72).n('pno',X+.625,1.8,50,70).n('pno',X+1.25,1.2,65,66); f.add(riser(.9,14),2.80,.32)
    C=['Dm','Bb','Gm','A','Bb']
    for i,(t,t2) in enumerate(zip(ts[:-1],ts[1:])):
        d=t2-t; r,v=CH[C[i]]; r=r if r>35 else r+12; m.pad(t,d,v,.9,980,.1,.3).ch('str',t,d+.05,[v[0],v[1],v[2]+12],58,0); nb=int(round(d/b))
        for k in range(nb*2): m.n('pno',t+k*b/2,.28,(r+12,r+24)[k%2],62+(10 if k%4==0 else 0)); m.n('piz',t+k*b/2,.22,v[(0,2,1,3)[k%4]]+12,56) if k%2 else None
        for k in range(nb): m.bass(t+k*b,b*.8,r,.9 if k%2==0 else .7); m.kick(t+k*b,.72) if k%2==0 else m.add(clap(k),t+k*b,.42); m.add(hat(k),t+k*b+b/2,.7); m.add(shaker(k),t+k*b,.5)
        f.add(whoosh(.42,350,5600,60+i,.55),t-.20,.48).add(impact(1.5,86,42,70+i,.25),t+.08,.32); p=(74,77,79,81,82)[i]; m.n('mar',t+.2,.6,p,92,0).n('vib',t+.2,1.2,p,72,0).n('cel',t+.2,1.,p+12,66,0)
    m.ch('pno',20.625,1.2,(48,60,64,67),70,0)
    for k in range(6): t=3.75+k*b; f.add(relay(True),t+.01,.55).add(relay(False),t+.32,.38)
    f.add(clack(9,.8),5.35,.5).add(ringback(.9),8.60,.38).add(ringback(.6),9.97,.36)
    P=ts[2]; f.add(whoosh(.7,500,2600,71,.35),P+.70,.20).add(clack(12,.7),P+1.49,.42).add(click(1900,.03,77,700),P+1.53,.30).add(shutter(),P+2.65,.85).add(shutter(),P+3.45,.70)      # the same moments as T1 and CEK in kurgu/sahne8.py
    Q=ts[3]; [f.add(pen(l,44+k),Q+a,.95) for k,(a,l) in enumerate(((.33,.24),(.62,.80),(1.50,.26),(1.81,.32),(2.20,.44),(2.70,.15),(2.90,.15),(3.09,.62)))]      # the strokes of the pen in kurgu/sahne8.py
    f.add(ringback(1.),ts[4]+.98,.38).add(birds(3.,83,1.6),ts[4]+.08,.4).add(riser(.9,16),ts[5]-.95,.24)
    end(m,f,ts[5],D,'D'); return finish('08-kaza-aninda',m,f,1.,1.,[(0.,1.,.3)])
def A9():
    D=17.5; m=Mu(D); f=Mix(D); b=.625
    f.add(rumble(2.6),0,1.35).add(rattle(2.3),.05,1.5).add(creak(.8,300),.35,.8).add(creak(.7,340,28),1.35,.7).add(shelffall(93,1.9),.55,.42).add(sub(2.2,28,1.),0,.8)
    m.ch('trm',0,2.45,(50,53,57),70).pad(0,2.4,(38,45,50,53),1.,480,.05,.15); [m.n('low',k*b/2,.28,(38,38,41,38,39,38,41,44)[k],84+k*3,0) for k in range(8)]; f.add(riser(1.1,14),1.38,.36)
    f.add(impact(2.4,80,34,17,.3),2.5,.55)
    r,v=bed(m,2.5,2.5,'D',.95,62,1050,.25,.5); m.n('pno',2.8,1.8,74,74).n('pno',3.425,1.8,78,74).n('pno',4.05,1.4,81,74).n('pno',2.8,2.2,50,68).bass(2.8,2.,38,.6); f.add(birds(2.4,91,2.2),2.6,.5).add(street(2.5,92),2.5,.35)
    m.pad(5.,3.7,(43,55,62,65),1.,760,.3,.4).ch('str',5.,3.75,(55,62,65),58).n('pno',5.25,1.6,70,72).n('pno',5.875,1.6,74,74).n('pno',5.875,2.,43,68).n('pno',6.75,1.5,72,64).n('pno',7.5,1.2,69,60); [f.add(clink(k),t,g) for k,t,g in((2500,5.3,.30),(3300,6.1,.22),(2900,7.3,.18))]; f.add(wind(3.7,94,400),5.,.35).add(riser(.9,15),7.85,.24)
    for t,d,c in [(8.75,1.25,'G'),(10.,1.25,'D'),(11.25,1.25,'A')]:
        r,v=bed(m,t,d,c,1.,66,1250,.10); [m.bass(t+k*b,b*.8,r,.9 if k==0 else .7) for k in range(2)]; m.arp('pno',t,d,v,(0,1,2,3),74,12,4)
    for t,p in((8.8,79),(9.45,83),(10.05,81),(10.7,78),(11.3,81),(11.9,85)): m.n('pno',t,1.2,p,80).n('vib',t,1.,p-12,60)
    m.beat(8.75,1,2.5,g=.75); m.kick(11.25,.7).kick(11.875,.5); m.add(clap(2),11.5625,.4); f.add(clink(3000),9.6,.22).add(clink(2700),10.6,.20); end(m,f,12.5,D,'D'); return finish('09-dask',m,f,auto=[(0,2.47,.85)])
def lull(m,t,d,c,q=.375,g=1.,bx=True):
    r,v=bed(m,t,d,c,.8*g,54,980,.35 if t else .1,.6); r=r if r>34 else r+12; k=int(round(d/q)); m.arp('gtr',t,d,v,((0,2,1,3,2,1)*4)[:k],60,12,k).n('pno',t,d,r+12,60).bass(t,d*.9,r,.5)
    if bx: [m.n('box',t+j*q,.8,v[(3,1,2,1,3,2)[j%6]]+24,52+(8 if j%3==0 else 0)) for j in range(k)]
    return v
def A10():
    D=16.; m=Mu(D); f=Mix(D)
    for t,d,c in [(0,1.5,'F'),(1.5,1.5,'Dm'),(3.,1.5,'Bb'),(4.5,1.5,'C'),(6.,1.5,'F'),(7.5,1.5,'Gm'),(9.,1.5,'Bb'),(10.5,.75,'C')]: lull(m,t,d,c)
    for t,p,d in((.375,72,.8),(1.125,77,.8),(1.5,81,1.2),(3.,82,1.),(3.75,81,.8),(4.5,79,1.4),(6.,81,1.),(6.75,84,.8),(7.5,82,1.4),(9.,86,1.),(9.75,84,.8),(10.5,79,.7)): m.n('pno',t,d+.5,p,72).n('cel',t,d,p,58)
    [m.add(shaker(k),3.+k*.375,.36 if k%2 else .22) for k in range(22)]; f.add(birds(3.,101,3.4),0,.8).add(wind(3.,102,360),0,.30).add(screw(.7),3.6,.6).add(clack(11,1.2),4.7,.22).add(birds(3.,104,1.6),6.,.35).add(whoosh(.9,250,2800,41,.6),8.6,.12)
    end(m,f,11.25,D,'F'); return finish('10-dogum',m,f)
def A11():
    D=16.; m=Mu(D); f=Mix(D)
    f.add(sea(3.3,111),0,.60).add(gull(3),.35,.55).add(gull(8,.9),1.7,.42).add(horn(),.15,.42)
    for t,d,c in [(0,1.5,'G'),(1.5,1.5,'Em'),(3.,1.5,'C'),(4.5,1.5,'G'),(6.,1.5,'D'),(7.5,1.5,'Em'),(9.,1.5,'C'),(10.5,.75,'D')]: lull(m,t,d,c,bx=t>=7.5,g=1.05)
    for t,p,d in((.75,74,1.),(1.5,79,1.2),(2.25,78,.7),(3.,76,1.4),(4.5,79,1.),(5.25,83,.8),(6.,81,1.4),(7.5,79,1.),(8.25,83,.8),(9.,88,1.2),(9.75,86,.8),(10.5,81,.7)): m.n('pno',t,d+.6,p,74).n('vib',t,d,p-12,50)
    m.ch('hrn',7.5,3.6,(55,64),56); [m.kick(7.5+k*.75,.30) for k in range(5)]; f.add(clink(2700),3.5,.16).add(paper(.4,112),4.6,.28).add(sea(3.8,113),7.5,.45).add(gull(12,.95),8.3,.22)
    end(m,f,11.25,D,'G'); return finish('11-tup-bebek',m,f)
def A12():
    D=16.5; m=Mu(D); f=Mix(D)
    f.add(birds(3.,121,2.6),0,.65).add(bikebell(),.35,.40).add(street(3.,122),0,.28).add(pen(.6,47),3.9,.55)
    for t,d,c in [(0,1.5,'D'),(1.5,1.5,'Bm'),(3.,1.5,'G'),(4.5,1.5,'As'),(6.,1.5,'D'),(7.5,1.5,'Bm'),(9.,1.5,'G'),(10.5,1.5,'A')]: lull(m,t,d,c,bx=False,g=1.1)
    for t,p,d in((.375,74,.8),(1.125,78,.7),(1.5,81,1.3),(3.,83,1.),(3.75,81,.8),(4.5,78,1.3),(6.,81,1.),(6.75,85,.8),(7.5,86,1.3),(9.,83,1.),(9.75,81,.8),(10.5,76,.8),(11.25,81,.7)): m.n('pno',t,d+.6,p,76).n('cel',t,d,p,46)
    m.ch('hrn',6.,2.9,(50,57),54).ch('hrn',9.,2.8,(55,62),56); [m.kick(6.+k*.75,.34) for k in range(8)]; [m.add(shaker(k),6.+k*.375,.34 if k%2 else .2) for k in range(16)]; ticks(f,[7.5,8.625,9.75],.10); f.add(clink(2600),6.4,.20).add(clink(3000),8.2,.16)
    end(m,f,12.,D,'D'); return finish('12-hayat',m,f)
def A13():      # car transporter: engine and open road, one breath at "not zero", then a steady drive ; one tick for every cover and for each of the three parts
    D=22.5; e=17.5; m=Mu(D); f=Mix(D); b=.625
    f.add(motor(5.2),0,.62).add(road(5.1,131),0,.34).add(birds(2.4,132,1.4),.1,.30).add(whoosh(1.1,180,2600,133,.5),.35,.24).add(whoosh(1.1,180,2400,134,.5),3.55,.20)
    r,v=bed(m,0,2.45,'D',cut=1100,a=.25); m.bass(0,1.2,r,.8).bass(1.25,1.1,r,.8); m.arp('piz',0,2.5,v,(0,1,2,3,2,1,2,3),66,0,8); m.n('pno',.15,1.3,74,80).n('pno',.80,1.4,78,82).n('pno',1.25,1.2,81,78)
    f.add(riser(.9,135),1.70,.22).add(impact(2.0,84,38,136,.35),2.62,.50); m.pad(2.5,2.4,(47,54,57,62),1.,720,.05,.3).ch('str',2.5,2.4,(47,54,59,62),64).n('pno',2.62,2.,71,86).n('pno',2.62,2.2,47,74).n('pno',3.30,1.6,69,80).n('pno',3.75,1.2,66,74); [m.n('piz',2.5+k*b/2,.25,(59,62,66,62,59,62,66,69)[k],60+k*3) for k in range(8)]; f.add(riser(1.1,137),3.95,.26)
    for t,d,c in [(5.,2.5,'D'),(7.5,2.5,'Bm'),(10.,2.5,'G'),(12.5,1.25,'A'),(13.75,1.25,'G'),(15.,1.25,'As'),(16.25,1.25,'A')]:
        r,v=bed(m,t,d,c,st_=68,a=.08,r=.3); q=int(round(d/(b/2)))
        for k in range(q): m.bass(t+k*b/2,b/2*.86,r if r>35 else r+12,.95 if k%4==0 else .72)
        for k in range(int(round(d/(b/4)))): m.syn.add(pluck(v[(0,2,1,3,2,1,3,2)[k%8]]+12,.34,1.+.04*k,(-.4 if k%2 else .4)),t+k*b/4,.22)
        m.ch('pno',t,d,[r+12]+list(v),74,0)
    for t,p in((5.12,81),(6.25,78),(7.62,78),(8.75,83),(10.12,83),(11.25,86),(12.5,85),(13.87,83),(15.12,81),(16.25,85),(16.87,88)): m.n('pno',t,1.2,p,82).n('vib',t,1.1,p-12,60)
    m.beat(5.,2,2.5,g=.92).beat(10.,3,2.5,g=1.); [m.add(clap(9),16.25+k*b/2,.16+.07*k) for k in range(4)]
    f.add(hava(),4.86,.42).add(whoosh(.7,250,5200,138),4.62,.34).add(street(2.6,139),5.,.30).add(birds(2.4,140,1.8),5.1,.34).add(whoosh(.6,300,6000,141),7.18,.32).add(motor(2.6,142,44.),7.45,.34).add(road(2.6,143),7.45,.20).add(whoosh(.6,300,6000,144),9.68,.32).add(cirt(),10.10,.34).add(cirt(71),10.62,.24).add(wind(3.7,145,420),10.,.30).add(whoosh(.7,250,5600,146),13.42,.34).add(motor(3.9,147,43.),13.7,.40).add(road(3.9,148),13.7,.24)
    ticks(f,[5.75,6.375,8.25,11.875,12.5],.20); [m.n('mar',t,.5,p,86,0) for t,p in ((5.75,81),(6.375,86),(8.25,83),(11.875,86),(12.5,91))]
    f.add(impact(1.8,88,40,149,.35),14.0,.40); [(f.add(relay(True),t,.42),f.add(ding(mf(p+12),1.4),t+.02,.11),m.n('mar',t,.6,p,92,0),m.n('cel',t,.8,p+12,60,0)) for t,p in ((14.375,79),(15.,83),(15.625,86))]; f.add(riser(1.1,150),16.37,.26)
    end(m,f,e,D,'D'); return finish('13-arac-tasima',m,f,1.,1.,[(2.60,3.0,.06)])
def A14():      # the building grows: ten storeys land on ten rising notes (three to a beat) ; five of them come back when the house is finished
    from snd3 import tak,demir,beton,tente,adim,kilit,kepce
    D=27.5; e=22.5; m=Mu(D); f=Mix(D); b=.625; q=b*2/3; KAT=[b/3*k for k in range(1,11)]; YUK=(62,64,66,69,71,74,76,78,81,86); BIT=(62,66,69,74,78)
    # 0-2.5: the site in fast motion ; every second storey is a big one
    f.add(street(2.6,151),0,.26).add(birds(2.2,152,1.2),0,.22).add(wind(2.6,153,620),0,.16); r,v=bed(m,0,2.45,'D',.8,58,1000,.05)
    for k,t in enumerate(KAT):
        g=1. if k%2 else .62; f.add(beton(k,50+2*k),t-.012,(.54+.035*k)*g).add(demir(k,1.+.05*k),t+.03,.22*g).add(whoosh(.18,600,6000,160+k,.8),t-.17,.13*g); [f.add(tak(k*4+j,1+.03*k),t-.14+j*.07,(.15+.05*j)*g) for j in range(2)]
        m.n('pno',t,1.1,YUK[k],84+k*2,0).n('mar',t,.5,YUK[k]+12,82,0)
        if k%2: m.n('pno',t,1.1,YUK[k]+12,64+k*2,0).ch('str',t,q*.95,[YUK[k]-12,YUK[k]-5],58+k*3,0).n('low',t,q*.9,(38,38,45,45,50)[k//2],92,0); m.kick(t,.55+.04*k)
    [m.add(shaker(k),k*b/6,.16+.010*k) for k in range(22)]; m.arp('piz',0,2.5,v,(0,1,2,3,2,1,2,3),58,0,8); f.add(riser(.5,154),1.98,.18)
    # 2.5-5: storm over the same site, the line climbs by half tones
    f.add(thunder(3.4,155,1.),2.50,1.05).add(rain(2.6,156,.8),2.46,.92).add(wind(2.7,157,430),2.45,.62).add(impact(2.2,80,34,158,.4),2.5,.50).add(thunder(2.4,159,.5),4.02,.62).add(creak(1.1,240,160),2.95,.26).add(creak(.9,205,161),4.05,.22).add(tente(2.4,162),2.55,.20).add(demir(9,.62,1.2),3.30,.12).add(demir(12,.55,1.2),4.42,.12)
    m.pad(2.5,2.4,(35,47,54,59,62),1.,640,.03,.25).ch('trm',2.5,2.4,(47,54,59),66); [m.n('str',3.125+k*b/2,b/2*1.1,62+k,70+k*4,0).n('str',3.125+k*b/2,b/2*1.1,50+k,66+k*4,0).n('pno',3.125+k*b/2,.5,74+k,68+k*4,0) for k in range(6)]; [m.n('tim',2.5+k*b/2,.4,35+(12 if k%4==0 else 0),70+k*4) for k in range(8)]; f.add(riser(1.1,163),3.9,.30)
    # 5-7.5: four risks, four hits
    stabs(m,f,5.,b); f.add(wind(.75,164,520),5.,.85).add(tente(.7,165,8.),5.,.62).add(rain(.8,166,.6),5.,.40).add(fire(.95),5.625,1.30).add(whoosh(.5,120,1500,167,.4),5.625,.40).add(kilit(3),6.27,.62).add(adim(.62,168,3.2),6.33,.66).add(water(.95,169),6.875,2.5).add(rain(.8,170,.6),6.875,.45).add(whoosh(.7,250,6000,171,.75),7.0,.40)
    # 7.5-18.75: the site is insured: warm and steady ; hammer and steel become the rhythm, they pause while the three workers look at us
    for t,d,c in [(7.5,2.5,'D'),(10.,1.25,'Bm'),(11.25,1.25,'G'),(12.5,1.25,'D'),(13.75,1.25,'Bm'),(15.,1.25,'G'),(16.25,1.25,'Em'),(17.5,1.25,'A')]:
        r,v=bed(m,t,d,c,st_=68,a=.08,r=.3); n=int(round(d/(b/2))); isci=11.2<t<14.9
        for k in range(n): m.bass(t+k*b/2,b/2*.86,r if r>35 else r+12,(.95 if k%4==0 else .70)*(.80 if isci else 1.))
        m.arp('pno',t,d,v,(0,1,2,3,2,1,2,3)[:n],66 if isci else 70,12,n)
        if isci: m.ch('hrn',t,d*.96,(r+12 if r<40 else r,r+19 if r<40 else r+7),56)
    for t,p in((7.62,78),(8.75,81),(9.37,83),(10.12,86),(11.37,83),(12.,86),(12.62,90),(13.25,88),(13.87,86),(14.5,83),(15.12,86),(15.75,83),(16.37,83),(17.,86),(17.62,88),(18.25,85)): m.n('vib',t,1.2,p-12,66).n('pno',t,1.3,p,80)
    for t,g in((7.5,.80),(11.25,.60),(15.,.82)): m.beat(t,1,2.5,g=g).beat(t+2.5,1,1.25,kp=(0,),cp=(2,),hats=4,g=g)      # one bar and a half for every scene
    [f.add(tak(30+k,1.1),7.5+k*b/2+(0 if k%3 else .01),.13 if k%4 else .20) for k in range(1,36) if k%4 in(1,3) and not 11<k<24]; [f.add(demir(40+k,1.5),t,.10) for k,t in enumerate((8.4375,10.9375,15.9375,18.4375))]
    f.add(ding(1174.7,1.6),7.62,.18).add(birds(3.4,172,2.),7.6,.34).add(street(3.6,173),7.5,.20); ticks(f,[8.125,8.75,9.375,10.],.18); [m.n('mar',t,.5,p,84,0) for t,p in((8.125,81),(8.75,83),(9.375,85),(10.,86))]
    f.add(whoosh(.6,300,5600,191),10.95,.30).add(ding(1174.7,1.6),11.37,.16).add(birds(3.6,192,2.2),11.3,.36).add(street(3.7,193),11.2,.18); ticks(f,[12.5,13.125],.18); [m.n('mar',t,.5,p,84,0) for t,p in((12.5,86),(13.125,90))]
    f.add(whoosh(.6,300,5600,174),14.70,.30).add(motor(4.,175,36.),14.85,.46).add(kepce(1.1,194),15.14,.40).add(kepce(1.5,176),16.17,.46).add(kepce(1.3,190),17.13,.34).add(creak(1.3,150,195),16.6,.10); ticks(f,[15.625,16.25,16.875],.18); [m.n('mar',t,.5,p,84,0) for t,p in((15.625,83),(16.25,85),(16.875,88))]
    # 18.75-22.5: two storeys at a time the house is finished: five notes of the beginning, now with the whole band
    f.add(whoosh(.7,250,6000,177),18.40,.36).add(birds(3.6,178,2.2),18.90,.30)
    for k in range(5):
        t=18.75+q*(k+1); f.add(beton(20+k,58+3*k,.7),t-.012,.34).add(whoosh(.3,700,7500,180+k,.8),t-.26,.18).add(ding(mf(BIT[k]+12),1.4),t+.01,.13); m.n('pno',t,1.4,BIT[k]+12,90+k*2,0).n('cel',t,1.2,BIT[k]+24,60+k*4,0).n('mar',t,.6,BIT[k]+12,82,0)
    for t,d,c in [(18.75,1.25,'G'),(20.,1.25,'D'),(21.25,1.25,'A')]:
        r,v=bed(m,t,d,c,1.05,74,a=.06,r=.3); [m.bass(t+k*b/2,b/2*.86,r if r>35 else r+12,.95 if k%4==0 else .72) for k in range(4)]; m.ch('hrn',t,d*.95,(r+12 if r<40 else r,r+19 if r<40 else r+7),62).ch('pno',t,d,[r+12]+list(v),74,0)
    m.beat(18.75,1,2.5,g=.95); [m.kick(21.25+k*b,.7) for k in range(2)]; [m.add(clap(9),21.25+k*b/2,.18+.07*k) for k in range(4)]; f.add(impact(1.8,88,40,186,.35),20.84,.36).add(riser(1.1,187),21.37,.26); m.n('pno',21.25,1.2,85,84).n('pno',21.87,1.,88,86)
    end(m,f,e,D,'D'); return finish('14-insaat',m,f,1.,1.,[(2.50,2.9,.10)])
if __name__=='__main__':
    import time
    for k in sys.argv[1:]: t=time.time(); globals()['A'+k](); print('film',k,'%.1fs'%(time.time()-t),flush=True)
