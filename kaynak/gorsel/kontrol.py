# finished film: are there really 60 different pictures a second, and where does the picture jump?  kontrol.py file...
import sys,cv2,numpy as np
for f in sys.argv[1:]:
    v=cv2.VideoCapture(f); p=None; D=[]
    while 1:
        ok,a=v.read()
        if not ok: break
        g=cv2.cvtColor(cv2.resize(a,(270,480),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY).astype('f4')
        if p is not None: D.append(float(np.abs(g-p).mean()))
        p=g
    D=np.array(D); J=[i for i in range(2,len(D)-2) if D[i]>4*max(D[i-2:i].mean(),D[i+1:i+3].mean(),.5)]; S=np.where(D<.02)[0]
    print(f.split('/')[-1],'pictures',len(D)+1,'| same as the one before:',len(S),[round((i+1)/60,2) for i in S[:8]],'| usual change %.2f'%np.median(D),'| sudden jumps at s:',[round((i+1)/60,2) for i in J])
