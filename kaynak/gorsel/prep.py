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
        if r[0]=='poly':      # ('poly',[[x,y],...],s): made-up lettering on a sign becomes an unreadable, softly blurred sign
            pt=np.array([[x*w,y*h] for x,y in r[1]]); m=np.zeros((h,w),'u1'); cv2.fillPoly(m,[np.round(pt).astype('i4')],1); m=m.astype('f4'); s_=r[2]; f=a.astype('f4'); n=cv2.GaussianBlur(f*m[:,:,None],(0,0),s_); d=cv2.GaussianBlur(m,(0,0),s_)[:,:,None]; b=n/np.maximum(d,1e-3); e=cv2.GaussianBlur(m,(0,0),1.)[:,:,None]; a=(f*(1-e)+b*e+.5).clip(0,255).astype('u1'); continue
        if r[0]=='darkpoly':     # [[points],brightness,feather,colour kept 0..1]: an outline goes dark and loses its warm colour (a lit window or a light strip during a power cut)
            pt=np.round(np.array([[x*w,y*h] for x,y in r[1]])).astype('i4'); m=np.zeros((h,w),'u1'); cv2.fillPoly(m,[pt],1); m=cv2.GaussianBlur(m.astype('f4'),(0,0),r[3])[:,:,None]; f=a.astype('f4'); g=f.mean(2,keepdims=True)*np.array((1.14,1.,.86),'f4'); c=r[4] if len(r)>4 else .2; a=(f*(1-m)+(f*c+g*(1-c))*r[2]*m+.5).clip(0,255).astype('u1'); continue
        if r[0]=='head':         # more room above the heads: the plain wall or sky above row ya is stretched by f, everything below moves down
            ya,f_=r[1]*h,r[2]*h; Y=np.arange(h,dtype='f4'); Y=np.where(Y<ya+f_,Y*ya/(ya+f_),Y-f_); X,Y=np.meshgrid(np.arange(w,dtype='f4'),Y.astype('f4')); a=cv2.remap(a,X,Y,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); continue
        if r[0]=='golge':        # [[points],[wall x0,x1],[shadow x0,y0,x1,y1],[left edge of the shadow at the top, at the bottom]]: a spoilt place in the shadow of a hand becomes the plain wall in that same shadow
            pt=np.round(np.array([[x*w,y*h] for x,y in r[1]])).astype('i4'); m=np.zeros((h,w),'u1'); cv2.fillPoly(m,[pt],1); m=cv2.GaussianBlur(m.astype('f4'),(0,0),.8)[:,:,None]; f=a.astype('f4'); q=lambda v,n: int(round(v*n)); X0,X1=q(r[2][0],w),q(r[2][1],w); sx0,sy0,sx1,sy1=q(r[3][0],w),q(r[3][1],h),q(r[3][2],w),q(r[3][3],h); y0,y1=pt[:,1].min()-4,pt[:,1].max()+5; K=q(.014,h); md=lambda z: np.median(z.reshape(-1,3),0)
            D=np.stack([md(f[y-K:y+K,X0:X1]) for y in range(y0,y1)]).astype('f4'); D=cv2.GaussianBlur(D[:,None],(1,0),sigmaX=1,sigmaY=6)[:,0]; R=md(f[sy0:sy1,sx0:sx1])/md(f[sy0:sy1,X0:X1]); u=np.linspace(0,1,y1-y0)[:,None]; e=1/(1+np.exp(-(np.arange(w)[None]-(r[4][0]*(1-u)+r[4][1]*u)*w)/1.3)); b=f.copy(); b[y0:y1]=D[:,None]*(1-(1-R)[None,None]*e[:,:,None])+cv2.GaussianBlur(np.random.default_rng(4).normal(0,3.2,(y1-y0,w,3)).astype('f4'),(0,0),.7); a=(f*(1-m)+b*m+.5).clip(0,255).astype('u1'); continue
        if r[0]=='duz':          # [[points],darkest,lightest,feather]: an outline becomes the plain cloth (or wall) around it; only neighbours between the two brightnesses count
            pt=np.array([[x*w,y*h] for x,y in r[1]]); M=np.zeros((h*8,w*8),'u1'); cv2.fillPoly(M,[np.round(pt*8).astype('i4')],255); M=cv2.resize(M,(w,h),interpolation=cv2.INTER_AREA).astype('f4')/255; m=(M>.02).astype('u1'); f=a.astype('f4'); l=cv2.GaussianBlur(f,(0,0),1.).mean(2)/255; v=((cv2.dilate(m,np.ones((5,5),'u1'))==0)&(l>=r[2])&(l<=r[3])).astype('f4'); v=cv2.erode(v,np.ones((3,3),'u1')); b=None
            for sg in(60,30,15,7,3): z=cv2.GaussianBlur(v,(0,0),sg)[:,:,None]; t=cv2.GaussianBlur(f*v[:,:,None],(0,0),sg); b=t/np.maximum(z,1e-4) if b is None else (t+b*.03)/(z+.03)
            hp=f-cv2.GaussianBlur(f,(0,0),1.5); near=(cv2.dilate(m,np.ones((61,61),'u1'))>0)&(v>0); n=cv2.GaussianBlur(np.random.default_rng(5).normal(0,1,(h,w)).astype('f4'),(0,0),.7); b=b+n[:,:,None]/n.std()*min(3.,float(hp.mean(2)[near].std())); m=cv2.GaussianBlur(M,(0,0),r[4])[:,:,None]; a=(f*(1-m)+b*m+.5).clip(0,255).astype('u1'); continue
        if r[0]=='duzle': import yerinde; a=(yerinde.duzle(a,r[1]*w,r[2]*h,r[3]*w,r[4]*h,r[5]*h)+.5).clip(0,255).astype('u1'); continue      # [x0,y0,x1,y1,up]: the edge of a dark bar is drawn straight
        if r[0]=='polyclone':    # [[points],dx,dy,shade at the top,shade at the bottom,feather,shade at the left]: an outline is covered with the same cloth from next to it
            pt=np.round(np.array([[x*w,y*h] for x,y in r[1]])).astype('i4'); m=np.zeros((h,w),'u1'); cv2.fillPoly(m,[pt],1); m=cv2.GaussianBlur(m.astype('f4'),(0,0),r[6])[:,:,None]; b=np.roll(a,(-int(round(r[3]*h)),-int(round(r[2]*w))),(0,1)).astype('f4'); u=np.clip((np.arange(h)-pt[:,1].min())/max(1,np.ptp(pt[:,1])),0,1)[:,None,None]; v=np.clip((np.arange(w)-pt[:,0].min())/max(1,.5*np.ptp(pt[:,0])),0,1)[None,:,None]; l_=r[7] if len(r)>7 else 1.; a=(a*(1-m)+np.clip(b*(r[4]*(1-u)+r[5]*u)*(l_+(1-l_)*v),0,255)*m+.5).astype('u1'); continue
        x0,y0,x1,y1=[int(round(v*q)) for v,q in zip(r[1:5],(w,h,w,h))]
        if r[0]=='dark': m=np.zeros((h,w),'f4'); m[y0:y1,x0:x1]=1; m=cv2.GaussianBlur(m,(0,0),r[6])[:,:,None]; f=a.astype('f4'); g=f.mean(2,keepdims=True)*np.array((1.12,1.,.88),'f4'); a=(f*(1-m)+(f*.35+g*.65)*r[5]*m+.5).clip(0,255).astype('u1')       # a lamp that should be off
        if r[0]=='bridge':       # the lines left and right of the box are drawn through it (grille bars, bonnet)
            sl=r[5]; X,Y=np.meshgrid(np.arange(x0,x1,dtype='f4'),np.arange(y0,y1,dtype='f4')); u=((X-x0)/max(1,x1-1-x0))[:,:,None]; f=a.astype('f4'); L=cv2.remap(cv2.blur(f,(3,1)),np.full_like(X,x0-2),Y-sl*(X-x0+2),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); Q=cv2.remap(cv2.blur(f,(3,1)),np.full_like(X,x1+2),Y+sl*(x1+2-X),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); a=a.copy(); a[y0:y1,x0:x1]=np.clip(L*(1-u)+Q*u+np.random.default_rng(3).normal(0,1.2,X.shape)[:,:,None],0,255).astype('u1')
        if r[0]=='clone': dx,dy=int(round(r[5]*w)),int(round(r[6]*h)); m=np.zeros((h,w),'f4'); m[y0:y1,x0:x1]=1; m=cv2.GaussianBlur(m,(0,0),1.3)[:,:,None]; b=np.roll(a,(-dy,-dx),(0,1)); a=(a*(1-m)+b*m+.5).astype('u1')       # covered with the same surface from next to it
        if r[0]=='rm': m=np.zeros((h,w),'u1'); cv2.ellipse(m,((x0+x1)//2,(y0+y1)//2),(max(1,(x1-x0)//2),max(1,(y1-y0)//2)),0,0,360,255,-1); a=cv2.inpaint(a,m,5,cv2.INPAINT_TELEA)
        if r[0]=='sky':      # [x0,y0,x1,y1]: the box is filled between the rows just above and just below it; dark things crossing its lower edge are left out
            q=a.astype('f4'); T=cv2.GaussianBlur(q[y0-14:y0,x0:x1].mean(0)[None],(41,1),0)[0]; B=q[y1:y1+14,x0:x1].mean(0); g=B.mean(1); X=np.arange(x1-x0); ok=g>np.median(g)*.93; ok=cv2.erode(ok.astype('u1')[None],np.ones((1,25)))[0]>0; B=np.stack([np.interp(X,X[ok],B[ok,c]) for c in range(3)],1).astype('f4'); B=cv2.GaussianBlur(B[None],(41,1),0)[0]
            u=(np.arange(y1-y0,dtype='f4')/(y1-y0))[:,None,None]; f=T[None]*(1-u)+B[None]*u; f+=cv2.GaussianBlur(q[y0:y1,x0-14:x0].mean(1)-f[:,0],(1,41),0)[:,None]*np.exp(-X/(.35*len(X)))[None,:,None]; m=np.zeros((h,w),'f4'); m[y0:y1,x0:x1]=1; m=cv2.GaussianBlur(m,(0,0),5)[:,:,None]; b=q.copy(); b[y0:y1,x0:x1]=f+np.random.default_rng(3).normal(0,1.2,f.shape); a=(q*(1-m)+b*m+.5).clip(0,255).astype('u1')
        if r[0]=='rmbox': m=np.zeros((h,w),'u1'); m[y0:y1,x0:x1]=255; a=cv2.inpaint(a,m,5,cv2.INPAINT_TELEA)
        if r[0]=='blurbox': b=cv2.GaussianBlur(a,(0,0),r[5]); m=np.zeros((h,w),'f4'); m[y0:y1,x0:x1]=1; m=cv2.GaussianBlur(m,(0,0),1.2)[:,:,None]; a=(a*(1-m)+b*m).astype('u1')
        if r[0]=='blur': b=cv2.GaussianBlur(a,(0,0),r[5]); m=np.zeros((h,w),'f4'); cv2.ellipse(m,((x0+x1)//2,(y0+y1)//2),(max(1,(x1-x0)//2),max(1,(y1-y0)//2)),0,0,360,1.,-1); m=cv2.GaussianBlur(m,(0,0),1.5)[:,:,None]; a=(a*(1-m)+b*m).astype('u1')
    return a[:,:,::-1].astype('f4')/255
def make(k,W=1188):
    a=load(k); h,w=a.shape[:2]; H=int(round(W*h/w)); l=cv2.resize(a,(W,H),interpolation=cv2.INTER_LANCZOS4); l=l+np.clip(l-cv2.GaussianBlur(l,(0,0),1.6),-.10,.10)*.85; q=.22 if w>=700 else .34; u=sr.up(a,W,H)*q+l*(1-q)      # mostly the photo itself: the network alone paints skin and cloth too smooth
    r=np.random.default_rng(abs(hash(k))%2**31); g=cv2.GaussianBlur(r.normal(0,1,(H,W)).astype('f4'),(0,0),.8)*.013; u=np.clip(u+g[:,:,None],0,1); np.save(SETS+k+'.npy',u.astype('f2'))
    if h>w and os.path.exists(dep.MODEL): q=dep.depth(a); q=cv2.resize(q,(W,H),interpolation=cv2.INTER_CUBIC); q=cv2.dilate(q,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13))); q=cv2.GaussianBlur(q,(0,0),7); np.save(SETS+k+'_d.npy',np.clip(q,0,1).astype('f2'))
    print(k,u.shape,flush=True)
if __name__=='__main__':
    ks=sys.argv[1:]
    if ks==['new']:
        import plates; ks=[k for k in plates.P if os.path.exists(src(k)) and (not os.path.exists(SETS+k+'.npy') or os.path.getmtime(SETS+k+'.npy')<os.path.getmtime(src(k)))]
    for k in ks: make(k)
