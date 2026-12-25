# layout check: every film with grey stand-ins for pictures that are not finished yet.  bos.py out.jpg fN t,t,t cols w
import sys; sys.path.insert(0,'/opt/ad/comp')
import engine as E,numpy as np,cv2,os
_o=E.sset; _c=E.conf
def sset(n):
    if os.path.exists(f'/opt/ad/sets/{n}.npy'): return _o(n)
    if n.endswith('_d'): return np.full((2112,1188),.5,'f4')
    a=(np.linspace(.62,.40,2112)[:,None,None]*np.ones((1,1188,3))*255).astype('u1').copy(); cv2.putText(a,n,(60,1700),0,3,(25,25,25),6); return (a/255.).astype('f4')
def conf(n,p='a'):
    try: return _c(n,p)
    except Exception: return np.full((1,1920,1080,3),.12,'f2')
import foto,parts,zilsahne,filmler
for m in(E,foto,parts,zilsahne,filmler):
    if hasattr(m,'sset'): m.sset=sset
    if hasattr(m,'conf'): m.conf=conf
if __name__=='__main__':
    zilsahne._z.setdefault('c',np.zeros_like(zilsahne.P('a')[:8],'f2')) if os.path.exists('/opt/ad/conf/zil_a.npy') and not os.path.exists('/opt/ad/conf/zil_c.npy') else None
    f=filmler.ALL[sys.argv[2]](); E.sheet(f,[float(x) for x in sys.argv[3].split(',')],sys.argv[1],cols=int(sys.argv[4]),w=int(sys.argv[5]))
