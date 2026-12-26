# photo -> short clip.  lrun.py enc|dit|dec : three separate passes so that the big parts are never in memory together
# jobs: /opt/ad/lq.txt  "plate WxHxFRAMES seed [steps [pictures per second [y0 [end]]]]"   end 1: the clip comes back to the photo at its end (keeps the camera where it is)
# y0: only the part of the picture below this height (0..1) comes to life; the wall or sky above it stays the photo (cliphd.py joins them) ; motion prompts: src/hareket.py
import sys,os,gc,time,json; sys.path.insert(0,'/opt/ad/src'); from ltx import *; import cv2
Q='/opt/ad/lq.txt'; CL='/opt/ad/clip/'; os.makedirs(CL,exist_ok=True)
def jobs():
    r=[]
    for l in open(Q):
        a=l.split()
        if a: W,H,T=map(int,a[1].split('x')); r.append((a[0],W,H,T,int(a[2]),int(a[3]) if len(a)>3 else 8,float(a[4]) if len(a)>4 else 24.,float(a[5]) if len(a)>5 else -1.,int(a[6]) if len(a)>6 else 0))
    return r
def tag(j): return f'{j[0]}_{j[4]}'
def fps(j): return j[6]
def sig(n):
    """8 = the schedule the model was distilled for; shorter runs leave out steps from its nearly flat beginning ; 3: clips that start from the photo (parca: foto)"""
    return {3:(.975,.909375,.725,.421875,0.),8:SIG,6:(1.,.9875,.975,.909375,.725,.421875,0.),5:(1.,.975,.909375,.725,.421875,0.),4:(1.,.95,.85,.5,0.)}[n]
def z0f(j): return CL+f'{j[0]}_{j[1]}x{j[2]}'+('' if j[7]<0 else f'_y{j[7]:.3f}')+'_z0.npy'
def still(k,W,H,y0=-1.):
    f='/opt/ad/sets/%s.npy'%k; im=np.load(f).astype('f4') if os.path.exists(f) else cv2.imread('/opt/ad/img/%s_11.png'%k)[:,:,::-1].astype('f4')/255
    if y0>=0: a=round(y0*im.shape[0]); im=im[a:a+round(im.shape[1]*H/W)]; assert abs(im.shape[0]/im.shape[1]-H/W)<.01,(k,'region leaves the picture')
    h,w=im.shape[:2]; s=max(W/w,H/h); im=cv2.resize(im,(max(W,round(w*s)),max(H,round(h*s))),interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC); y=(im.shape[0]-H)//2; x=(im.shape[1]-W)//2; return np.ascontiguousarray(np.clip(im[y:y+H,x:x+W],0,1))
def enc(c):
    m={}
    for j in jobs():
        k,W,H=j[:3]; o=z0f(j)
        if os.path.exists(o): continue
        if (H,W) not in m: m.clear(); gc.collect(); m[(H,W)]=c.compile_model(venc(H//4,W//4,1),'CPU',CFG()); KEEP.clear(); gc.collect()
        t=time.time(); z=m[(H,W)]([patch(h264(still(k,W,H,j[7]))[None])])[0]; np.save(o,z.astype('f4')); print('enc',k,z.shape,'std %.2f'%z.std(),'%.1fs'%(time.time()-t),flush=True)
def mem():
    d={l.split(':')[0]:l.split(':')[1] for l in open('/proc/self/status')}; return int(d['RssAnon'].split()[0])/1e6
def bol(m,per):
    """cut a part of the transformer into pieces of `per` layers. The working memory of a layer grows with the length of the clip; with short pieces only these few layers need it at the same time"""
    N=lambda o: [t.get_node() for t in o.get_target_inputs()]; ekle=lambda o: [t.get_node() for t in o.get_target_inputs() if t.get_node().get_type_name()=='Add' and t.get_index()==0]
    P={q.get_friendly_name():q for q in m.get_parameters()}; o=(P['h'] if 'h' in P else P['x']).output(0)
    while not ekle(o) or len(N(o))<2: o=N(o)[0].output(0)
    A=[]
    while ekle(o): a=ekle(o)[0]; A.append(a); o=a.output(0)      # h=h+..., three times in every layer
    assert len(A)==3*NL//PARTS,len(A); out=[]; son=m.get_results()[0].input_value(0)
    def giris(o):
        g=[]; seen=set(); todo=[o.get_node()]
        while todo:
            n=todo.pop()
            if id_(n) in seen: continue
            seen.add(id_(n)); g+=[n] if n.get_type_name()=='Parameter' else []; todo+=[v.get_node() for v in n.input_values()]
        return g
    id_=lambda n: n.get_name()
    for j in range(per,NL//PARTS,per):
        a=A[3*j-1]; q=O.parameter([1,-1,D],F,name='h'); q.output(0).get_tensor().set_names({'h'})
        for t in list(a.output(0).get_target_inputs()): t.replace_source_output(q.output(0))
        out.append(a.output(0))
    return [ov.Model([o],giris(o),f'{m.get_friendly_name()}_{i}') for i,o in enumerate(out+[son])]
class Dit:
    """48 layers do not fit into memory together: all clips go through one sixth of the model (long clips: one or two layers), then the next piece is loaded"""
    def __init__(s,c,per=0): s.c=c; s.per=per; s.M=Mods(); s.q={}
    def mod(s,sg):
        if sg not in s.q: s.q[sg]=s.M(sg)
        return s.q[sg]
    def v(s,L,sg):
        """L: clips as dicts with x, idx, ctx, cs -> velocity for each"""
        q=s.mod(sg); H=[a['x'] for a in L]; n=max(a['x'].shape[1] for a in L); per=s.per or (4 if n<=3000 else 2 if n<=9000 else 1)      # about 6 GB at most
        for k in range(PARTS):
            m=s.c.read_model(OVD+f'p{k}.xml')
            for u in (bol(m,per) if per<NL//PARTS else [m]):
                g=[p.get_friendly_name() for p in u.get_parameters()]; r=s.c.compile_model(u,'CPU',CFG()).create_infer_request()
                for i,a in enumerate(L):
                    t=dict(idx=a['idx'],tm=q['tm'],pm=q['pm'],em=q['em'],ctx=a['ctx'],cos=a['cs'][0],sin=a['cs'][1],x=H[i],h=H[i]); r.infer([t[x] for x in g]); H[i]=r.get_output_tensor(0).data.copy()
                del r; gc.collect(); trim()
            del m,u; gc.collect()
        return H
def clip(z0,ctx,T,seed,fps=24.,end=0):
    """z0: clean latent of the first picture [1,128,1,h,w]; everything after it starts as noise"""
    _,_,_,h,w=z0.shape; n=T*h*w; n0=h*w; x=np.random.default_rng(seed).normal(size=(1,n,128)).astype('f4'); x[0,:n0]=z0.reshape(128,-1).T; idx=np.r_[np.zeros(n0,'i8'),np.ones(n-n0,'i8')]
    if end: x=np.concatenate([x,x[:,:n0]],1); idx=np.r_[idx,np.zeros(n0,'i8')]
    return dict(x=x,n0=n0,n=n,idx=idx,cs=pos(T,h,w,fps,bool(end)),ctx=ctx,shape=(1,128,T,h,w))
def dit_(c,batch=6):
    D_=Dit(c)
    while True:
        J=[j for j in jobs() if not os.path.exists(CL+tag(j)+'_z.npy') and os.path.exists(z0f(j)) and os.path.exists(f'/opt/ad/cond/ltx_{j[0]}.npy')]
        if not J:
            if os.path.exists('/opt/ad/lstop'): break
            time.sleep(3); continue
        st=J[0][5]; J=[j for j in J if j[5]==st][:batch]; sg=sig(st); t0=time.time(); k0=0
        L=[clip(np.load(z0f(j)),np.load(f'/opt/ad/cond/ltx_{k}.npy').astype('f4')[None],(N_-1)//8+1,s,fps(j),j[8]) for j in J for k,W,H,N_,s,_ in [j[:6]]]
        ck=CL+'step.npz'; tags=' '.join(tag(j)+f'_{j[1]}x{j[2]}x{j[3]}_{j[8]}' for j in J)       # after every step the state is saved, so an interrupted batch goes on where it was
        if os.path.exists(ck):
            q=np.load(ck)
            if str(q['tags'])==tags:
                k0=int(q['i'])+1; print('  resumed after step',k0-1,flush=True)
                for n_,l in enumerate(L): l['x']=q[f'x{n_}']
        for i,(a,b) in enumerate(zip(sg,sg[1:])):
            if i<k0: continue
            t=time.time(); V=D_.v(L,a)
            for l,v in zip(L,V): l['x'][:,l['n0']:l['n']]+=(b-a)*v[:,l['n0']:l['n']]
            print('  step %d sigma %.3f %.0fs  mem %.1f  v std %s'%(i,a,time.time()-t,mem(),' '.join('%.2f'%v[:,l['n0']:l['n']].std() for l,v in zip(L,V))),flush=True); V=None; np.savez(ck+'.tmp.npz',tags=tags,i=i,**{f'x{n_}':l['x'] for n_,l in enumerate(L)}); os.replace(ck+'.tmp.npz',ck)
        for j,l in zip(J,L): np.save(CL+tag(j)+'_z.npy',l['x'][0,:l['n']].T.reshape(l['shape'])); print('DIT',tag(j),'%.0fs'%((time.time()-t0)/len(J)),flush=True)
        os.remove(ck)
def dec(c):
    m={}
    for j in sorted(jobs(),key=lambda j:j[1:4]):
        o=CL+tag(j)+'.npy'; f=CL+tag(j)+'_z.npy'
        if os.path.exists(o) or os.path.exists(CL+tag(j)+'_hd.npy') or not os.path.exists(f): continue
        z=np.load(f); q=z.shape[2:]
        if q not in m: m.clear(); gc.collect(); m[q]=c.compile_model(vdec(*q),'CPU',CFG()); KEEP.clear(); gc.collect()
        t=time.time(); v=unpatch(m[q]([z])[0]); np.save(o,(v*255+.5).astype('u1')); json.dump(dict(plate=j[0],fps=j[6],y0=j[7],steps=j[5]),open(CL+tag(j)+'.json','w')); print('dec',tag(j),v.shape,'%.0fs'%(time.time()-t),flush=True)
def sheet(names,n=6,w=200):
    R=[]
    for a in names: v=np.load(CL+a+'.npy'); R.append(np.hstack([cv2.resize(v[i],(w,int(w*v.shape[1]/v.shape[2])),interpolation=cv2.INTER_AREA) for i in np.linspace(0,len(v)-1,n).round().astype(int)]))
    cv2.imwrite('/opt/ad/out/clips.png',np.vstack(R)[:,:,::-1])
if __name__=='__main__':
    c=ov.Core()
    if sys.argv[1]=='sheet': sheet(sys.argv[2:])
    else: dict(enc=enc,dit=dit_,dec=dec)[sys.argv[1]](c); print(sys.argv[1].upper()+'DONE',flush=True)
