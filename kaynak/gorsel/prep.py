# finished pictures -> film plates: small repairs, 1188 px wide upscale, depth map
import sys,os,json; sys.path[:0]=['/opt/ad/src','/opt/ad/comp']
import numpy as np,cv2
import sr,dep
IMG='/opt/ad/img/'; SETS='/opt/ad/sets/'
PICK=json.load(open('/opt/ad/src/pick.json')) if os.path.exists('/opt/ad/src/pick.json') else {}
# repairs in fractions of the picture: ('rm',x0,y0,x1,y1) paints a spot out, ('blur',x0,y0,x1,y1,s) softens a badge
FIX=json.load(open('/opt/ad/src/fix.json')) if os.path.exists('/opt/ad/src/fix.json') else {}
def src(k):
    f=PICK.get(k,f'{k}_11.png'); return IMG+f
def load(k):
    a=cv2.imread(src(k))
    if a is None: raise SystemExit('missing '+src(k))
    h,w=a.shape[:2]
    for r in FIX.get(k,[]):
        x0,y0,x1,y1=[int(round(v*q)) for v,q in zip(r[1:5],(w,h,w,h))]
        if r[0]=='rm': m=np.zeros((h,w),'u1'); cv2.ellipse(m,((x0+x1)//2,(y0+y1)//2),(max(1,(x1-x0)//2),max(1,(y1-y0)//2)),0,0,360,255,-1); a=cv2.inpaint(a,m,5,cv2.INPAINT_TELEA)
        if r[0]=='rmbox': m=np.zeros((h,w),'u1'); m[y0:y1,x0:x1]=255; a=cv2.inpaint(a,m,5,cv2.INPAINT_TELEA)
        if r[0]=='blurbox': b=cv2.GaussianBlur(a,(0,0),r[5]); m=np.zeros((h,w),'f4'); m[y0:y1,x0:x1]=1; m=cv2.GaussianBlur(m,(0,0),1.2)[:,:,None]; a=(a*(1-m)+b*m).astype('u1')
        if r[0]=='blur': b=cv2.GaussianBlur(a,(0,0),r[5]); m=np.zeros((h,w),'f4'); cv2.ellipse(m,((x0+x1)//2,(y0+y1)//2),(max(1,(x1-x0)//2),max(1,(y1-y0)//2)),0,0,360,1.,-1); m=cv2.GaussianBlur(m,(0,0),1.5)[:,:,None]; a=(a*(1-m)+b*m).astype('u1')
    return a[:,:,::-1].astype('f4')/255
def make(k,W=1188):
    a=load(k); h,w=a.shape[:2]; H=int(round(W*h/w)); u=sr.up(a,W,H); lo=cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC); d=u-cv2.GaussianBlur(u,(0,0),1.4); u=u+np.clip(d,-.05,.05)*.35
    r=np.random.default_rng(abs(hash(k))%2**31); g=cv2.GaussianBlur(r.normal(0,1,(H,W)).astype('f4'),(0,0),.8)*.010; u=np.clip(u+g[:,:,None],0,1); np.save(SETS+k+'.npy',u.astype('f2'))
    if h>w: q=dep.depth(a); q=cv2.resize(q,(W,H),interpolation=cv2.INTER_CUBIC); q=cv2.dilate(q,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13))); q=cv2.GaussianBlur(q,(0,0),7); np.save(SETS+k+'_d.npy',np.clip(q,0,1).astype('f2'))
    print(k,u.shape,flush=True)
if __name__=='__main__':
    ks=sys.argv[1:]
    if ks==['new']:
        import plates; ks=[k for k in plates.P if os.path.exists(src(k)) and (not os.path.exists(SETS+k+'.npy') or os.path.getmtime(SETS+k+'.npy')<os.path.getmtime(src(k)))]
    for k in ks: make(k)
