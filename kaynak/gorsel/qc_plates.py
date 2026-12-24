# every picture belongs to one film only, and no two pictures show nearly the same thing
import re,sys,glob,cv2,numpy as np
s=open('/opt/ad/comp/filmler.py').read(); P=re.split(r'\n# ---------- (\d+) ',s); bad=0; use={}
for i in range(1,len(P),2):
    f=P[i]; q=set(re.findall(r"'(f\d+_[a-z0-9_]+)'",P[i+1])); use[f]=q
    for k in q:
        if k.split('_')[0]!='f'+f: print('film',f,'uses',k); bad+=1
print('pictures per film:',{f:len(q) for f,q in use.items()},'foreign pictures:',bad)
def h(k): a=np.clip(np.load(f'/opt/ad/sets/{k}.npy').astype('f4'),0,1); g=cv2.resize(cv2.cvtColor(a,cv2.COLOR_RGB2GRAY),(17,16),interpolation=cv2.INTER_AREA); return (g[:,1:]>g[:,:-1]).ravel()
K=[k for f in use for k in sorted(use[f]) if glob.glob(f'/opt/ad/sets/{k}.npy')]; H=[h(k) for k in K]; L=[]
for i in range(len(K)):
    for j in range(i+1,len(K)):
        if K[i].split('_')[0]!=K[j].split('_')[0]: L.append((np.mean(H[i]!=H[j]),K[i],K[j]))
print('most alike pictures of different films (0 = same, 0.5 = unrelated):'); [print('  %.2f %s %s'%a) for a in sorted(L)[:5]]
