# contact sheet of conformed linear shots through the AgX view: name[:pass+pass] ...
import sys; sys.path.insert(0,'/opt/ad/comp')
import numpy as np,cv2,color
out=sys.argv[1]; rows=[]
for a in sys.argv[2:]:
    q_=a.split(':'); n=q_[0]; p=q_[1] if len(q_)>1 else 'a'; e=q_[2] if len(q_)>2 else 0; ps=p.split('+'); ms=[np.load(f'/opt/ad/conf/{n}_{q}.npy',mmap_mode='r') for q in ps]; N=ms[0].shape[0]; r=[]
    for k in (0,.2,.4,.6,.8,1):
        i=int(round(k*(N-1))); x=sum(np.asarray(m[i,::4,::4],'f4') for m in ms); o=np.ascontiguousarray((np.clip(color.agx(x,float(e)),0,1)*255).astype('uint8')[:,:,::-1]); cv2.putText(o,f'{n} {p} {i}',(6,470),0,.45,(0,255,255),1,cv2.LINE_AA); r.append(o)
    rows.append(np.hstack(r))
cv2.imwrite(out,np.vstack(rows),[1,90])
