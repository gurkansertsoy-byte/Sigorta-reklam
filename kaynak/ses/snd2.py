# more synthesised effects for the new films
from snd import *
def put(o,x,t,g=1.,p=0.):
    x=st(x,p) if x.ndim==1 else x; i=n_(t)
    if i<0: x=x[-i:]; i=0
    m=min(len(x),len(o)-i)
    if m>0: o[i:i+m]+=x[:m]*g
def zil(d=.42,f=112.,seed=1):
    """apartment door buzzer"""
    t=T(d); r=rng(seed); s=np.sign(np.sin(2*np.pi*f*t+.7*np.sin(2*np.pi*f*.5*t)))*.5+sum(np.sin(2*np.pi*f*k*t+k*k)*a for k,a in((3,.4),(5,.34),(8,.25),(13,.2),(21,.12))); s=bp(s,240,5200)*(.82+.18*np.sign(np.sin(2*np.pi*27*t))); e=np.minimum(1,t/.004)*np.minimum(1,(d-t)/.012); return rev(st(s*e*.30),.20,1.1,4200)
def dingdong(g=1.): 
    o=np.zeros((n_(2.6),2)); put(o,ding(659.3,1.9),0,.9); put(o,ding(523.3,1.9),.46,.9); return o*g
def kepenk(d=1.9,seed=5):
    """metal roller shutter going up"""
    r=rng(seed); o=np.zeros((n_(d+.6),2)); t=0.; k=0
    while t<d:
        u=t/d; tt=T(.09); f=r.uniform(900,1500); x=(np.sin(2*np.pi*f*tt)*np.exp(-tt/.012)*.35+np.sin(2*np.pi*f*2.6*tt)*np.exp(-tt/.007)*.22+bp(r.normal(0,1,len(tt)),700,6200)*np.exp(-tt/.010)*.8); put(o,x,t,.32+.30*u,r.uniform(-.4,.4)); t+=.085-.035*math.sin(math.pi*min(1,u*1.05))+r.uniform(-.006,.006); k+=1
    q=T(d); put(o,bp(wn(d,seed+3),180,1400)*(np.sin(np.pi*np.minimum(1,q/d))**.6)[:,None],0,.55); put(o,clack(7,.42),d-.02,1.0); put(o,boom(.8,70),d,.35); return rev(o,.16,1.2,5200)
def spark(d=.55,seed=9,n=26):
    r=rng(seed); o=np.zeros((n_(d+.2),2)); q=T(d); put(o,buzz(d)*np.exp(-q/.22)[:,None],0,1.1)
    for _ in range(n):
        tt=T(.03); c=r.exponential(d*.26)
        if c<d: put(o,bp(r.normal(0,1,len(tt)),1800,12000)*np.exp(-tt/r.uniform(.001,.005)),c,r.uniform(.4,1.5)*np.exp(-c*1.5),r.uniform(-.5,.5))
    return o
def gull(seed=3,p=1.):
    r=rng(seed); o=np.zeros((n_(1.9),2)); t0=0.
    for i in range(r.integers(3,6)):
        d=r.uniform(.16,.30); t=T(d); u=t/d; f=(1450+520*np.sin(np.pi*np.minimum(1,u*1.4))-620*u)*p*r.uniform(.94,1.06); ph=2*np.pi*np.cumsum(f)/SR; x=(np.sin(ph)+.5*np.sin(2*ph)+.28*np.sin(3*ph))*np.sin(np.pi*u)**.7*(.85+.15*np.sin(2*np.pi*61*t)); put(o,bp(x,700,6500)*.20,t0,1.-.12*i,r.uniform(-.2,.6)); t0+=d+r.uniform(.05,.14)
    return rev(o,.45,2.6,4200)
def horn(d=2.6,f=146.8):
    """ferry in the distance"""
    t=T(d); e=np.minimum(1,t/.28)*np.minimum(1,(d-t)/.7); x=sum(np.sin(2*np.pi*f*k*q*t+k)/k**1.1 for k in range(1,9) for q in(1.,1.189)); return rev(st(lp(x*e*.10,900),.35),.7,3.4,2600)
def birds(d,seed=11,n=3.2):
    r=rng(seed); o=np.zeros((n_(d),2))
    for _ in range(int(d*n)):
        c=r.uniform(0,d); f0=r.uniform(2900,5200); p=r.uniform(-.8,.8); g=r.uniform(.03,.10)
        for j in range(r.integers(1,5)): dd=r.uniform(.04,.10); t=T(dd); f=f0*(1+r.uniform(-.18,.18)*np.sin(np.pi*t/dd))+r.uniform(-300,300); put(o,np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*t/dd)**1.5,c+j*r.uniform(.08,.13),g,p)
    return rev(o,.35,1.8,7000)[:n_(d)]
def wind(d,seed=13,f=500): t=T(d); r=rng(seed); g=np.interp(t,np.linspace(0,d,int(d*1.4)+3),r.uniform(.35,1.,int(d*1.4)+3)); return bp(wn(d,seed),120,f*2.2)*(g**1.6)[:,None]*1.3
def street(d,seed=15): t=T(d); e=np.minimum(1,t/.25)*np.minimum(1,(d-t)/.25); return (lp(wn(d,seed),340)*1.2+bp(wn(d,seed+1),900,3600)*.16)*e[:,None]
def sea(d,seed=17): t=T(d); e=np.minimum(1,t/.3)*np.minimum(1,(d-t)/.3); return (bp(wn(d,seed),220,2600)*(.42+.34*np.sin(2*np.pi*.27*t+.6))[:,None]+lp(wn(d,seed+1),260)*.6)*e[:,None]
def bikebell(seed=19):
    o=np.zeros((n_(1.6),2))
    for c,g in((0,1.),(.075,.7),(.15,.85),(.225,.55)): put(o,ding(2217,1.1),c,.42*g)
    return o
def clink(f=2900): t=T(.7); return rev(st(sum(np.sin(2*np.pi*f*k*t)*np.exp(-t/q)*a for k,a,q in((1,.5,.16),(1.52,.3,.09),(2.41,.18,.05)))*.35),.28,1.2)
def rattle(d=2.2,seed=23):
    """china in a shaking cabinet"""
    r=rng(seed); o=np.zeros((n_(d+.3),2)); t=0.
    while t<d: 
        tt=T(.16); f=r.uniform(2200,5400); put(o,np.sin(2*np.pi*f*tt)*np.exp(-tt/r.uniform(.012,.05))+.4*np.sin(2*np.pi*f*1.51*tt)*np.exp(-tt/.02),t,r.uniform(.04,.17)*(.4+.6*math.sin(math.pi*min(1,t/d))),r.uniform(-.7,.7)); t+=r.uniform(.018,.075)
    return rev(o,.2,1.1,7000)
def creak(d=.8,f=310,seed=27): t=T(d); r=rng(seed); j=np.interp(t,np.linspace(0,d,18),r.uniform(.8,1.2,18)); ph=2*np.pi*np.cumsum(f*j)/SR; p=np.maximum(0,np.sin(2*np.pi*np.cumsum(34*j)/SR))**6; return st(bp((np.sin(ph)+.6*np.sin(2.3*ph))*p*np.sin(np.pi*t/d),200,3000)*.30)
def screw(d=.7,seed=29): t=T(d); return st(bp(rng(seed).normal(0,1,len(t)),1400,5200)*np.maximum(0,np.sin(2*np.pi*3.2*t))**2*.25)
def paper(d=.45,seed=33): t=T(d); r=rng(seed); e=np.interp(t,np.linspace(0,d,14),np.abs(r.normal(.5,.4,14)))*np.sin(np.pi*t/d); return bp(wn(d,seed),1600,9000)*e[:,None]*.9
if __name__=='__main__':
    for k in('zil','dingdong','kepenk','spark','gull','horn','bikebell','clink','rattle','creak','screw','paper'): x=globals()[k](); print(k,x.shape,'peak %.2f rms %.3f'%(np.abs(x).max(),np.sqrt((x**2).mean())),np.isnan(x).any())
    for k in('birds','wind','street','sea'): x=globals()[k](3.); print(k,x.shape,'peak %.2f rms %.3f'%(np.abs(x).max(),np.sqrt((x**2).mean())),np.isnan(x).any())
def motor(d,seed=61,f=41.):
    """a lorry's diesel engine under way, heard from outside: firing pulses, turbo hiss"""
    t=T(d); r=rng(seed); j=np.interp(t,np.linspace(0,d,int(d*6)+3),r.normal(1,.012,int(d*6)+3)); ph=2*np.pi*np.cumsum(f*j)/SR; x=sum(np.sin(k*ph+k*k)*a for k,a in((1,.55),(2,.80),(3,.42),(4,.34),(6,.20),(9,.09))); x=np.tanh(x*.8)*(.86+.14*np.sin(ph/2)); e=np.minimum(1,t/.35)*np.minimum(1,(d-t)/.35); return (st(lp(x,420)*.30)+bp(wn(d,seed+1),900,2600)*.10+bp(wn(d,seed+2),5200,8200)*.05)*e[:,None]
def hava(d=.75,seed=63):
    """air brake letting go"""
    t=T(d); return rev(bp(wn(d,seed),1700,9500)*(np.minimum(1,t/.006)*np.exp(-np.maximum(0,t-.10)/.13))[:,None]*1.2,.14,.9)
def cirt(seed=67,n=6):
    """ratchet of a lashing strap"""
    o=Mix(.62); [o.add(click(1900+90*k,.02,seed+k,640),.02+.085*k,.55+.05*k) for k in range(n)]; return o.b
