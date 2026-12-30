# sounds of a building site, all made from numbers (film 14): hammer on formwork, steel bars, a slab that lands, wind in a scaffold net, steps on gravel, padlock, shovel and soil, reverse signal
from snd2 import *
def tak(seed=1,p=1.,g=1.):
    """hammer on a plywood panel"""
    r=rng(5000+seed); t=T(.22); f=r.uniform(330,420)*p; x=np.sin(2*np.pi*f*t)*np.exp(-t/.020)*.8+np.sin(2*np.pi*f*2.37*t)*np.exp(-t/.011)*.42+np.sin(2*np.pi*f*4.1*t)*np.exp(-t/.006)*.25+bp(r.normal(0,1,len(t)),900,5200)*np.exp(-t/.0035)*.55; return rev(st(np.tanh(x*1.3)*.5*g,r.uniform(-.5,.5)),.16,.8)
def demir(seed=1,p=1.,d=.7,g=1.):
    """a steel bar touches another one"""
    r=rng(5100+seed); t=T(d); o=np.zeros((len(t),2))
    for k,a in((1,.5),(1.83,.42),(2.76,.36),(3.91,.28),(5.4,.20),(7.2,.12)): f=760*p*k*r.uniform(.985,1.015); o+=(np.sin(2*np.pi*f*t+r.uniform(0,6))*np.exp(-t/(r.uniform(.10,.24)/k**.55))*a)[:,None]*np.array([r.uniform(.4,1),r.uniform(.4,1)])
    o+=(hp(r.normal(0,1,len(t)),3000)*np.exp(-t/.003)*.5)[:,None]; return rev(o*.22*g,.24,1.3,8000)
def beton(seed=1,f=52.,g=1.):
    """a slab lands: short, heavy, dry"""
    t=T(.75); r=rng(5200+seed); x=np.sin(2*np.pi*np.cumsum(f*(1+1.5*np.exp(-t/.022)))/SR)*np.exp(-t/.16)*.9; x=np.tanh(x*1.7)*.62; n=lp(r.normal(0,1,(len(t),2)),900)*np.exp(-t/.035)[:,None]*1.0+bp(r.normal(0,1,(len(t),2)),1200,4200)*np.exp(-t/.012)[:,None]*.35; return rev(st(x)+n*.55,.16,1.1,4200)*g
def tente(d=2.,seed=1,hz=6.2):
    """torn netting beats in the wind"""
    r=rng(5300+seed); t=T(d); o=np.zeros((len(t),2)); c=.02
    while c<d-.12: m=n_(.12); i=n_(c); e=np.arange(m)/SR; q=bp(r.normal(0,1,(m,2)),260,3400)*(np.minimum(1,e/.004)*np.exp(-e/.026))[:,None]; o[i:i+m]+=q[:len(o)-i]*r.uniform(.25,1.); c+=r.uniform(.6,1.5)/hz
    return rev(o*.55,.14,.9)
def adim(d=1.,seed=1,hz=2.3):
    """steps on gravel"""
    r=rng(5400+seed); o=np.zeros((n_(d+.2),2)); c=.04
    while c<d-.1:
        for _ in range(26): i=n_(c+abs(r.normal(0,.045))); m=n_(.012); e=np.arange(m)/SR; f=r.uniform(1400,5200); o[i:i+m]+=((np.sin(2*np.pi*f*e)*.4+r.normal(0,1,m)*.5)*np.exp(-e/r.uniform(.0015,.004))*r.uniform(.05,.30))[:len(o)-i,None]
        i=n_(c); m=n_(.10); e=np.arange(m)/SR; o[i:i+m]+=(np.sin(2*np.pi*78*e)*np.exp(-e/.03)*.35)[:,None]; c+=1/hz*r.uniform(.94,1.06)
    return rev(o*.8,.12,.8)
def kilit(seed=1): o=Mix(.7); o.add(click(1700,.02,seed+80,480),.0,.9).add(demir(seed+3,2.1,.4),.01,.55).add(click(2500,.02,seed+81,700),.09,.7); return o.b
def kepce(d=1.2,seed=1):
    """earth slides out of the bucket"""
    r=rng(5500+seed); t=T(d); e=np.minimum(1,t/.08)*np.minimum(1,(d-t)/.5)**1.5; o=lp(r.normal(0,1,(len(t),2)),620)*e[:,None]*1.5+bp(r.normal(0,1,(len(t),2)),900,3600)*(e**2)[:,None]*.20
    for _ in range(int(60*d)): i=n_(r.uniform(.03,d-.05)); m=n_(.02); q=np.arange(m)/SR; o[i:i+m]+=(np.sin(2*np.pi*r.uniform(300,1500)*q)*np.exp(-q/.005)*r.uniform(.05,.28))[:,None]*np.array([r.uniform(.3,1),r.uniform(.3,1)])
    return o*.5
def geri(n=3,f=1180.):
    """a machine reverses somewhere on the site"""
    t=T(.28); x=lp(np.sin(2*np.pi*f*t)*np.minimum(1,t/.01)*np.minimum(1,(.28-t)/.02)*.10,2600); o=Mix(n*.62+.3); [o.add(rev(st(x,.35),.5,2.4),k*.62,1.) for k in range(n)]; return o.b
if __name__=='__main__':
    for k in('tak','demir','beton','tente','adim','kilit','kepce','geri'): x=globals()[k](); print(k,x.shape,'peak %.2f rms %.3f'%(np.abs(x).max(),np.sqrt((x**2).mean())),np.isnan(x).any())
