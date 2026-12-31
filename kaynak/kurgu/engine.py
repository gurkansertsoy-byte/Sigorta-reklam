import sys; sys.path[:0]=['/opt/ad/comp']
import numpy as np,cv2,math,os,subprocess,time
from multiprocessing import Pool
import fx,color
from fx import *
from type import *
cv2.setNumThreads(1)
FPS=60
_mm={}
def conf(n,p):
    k=f'{n}_{p}'
    if k not in _mm: _mm[k]=np.load(f'/opt/ad/conf/{k}.npy',mmap_mode='r')
    return _mm[k]
USED=set()      # pictures touched by the frame being drawn
def sset(n):
    USED.add(n)
    if n not in _mm: _mm[n]=np.load(f'/opt/ad/sets/{n}.npy').astype('f4')
    return _mm[n]
val=lambda v,t,T: v(t,T) if callable(v) else v
def camx(x,z,dx,dy,r):
    """move the plate; anything above its top edge becomes a soft reflection instead of stretched pixels"""
    o=xform(x,z,dx,dy,r,bm=cv2.BORDER_REFLECT_101); e=dy+H/2*(1-z)
    if e>2: h=int(e+170); m=np.clip((e+16-YY[:h])/100,0,1)[:,:,None]; m=m*m*(3-2*m); o[:h]=o[:h]*(1-m)+gb(o[:h],24)*m
    return o
def cg(name,gain=None,start=0,rate=1.,exp=0.,bl=.05,fl=0.,flthr=4.,lin=None,post=None,cam=None,look='AgX - Medium High Contrast',thr=1.,tint=None,src=60):
    """3D shot. gain: dict pass->value or f(t,T) ; src: pictures a second in the file; moments between two of its pictures are worked out along the motion"""
    gain=gain or {'a':1.}
    def fn(t,T):
        m=conf(name,next(iter(gain))); ix=conf(name,next(iter(gain))+'_i') if os.path.exists(f'/opt/ad/conf/{name}_{next(iter(gain))}_i.npy') else None; n_=m.shape[0] if ix is None else len(ix); f=start+rate*t*src; f=min(max(0,f),n_-1); i=int(f+1e-4) if ix is None else int(ix[int(f+.5)]); q=f-i if ix is None else 0.; x=np.zeros((H,W,3),'f4')
        for p,g in gain.items():
            g=val(g,t,T)
            if g:
                a=np.asarray(conf(name,p)[i],'f4')
                if q>.03 and i+1<m.shape[0]: a=halfway(a,np.asarray(conf(name,p)[i+1],'f4'),q)
                x+=a*np.array(g,'f4')
        if tint is not None: x*=np.array(val(tint,t,T),'f4')
        if cam: z,dx,dy,r=cam(t,T); x=camx(x,z,dx,dy,r)
        if lin: x=lin(x,t,T)
        if bl: x=bloom(x,val(bl,t,T),thr)
        if fl: x=flare(x,val(fl,t,T),flthr)
        o=color.agx(x,val(exp,t,T),look); return post(o,t,T) if post else o
    return fn
def halfway(a,b,q):
    """picture between two 3D pictures (linear light)"""
    import sys; sys.path.append('/opt/ad/src'); import ara; e=lambda x: np.power(np.clip(x,0,None)/(1+np.clip(x,0,None)),1/2.2).astype('f4'); y=np.clip(ara.between(e(a),e(b),q,size=960,th=1),0,.9995)**2.2; return (y/(1-y)).astype('f4')
def rainlin(amt=.5,base=.02,layers=(0,1,2),fogamt=0.,fogcol=(.5,.6,.8)):
    """rain and mist lit by the picture itself (linear light)"""
    def f(x,t,T):
        L=gb(luma(np.minimum(x,6)),70); a=val(amt,t,T); r=rain(t+3.1,1.,layers); x=x+(r*(base+L*.55)*a)[:,:,None]*np.array((.92,1.,1.12),'f4')
        if fogamt: x=x+(fog(t)*(L*.5+.004)*fogamt)[:,:,None]*np.array(fogcol,'f4')
        return x
    return f
def chain(*fs):
    def f(x,t,T):
        for g in fs: x=g(x,t,T)
        return x
    return f
# ---------- photographic sets
def crop(can,cx,cy,z,depth=None,par=(0,0)):
    """window of 1080/z x 1920/z px centred on (cx,cy) of the canvas"""
    h,w=can.shape[:2]; s=1/z; X=(XX-W/2)*s+cx; Y=(YY-H/2)*s+cy
    if depth is not None:
        d=cv2.remap(depth,X,Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); X=X-par[0]*(d-.5); Y=Y-par[1]*(d-.5)
    return cv2.remap(can,X,Y,cv2.INTER_LINEAR if s<=1.15 else cv2.INTER_AREA,borderMode=cv2.BORDER_REFLECT_101)
# ---------- timeline
class Film:
    def __init__(s,name,dur,shots,texts=(),post=None,logo=None,grain=.012,vig=.32,overlay=None):
        s.name=name; s.dur=dur; s.N=int(round(dur*FPS)); s.shots=shots; s.texts=texts; s.post=post; s.logo=logo; s.gr=grain; s.vig=vig; s.overlay=overlay
    def pic(s,t):
        """picture without text"""
        idx=[i for i,h in enumerate(s.shots) if h[0]<=t+1e-6]; i=idx[-1]; h=s.shots[i]; tr=h[3] if len(h)>3 else ('cut',); tl=t-h[0]; T=h[1]-h[0]; a=h[2](tl,T)
        if tr[0]=='x' and tl<tr[1] and i>0: p=s.shots[i-1]; b=p[2](t-p[0],p[1]-p[0]); u=easeio(tl/tr[1]); a=b*(1-u)+a*u
        elif tr[0]=='black' and tl<tr[1]: a=a*easeio(tl/tr[1])
        elif tr[0]=='flash' and tl<tr[1]: u=(1-tl/tr[1])**2; a=a*(1-u*.3)+u*np.array(tr[2] if len(tr)>2 else (1.,1.,1.),'f4')
        elif tr[0]=='zoom' and tl<tr[1]: u=(1-tl/tr[1])**2; a=zoomblur(a,.16*u,7) if u>.02 else a
        elif tr[0]=='whip' and tl<tr[1]: u=(1-tl/tr[1]); a=dirblur(xform(a,1,W*.16*u*u*(tr[2] if len(tr)>2 else 1),0),1+220*u*u,0)
        nx=s.shots[i+1] if i+1<len(s.shots) else None
        if nx and len(nx)>3 and nx[3][0]=='whip' and nx[0]-t<nx[3][1]*.7: u=1-(nx[0]-t)/(nx[3][1]*.7); a=dirblur(xform(a,1,-W*.16*u*u*(nx[3][2] if len(nx[3])>2 else 1),0),1+220*u*u,0)
        if nx and len(nx)>3 and nx[3][0]=='black' and nx[0]-t<nx[3][1]: a=a*easeio((nx[0]-t)/nx[3][1])
        return a.astype('f4')
    def frame(s,i,text=True):
        t=i/FPS; a=np.ascontiguousarray(s.pic(t)); a=vignette(a,val(s.vig,t,s.dur))
        if s.post: a=s.post(a,t)
        if s.gr: a=grain(a,i//2,s.gr)      # the grain changes 30 times a second
        a=np.ascontiguousarray(a.astype('f4'))
        if text:
            for t0,t1,dark in (s.logo or ()):
                if t0<=t<=t1: logo(a,65,282,232,max(0,min(1,(t-t0)/.35,(t1-t)/.2)),dark)
            for x in s.texts: 
                r=x.draw(a,t) if hasattr(x,'draw') else x(a,t)
                if r is not None: a=r
        return (np.clip(a,0,1)*255+.5).astype('uint8')
FILM=None
# finished frames are kept (jpeg) and reused while neither their code nor their pictures and clips have changed
import json,hashlib,re,glob
FC='/opt/ad/fcache/'; CODE=''
def _st(n):
    o=[]
    for p in ((f'/opt/ad/clip/{n[2:]}_60.npy',f'/opt/ad/clip/{n[2:]}_60.json',f'/opt/ad/clip/{n[2:]}_60f.npy') if n.startswith('b_') else (f'/opt/ad/sets/{n}.npy',f'/opt/ad/clip/{n}_hd.npy')):
        try: q=os.stat(p); o+=[q.st_mtime_ns,q.st_size]
        except OSError: o+=[0,0]
    return o
def _code(film):
    """base code of the film (without its list of shots) and one code per shot, so that a change in one shot leaves the others alone"""
    import ast
    h=hashlib.sha1()
    for p in sorted(glob.glob('/opt/ad/comp/*.py')):
        if os.path.basename(p) in ('engine.py','parts.py','type.py','foto.py','fx.py','color.py','zilsahne.py'): h.update(re.sub(r'(?s)# finished frames are kept.*?\ndef sheet','',open(p).read()).encode())
    s=open('/opt/ad/comp/filmler.py').read(); own=None; D={}
    for f in ast.parse(s).body:
        g=ast.get_source_segment(s,f)
        if isinstance(f,ast.FunctionDef) and re.fullmatch(r'F\d+',f.name):
            if f"Film('{film.name}'" in g: own=f,g
        elif isinstance(f,(ast.FunctionDef,ast.ClassDef)): D[f.name]=f,g
        elif isinstance(f,ast.Assign):
            for x in ast.walk(ast.Module([ast.Expr(t) for t in f.targets],[])):
                if isinstance(x,ast.Name): D[x.id]=f,g
    f,g=own; seen=set(); todo=[f]
    while todo:      # only the helpers this film really uses
        for x in ast.walk(todo.pop()):
            if isinstance(x,ast.Name) and x.id in D and x.id not in seen: seen.add(x.id); todo.append(D[x.id][0])
    for x in sorted(seen): h.update(D[x][1].encode())
    L=[a.value for a in f.body if isinstance(a,ast.Assign) and getattr(a.targets[0],'id','')=='sh']; E=[ast.get_source_segment(s,x) for x in L[0].elts] if L and isinstance(L[0],ast.List) else []
    if len(E)!=len(film.shots): E=[g]*len(film.shots)
    for x in E: g=g.replace(x,'')
    h.update(g.encode())
    for p in sorted(glob.glob('/opt/ad/conf/*.npy')):      # 3D pictures: the calendar belongs to film 7, the bell panel to films 1 and 6, the logo to all
        if film.name[:2] in dict(takvim='07',zil='01 06').get(os.path.basename(p).split('_')[0],film.name): q=os.stat(p); h.update(f'{p}{q.st_mtime_ns}{q.st_size}'.encode())
    # crash, phone and report scenes: their own code and pictures count only for the shots that use them
    def dosya(*L):
        q=hashlib.sha1()
        for p in L: q.update(open(p,'rb').read() if p.endswith(('.py','.json')) else str((os.stat(p).st_mtime_ns,os.stat(p).st_size)).encode() if os.path.exists(p) else b'-')
        return q.hexdigest()
    C='/opt/ad/comp/'; I='/opt/ad/img/'; ek={'carp(':lambda: dosya(C+'carpis.py',C+'kazalar.py',*sorted(q for q in glob.glob(I+'k[128]_*') if not q.endswith('_asama.npz'))),'fold(':lambda: dosya(C+'sahne8.py',C+'telefon.py',*sorted(glob.glob(I+'y8_*')+glob.glob('/opt/ad/out/fold/*.png'))),'yolda(':lambda: dosya(C+'sahne13.py',C+'akis.py',I+'f13_tepe_11.png',*sorted(glob.glob('/opt/ad/sets/f13_*.npy'))),'tutanak(':lambda: dosya(C+'sahne8.py',C+'yazi.py',C+'tutanak.json',*sorted(glob.glob(I+'y8_form*')))}
    if film.name[:2]=='14':      # building site: scenes with the building that grows ; strips ; excavator
        s14=lambda: dosya(C+'sahne14.py',C+'olcu14.py',*sorted(glob.glob('/opt/ad/sets/f14_?_*.np?')+glob.glob('/opt/ad/out/bina/*')+glob.glob('/opt/ad/out/vinc_*/*_0000.png'))); ek.update({'S.yuk':s14,'S.fir':s14,'S.bit':s14,',st)':lambda: dosya(C+'sahne14.py',*sorted(glob.glob('/opt/ad/sets/f14_s_*.npy'))),'M.':lambda: dosya(C+'makine14.py',*sorted(glob.glob('/opt/ad/sets/f14_kazici*')))})
    return h.hexdigest(),[hashlib.sha1((x+''.join(f() for k,f in ek.items() if k in x)).encode()).hexdigest()[:12] for x in E]
def _key(i):
    t=i/FPS; S=FILM.shots; n=[k for k,h in enumerate(S) if h[0]<=t+1e-6][-1]; return CODE[0]+''.join(CODE[1][k] for k in range(max(0,n-1),min(len(S),n+2)) if k==n or (k<n and t-S[n][0]<.5) or (k>n and S[k][0]-t<.5))
def _wait():
    import sys; sys.path.append('/opt/ad/src'); import parca; return {v['k'] for k,v in parca.P.items() if not os.path.exists(f'/opt/ad/clip/{k}_60.npy')}      # photos still waiting for their moving parts are not worth keeping
def _klip(p):
    """the kept picture shows just the clips its photos have today (a photo may have got a clip with another name while the old one is still on the disk)"""
    import sys; sys.path.append('/opt/ad/src'); import parca; B={n for n in p if n[:2]=='b_'}; return not B or B=={'b_'+a for a,q in parca.P.items() if q['k'] in p}
def _w(i):
    b=f'{FC}{FILM.name}/{i:04d}'
    try:
        k=json.load(open(b+'.k'))
        if k['c']==_key(i) and _klip(k['p']) and all(_st(n)==v for n,v in k['p'].items()):
            a=cv2.imread(b+'.jpg')
            if a is not None: return a[:,:,::-1].tobytes()
    except (OSError,ValueError): pass
    USED.clear(); a=FILM.frame(i); u={n[:-2] if n.endswith('_d') else n for n in USED}
    if not u&WAIT: cv2.imwrite(b+'.jpg',a[:,:,::-1],[cv2.IMWRITE_JPEG_QUALITY,95]); json.dump(dict(c=_key(i),p={n:_st(n) for n in sorted(u)}),open(b+'.k','w'))
    return a.tobytes()
def run(film,out,audio=None,procs=4,crf=17,rng=None):
    global FILM,CODE,WAIT; FILM=film; CODE=_code(film); WAIT=_wait(); os.makedirs(FC+film.name,exist_ok=True); t=time.time(); mr='%dk'%min(16000,int(27.6e6*8/film.dur/1000-256));     # every film stays under 30 MB
    ids=range(film.N) if rng is None else rng
    cmd=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-']+(['-i',audio] if audio else [])+['-c:v','libx264','-preset','medium','-crf',str(crf),'-maxrate',mr,'-bufsize','24M','-profile:v','high','-level','4.2','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-g','120']+(['-c:a','aac','-b:a','256k','-ar','48000','-shortest'] if audio else [])+['-movflags','+faststart',out]
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    with Pool(procs) as pool:
        for b in pool.imap(_w,ids,chunksize=2): p.stdin.write(b)
    p.stdin.close(); p.wait(); print(film.name,out,'frames',len(ids),'%.0fs'%(time.time()-t))
def sheet(film,ts,out,cols=6,w=270,text=True):
    I=[cv2.resize(film.frame(int(round(t*FPS)),text)[:,:,::-1],(w,int(w*16/9)),interpolation=cv2.INTER_AREA) for t in ts]
    for i,t in zip(I,ts): cv2.putText(i,f'{t:.2f}',(6,int(w*16/9)-8),0,.45,(0,255,255),1,cv2.LINE_AA)
    while len(I)%cols: I.append(np.zeros_like(I[0]))
    cv2.imwrite(out,np.vstack([np.hstack(I[k:k+cols]) for k in range(0,len(I),cols)]),[1,90])
PHONE='0541 198 02 98'
