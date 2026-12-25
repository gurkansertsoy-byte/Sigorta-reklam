# parts of a photo that come to life: the face (or hand, or branch) is cut out of the film plate in the size it has in the film and only that part becomes a clip.
#   bolge.py enc|dit|dec     jobs in /opt/ad/bq.txt: "name plate x0,y0,w WxHxPICTURES seed steps pictures-per-second text-key [end]"   (x0,y0,w: pixels of the 1188 px wide plate)
# three separate passes so that the big parts are never in memory together ; end 1: the clip comes back to the photo at its end
import sys; sys.path.insert(0,'/opt/ad/src'); from lrun import *
BQ='/opt/ad/bq.txt'
def bjobs():
    r=[]
    for l in open(BQ):
        a=l.split()
        if not a or a[0][0]=='#': continue
        W,H,T=map(int,a[3].split('x')); x,y,w=map(float,a[2].split(',')); r.append(dict(n=a[0],k=a[1],x=x,y=y,w=w,W=W,H=H,T=T,seed=int(a[4]),st=int(a[5]),fps=float(a[6]),txt=a[7],end=int(a[8]) if len(a)>8 else 0))
    return r
f=lambda j,e: CL+j['n']+e
def cut(j):
    im=np.load(f'/opt/ad/sets/{j["k"]}.npy').astype('f4'); s=j['w']/j['W']; X,Y=np.meshgrid((np.arange(j['W'],dtype='f4')+.5)*s-.5+j['x'],(np.arange(j['H'],dtype='f4')+.5)*s-.5+j['y'])
    if s>1.05: im=cv2.GaussianBlur(im,(0,0),.45*s)
    return np.clip(cv2.remap(im,X,Y,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),0,1)
def enc(c,crf=23):
    m={}
    for j in bjobs():
        if os.path.exists(f(j,'_z0.npy')): continue
        q=(j['H'],j['W'])
        if q not in m: m.clear(); gc.collect(); m[q]=c.compile_model(venc(q[0]//4,q[1]//4,1),'CPU',CFG()); KEEP.clear(); gc.collect()
        t=time.time(); a=cut(j); cv2.imwrite(f(j,'_0.png'),(a[:,:,::-1]*255+.5).astype('u1')); z=m[q]([patch(h264(a,crf)[None])])[0]; np.save(f(j,'_z0.npy'),z.astype('f4')); print('enc',j['n'],z.shape,'std %.2f'%z.std(),'%.1fs'%(time.time()-t),flush=True)
def dit(c,batch=6,tok=16000):
    D_=Dit(c); ck=CL+'bstep.npz'
    while True:
        J=[j for j in bjobs() if not os.path.exists(f(j,'_z.npy')) and os.path.exists(f(j,'_z0.npy')) and os.path.exists(f'/opt/ad/cond/ltx_{j["txt"]}.npy')]
        if not J: break
        J=[j for j in J if j['st']==J[0]['st']]; B=[]; n=0
        for j in J:
            q=j['W']*j['H']//1024*((j['T']-1)//8+1)
            if B and (n+q>tok or len(B)>=batch): break
            B.append(j); n+=q
        sg=sig(B[0]['st']); t0=time.time(); k0=0; L=[clip(np.load(f(j,'_z0.npy')),np.load(f'/opt/ad/cond/ltx_{j["txt"]}.npy').astype('f4')[None],(j['T']-1)//8+1,j['seed'],j['fps'],j['end']) for j in B]; tags=' '.join(f"{j['n']}_{j['W']}x{j['H']}x{j['T']}_{j['seed']}_{j['st']}" for j in B)
        if os.path.exists(ck):                    # an interrupted batch goes on where it was
            q=np.load(ck)
            if str(q['tags'])==tags:
                k0=int(q['i'])+1; print('  resumed after step',k0-1,flush=True)
                for i,l in enumerate(L): l['x']=q[f'x{i}']
        print('batch',tags,n,'tokens',flush=True)
        for i,(a,b) in enumerate(zip(sg,sg[1:])):
            if i<k0: continue
            t=time.time(); V=D_.v(L,a)
            for l,v in zip(L,V): l['x'][:,l['n0']:l['n']]+=(b-a)*v[:,l['n0']:l['n']]
            print('  step %d sigma %.3f %.0fs  mem %.1f'%(i,a,time.time()-t,mem()),flush=True); V=None; np.savez(ck+'.tmp.npz',tags=tags,i=i,**{f'x{q}':l['x'] for q,l in enumerate(L)}); os.replace(ck+'.tmp.npz',ck)
        for j,l in zip(B,L): np.save(f(j,'_z.npy'),l['x'][0,:l['n']].T.reshape(l['shape']))
        print('DIT',tags,'%.0fs'%(time.time()-t0),flush=True); os.remove(ck)
def dec(c):
    m={}
    for j in sorted(bjobs(),key=lambda j:(j['W'],j['H'],j['T'])):
        o=f(j,'.npy')
        if os.path.exists(o) or not os.path.exists(f(j,'_z.npy')): continue
        z=np.load(f(j,'_z.npy')); q=z.shape[2:]
        if q not in m: m.clear(); gc.collect(); m[q]=c.compile_model(vdec(*q),'CPU',CFG()); KEEP.clear(); gc.collect()
        t=time.time(); v=unpatch(m[q]([z])[0]); np.save(o,(v*255+.5).astype('u1')); json.dump({a:j[a] for a in('k','x','y','w','W','H','T','fps','st','seed')},open(f(j,'.json'),'w')); print('dec',j['n'],v.shape,'%.0fs'%(time.time()-t),flush=True)
if __name__=='__main__':
    c=ov.Core(); dict(enc=enc,dit=dit,dec=dec)[sys.argv[1]](c); print('B'+sys.argv[1].upper()+'DONE',flush=True)
