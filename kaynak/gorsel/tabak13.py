"""plates of film 13: tabak13.py name picture [ayna] [kay=130]      ayna: mirrored, kay: the picture sits that many pixels lower (the sky goes on above it)"""
import sys; sys.path[:0]=['/opt/ad/src','/opt/ad/comp']
import numpy as np,cv2
n,f=sys.argv[1:3]; W,H=1188,2112; a=cv2.imread(f)[:,:,::-1].astype('f4')/255; ay='ayna' in sys.argv; kay=next((int(x[4:]) for x in sys.argv if x.startswith('kay=')),0)
if ay: a=np.ascontiguousarray(a[:,::-1])
if a.shape[1]>W: u=cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA); u=u+np.clip(u-cv2.GaussianBlur(u,(0,0),1.2),-.06,.06)*.45
else:
    import sr; l=cv2.resize(a,(W,H),interpolation=cv2.INTER_LANCZOS4); l=l+np.clip(l-cv2.GaussianBlur(l,(0,0),1.6),-.10,.10)*.85; u=sr.up(a,W,H)*.30+l*.70
if kay:      # the upper rows of the sky, evened out, are drawn out upwards
    t=np.array([u[y:y+8].mean(0) for y in range(0,240,8)]); t=cv2.GaussianBlur(t,(0,0),sigmaX=60,sigmaY=3); y=np.arange(kay)-kay; s0=t[0][None]; d=(t[0]-t[-1])/232.; sky=np.clip(s0-d[None]*0+(-y)[:,None,None]*d[None]*np.linspace(.5,1,kay)[:,None,None],0,1); b=np.vstack([sky.astype('f4'),u[:H-kay]]); q=60; w=np.linspace(0,1,q)[:,None,None]; b[kay:kay+q]=b[kay:kay+q]*w+np.repeat(sky[-1:],q,0)*(1-w); u=b
r=np.random.default_rng(13); g=cv2.GaussianBlur(r.normal(0,1,(H,W)).astype('f4'),(0,0),.8)*.013; np.save(f'/opt/ad/sets/{n}.npy',np.clip(u+g[:,:,None],0,1).astype('f2')); cv2.imwrite(f'/opt/ad/logs/tabak_{n}.jpg',(np.clip(cv2.resize(u,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA),0,1)[:,:,::-1]*255).astype('u1')); print(n,u.shape,flush=True)
