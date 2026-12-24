import sys,json; sys.path.insert(0,'/opt/ad/audio')
from snd import *
from concurrent.futures import ThreadPoolExecutor
from scipy.ndimage import uniform_filter1d,maximum_filter1d
mf=lambda p:440*2**((p-69)/12)
db=lambda d:10**(d/20)
# ---------- synths
def _tab(f,cut,sl=2.0,odd=False):
    K=int(max(1,min(80,14000/f))); x=np.arange(4096)/4096; w=np.zeros(4096)
    for k in range(1,K+1):
        if odd and k%2==0: continue
        w+=np.sin(2*np.pi*k*x)/k/(1+(k*f/cut)**sl)
    return w/np.abs(w).max()
def osc(f,n,tab,ph=0.): p=((np.arange(n)/SR*f+ph)%1)*4096; i=p.astype(int)%4096; fr=p-np.floor(p); return tab[i]*(1-fr)+tab[(i+1)%4096]*fr
def pad(ps,d,cut=1000,a=.6,r=.8,det=7,seed=3):
    n=n_(d); t=T(d); o=np.zeros((n,2)); R=rng(seed)
    for p in ps:
        f=mf(p); tb=_tab(f,cut)
        for c,pan in((-det,-.75),(0,.0),(det,.75)): o+=st(osc(f*2**(c/1200),n,tb,R.uniform()),pan)
    e=np.clip(np.minimum(t/a,(d-t)/r),0,1); e=e*e*(3-2*e); return o*(e*(1+.05*np.sin(2*np.pi*.21*t)))[:,None]/len(ps)*.30
def pluck(p,d=.5,br=1.,pan=0.):
    t=T(d); f=mf(p); x=sum(np.sin(2*np.pi*f*k*t)*np.exp(-t*(5+k*3.2/br))/k**1.15 for k in range(1,11) if f*k<15000); x*=np.minimum(1,t/.002)*np.minimum(1,(d-t)/.03); return st(x*.34,pan)
def bass(p,d,dr=1.5): t=T(d); f=mf(p); x=np.sin(2*np.pi*f*t)+.30*np.sin(4*np.pi*f*t)+.10*np.sin(6*np.pi*f*t); e=np.minimum(1,t/.008)*np.minimum(1,(d-t)/.05)*(.55+.45*np.exp(-t/.25)); return st(np.tanh(x*e*dr)*.30)
def kick(g=1.): t=T(.34); f=46+95*np.exp(-t/.026); x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/.105)+rng(5).normal(0,1,len(t))*np.exp(-t/.0016)*.22; return st(np.tanh(x*1.7)*.62*g)
def clap(seed=1): 
    t=T(.32); r=rng(seed); x=np.zeros(len(t))
    for c,a in((0,.6),(.011,.7),(.022,1.)): m=t>=c; x+=np.where(m,np.exp(-np.maximum(0,t-c)/(.007 if c<.02 else .075)),0)*a*r.normal(0,1,len(t))
    return rev(st(bp(x,850,5200)*.30),.20,1.0)
def hat(seed=0,o=.022): t=T(.12); return st(hp(rng(300+seed).normal(0,1,len(t)),7800)*np.exp(-t/o)*.13,rng(seed).uniform(-.3,.3))
def shaker(seed=0): t=T(.10); return st(bp(rng(400+seed).normal(0,1,len(t)),4800,12000)*np.minimum(1,t/.022)*np.exp(-np.maximum(0,t-.022)/.020)*.15,.25)
def sub(d=1.2,p=26,g=1.): t=T(d); return st(np.sin(2*np.pi*mf(p)*t)*np.minimum(1,t/.02)*np.exp(-t/(d*.42))*.5*g)
def tone(p,d,a=.5,g=.05): t=T(d); return rev(st(np.sin(2*np.pi*mf(p)*t+.25*np.sin(2*np.pi*4.6*t))*np.clip(np.minimum(t/a,(d-t)/a),0,1)*g),.5,3.)
def tick(hi=True): return click(2900 if hi else 2100,.03,31 if hi else 33,700 if hi else 520)*.8
def powerdown(d=.9): t=T(d); f=420*np.exp(-t/.30)+30; x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/.42)*.35; return st(x)+bp(wn(d,77),200,1800)*np.exp(-t/.10)[:,None]*.5
def swell(d=2.,p=62): x=pad((p-12,p-5,p,p+4),d,2600,d*.92,.06); return x*1.5
CH=dict(D=(38,(57,62,66,69)),Bm=(35,(57,62,66,71)),G=(43,(59,62,67,69)),A=(45,(57,61,64,69)),As=(45,(57,62,64,69)),Dm=(38,(57,62,65,69)),Bb=(34,(58,62,65,70)),F=(41,(57,60,65,69)),C=(36,(55,60,64,67)),Gm=(43,(58,62,67,70)),Am=(45,(57,60,64,69)),Em=(40,(55,59,64,67)),Fa=(41,(57,60,67,69)),E=(40,(56,59,64,68)),F2=(29,(60,65,69,72)))
class Mu:
    """music sheet : soundfont tracks + synth layers, side-chained to the kick"""
    LV={'pno':-19.5,'str':-25.5,'piz':-23,'mar':-22,'cel':-24,'box':-23.5,'gtr':-22,'hrn':-25,'cho':-28,'vib':-23,'tim':-19,'low':-25,'har':-23,'trm':-26}
    PG={'pno':0,'str':48,'piz':45,'mar':12,'cel':8,'box':10,'gtr':24,'hrn':60,'cho':52,'vib':11,'tim':47,'low':43,'har':46,'trm':44}
    RV={'pno':.24,'str':.34,'piz':.22,'mar':.18,'cel':.32,'box':.34,'gtr':.22,'hrn':.36,'cho':.42,'vib':.28,'tim':.30,'low':.26,'har':.32,'trm':.34}
    def __init__(s,dur): s.dur=dur; s.sc=Score(); s.syn=Mix(dur); s.dr=Mix(dur); s.k=[]; s.r=rng(4242); s.gain={}
    def n(s,i,t,d,p,v=78,h=.006): s.sc.note((s.PG[i],i),max(0,t+s.r.normal(0,h) if h else t),d,p,v+s.r.integers(-4,5)); return s
    def ch(s,i,t,d,ps,v=74,strum=.012): [s.n(i,t+k*strum,d-k*strum,p,v,.003) for k,p in enumerate(ps)]; return s
    def arp(s,i,t,bar,ps,pat=(0,1,2,3,2,1,2,3),v=70,up=12,div=8):
        st_=bar/div
        for k,j in enumerate(pat): s.n(i,t+k*st_,bar-k*st_+.15,ps[j%len(ps)]+up*(j//len(ps)+1)-(12 if up==0 else 0),v+(9 if k==0 else 4 if k==4 else 0)-k%2*4)
        return s
    def pad(s,t,d,ps,g=1.,cut=1000,a=.5,r=.7): s.syn.add(pad(ps,d+r*.6,cut,a,r),t,g); return s
    def bass(s,t,d,p,g=1.): s.syn.add(bass(p,d),t,g); return s
    def kick(s,t,g=1.): s.dr.add(kick(),t,g); s.k.append((t,g)); return s
    def add(s,x,t,g=1.): s.dr.add(x,t,g); return s
    def beat(s,t0,bars,bar,kp=(0,2),cp=(1,3),hats=8,g=1.,swing=0.):
        b=bar/4
        for m in range(bars):
            [s.kick(t0+m*bar+q*b,.85*g) for q in kp]; [s.add(clap(m),t0+m*bar+q*b,.62*g) for q in cp]
            for h in range(hats): s.add(hat(h+m*8) if h%2 else shaker(h),t0+m*bar+h*bar/hats,(.9 if h%2 else .6)*g)
        return s
    def mix(s):
        with ThreadPoolExecutor(3) as ex: stems=dict(kv for d_ in ex.map(lambda it:_one(it,s.dur),s.sc.tr.items()) for kv in d_.items())
        o=np.zeros((n_(s.dur),2))
        for (pg,i),x in stems.items():
            e=np.sqrt(np.maximum(uniform_filter1d((x**2).mean(1),4800),0)); a=e>e.max()*.12; r=np.sqrt((x[a]**2).mean())+1e-9; o+=rev(x*db(s.LV[i]+s.gain.get(i,0))/r,s.RV[i],2.4,5200)[:len(o)]
        duck=np.ones(n_(s.dur)); t=np.arange(len(duck))/SR
        for k,g in s.k: d=t-k; m=(d>=0)&(d<.4); duck[m]=np.minimum(duck[m],1-.42*g*np.exp(-d[m]/.11)*np.minimum(1,d[m]/.004+.3))
        return (o+rev(s.syn.b,.22,2.2)[:len(o)])*duck[:,None]+s.dr.b
def _one(it,dur): q=Score(); q.tr={it[0]:it[1]}; return q.render(dur)
def end(mu,fx,t0,dur,key='D',slog=.55):
    """brand sign-off shared by all films: three rising notes locked to slogan / phone / call to action"""
    R={'D':62,'F':65,'G':67,'C':60}[key]; b,v={'D':CH['D'],'F':CH['F'],'G':CH['G'],'C':CH['C']}[key]; L=dur-t0
    mu.pad(t0,L-.2,(R-12,R-5,R,R+2,R+4),.95,1300,.25,1.2); xb=bass(b,L-.2); mu.syn.add(xb*np.exp(-np.arange(len(xb))/SR/1.7)[:,None],t0,.95); mu.ch('str',t0,L-.3,(R-12,R-5,R+4,R+7),70)
    for dt,p,vv in((slog,R+7,84),(slog+.40,R+12,92),(slog+.72,R+16,98)): mu.n('pno',t0+dt,2.6,p,vv,0); mu.n('pno',t0+dt,2.6,p+12,vv-20,0); mu.n('cel',t0+dt,2.,p+12,vv-8,0)
    mu.ch('pno',t0+slog+.72,3.2,(R-12,R-5,R,R+4),66,.02); mu.n('vib',t0+slog+1.35,2.4,R+19,58)
    fx.add(boom(2.6,44),t0,.55).add(whoosh(.8,300,5200,19),t0-.40,.30).add(ding(mf(R+24),1.6),t0+slog+.72,.16)
def finish(name,mu,fx,mg=1.,fg=1.,duck=(),target=-14.5,fade=.6,auto=()):
    m=mu.mix(); t=np.arange(len(m))/SR; g=np.ones(len(m))
    for a,b,v in duck: q=np.clip(np.minimum((t-a)/.03,(b-t)/.35),0,1); g=np.minimum(g,1-(1-v)*q)
    x=m*g[:,None]*mg+fx.b*fg; G=np.ones(len(m))
    for a,b,v in auto: q=np.clip(np.minimum((t-a)/.04 if a>0 else 1.,(b-t)/.03),0,1); G*=1-(1-v)*q
    x=x*G[:,None]; sf.write(f'/opt/ad/wav/{name}_music.wav',np.clip(m*.7,-1,1),SR); return master(x,f'/opt/ad/wav/{name}.wav',target,fade)
