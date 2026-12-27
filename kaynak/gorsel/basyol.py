"""basyol.py: the girl on the bicycle (film 12) looks ahead all the time. Her head of the photo is put on her neck in every picture of the clip, as large as she is at that moment (shirt and sleeves are tracked).
This sketch, a moving film, becomes latents (clip/f12_basyol.npy) from which bolge.py dit starts (parca: yol); with some noise on top of it the model draws head, hair and light anew.
(First try: one standing picture per time cell. The clip then moved in jerks with double heads in between.)
   basyol.py resim   pictures (out/basyol.jpg, out/basyol.mp4)      basyol.py kod   latents"""
import sys; sys.path.insert(0,'/opt/ad/src')
import numpy as np,cv2
KAY='/opt/ad/clip/f12_bas2.npy'      # the same cut-out, already decoded: everything around the head is the finished clip
BAS=[(364,300),(363,262),(376,232),(398,205),(425,186),(455,176),(480,177),(505,185),(530,202),(548,227),(557,256),(559,300),(557,330),(546,332),(546,360),(557,395),(567,440),(573,500),(577,560),(562,574),(545,586),(480,586),(455,576),(440,576),(395,580),(370,574),(357,548),(355,480),(361,430),(371,395),(384,362),(381,326),(371,318)]      # helmet, face, hair and neckline in picture 0
BOY=(455,420)      # the neck
SAL=1.8      # degrees: the head sways a little while she pedals
# old head in the clip: picture -> left, right, top of the helmet, chin
ESKI={0:(364,554,180,404),4:(354,544,176,404),8:(338,534,174,404),12:(312,526,172,404),16:(296,526,170,400),20:(282,518,170,404),24:(276,508,170,410),28:(276,496,168,426),32:(278,488,166,440),36:(256,480,168,448),40:(230,462,178,464),44:(194,440,152,448),48:(176,434,114,416),52:(146,420,104,412),56:(96,376,96,430),60:(60,350,96,430),64:(20,320,100,440)}
def yumusat(a,s): return cv2.GaussianBlur(np.asarray(a,'f8').reshape(len(a),-1),(1,0),sigmaX=1e-3,sigmaY=s,borderType=cv2.BORDER_REPLICATE).reshape(np.shape(a))
def iz(g):
    m=np.zeros(g[0].shape,'u1'); M=np.eye(3); R=[M.copy()]; box=np.array([[270,430],[640,430],[640,640],[270,640]],'f4')
    for i in range(1,len(g)):
        b=cv2.perspectiveTransform(box[None],M)[0]; m[:]=0; cv2.fillConvexPoly(m,b.round().astype(int),255); m[700:]=0
        p=cv2.goodFeaturesToTrack(g[i-1],600,.004,6,mask=m); q,st,_=cv2.calcOpticalFlowPyrLK(g[i-1],g[i],p,None,winSize=(25,25),maxLevel=4); r,_,_=cv2.calcOpticalFlowPyrLK(g[i],g[i-1],q,None,winSize=(25,25),maxLevel=4); ok=(np.abs(r-p).max((1,2))<.6)&(st[:,0]>0)
        A,_=cv2.estimateAffinePartial2D(p[ok],q[ok],ransacReprojThreshold=1.5,maxIters=5000); M=np.vstack([A,[0,0,1]])@M; R.append(M.copy())
    return R
def film():
    v=np.load(KAY); N=len(v); g=[cv2.cvtColor(a,cv2.COLOR_RGB2GRAY) for a in v]; R=iz(g); H,W=g[0].shape; k=2
    s=np.array([np.hypot(r[0,0],r[1,0]) for r in R]); n=np.array([(r@np.array([*BOY,1.]))[:2] for r in R]); w=np.clip(np.arange(N)/6,0,1); s2,n2=yumusat(s,1.8),yumusat(n,1.8); s=s*(1-w)+s2*w; n=n*(1-w[:,None])+n2*w[:,None]; s[0]=1; n[0]=BOY
    E=np.array([[np.interp(i,list(ESKI),[ESKI[t][c] for t in ESKI]) for c in range(4)] for i in range(N)])
    # behind the old head: filled in at half size, then calmed over the neighbouring pictures, so that it does not flicker
    Z=[]; M=[]
    for i in range(N):
        x0,x1,y0,y1=E[i]; e=np.zeros((H,W),'u1'); cv2.ellipse(e,(int((x0+x1)/2),int((y0+y1)/2)),(int((x1-x0)/2+14),int((y1-y0)/2+14)),0,0,360,255,-1); M.append(e)
        z=cv2.inpaint(cv2.resize(v[i],(W//k,H//k),interpolation=cv2.INTER_AREA),cv2.resize(e,(W//k,H//k),interpolation=cv2.INTER_NEAREST),7,cv2.INPAINT_TELEA); Z.append(cv2.GaussianBlur(z.astype('f4'),(0,0),2))
    Z=np.array(Z); Z=yumusat(Z,3.).astype('f4')
    bas=v[0].astype('f4'); mk=np.zeros((H,W),'f4'); cv2.fillPoly(mk,[np.array(BAS)],1.,lineType=cv2.LINE_AA); u=np.clip((np.arange(H,dtype='f4')[:,None]-420)/30,0,1); mk=cv2.erode(mk,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))*(1-u)+mk*u; mk=cv2.GaussianBlur(mk,(0,0),1.6); L=[]      # helmet and face without the thin rim of the old background
    for i in range(N):
        if i==0: L.append(v[0].astype('f4')); continue
        w_=np.radians(SAL*np.sin(2*np.pi*i/44)); c_,s_=s[i]*np.cos(w_),s[i]*np.sin(w_); A=np.array([[c_,-s_,n[i,0]-c_*BOY[0]+s_*BOY[1]],[s_,c_,n[i,1]-s_*BOY[0]-c_*BOY[1]]],'f4'); b=cv2.warpAffine(bas,A,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); m=np.clip(cv2.warpAffine(mk,A,(W,H)),0,1)[...,None]
        q=cv2.GaussianBlur(M[i].astype('f4')/255,(0,0),4)[...,None]; a=v[i].astype('f4')*(1-q)+cv2.resize(Z[i],(W,H),interpolation=cv2.INTER_CUBIC)*q; L.append(np.clip(a*(1-m)+b*m,0,255))
    print('scale %.3f..%.3f  neck moves at most %.1f px per picture, change of that at most %.2f'%(s.min(),s.max(),np.abs(np.diff(n,axis=0)).max(),np.abs(np.diff(n,2,axis=0)).max())); return np.array(L,'f4')/255
if __name__=='__main__':
    L=film(); H,W=L.shape[1:3]
    if sys.argv[1]=='resim':
        import subprocess
        u=[cv2.resize(L[i],(352,384),interpolation=cv2.INTER_AREA) for i in range(0,64,4)]; cv2.imwrite('/opt/ad/out/basyol.jpg',(np.vstack([np.hstack(u[:8]),np.hstack(u[8:])])[:,:,::-1]*255).astype('u1'),[1,92])
        subprocess.run(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-crf','16','-pix_fmt','yuv420p','/opt/ad/out/basyol.mp4'],input=(L*255+.5).astype('u1').tobytes(),check=True)
    else:
        from lrun import *
        N=len(L); t=time.time(); m=ov.Core().compile_model(venc(H//4,W//4,N),'CPU',CFG()); KEEP.clear(); gc.collect(); print('compiled %.0fs mem %.1f'%(time.time()-t,mem()),flush=True)
        L[0]=h264(L[0]); z=m([patch(L)])[0]; print(z.shape,'std',[round(float(z[:,:,i].std()),2) for i in range(z.shape[2])],'%.0fs mem %.1f'%(time.time()-t,mem())); np.save(CL+'f12_basyol.npy',z[0,:,1:].astype('f4')); print('BASYOLDONE')
