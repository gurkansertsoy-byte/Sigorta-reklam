# changes to existing photos, one job file each (put "EDIT /opt/ad/ej/<name>.json" into kq.txt):
#   {"src":"/opt/ad/img/a.png","up":2,"rect":[x0,y0,x1,y1],"prompt":"...","seed":11,"steps":4,"start":1.0,"ref":true,"mask":[["ell",cx,cy,rx,ry],["poly",[x,y],...]],"extra":["file"],"out":"/opt/ad/img/b.png"}
# up: factor the source is enlarged with (sharp model) before the cut-out ; rect and mask in pixels of the enlarged photo ; out: only the cut-out, "paste": also written back into the whole photo
import sys,json,time,os,hashlib; sys.path[:0]=['/opt/ad/src','/opt/ad/comp']
import numpy as np,cv2,fx2
def big(f,up):
    """enlarged photo, kept on disk"""
    if up==1: return cv2.imread(f)[:,:,::-1].astype('f4')/255
    p=f[:-4]+f'_x{up}.png'
    if not os.path.exists(p) or os.path.getmtime(p)<os.path.getmtime(f):
        import sr; a=cv2.imread(f)[:,:,::-1].astype('f4')/255; b=sr.up4(a); h,w=a.shape[:2]; b=cv2.resize(b,(int(w*up),int(h*up)),interpolation=cv2.INTER_AREA); cv2.imwrite(p,(np.clip(b[:,:,::-1],0,1)*255+.5).astype('u1')); return b
    return cv2.imread(p)[:,:,::-1].astype('f4')/255
def mask(q,h,w,x0=0,y0=0):
    m=np.zeros((h,w),'f4')
    for a in q:
        if a[0]=='ell': cv2.ellipse(m,(int(a[1]-x0),int(a[2]-y0)),(int(a[3]),int(a[4])),a[5] if len(a)>5 else 0,0,360,1.,-1,cv2.LINE_AA)
        elif a[0]=='rect': m[max(0,int(a[2]-y0)):int(a[4]-y0),max(0,int(a[1]-x0)):int(a[3]-x0)]=1
        elif a[0]=='file': g=cv2.imread(a[1],0).astype('f4')/255; m=np.maximum(m,g[y0:y0+h,x0:x0+w])
        else: cv2.fillPoly(m,[np.array([[p[0]-x0,p[1]-y0] for p in a[1:]],'i4')],1.,cv2.LINE_AA)
    return m
def run(K,f):
    j=json.load(open(f)); o=j['out']
    if os.path.exists(o): return
    t=time.time(); a=big(j['src'],j.get('up',1)); x0,y0,x1,y1=j.get('rect') or (0,0,a.shape[1]//16*16,a.shape[0]//16*16); c=np.ascontiguousarray(a[y0:y1,x0:x1]); h,w=c.shape[:2]; k=j.get('scale'); assert h%16==0 and w%16==0,(h,w)
    p=j['prompt']; cond=fx2.text(p,'e_'+hashlib.md5(p.encode()).hexdigest()[:10]); m=mask(j['mask'],h,w,x0,y0) if j.get('mask') else None; ex=[np.ascontiguousarray((lambda q: q[:q.shape[0]//16*16,:q.shape[1]//16*16])(cv2.imread(e)[:,:,::-1].astype('f4')/255)) for e in j.get('extra',())]
    im=fx2.edit(K,c,cond,j.get('seed',11),m,j.get('steps',4),j.get('start',1.),j.get('ref',True),ex,feather=j.get('feather',6)); cv2.imwrite(o+'.tmp.png',(np.clip(im[:,:,::-1],0,1)*255+.5).astype('u1')); os.rename(o+'.tmp.png',o)
    if j.get('paste'): a=a.copy(); a[y0:y1,x0:x1]=im; cv2.imwrite(j['paste'],(np.clip(a[:,:,::-1],0,1)*255+.5).astype('u1'))
    print('EDITDONE',os.path.basename(f),'%dx%d %.0fs'%(w,h,time.time()-t),flush=True)
if __name__=='__main__':
    K=fx2.Klein(); [run(K,f) for f in sys.argv[1:]]
