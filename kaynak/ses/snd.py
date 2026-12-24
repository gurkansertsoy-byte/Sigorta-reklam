import numpy as np,subprocess,os,math,mido,tempfile,soundfile as sf
from scipy.ndimage import maximum_filter1d
from scipy.signal import butter,sosfilt,sosfiltfilt,fftconvolve,resample_poly
SR=48000; SF3='/usr/share/sounds/sf3/MuseScore_General_Full.sf3'; SF2='/usr/share/sounds/sf2/FluidR3_GM.sf2'
def n_(d): return int(round(d*SR))
def T(d): return np.arange(n_(d))/SR
def rng(s): return np.random.default_rng(s)
def bp(x,lo,hi,o=2): return sosfilt(butter(o,[lo/(SR/2),min(.99,hi/(SR/2))],'band',output='sos'),x,axis=0)
def lp(x,f,o=2): return sosfilt(butter(o,min(.99,f/(SR/2)),'low',output='sos'),x,axis=0)
def hp(x,f,o=2): return sosfilt(butter(o,f/(SR/2),'high',output='sos'),x,axis=0)
def st(x,pan=0.): 
    if x.ndim==2: return x
    a=(pan+1)*math.pi/4; return np.stack([x*math.cos(a),x*math.sin(a)],1)*1.0
def env(n,a,d,p=1.): t=np.arange(n)/SR; return np.minimum(1,t/max(a,1e-4))*np.exp(-np.maximum(0,t-a)/d)**p
def wn(d,seed=0,ch=2): return rng(seed).normal(0,1,(n_(d),ch))*.25
_ir={}
def ir(d=2.2,seed=5,bright=6000,pre=.012):
    k=(d,seed,bright)
    if k not in _ir:
        n=n_(d*1.3); t=np.arange(n)/SR; x=rng(seed).normal(0,1,(n,2))*np.exp(-6.9*t/d)[:,None]; hi=lp(x,bright); lo=lp(x,900); w=np.exp(-t*2.2/d*2)[:,None]; y=hi*w+lo*(1-w); y=hp(y,140); y=np.vstack([np.zeros((n_(pre),2)),y]); _ir[k]=y/np.sqrt((y**2).sum(0).mean())
    return _ir[k]
def rev(x,mix=.25,d=2.2,bright=6000,seed=5):
    x=st(x); I=ir(d,seed,bright); w=np.stack([fftconvolve(x[:,c],I[:,c]) for c in(0,1)],1)*.55; o=np.zeros_like(w); o[:len(x)]=x*(1-mix*.4); return o+w*mix
class Mix:
    def __init__(s,dur): s.n=n_(dur); s.b=np.zeros((s.n,2)); s.dur=dur
    def add(s,x,t,g=1.,pan=0.):
        x=st(x,pan) if x.ndim==1 else x; i=n_(t); 
        if i<0: x=x[-i:]; i=0
        m=min(len(x),s.n-i)
        if m>0: s.b[i:i+m]+=x[:m]*g
        return s
# ---------- sound effects
def rain(d,seed=1,heavy=.5):
    x=wn(d,seed); a=bp(x,900,9000)*.55+bp(wn(d,seed+1),250,1400)*.32*heavy; t=T(d); a*=(1+.10*np.sin(t*.9+1)+.07*np.sin(t*2.3))[:,None]; r=rng(seed+2); k=np.zeros((n_(d),2))
    for _ in range(int(d*90*heavy)):
        i=r.integers(0,max(1,n_(d)-700)); f=r.uniform(1800,6200); m=600; e=np.exp(-np.arange(m)/SR/.0032); k[i:i+m]+=(np.sin(2*np.pi*f*np.arange(m)/SR)*e*r.uniform(.03,.16))[:,None]*np.array([r.uniform(.3,1),r.uniform(.3,1)])
    o=a+k*.6; f=n_(.35); o[:f]*=np.linspace(0,1,f)[:,None]; o[-f:]*=np.linspace(1,0,f)[:,None]; return o
def thunder(d=4.5,seed=3,close=.6):
    t=T(d); r=rng(seed); x=wn(d,seed); e=np.zeros_like(t)
    for _ in range(11): c=r.uniform(0,d*.55)**1.1; e+=r.uniform(.3,1)*np.where(t>c,np.exp(-(t-c)/r.uniform(.2,.9)),0)*np.minimum(1,np.maximum(0,(t-c))/.03)
    b=lp(x,170,3)*e[:,None]*3.2+lp(wn(d,seed+4),700)*(e**1.5)[:,None]*.55; c=hp(wn(d,seed+7),900)*env(len(t),.002,.11)[:,None]*1.3*close+bp(wn(d,seed+8),200,2400)*env(len(t),.004,.32)[:,None]*1.2*close; o=b+c; o*=np.minimum(1,(d-t)/.8)[:,None]; return rev(o,.3,3.)
def whoosh(d=.6,lo=250,hi=4200,seed=11,peak=.55,rise=False):
    x=wn(d,seed); t=T(d)/d; m=np.zeros_like(x); K=14
    for i in range(K):
        f=lo*(hi/lo)**(i/(K-1)); c=np.clip(t/peak,0,1) if not rise else t; c=np.where(t<peak,c,1-(t-peak)/(1-peak)*.75) if not rise else c; w=np.exp(-((c-i/(K-1))/.16)**2); m+=bp(x,f*.75,f*1.35)*w[:,None]
    e=np.where(t<peak,(t/peak)**2.2,(1-(t-peak)/(1-peak))**1.6) if not rise else t**2.4; pan=np.stack([np.cos(t*np.pi/2*.8+.15),np.sin(t*np.pi/2*.8+.15)],1); return m*e[:,None]*pan*2.2
def riser(d=2.,seed=13): 
    t=T(d); u=t/d; x=whoosh(d,300,7500,seed,rise=True)*.8; f=110*2**(u*1.6); s=sum(np.sin(2*np.pi*np.cumsum(f*k)/SR)/k for k in(1,2,3)); x+=(s*u**2.5*.10)[:,None]; q=n_(.012); x[-q:]*=np.linspace(1,0,q)[:,None]; return x
def impact(d=2.6,f0=95,f1=34,seed=17,bright=.5):
    t=T(d); f=f1+(f0-f1)*np.exp(-t/.055); s=np.sin(2*np.pi*np.cumsum(f)/SR)*env(len(t),.002,.55); s=np.tanh(s*1.6)*.8; k=lp(wn(d,seed),2600)*env(len(t),.001,.05)[:,None]*2.4*bright+bp(wn(d,seed+1),120,900)*env(len(t),.003,.22)[:,None]*1.1; return rev(st(s)+k,.28,2.8,4200)
def boom(d=3.,f=46): t=T(d); s=np.sin(2*np.pi*np.cumsum(f*(1+.9*np.exp(-t/.04)))/SR)*env(len(t),.004,.8); return st(np.tanh(s*1.8)*.7)
def crash(seed=23,d=3.6):
    """metal + glass"""
    t=T(d); r=rng(seed); o=np.zeros((len(t),2)); o+=lp(wn(d,seed),380,2)*env(len(t),.001,.16)[:,None]*5+bp(wn(d,seed+1),300,3800)*env(len(t),.001,.10)[:,None]*4.2
    for f in(173,241,318,427,563,742,981,1290,1711,2230): o+=(np.sin(2*np.pi*f*r.uniform(.97,1.03)*t+r.uniform(0,6))*env(len(t),.001,r.uniform(.05,.24))*r.uniform(.12,.34))[:,None]*np.array([r.uniform(.4,1),r.uniform(.4,1)])
    for _ in range(170): # glass
        c=.02+r.exponential(.38); 
        if c>d-.2: continue
        i=n_(c); m=n_(.16); f=r.uniform(2600,9800); e=np.exp(-np.arange(m)/SR/r.uniform(.006,.040)); o[i:i+m]+=(np.sin(2*np.pi*f*np.arange(m)/SR)*e*r.uniform(.02,.11)*np.exp(-c*.9))[:,None]*np.array([r.uniform(.2,1),r.uniform(.2,1)])
    o+=hp(wn(d,seed+5),3500)*(env(len(t),.004,.30)*.55)[:,None]; q=boom(d); return rev(np.tanh(o*.9)+q*.9,.22,2.4,7000)
def skid(d=.95,seed=29):
    t=T(d); r=rng(seed); j=np.interp(t,np.linspace(0,d,40),r.normal(0,1,40)); f=1180-260*t/d+34*j; s=np.zeros_like(t)
    for k,a in((1,1.),(2,.45),(3,.25),(1.5,.35)): s+=a*np.sin(2*np.pi*np.cumsum(f*k)/SR+.6*np.sin(2*np.pi*73*t))
    s*=(.7+.3*np.abs(np.interp(t,np.linspace(0,d,170),r.normal(0,1,170)))); x=st(s*.16)+bp(wn(d,seed),700,3600)*.55; e=np.minimum(1,t/.05)*np.minimum(1,(d-t)/.03); return x*e[:,None]
def click(f=2400,d=.03,seed=31,body=420): t=T(max(d*4,.12)); return st((np.sin(2*np.pi*f*t)*np.exp(-t/.0035)*.5+np.sin(2*np.pi*body*t)*np.exp(-t/.018)*.7+rng(seed).normal(0,1,len(t))*np.exp(-t/.0022)*.55)*.6)
def flap(seed=0,g=1.): 
    r=rng(1000+seed); t=T(.14); a=rng(seed).normal(0,1,len(t)); x=bp(a,900*r.uniform(.9,1.1),5200)*np.exp(-t/.006)*1.5+np.sin(2*np.pi*r.uniform(300,360)*t)*np.exp(-t/.014)*.55; y=np.roll(x,n_(.022))*.35; y[:n_(.022)]=0; return st((x+y)*g*.8,r.uniform(-.25,.25))
def clack(seed=0,p=1.): r=rng(2000+seed); t=T(.25); f=r.uniform(560,660)*p; x=np.sin(2*np.pi*f*t)*np.exp(-t/.030)*.75+np.sin(2*np.pi*f*2.71*t)*np.exp(-t/.013)*.42+np.sin(2*np.pi*f*.37*t)*np.exp(-t/.05)*.5+rng(seed).normal(0,1,len(t))*np.exp(-t/.0028)*.5; return rev(st(x*.7),.16,1.2)
def relay(on=True): t=T(.08); f=1900 if on else 1500; x=np.sin(2*np.pi*f*t)*np.exp(-t/.0028)*.6+np.sin(2*np.pi*430*t)*np.exp(-t/.010)*.5+rng(7 if on else 8).normal(0,1,len(t))*np.exp(-t/.0018)*.4; return st(x*.7)
def shutter(): t=T(.32); r=rng(41); x=np.zeros(len(t)); 
def shutter():
    n=n_(.34); x=np.zeros(n); 
    for c,a,q in((0,.9,.004),(.012,.6,.006),(.085,.35,.010),(.120,1.,.005),(.138,.5,.007)): m=n_(.09); i=n_(c); s=bp(rng(int(c*1e4)+3).normal(0,1,m),1100,7800)*np.exp(-np.arange(m)/SR/q)*a; x[i:i+m]+=s[:n-i] if i+m>n else s
    return st(x*.95)
def ringback(d=1.6): t=T(d); e=np.minimum(1,t/.02)*np.minimum(1,(d-t)/.03); x=np.sin(2*np.pi*425*t)*.5+.07*np.sin(2*np.pi*850*t); return st(bp(x*e,300,3000)*.8)
def pen(d=.9,seed=43):
    t=T(d); r=rng(seed); e=np.clip(np.interp(t,np.linspace(0,d,26),np.abs(r.normal(.55,.45,26))),0,1.2); return bp(wn(d,seed),1700,6400)*e[:,None]*(np.minimum(1,t/.03)*np.minimum(1,(d-t)/.05))[:,None]*.9
def buzz(d=.5): t=T(d); x=sum(np.sin(2*np.pi*100*k*t+k)*a for k,a in((1,.6),(2,.5),(3,.35),(5,.25),(7,.2),(11,.12),(17,.08))); return st(bp(x*(.7+.3*np.sign(np.sin(2*np.pi*13*t))),90,4200)*.35)
def heart(): t=T(.9); h=lambda c,a:np.where(t>c,np.sin(2*np.pi*(48+26*np.exp(-np.maximum(0,t-c)/.03))*(t-c))*np.exp(-np.maximum(0,t-c)/.09)*np.minimum(1,np.maximum(0,t-c)/.006),0)*a; return st(np.tanh((h(0,1)+h(.24,.72))*1.7)*.8)
def water(d,seed=51):
    t=T(d); r=rng(seed); o=lp(bp(wn(d,seed),180,1100),900)*(.45+.35*np.sin(t*1.4+.5)*np.sin(t*.63+1))[:,None]*1.0
    for _ in range(int(d*9)):
        i=r.integers(0,max(1,n_(d)-9000)); m=n_(r.uniform(.05,.16)); f=r.uniform(300,900); tt=np.arange(m)/SR; o[i:i+m]+=(np.sin(2*np.pi*(f*tt+f*r.uniform(1.5,4)*tt**2))*np.sin(np.pi*tt/tt[-1])**2*r.uniform(.03,.15))[:,None]*np.array([r.uniform(.3,1),r.uniform(.3,1)])
    return o
def fire(d,seed=61):
    t=T(d); r=rng(seed); o=lp(wn(d,seed),420)*1.0*(.8+.2*np.sin(t*5))[:,None]; 
    for _ in range(int(d*38)): i=r.integers(0,max(1,n_(d)-3000)); m=n_(.03); o[i:i+m]+=(bp(r.normal(0,1,m),900,8000)*np.exp(-np.arange(m)/SR/.004)*r.uniform(.1,.7))[:,None]*np.array([r.uniform(.3,1),r.uniform(.3,1)])
    return o
def shelffall(seed=91,d=1.9):
    """bracket snaps, books slide and drop, a vase breaks, plaster patters down"""
    r=rng(seed); o=np.zeros((n_(d),2)); 
    def put(x,t,g,p=0.):
        i=n_(t); m=min(len(x),len(o)-i); 
        if m>0: o[i:i+m]+=st(x[:m],p)*g
    def burst(lo,hi,q,m=.12,k=0): n=n_(m); return bp(r.normal(0,1,n),lo,hi)*np.exp(-np.arange(n)/SR/q)
    put(burst(700,4200,.010),.17,1.0,.3); put(burst(180,900,.030,.2),.175,1.1,.3); put(burst(1800,6500,.004),.195,.7,.35)
    for i in range(11):
        t=.42+i*.075+r.uniform(-.03,.03); tt=T(.16); f=r.uniform(85,150); p=r.uniform(-.1,.7); put(np.sin(2*np.pi*(f+60*np.exp(-tt/.012))*tt)*np.exp(-tt/.040),t,r.uniform(.35,.75),p); put(burst(420,2600,r.uniform(.010,.022)),t,r.uniform(.35,.8),p)
    for _ in range(26):
        t=1.02+r.exponential(.055); tt=T(.22); f=r.uniform(1900,7200); put(np.sin(2*np.pi*f*tt+r.uniform(0,6))*np.exp(-tt/r.uniform(.012,.060)),t,r.uniform(.05,.20),r.uniform(.1,.9))
    put(burst(2200,9000,.028,.2),1.02,.55,.5)
    for _ in range(110): put(burst(600,5200,r.uniform(.0012,.004),.03),.10+r.uniform(0,1.6)*r.uniform(.2,1),r.uniform(.10,.42),r.uniform(-.9,.9))
    return rev(o,.16,1.1,5200)[:n_(d)]
def rumble(d,seed=71): t=T(d); r=rng(seed); j=np.interp(t,np.linspace(0,d,int(d*22)+2),np.abs(r.normal(.7,.35,int(d*22)+2))); return lp(wn(d,seed),95,3)*5*j[:,None]+bp(wn(d,seed+1),200,1500)*(j**3)[:,None]*.5
def road(d,seed=81): t=T(d); return lp(wn(d,seed),520)*1.3+bp(wn(d,seed+1),1200,5200)*.42*(1+.2*np.sin(t*3))[:,None]
def ding(f=1318.5,d=1.6): t=T(d); return rev(st(sum(np.sin(2*np.pi*f*k*t)*np.exp(-t/q)*a for k,a,q in((1,.5,.42),(2.01,.22,.22),(3.02,.12,.12),(5.1,.05,.05)))),.3,1.8)
# ---------- music
class Score:
    def __init__(s): s.tr={}
    def note(s,inst,t,d,p,v=80): s.tr.setdefault(inst,[]).append((t,d,p,int(max(1,min(127,v))))); return s
    def chord(s,inst,t,d,ps,v=80,strum=0.): [s.note(inst,t+i*strum,d,p,v) for i,p in enumerate(ps)]; return s
    def render(s,dur,gains=None,sf_=SF3):
        """each instrument -> stereo stem. inst=(program,name) ; program 128 = drum kit"""
        out={}
        for inst,ns in s.tr.items():
            pg=inst[0]; ch=9 if pg>=128 else 0; mf=mido.MidiFile(ticks_per_beat=960); tk=mido.MidiTrack(); mf.tracks.append(tk); tk.append(mido.MetaMessage('set_tempo',tempo=500000)); ev=[(0,0,mido.Message('program_change',channel=ch,program=pg-128 if pg>=128 else pg)),(0,0,mido.Message('control_change',channel=ch,control=91,value=0)),(0,0,mido.Message('control_change',channel=ch,control=93,value=0))]
            for t,d,p,v in ns: ev+=[(t,2,mido.Message('note_on',channel=ch,note=p,velocity=v)),(t+d,1,mido.Message('note_off',channel=ch,note=p,velocity=0))]
            last=0
            for t,_,m in sorted(ev,key=lambda e:(e[0],e[1])): k=int(round(max(0,t)*1920)); tk.append(m.copy(time=k-last)); last=k
            fd,mp=tempfile.mkstemp('.mid'); os.close(fd); mf.save(mp); wp=mp[:-4]+'.wav'; subprocess.run(['fluidsynth','-ni','-q','-o','synth.dynamic-sample-loading=1','-g','0.7','-r',str(SR),'-R','0','-C','0','-F',wp,sf_,mp],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); x,_=sf.read(wp); os.remove(mp); os.remove(wp); x=x[:n_(dur)]; x=np.vstack([x,np.zeros((n_(dur)-len(x),2))]) if len(x)<n_(dur) else x; out[inst]=x
        return out
def lufs(x):
    fd,p=tempfile.mkstemp('.wav'); os.close(fd); sf.write(p,x,SR,subtype='FLOAT'); r=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',p,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr; os.remove(p); g=lambda k:float([l for l in r.splitlines() if k in l][-1].split(':')[1].split()[0]); return g('I:'),g('Peak:'),g('LRA:')
def master(x,out,target=-14.5,fade=.35):
    x=hp(x,28); 
    for _ in range(3):
        g=target-lufs(x)[0]; x=x*10**(g/20); # soft clip + lookahead limiter
        a=np.abs(x).max(1); w=n_(.004); from_=maximum_filter1d(a,2*w+1); gr=np.minimum(1,.87/np.maximum(from_,1e-6)); k=np.hanning(2*w+1); k/=k.sum(); rel=np.copy(gr); c=math.exp(-1/(SR*.09)); 
        rel=_release(gr,c); gr=np.convolve(np.pad(rel,(w,w),mode='edge'),k,'valid'); x=x*gr[:,None]
    f=n_(fade); x[-f:]*=np.linspace(1,0,f)[:,None]**1.2; x[:200]*=np.linspace(0,1,200)[:,None]; sf.write(out,np.clip(x,-.98,.98),SR,subtype='PCM_24'); r=lufs(x); print(os.path.basename(out),'LUFS %.1f peak %.1f LRA %.1f'%r); return r
import numba
@numba.njit(cache=True)
def _release(g,c):
    o=np.empty_like(g); y=1.
    for i in range(len(g)): y=g[i] if g[i]<y else g[i]+(y-g[i])*c; o[i]=y
    return o
