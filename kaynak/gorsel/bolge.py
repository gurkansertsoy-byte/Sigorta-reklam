# parts of a photo that come to life: the face (or hand, or branch) is cut out of the film plate in the size it has in the film and only that part becomes a clip.
#   bolge.py enc|dit|dec     jobs in /opt/ad/bq.txt: "name plate x0,y0,w WxHxPICTURES seed steps pictures-per-second text-key [end [left/right/top]]"   (x0,y0,w: pixels of the 1188 px wide plate)
# three separate passes so that the big parts are never in memory together ; end 1: the clip comes back to the photo at its end
# the background at the border of the cut-out (one latent cell = 32 pixels) is given to the model as known and still in every picture (halka): the camera stands still, walls and trees stay joined to the photo
import sys; sys.path.insert(0,'/opt/ad/src'); from lrun import *
BQ='/opt/ad/bq.txt'
def bjobs():
    r=[]
    for l in open(BQ):
        a=l.split()
        if not a or a[0][0]=='#': continue
        W,H,T=map(int,a[3].split('x')); x,y,w=map(float,a[2].split(',')); r.append(dict(n=a[0],k=a[1],x=x,y=y,w=w,W=W,H=H,T=T,seed=int(a[4]),st=int(a[5]),fps=float(a[6]),txt=a[7],end=int(a[8]) if len(a)>8 else 0,kb=[float(v) for v in a[9].split('/')] if len(a)>9 else [1.,1.,1.]))
    return r
f=lambda j,e: CL+j['n']+e
def cut(j):
    im=np.load(f'/opt/ad/sets/{j["k"]}.npy').astype('f4'); s=j['w']/j['W']; X,Y=np.meshgrid((np.arange(j['W'],dtype='f4')+.5)*s-.5+j['x'],(np.arange(j['H'],dtype='f4')+.5)*s-.5+j['y'])
    if s>1.05: im=cv2.GaussianBlur(im,(0,0),.45*s)
    return np.clip(cv2.remap(im,X,Y,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),0,1)
def enc(c,crf=23):
    m={}
    for j in bjobs():
        if os.path.exists(f(j,'_z0.npy')) or not os.path.exists(f'/opt/ad/sets/{j["k"]}.npy'): continue
        q=(j['H'],j['W'])
        if q not in m: m.clear(); gc.collect(); m[q]=[c.compile_model(venc(q[0]//4,q[1]//4,n),'CPU',CFG()) for n in(1,9)]; KEEP.clear(); gc.collect()
        t=time.time(); a=cut(j); cv2.imwrite(f(j,'_0.png'),(a[:,:,::-1]*255+.5).astype('u1')); b=h264(a,crf); z=m[q][0]([patch(b[None])])[0]; zs=m[q][1]([patch(np.repeat(b[None],9,0))])[0][:,:,1:]; np.save(f(j,'_zs.npy'),zs.astype('f4')); np.save(f(j,'_z0.npy'),z.astype('f4')); print('enc',j['n'],z.shape,'std %.2f %.2f'%(z.std(),zs.std()),'%.1fs'%(time.time()-t),flush=True)
def halka(j,h,w,n=1):
    """latent cells of the border that stay as they are in the photo: the background. Where people reach over the border it is free (bolge60.py joins them to the photo): a border that is closed all round, or a fixed last picture, freezes everybody.
    kb = left/right/top: down to which part of the height the left and the right side are fixed ; top 1 or 0 ; the lower side only if both sides are fixed all the way"""
    r=np.zeros((h,w),bool); PW,PH=1188,2112; ww,hh=j['w'],j['w']*j['H']/j['W']; l,q,t=(list(j['kb'])+[1.])[:3]
    if j['x']>2: r[:int(round(h*l)),:n]=True
    if j['x']+ww<PW-2: r[:int(round(h*q)),-n:]=True
    if j['y']>2 and t: r[:n]=True
    if j['y']+hh<PH-6 and l>=1 and q>=1: r[-n:]=True
    return r
def sabitle(l,j):
    """known cells: clean, time step 0, never changed"""
    _,_,T,h,w=l['shape']; r=halka(j,h,w).reshape(-1); zs=np.load(f(j,'_zs.npy'))[0,:,-1].reshape(128,-1).T; l['fr']=np.ones(l['n'],bool); l['fr'][:l['n0']]=False
    for t in range(1,T): k=t*h*w+np.where(r)[0]; l['x'][0,k]=zs[r]; l['idx'][k]=0; l['fr'][k]=False
    q=__import__('parca').P.get(j['n'],{}).get('dolu')
    if q:      # (name, columns to its left, columns at its border that are made anew): the middle is a finished clip and stays as it is, only what lies beside it is made
        z=np.load(CL+q[0]+'_z.npy')[0]; b=q[2]; ww=z.shape[3]; assert z.shape[1:3]==(T,h)
        for t in range(1,T):
            for y in range(h): k=t*h*w+y*w+np.arange(q[1]+b,q[1]+ww-b); l['x'][0,k]=z[:,t,y,b:ww-b].T; l['idx'][k]=0; l['fr'][k]=False
        print('  known cells %.0f %%'%(100*(1-l['fr'].mean())),flush=True)
    q=__import__('parca').P.get(j['n'],{}).get('ic')
    if q:      # (name, its column, its row, (x0,y0,x1,y1)): a piece of a finished clip in which only the cells x0..x1, y0..y1 are made anew (icyama.py takes it out and puts it back)
        z=np.load(CL+q[0]+'_z.npy')[0][:,:,q[2]:q[2]+h,q[1]:q[1]+w]; assert z.shape==(128,T,h,w),z.shape; g=np.random.default_rng(j['seed']+100); R=q[3] if isinstance(q[3],list) else [q[3]]*(T-1); assert len(R)==T-1      # a list: another place for every time cell (something that moves through the picture)
        for t in range(1,T):
            u0,v0,u1,v1=R[t-1]; bos=np.zeros((h,w),bool); bos[v0:v1,u0:u1]=True; r=np.where(~bos.reshape(-1))[0]; bos=np.where(bos.reshape(-1))[0]
            k=t*h*w+r; l['x'][0,k]=z[:,t].reshape(128,-1).T[r]; l['idx'][k]=0; l['fr'][k]=False; k=t*h*w+bos; l['x'][0,k]=g.normal(size=(len(k),128)); l['idx'][k]=1; l['fr'][k]=True
        print('  made anew %.0f %%'%(100*l['fr'].mean()),flush=True)
    return l
def fotodan(l,j,sg):
    """calm clip: it does not start from pure noise but from the photo standing still, with noise up to the value parca.P[..]['foto'] of the schedule: every head keeps its place and its direction, only small movements come in (blink, smile, breath)"""
    p=__import__('parca').P.get(j['n'],{}); s=p.get('foto'); l['ilk']=0
    if s:
        l['ilk']=sg.index(s); _,_,T,h,w=l['shape']; zs=np.load(f(j,'_zs.npy'))[0,:,-1].reshape(128,-1).T; Y=np.load(CL+p['yol']+'.npy') if p.get('yol') else None      # yol: latents of another picture for every time cell (somebody who moves through the picture, basyol.py)
        for t in range(1,T): k=t*h*w+np.arange(h*w); q=l['fr'][k]; zs=zs if Y is None else Y[:,t-1].reshape(128,-1).T; l['x'][0,k[q]]=(1-s)*zs[q]+s*l['x'][0,k[q]]
    return l
def dit(c,batch=6,tok=35000):      # reading the model from the disk costs the same for every batch (about 70 s a step): few large batches are quicker
    D_=Dit(c); ck=CL+'bstep.npz'
    while True:
        J=[j for j in bjobs() if not os.path.exists(f(j,'_z.npy')) and os.path.exists(f(j,'_z0.npy')) and os.path.exists(f'/opt/ad/cond/ltx_{j["txt"]}.npy')]
        if not J: break
        J=[j for j in J if j['st']==J[0]['st']]; B=[]; n=0
        for j in J:
            q=j['W']*j['H']//1024*((j['T']-1)//8+1)
            if B and (n+q>tok or len(B)>=batch): break
            B.append(j); n+=q
        sg=sig(B[0]['st']); t0=time.time(); k0=0; L=[sabitle(clip(np.load(f(j,'_z0.npy')),np.load(f'/opt/ad/cond/ltx_{j["txt"]}.npy').astype('f4')[None],(j['T']-1)//8+1,j['seed'],j['fps'],j['end']),j) for j in B]; [fotodan(l,j,sg) for l,j in zip(L,B)]; tags=' '.join(f"{j['n']}_{j['W']}x{j['H']}x{j['T']}_{j['seed']}_{j['st']}" for j in B)
        if os.path.exists(ck):                    # an interrupted batch goes on where it was
            q=np.load(ck)
            if str(q['tags'])==tags:
                k0=int(q['i'])+1; print('  resumed after step',k0-1,flush=True)
                for i,l in enumerate(L): l['x']=q[f'x{i}']
        print('batch',tags,n,'tokens',flush=True)
        for i,(a,b) in enumerate(zip(sg,sg[1:])):
            if i<k0: continue
            A=[l for l in L if l['ilk']<=i]
            if not A: continue
            t=time.time(); V=D_.v(A,a)
            for l,v in zip(A,V): k=np.where(l['fr'])[0]; l['x'][0,k]+=(b-a)*v[0,k]
            print('  step %d sigma %.3f %.0fs  mem %.1f'%(i,a,time.time()-t,mem()),flush=True); V=None; np.savez(ck+'.tmp.npz',tags=tags,i=i,**{f'x{q}':l['x'] for q,l in enumerate(L)}); os.replace(ck+'.tmp.npz',ck)
        for j,l in zip(B,L): np.save(f(j,'_z.npy'),l['x'][0,:l['n']].T.reshape(l['shape']))
        print('DIT',tags,'%.0fs'%(time.time()-t0),flush=True); os.remove(ck); return      # one batch at a time: yonet.sh turns it into pictures at once, then comes back for the next
def coz(c,z,parca=None):
    """latents -> pictures. In plain f32 the decoder needs twice the memory: a large clip is decoded in two parts, one above the other (or side by side), that share nine cells, and joined softly in the middle of these"""
    _,_,t,h,w=z.shape; ax=3 if h>=w else 4; n=z.shape[ax]; iki=(hassas()=='f32' and ((t-1)*8+1)*h*w*1024>40e6) if parca is None else parca==2; L=(n+10)//2; P=[(0,L),(n-L,n)] if iki else [(0,n)]; m=None; V=[]
    for a,b in P:
        q=np.ascontiguousarray(z[:,:,:,a:b] if ax==3 else z[:,:,:,:,a:b])
        if m is None: m=c.compile_model(vdec(*q.shape[2:]),'CPU',CFG()); KEEP.clear(); gc.collect()
        V.append(unpatch(m([q])[0]))
    if not iki: return V[0]
    m=None; gc.collect(); y=np.arange(n*32,dtype='f4')+.5; o=(P[1][0]+P[0][1])*16; g=np.clip((y-o)/64+.5,0,1); g=g*g*(3-2*g); T,H,W=V[0].shape[0],h*32,w*32; v=np.zeros((T,H,W,3),'f4'); sl=lambda a,b: (slice(None),slice(a*32,b*32)) if ax==3 else (slice(None),slice(None),slice(a*32,b*32)); sh=(1,-1,1,1) if ax==3 else (1,1,-1,1)
    for (a,b),q,k in zip(P,V,(1-g,g)): v[sl(a,b)]+=q*k[a*32:b*32].reshape(sh)
    return v
def dec(c):
    for j in sorted(bjobs(),key=lambda j:(j['W'],j['H'],j['T'])):
        if sys.argv[2:] and j['n'] not in sys.argv[2:]: continue      # dec name…: only these
        o=f(j,'.npy')
        if os.path.exists(o) or not os.path.exists(f(j,'_z.npy')): continue
        z=np.load(f(j,'_z.npy')); t=time.time(); v=coz(c,z); np.save(o,(v*255+.5).astype('u1')); json.dump({a:j[a] for a in('k','x','y','w','W','H','T','fps','st','seed','end','kb')},open(f(j,'.json'),'w')); print('dec',j['n'],v.shape,'%.0fs'%(time.time()-t),flush=True)
        os.execv(sys.executable,[sys.executable,*sys.argv])      # a fresh start for every clip: the memory of the last one is free again (the largest clips need nearly all of it)
if __name__=='__main__':
    c=ov.Core(); dict(enc=enc,dit=dit,dec=dec)[sys.argv[1]](c); print('B'+sys.argv[1].upper()+'DONE',flush=True)
