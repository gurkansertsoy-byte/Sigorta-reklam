# a part of a finished clip is made anew:   icyama.py al name…      takes the piece out of the finished clip, ready for bolge.py dit
#                                              icyama.py koy name target dx dy      puts the new cells back into the latents of target (its cells are dx, dy further on than those of the clip the piece came from); then bolge.py dec target
import sys,os; sys.path.insert(0,'/opt/ad/src')
import numpy as np,parca
CL='/opt/ad/clip/'
if sys.argv[1]=='al':
    for n in sys.argv[2:]:
        q=parca.P[n]; a,cx,cy,_=q['ic']; h,w=q['H']//32,q['W']//32; z=np.load(CL+a+'_z.npy')[:,:,:,cy:cy+h,cx:cx+w]; np.save(CL+n+'_z0.npy',z[:,:,:1]); np.save(CL+n+'_zs.npy',z[:,:,1:2]); print(n,z.shape)
else:
    n,t,dx,dy=sys.argv[2],sys.argv[3],int(sys.argv[4]),int(sys.argv[5]); _,cx,cy,R=parca.P[n]['ic']; R=R if isinstance(R,list) else [R]; x0,y0,x1,y1=min(r[0] for r in R),min(r[1] for r in R),max(r[2] for r in R),max(r[3] for r in R); h=CL+t+'_z_ham.npy'; f=CL+t+'_z.npy'
    if not os.path.exists(h): os.replace(f,h)
    z=np.load(h); y=np.load(CL+n+'_z.npy'); X,Y=cx+dx,cy+dy; e=np.abs(z[:,:,:,Y:Y+y.shape[3],X:X+y.shape[4]]-y).mean((0,1,2)); print('changed cells',int((e>1e-3).sum()),'of',(x1-x0)*(y1-y0)); z[:,:,:,Y+y0:Y+y1,X+x0:X+x1]=y[:,:,:,y0:y1,x0:x1]; np.save(f,z)
    if os.path.exists(CL+t+'.npy'): os.remove(CL+t+'.npy')
    print(n,'->',t,z.shape)
