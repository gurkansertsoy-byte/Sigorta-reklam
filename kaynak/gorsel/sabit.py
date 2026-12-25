"""parts of a finished clip that must stay like the photo while the object they belong to moves in the picture (headlights that blink, a sign):
the movement of the object is measured between the photo and every picture, then the parts are laid over it from the photo.   sabit.py <clip> <plate>"""
import sys,cv2,numpy as np,os
sys.path.insert(0,'/opt/ad/src'); sys.path.insert(0,'/opt/ad/comp')
import cliphd as C
from foto import clip_
# plate: (box of the object used for measuring, parts as polygons)   -- plate pixels
OBJ=dict(f7_araba=((150,1290,925,1690),([(180,1395),(140,1480),(150,1520),(258,1560),(268,1452)],[(728,1462),(688,1575),(900,1532),(926,1430),(905,1408)])))
def read(name):
    a=np.load(C.CL+name+'_hd.npy',mmap_mode='r'); n=int(np.frombuffer(a[:8].tobytes(),'<i8')[0]); q=np.frombuffer(a[8:8+8*(n+1)].tobytes(),'<i8'); d=a[8+8*(n+1):]
    return [cv2.imdecode(np.array(d[q[i]:q[i+1]]),1)[:,:,::-1] for i in range(n)]
def go(name,plate,feather=9):
    V=read(name); H,W=V[0].shape[:2]; P=np.clip(np.load(f'/opt/ad/sets/{plate}.npy').astype('f4'),0,1); assert P.shape[:2]==(H,W),(P.shape,V[0].shape)
    (x0,y0,x1,y1),parts=OBJ[plate]; K=.5; g=lambda a: cv2.GaussianBlur(cv2.resize(cv2.cvtColor(a.astype('f4'),cv2.COLOR_RGB2GRAY),None,fx=K,fy=K,interpolation=cv2.INTER_AREA),(0,0),1.2)
    part=np.zeros((H,W),'f4'); [cv2.fillPoly(part,[np.int32(p)],1.) for p in parts]; meas=np.zeros((H,W),'u1'); meas[y0:y1,x0:x1]=255; meas[cv2.dilate(part,np.ones((31,31)))>0]=0; mk=cv2.resize(meas,None,fx=K,fy=K,interpolation=cv2.INTER_NEAREST)
    soft=cv2.GaussianBlur(part,(0,0),feather); ref=g(P); A=np.eye(2,3,dtype='f4'); o=[]; ring=((cv2.dilate(part,np.ones((61,61)))>0)&(cv2.dilate(part,np.ones((25,25)))==0)).astype('f4')
    for i,v in enumerate(V):
        f=v.astype('f4')/255; cc,A=cv2.findTransformECC(ref,g(f),A,cv2.MOTION_AFFINE,(3,120,1e-6),mk,5)      # photo -> picture i
        M=A.copy(); M[:,2]/=K; sz=(W,H); w=cv2.warpAffine(P,M,sz,flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); m=np.clip(cv2.warpAffine(soft,M,sz,flags=cv2.INTER_LINEAR),0,1)[:,:,None]; r=cv2.warpAffine(ring,M,sz,flags=cv2.INTER_LINEAR)[:,:,None]
        e=np.clip((f*r).sum((0,1))/((w*r).sum((0,1))+1e-6),.85,1.15); o.append((np.clip(f*(1-m)+w*e*m,0,1)*255+.5).astype('u1'))
        if i%8==0: print(i,'match %.3f'%cc,'scale %.3f'%np.sqrt(abs(np.linalg.det(M[:,:2]))),'shift %.0f %.0f'%tuple(M[:,:2]@np.float32([540,1500])+M[:,2]-np.float32([540,1500])),'gain',e.round(2),flush=True)
    os.replace(C.CL+name+'_hd.npy',C.CL+name+'_ham.npy'); C.pack(C.CL+name+'_hd.npy',o)
if __name__=='__main__': go(sys.argv[1],sys.argv[2])
