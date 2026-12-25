# picture service: keeps the model loaded, works through /opt/ad/kq.txt ("plate WxH seed [ref=path[@y0-y1],path]")
import sys,time,os,fcntl,importlib,traceback; sys.path.insert(0,'/opt/ad/src')
import fx2,plates,numpy as np,cv2
Q='/opt/ad/kq.txt'
def pop():
    with open(Q,'a+') as f:
        fcntl.flock(f,2); f.seek(0); L=f.read().splitlines(); 
        if not L: return None
        f.seek(0); f.truncate(); f.write('\n'.join(L[1:])+('\n' if L[1:] else '')); return L[0].strip()
def ref(p):
    """picture given as an example; "file@0.25-0.85" = only this part of its height, at 576 pixels width (the same person in another scene)"""
    f,_,c=p.partition('@'); a=cv2.imread(f)[:,:,::-1].astype('f4')/255
    if c: y0,y1=map(float,c.split('-')); h=a.shape[0]; a=a[int(y0*h):int(y1*h)]; a=cv2.resize(a,(576,round(a.shape[0]*576/a.shape[1]/16)*16),interpolation=cv2.INTER_AREA)
    return np.ascontiguousarray(a)
K=fx2.Klein()
while True:
    j=pop()
    if j is None:
        if os.path.exists('/opt/ad/kstop'): break
        time.sleep(3); continue
    if not j: continue
    open('/opt/ad/kq.now','w').write(j if j!='DUR' else '')      # film.sh puts an unfinished job back into the queue
    if j=='DUR': print('DUR',flush=True); break      # give the memory back (another model has its turn, see yonet.sh)
    if j[:2]=='B ' or j[:5]=='PREP ':      # "B plate file": base photo with its first repairs (fix0.json) -> b_<plate>.png, the picture the new neighbourhood is painted into ; "PREP plate": finished photo -> film plate
        try:
            import prep,json; importlib.reload(prep); a=j.split(); t=time.time()
            if a[0]=='B':
                if not os.path.exists(f'/opt/ad/img/b_{a[1]}.png'): prep.FIX=json.load(open('/opt/ad/src/fix0.json')); prep.PICK={a[1]:a[2]}; q=prep.load(a[1]); cv2.imwrite(f'/opt/ad/img/b_{a[1]}.png',(q[:,:,::-1]*255+.5).astype('u1'))
            elif not os.path.exists(f'/opt/ad/sets/{a[1]}.npy') or os.path.getmtime(f'/opt/ad/sets/{a[1]}.npy')<os.path.getmtime(prep.src(a[1])): prep.make(a[1])
            print('OK',j,'%.0fs'%(time.time()-t),flush=True)
        except (Exception,SystemExit): print('ERR',j,traceback.format_exc()[-400:],flush=True)
        continue
    if j.startswith('EDIT '):      # "EDIT job.json": a change to an existing photo (see duzelt.py)
        try: import duzelt; importlib.reload(duzelt); duzelt.run(K,j.split()[1])
        except Exception: print('ERR',j,traceback.format_exc()[-600:],flush=True)
        continue
    try:
        a=j.split(); k=a[0]; W,H=map(int,a[1].split('x')); s=int(a[2]); refs=[]; o=f'/opt/ad/img/{k}_{s}.png'
        for x in a[3:]:
            if x.startswith('ref='): refs=[ref(p) for p in x[4:].split(',')]
        if os.path.exists(o): continue
        importlib.reload(plates); t=time.time(); p=plates.P[k]+(plates.REAL if k not in getattr(plates,'RAW',()) else ''); import hashlib; c=fx2.text(p,k+'_'+hashlib.md5(p.encode()).hexdigest()[:6]); im=K(c,W,H,s,refs=refs,log=False); cv2.imwrite(o,(im[:,:,::-1]*255+.5).astype('u1')); K.slim(); print('DONE %s %s %.0fs  mem %.1f GB'%(k,s,time.time()-t,int(open('/proc/self/statm').read().split()[1])*4096/1e9),flush=True)
    except Exception: print('ERR',j,traceback.format_exc()[-400:],flush=True)
