import sys; sys.path.insert(0,'/opt/ad/audio')
from music import *
def flips(start,t0,land=True):
    o=[]; f=6.
    for n in range(2,27): d=2.6 if n<18 else 3.6 if n<24 else 5.; o.append((t0+(f+d*.8-start)/24,n)); u=(n-2)/24; f+=1.55+(0 if u<.62 else (u-.62)/.38)**2.2*6.5
    return o
def stabs(m,f,t0,dt):
    """four disasters, four rising hits"""
    for i,(r,c) in enumerate(((38,'Dm'),(41,'F'),(43,'Gm'),(45,'A'))):
        t=t0+i*dt; v=88+i*8; m.ch('str',t,dt*.92,[p for p in CH[c][1]],v,0).ch('trm',t,dt*.95,[p+12 for p in CH[c][1][1:]],v-8,0).n('low',t,dt*.9,r,104,0).n('tim',t,.7,r+(12 if r<41 else 0),104,0).ch('hrn',t,dt*.8,[r+12,r+19],92,0); m.ch('pno',t,dt,[r-12,r],100,0); f.add(boom(1.2,46+i*4),t,.50).add(whoosh(.34,400,5200,40+i,.8),t-.26,.34)
def disasters(f,t0,dt):
    f.add(shelffall(),t0,.62).add(rumble(dt*1.5),t0,1.25).add(clack(3,.45),t0+.05,.35).add(water(dt*1.4,8),t0+dt,2.6).add(rain(dt*1.3,5,.6),t0+dt,.55).add(fire(dt*1.5),t0+2*dt,1.25).add(thunder(3.,6,1.),t0+3*dt+.10,1.05)
def lamps(f,ts,g=.5):
    for t in ts:
        f.add(relay(True),t,g)
        for d in(.05,.13): f.add(click(3600,.02,9,900),t+d,g*.18)
        f.add(buzz(.3),t,.10)
def A1():
    D=28.75; m=Mu(D); f=Mix(D); b=.625
    f.add(rain(2.55,1,.4),0,.60).add(road(2.5),0,.30).add(road(1.3,82),1.2,.55); lamps(f,[.28],.7); f.add(heart(),0.02,.75).add(heart(),1.27,.85).add(riser(1.25,14),1.25,.50).add(skid(.86),1.62,.80)
    m.pad(0,2.4,(38,45,50,53),1.,520,.05,.2); [m.n('piz',k*b/2,.25,(62,62,65,62,64,62,61,62)[k],52+k*5) for k in range(8)]; m.ch('trm',0,2.4,(50,57),58)
    f.add(crash(),2.5,1.05).add(rain(2.6,7,.6),2.5,.75).add(tone(93,2.2,.4,.018),2.6).add(heart(),4.2,.5); m.n('pno',3.75,1.6,69,56).n('pno',4.375,1.4,65,54).pad(3.4,1.6,(38,50,57),.8,480,.7,.3)
    f.add(rain(2.55,9,.5),5.,.70).add(thunder(3.3,3,.8),5.14,.95).add(thunder(2.2,12,.3),6.62,.5).add(riser(1.15,15),6.33,.40); m.pad(5.,2.4,(50,57,62,65),1.,760,.2,.2).ch('str',5.,2.4,(50,57,62),60).n('pno',5.3,1.2,74,76).n('pno',5.3,2.,50,74).n('pno',5.925,1.2,77,74).n('pno',6.55,1.2,76,72)
    stabs(m,f,7.5,b); disasters(f,7.5,b)
    f.add(whoosh(.9,250,6000,21,.75),9.42,.50); lamps(f,[10.05,10.27],.45); f.add(ding(1174.7,1.8),10.1,.18)
    P=[(10.,2.5,'D'),(12.5,2.5,'Bm'),(15.,2.5,'G'),(17.5,2.5,'A'),(20.,1.25,'G'),(21.25,1.25,'As'),(22.5,1.25,'D')]
    for t,d,c in P:
        r,v=CH[c]; m.pad(t,d,v,1.,1250,.12,.35).ch('str',t,d+.1,[v[0],v[1],v[2]+12],66,0); q=d/2.5; m.bass(t,d*.48,r,.9).bass(t+d*.5,d*.23,r,.8).bass(t+d*.75,d*.23,r+7 if r<44 else r-5,.8)
        m.arp('pno',t,2.5 if d>2 else 1.25,v,(0,1,2,3,2,1,2,3) if d>2 else (0,1,2,3),72,12,8 if d>2 else 4)
    for t,p in((10.05,78),(11.25,81),(12.5,83),(13.75,81),(15.,79),(16.25,83),(17.5,81),(18.75,85)): m.n('vib',t,1.2,p-12,66).n('pno',t,1.3,p,80)
    m.beat(12.5,1,2.5,kp=(0,2),cp=(),hats=8,g=.62).beat(15.,2,2.5,g=.85); [m.kick(20+k*b,.7) for k in range(4)]; [m.add(clap(9),20+k*b/2,.18+.05*k) for k in range(4,8)]
    f.add(whoosh(.6,300,4800,31),12.2,.22).add(whoosh(.6,300,4800,32),14.72,.18).add(whoosh(.7,250,5600,33),17.15,.28)
    [f.add(flap(n),t,.34+.012*n) for t,n in flips(4,20.)]; f.add(riser(1.2,16),21.3,.34).add(impact(2.2,90,38,18,.5),22.5,.62); m.ch('pno',22.5,1.3,(50,57,62,66,69,74),98,0)
    end(m,f,23.75,D,'D'); return finish('01-tanitim',m,f,1.,1.,[(2.42,3.7,.12)],auto=[(0,2.47,.66),(5.,7.46,.80)])
def A2():
    D=17.5; m=Mu(D); f=Mix(D); b=.625
    f.add(rain(2.55,1,.4),0,.62).add(road(1.3),0,.35).add(road(1.35,83),1.18,.75).add(heart(),0.02,.75).add(relay(True),.55,.55).add(sub(.9,33),.55,.45).add(riser(1.25,14),1.25,.50).add(skid(1.16),1.32,.85)
    m.pad(0,2.4,(38,45,50,53),1.,520,.05,.2); [m.n('piz',k*b/2,.25,(62,62,65,62,64,62,61,62)[k],52+k*5) for k in range(8)]; m.ch('trm',0,2.4,(50,57),58)
    f.add(crash(24),2.5,1.05).add(rain(2.6,7,.6),2.5,.75).add(tone(93,2.,.4,.018),2.6).add(riser(1.0,17),4.0,.36); m.n('pno',3.125,1.8,69,70).n('pno',3.125,2.,50,70).n('pno',3.75,1.4,74,78).n('pno',3.75,1.4,57,66).pad(3.2,1.75,(50,57,62,65),1.,800,1.2,.12).ch('str',3.7,1.25,(50,57,62),64)
    P=[(5.,2.5,'Dm'),(7.5,2.5,'Bb'),(10.,1.25,'F'),(11.25,1.25,'C')]
    for t,d,c in P:
        r,v=CH[c]; m.pad(t,d,v,1.,1250,.10,.3).ch('str',t,d+.1,[v[0],v[1],v[2]+12],70,0)
        for k in range(int(round(d/(b/2)))): m.bass(t+k*b/2,b/2*.86,r if r>35 else r+12,.80 if k%4 else 1.)
        for k in range(int(round(d/(b/4)))): m.syn.add(pluck(v[(0,2,1,3,2,1,3,2)[k%8]]+12,.36,1.+.04*k,(-.4 if k%2 else .4)),t+k*b/4,.30)
        m.ch('pno',t,d,[r+12]+list(v),76,0)
    m.beat(5.,1,2.5,g=.85).beat(7.5,2,2.5,g=1.); f.add(whoosh(.7,250,5200,33),4.62,.40).add(road(2.4,84)*np.linspace(.2,1,n_(2.4))[:,None]**1.5,5.0,.34).add(whoosh(.6,300,6000,34),7.2,.40).add(impact(1.6,85,40,19,.3),7.5,.35)
    for i,p in enumerate((70,72,74,77,79,81,84)): t=8.05+.5*i; m.n('mar',t,.5,p,88,0).n('vib',t,.8,p,62,0); f.add(click(3000,.02,50+i,900),t,.18)
    f.add(riser(1.2,16),11.3,.30); end(m,f,12.5,D,'D'); return finish('02-kasko',m,f,1.,1.,[(2.42,3.1,.10)],auto=[(0,2.47,.66)])
def A3():
    D=19.; m=Mu(D); f=Mix(D); b=.75
    f.add(water(3.8,52),0,2.4).add(lp(rain(3.8,2,.7),1100),0,1.0); 
    for d,g in((1.42,.5),(1.48,.7),(1.56,.5),(1.61,.7),(1.72,.4),(1.78,.6)): f.add(relay(False),d,g*.6).add(buzz(.10),d,.35)
    f.add(relay(False),1.84,.8).add(powerdown(1.),1.84,.55).add(thunder(2.6,9,.35),2.42,.75)
    m.pad(0,3.7,(38,50,57,62),1.,640,.2,.3).n('pno',.15,2.,69,66).n('pno',.15,2.6,50,62).n('pno',.9,2.,67,60).n('pno',1.65,2.,65,58).n('pno',2.25,1.4,74,74).n('pno',2.625,1.4,76,72).n('pno',2.25,1.6,57,62).ch('trm',1.9,1.8,(50,57,62),52); f.add(heart(),2.25,.6).add(riser(.9,15),2.82,.34)
    stabs(m,f,3.75,b); disasters(f,3.75,b)
    f.add(rain(2.6,9,.6),6.7,.80).add(thunder(3.,3,.8),6.86,.95).add(heart(),7.5,.55); m.pad(6.75,1.5,(38,50,57,65),1.,600,.1,.3).n('pno',7.5,1.,69,60)
    lamps(f,[8.25,8.65],.6); f.add(whoosh(1.1,220,5600,21,.7),7.75,.42).add(ding(1396.9,1.8),8.3,.18).add(swell(1.5,65),6.95,.55)
    P=[(8.25,2.25,'F'),(10.5,1.5,'Dm'),(12.,1.5,'Bb'),(13.5,.75,'C')]
    for t,d,c in P:
        r,v=CH[c]; m.pad(t,d,v,1.05,1300,.10,.35).ch('str',t,d+.1,[v[0],v[1],v[2]+12],68,0).bass(t,d*.95,r if r>34 else r+12,.85); k=int(round(d/.375)); m.arp('pno',t,d,v,(0,1,2,3,2,1)[:k] if k<=6 else (0,1,2,3,2,1),72,12,k if k<=6 else 6)
    for t,p in((8.3,81),(9.,84),(9.75,82),(10.5,81),(11.25,77),(12.,82),(12.75,81),(13.5,79)): m.n('pno',t,1.3,p,78)
    m.beat(9.75,1,3.,kp=(0,2),cp=(1,3),hats=8,g=.70); m.kick(12.75,.7).kick(14.0,.45); m.add(clap(3),13.5,.5); [m.add(hat(k),12.75+k*.375,.8) for k in range(4)]
    for i,p in enumerate((69,72,74,77,79,81)): t=9.75+.75*i; m.n('cel',t,.8,p,84,0).n('mar',t,.5,p,78,0); f.add(click(3000,.02,50+i,900),t,.16)
    end(m,f,14.25,D,'F'); return finish('03-konut',m,f,auto=[(0,3.72,.80),(6.78,8.2,.85)])
def A4():
    D=17.5; m=Mu(D); f=Mix(D); b=.625; H=json.load(open('/opt/ad/audio/dom_hits.json'))
    for i,t in enumerate(H[1:]): f.add(clack(i,1.-.018*i),max(0,t),.50+.035*i)
    f.add(clack(40,1.),.05,.5).add(clack(41,.62),2.95,1.1).add(impact(2.4,88,36,27,.45),2.95,.80)
    m.pad(0,2.8,(38,45,50,53),1.,560,.05,.12).ch('trm',0,2.75,(50,57),60); [m.n('piz',k*b/2,.25,(62,65,64,62,69,65,64,61)[k%8],58+k*4) for k in range(9)]; f.add(riser(1.5,14),1.3,.34)
    f.add(whoosh(.5,300,4200,30),2.28,.25); m.ch('pno',3.125,2.,(43,55,62,67,71),84,.02).pad(3.1,1.95,CH['G'][1],1.,1000,.35,.3).n('pno',3.75,1.2,74,80).n('pno',4.375,1.,79,82).ch('str',3.125,1.9,(55,62,71),64); f.add(riser(.9,16),4.05,.22)
    lamps(f,[5.25,5.6,5.95],.5)
    P=[(5.,2.5,'G'),(7.5,1.25,'Em'),(8.75,1.25,'C'),(10.,1.25,'G'),(11.25,1.25,'D')]
    for t,d,c in P:
        r,v=CH[c]; m.pad(t,d,v,1.,1250,.10,.35).ch('str',t,d+.1,[v[0],v[1],v[2]+12],68,0)
        for k in range(int(round(d/b))): m.bass(t+k*b,b*.8,r,.95 if k%2==0 else .75)
        m.arp('pno',t,d,v,(0,1,2,3,2,1,2,3) if d>2 else (0,1,2,3),72,12,8 if d>2 else 4)
    m.beat(5.,1,2.5,kp=(0,2),cp=(),g=.7).beat(7.5,2,2.5,g=.9)
    for i,p in enumerate((67,71,72,74,76,78)): t=6.875+.9375*i; m.n('mar',t,.5,p,88,0).n('vib',t,.9,p,64,0); f.add(click(3000,.02,50+i,900),t,.18)
    for t,p in((5.,83),(6.25,79),(7.5,76),(8.75,79),(10.,83),(11.25,81)): m.n('pno',t,1.2,p,78)
    f.add(whoosh(.6,300,4800,31),4.7,.26); end(m,f,12.5,D,'G'); return finish('04-isyeri',m,f,auto=[(0,2.92,.80)])
def A5():
    D=15.75; m=Mu(D); f=Mix(D)
    P=[(0,3.,'F'),(3.,3.,'Dm'),(6.,3.,'Bb'),(9.,1.5,'Gm'),(10.5,.75,'C')]
    for t,d,c in P:
        r,v=CH[c]; m.pad(t,d,v,.8,1000,.3 if t else .05,.5).ch('str',t,d+.15,[v[0],v[1],v[2]+12],56,0).n('pno',t,d,r+12 if r<40 else r,64); k=int(round(d/.375))
        pat=((0,2,1,3,2,1,3,2)*2)[:k]; m.arp('gtr',t,d,v,pat,64,12,k); [m.n('box',t+j*.375,.7,v[(3,1,2,1,3,2,1,2)[j%8]]+24,54+(8 if j%4==0 else 0)) for j in range(k)]
        m.bass(t,d*.9,r if r>34 else r+12,.55)
    for t,p,d in((.75,72,.7),(1.5,77,.7),(2.25,76,.7),(3.,74,1.4),(4.5,77,.7),(5.25,81,.7),(6.,82,1.4),(7.5,81,.7),(8.25,77,.7),(9.,79,1.4),(10.5,79,.7)): m.n('pno',t,d+.5,p,74).n('cel',t,d,p,58)
    [m.add(shaker(k),3.+k*.375,.5 if k%2 else .3) for k in range(22)]; [m.kick(6.+k*1.5,.35) for k in range(4)]
    f.add(whoosh(.9,250,3200,41,.6),2.6,.16).add(whoosh(.9,250,3200,42,.6),6.4,.16).add(ding(1396.9,1.6),4.62,.14)
    for i,p in enumerate((70,74,77,79,84)): t=7.5+.75*i; m.n('mar',t,.5,p,78,0).n('cel',t,.8,p+12,70,0); f.add(click(3000,.02,50+i,900),t,.10)
    end(m,f,11.25,D,'F'); return finish('05-cocuk-sagligi',m,f)
def A6():
    D=15.; m=Mu(D); f=Mix(D); b=.625
    [f.add(flap(n),t,.42+.014*n) for t,n in flips(4,0.)]; m.pad(0,2.45,(38,50,57,62),1.,700,.05,.1); [m.bass(k*b/2,b/2*.8,38,.8) for k in range(8)]; [m.kick(k*b,.75) for k in range(4)]
    for k in range(16): m.n('piz',k*b/4,.2,(62,66,69,74)[k%4]+(0 if k<8 else 12),56+k*3)
    [m.add(clap(5),b*2+k*b/4,.12+.05*k) for k in range(8)]; f.add(riser(1.3,14),1.2,.42).add(impact(2.4,92,38,18,.5),2.5,.75); m.ch('pno',2.5,1.4,(43,55,62,67,71,74),102,0).ch('str',2.5,1.35,(55,62,71,79),84,0).ch('hrn',2.5,1.2,(55,62),84,0).pad(2.5,1.25,CH['G'][1],1.1,1500,.03,.3); f.add(ding(1567.98,1.8),2.5,.20)
    P=[(3.75,2.5,'G'),(6.25,1.25,'Em'),(7.5,1.25,'C'),(8.75,1.25,'D')]
    for t,d,c in P:
        r,v=CH[c]; m.pad(t,d,v,1.,1300,.10,.3).ch('str',t,d+.1,[v[0],v[1],v[2]+12],66,0)
        for k in range(int(round(d/(b/2)))): m.bass(t+k*b/2,b/2*.84,r,.95 if k%4==0 else .72)
        for k in range(int(round(d/(b/4)))): m.syn.add(pluck(v[(0,2,1,3,2,1,3,2)[k%8]]+12,.34,1.1,(-.4 if k%2 else .4)),t+k*b/4,.30)
        m.ch('pno',t,d,[r+12]+list(v),78,0)
    m.beat(3.75,1,2.5,g=1.).beat(6.25,1,2.5,g=1.); m.kick(8.75,.85).kick(9.375+.3125,.6); m.add(clap(2),9.375,.6); [m.add(hat(k),8.75+k*b/2,.9) for k in range(4)]
    for t,p in((3.75,83),(4.375,86),(5.,83),(5.9375,79),(6.25,79),(6.875,83),(7.5,84),(8.125,83),(8.75,81),(9.375,86)): m.n('mar',t,.5,p,84).n('vib',t,.8,p,60)
    f.add(whoosh(.6,300,4800,31),3.45,.30).add(whoosh(.42,400,6400,35,.5),7.80,.42).add(whoosh(.42,400,6400,36,.5),8.14,.46).add(click(1800,.03,60,300),8.92,.45).add(whoosh(.4,300,4800,37),5.55,.18)
    end(m,f,10.,D,'G'); return finish('06-26-sirket',m,f)
def A7():
    B=13/24; D=27*B; m=Mu(D); f=Mix(D); a,bb,e=7*B,12*B,18*B
    [f.add(tick(k%2==0),.5-B/2*1+k*B/2 if .5-B/2+k*B/2>0 else 0.,.55 if k%2==0 else .34) for k in range(12)]
    for i in range(5): t=.5+B*i; f.add(flap(i+3),t+.165,.85); f.add(sub(.7,33),t+.165,.18+.05*i); m.n('pno',t,.9,(57,60,57,60,56)[i],64+i*6,0).n('piz',t,.3,(69,72,69,72,68)[i],70+i*5,0).n('piz',t+B/2,.3,(64,64,64,64,64)[i],56,0)
    m.pad(0,a-.1,(45,52,57,60),1.,620,.05,.3).ch('trm',.5,3.2,(57,64),54); f.add(riser(1.0,14),1.72,.30).add(impact(2.4,82,33,17,.35),2.82,.80).add(boom(2.6,40),2.82,.5)
    m.pad(a,5*B-.05,(41,53,57,60),1.,560,.2,.4).ch('str',a,5*B,(53,57,60),56).n('pno',a+.35,1.4,72,68).n('pno',a+.95,1.4,69,70).n('pno',a+.95,1.8,41,66).n('pno',a+1.6,1.,68,62)
    for d in(.65,.71,.79,.84,.95,1.01): f.add(relay(False),a+d,.34).add(buzz(.09),a+d,.30)
    f.add(relay(False),a+1.07,.8).add(powerdown(1.),a+1.07,.65).add(rain(5*B,3,.4),a,.45).add(whoosh(.7,250,5000,21,.7),bb-.45,.32)
    f.add(ringback(1.),bb+.45,.42).add(ringback(1.),bb+2.05,.40)
    for t,d,c in((bb,3*B,'Fa'),(bb+3*B,3*B,'G')):
        r,v=CH[c]; m.pad(t,d,v,1.,1200,.12,.35).ch('str',t,d+.1,[v[0],v[1],v[2]+12],66,0); [m.bass(t+k*B,B*.8,r,.9 if k%2==0 else .75) for k in range(3)]; m.arp('pno',t,d,v,(0,1,2,3,2,1),70,12,6); [m.kick(t+k*B,.6 if k else .8) for k in range(3)]; m.add(clap(1),t+B,.5)
    m.n('pno',bb+.25,1.2,81,76).n('pno',bb+.80,1.2,84,80).n('pno',bb+3*B,1.2,83,78).n('pno',bb+4.5*B,.9,86,80); f.add(riser(.8,16),e-.85,.24); end(m,f,e,D,'C'); return finish('07-police-yenileme',m,f,auto=[(0,2.80,.80)])
def A8():
    D=23.75; m=Mu(D); f=Mix(D); b=.625; ts=[2.5,6.25,9.375,12.5,15.625,18.75]
    f.add(crash(25),0.,.90).add(rain(2.6,7,.6),0.,.80).add(tone(93,2.,.3,.014),.1); m.pad(.3,2.15,(38,50,57,62),1.,620,.5,.2).n('pno',.82,1.5,69,72).n('pno',.82,1.8,50,70).n('pno',1.45,1.,65,66); f.add(riser(.9,14),1.55,.32)
    C=['Dm','Bb','Gm','A','Bb']; 
    for i,(t,t2) in enumerate(zip(ts[:-1],ts[1:])):
        d=t2-t; r,v=CH[C[i]]; r=r if r>35 else r+12; m.pad(t,d,v,.9,980,.1,.3).ch('str',t,d+.05,[v[0],v[1],v[2]+12],58,0); nb=int(round(d/b))
        for k in range(nb*2): m.n('pno',t+k*b/2,.28,(r+12,r+24)[k%2],62+(10 if k%4==0 else 0)); m.n('piz',t+k*b/2,.22,v[(0,2,1,3)[k%4]]+12,56) if k%2 else None
        for k in range(nb): m.bass(t+k*b,b*.8,r,.9 if k%2==0 else .7); m.kick(t+k*b,.72 if k%2==0 else .0) if k%2==0 else m.add(clap(k),t+k*b,.42); m.add(hat(k),t+k*b+b/2,.7); m.add(shaker(k),t+k*b,.5)
        f.add(whoosh(.42,350,5600,60+i,.55),t-.20,.48).add(impact(1.5,86,42,70+i,.25),t+.08,.32); p=(74,77,79,81,82)[i]; m.n('mar',t+.2,.6,p,92,0).n('vib',t+.2,1.2,p,72,0).n('cel',t+.2,1.,p+12,66,0)
    m.ch('pno',17.5,1.2,(48,60,64,67),70,0)
    for k in range(6): t=2.5+k*b; f.add(relay(True),t+.01,.55).add(relay(False),t+.32,.38)
    f.add(rain(3.7,3,.4),2.5,.42).add(ringback(.9),7.35,.38).add(ringback(.6),8.72,.36).add(shutter(),10.9375,.85).add(pen(.8,44),13.0,.95).add(pen(.7,45),14.15,.90).add(ringback(1.),16.6,.38).add(riser(.9,16),17.8,.24)
    end(m,f,18.75,D,'D'); return finish('08-kaza-aninda',m,f,1.,1.,[(0.,1.,.3)])
if __name__=='__main__':
    import time
    for k in sys.argv[1:]: t=time.time(); globals()['A'+k](); print('film',k,'%.1fs'%(time.time()-t),flush=True)
