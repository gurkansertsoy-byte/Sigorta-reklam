"""basyol.py: the girl on the bicycle (film 12) looks ahead all the time. Her head of the photo is put on her neck in every time cell of the clip, as large as she is at that moment (gövde = shirt and sleeves, tracked);
these pictures become latents (clip/f12_basyol.npy) from which bolge.py dit starts (parca: yol). Only a sketch: with the noise on top of it the model draws head, hair and light anew.
   basyol.py resim   pictures (out/basyol.jpg)      basyol.py kod   latents"""
import sys; sys.path.insert(0,'/opt/ad/src')
import numpy as np,cv2
KAY='/opt/ad/clip/f12_bas2.npy'      # the same cut-out, already decoded: everything around the head is the finished clip
BAS=[(364,300),(363,262),(376,232),(398,205),(425,186),(455,176),(480,177),(505,185),(530,202),(548,227),(557,256),(559,300),(557,330),(546,332),(546,360),(557,395),(567,440),(573,500),(577,560),(562,574),(545,586),(480,586),(455,576),(440,576),(395,580),(370,574),(357,548),(355,480),(361,430),(371,395),(384,362),(381,326),(371,318)]      # helmet, face, hair and neckline in picture 0
BOY=(455,420)      # the neck
# old head in the clip: picture -> left, right, top of the helmet, chin
ESKI={0:(364,554,180,404),4:(354,544,176,404),8:(338,534,174,404),12:(312,526,172,404),16:(296,526,170,400),20:(282,518,170,404),24:(276,508,170,410),28:(276,496,168,426),32:(278,488,166,440),36:(256,480,168,448),40:(230,462,178,464),44:(194,440,152,448),48:(176,434,114,416),52:(146,420,104,412),56:(96,376,96,430),60:(60,350,96,430),64:(20,320,100,440)}
def iz(v,g):
    m=np.zeros(g[0].shape,'u1'); M=np.eye(3); R=[M.copy()]; box=np.array([[270,430],[640,430],[640,640],[270,640]],'f4')
    for i in range(1,len(g)):
        b=cv2.perspectiveTransform(box[None],M)[0]; m[:]=0; cv2.fillConvexPoly(m,b.round().astype(int),255); m[700:]=0
        p=cv2.goodFeaturesToTrack(g[i-1],600,.004,6,mask=m); q,st,_=cv2.calcOpticalFlowPyrLK(g[i-1],g[i],p,None,winSize=(25,25),maxLevel=4); r,_,_=cv2.calcOpticalFlowPyrLK(g[i],g[i-1],q,None,winSize=(25,25),maxLevel=4); ok=(np.abs(r-p).max((1,2))<.6)&(st[:,0]>0)
        A,_=cv2.estimateAffinePartial2D(p[ok],q[ok],ransacReprojThreshold=1.5,maxIters=5000); M=np.vstack([A,[0,0,1]])@M; R.append(M.copy())
    return R
def resimler():
    v=np.load(KAY); g=[cv2.cvtColor(a,cv2.COLOR_RGB2GRAY) for a in v]; R=iz(v,g); H,W=g[0].shape; bas=v[0].astype('f4'); mk=np.zeros((H,W),'f4'); cv2.fillPoly(mk,[np.array(BAS)],1.,lineType=cv2.LINE_AA); mk=cv2.GaussianBlur(mk,(0,0),2.); L=[]
    for t in range(1,9):
        p=8*t-4; s=float(np.hypot(R[p][0,0],R[p][1,0])); n=R[p]@np.array([*BOY,1.]); A=np.array([[s,0,n[0]-s*BOY[0]],[0,s,n[1]-s*BOY[1]]],'f4'); b=cv2.warpAffine(bas,A,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); m=np.clip(cv2.warpAffine(mk,A,(W,H)),0,1)
        x0,x1,y0,y1=ESKI[p]; e=np.zeros((H,W),'u1'); cv2.ellipse(e,((x0+x1)//2,(y0+y1)//2),((x1-x0)//2+14,(y1-y0)//2+14),0,0,360,255,-1); k=2; z=cv2.resize(v[p],(W//k,H//k),interpolation=cv2.INTER_AREA); z=cv2.inpaint(z,cv2.resize(e,(W//k,H//k),interpolation=cv2.INTER_NEAREST),7,cv2.INPAINT_TELEA); z=cv2.GaussianBlur(cv2.resize(z,(W,H),interpolation=cv2.INTER_CUBIC).astype('f4'),(0,0),4); q=cv2.GaussianBlur(e.astype('f4')/255,(0,0),4)[...,None]
        a=v[p].astype('f4')*(1-q)+z*q; a=a*(1-m[...,None])+b*m[...,None]; L.append(np.clip(a,0,255)); print('time cell %d picture %d scale %.3f neck %.0f %.0f'%(t,p,s,*n[:2]))
    return np.array(L,'f4')/255
if __name__=='__main__':
    L=resimler()
    if sys.argv[1]=='resim': u=[cv2.resize(a,(528,576),interpolation=cv2.INTER_AREA) for a in L]; cv2.imwrite('/opt/ad/out/basyol.jpg',(np.vstack([np.hstack(u[:4]),np.hstack(u[4:])])[:,:,::-1]*255).astype('u1'),[1,92])
    else:
        from lrun import *
        H,W=L.shape[1:3]; m=ov.Core().compile_model(venc(H//4,W//4,9),'CPU',CFG()); KEEP.clear(); gc.collect(); Z=[]
        for a in L: t=time.time(); Z.append(m([patch(np.repeat(h264(a,23)[None],9,0))])[0][:,:,1:2]); print(Z[-1].shape,'std %.2f %.1fs'%(Z[-1].std(),time.time()-t),flush=True)
        np.save(CL+'f12_basyol.npy',np.concatenate(Z,2)[0].astype('f4')); print('BASYOLDONE')
