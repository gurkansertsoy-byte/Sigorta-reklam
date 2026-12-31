# raw clip: how long is the step from every picture to the next one, compared with its neighbours? 1 = even, 2 = one picture is missing (then: adim={picture: 2} in parca.py), 0 = shown twice.   adim.py name
import numpy as np,cv2,sys
n=sys.argv[1]; v=np.load(f'/opt/ad/clip/{n}.npy',mmap_mode='r'); T=len(v); d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); g=[cv2.resize(cv2.cvtColor(np.asarray(v[i]),cv2.COLOR_RGB2GRAY),None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA) for i in range(T)]
F=np.stack([cv2.resize(cv2.GaussianBlur(d.calc(g[i],g[i+1],None),(0,0),3),None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA)*2 for i in range(T-1)]); r=np.ones(T-1)
for i in range(1,T-2):
    m=(F[i-1]+F[i+1])/2; w=(np.hypot(*F[i-1].transpose(2,0,1))>.25)&(np.hypot(*F[i+1].transpose(2,0,1))>.25); a,b=F[i][w],m[w]; r[i]=(a*b).sum()/max((b*b).sum(),1e-6) if w.sum()>40 else np.nan
print(n,'uneven steps:',[(i,round(float(q),2)) for i,q in enumerate(r) if q>1.7 or q<.35]); print('usual %.2f'%np.nanmedian(r),' every 24th from 21:',np.round(r[21::24],2).tolist())
