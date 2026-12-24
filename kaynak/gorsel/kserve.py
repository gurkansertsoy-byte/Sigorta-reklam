# picture service: keeps the model loaded, works through /opt/ad/kq.txt ("plate WxH seed [ref=path,path]")
import sys,time,os,fcntl,importlib,traceback; sys.path.insert(0,'/opt/ad/src')
import fx2,plates,numpy as np,cv2
Q='/opt/ad/kq.txt'
def pop():
    with open(Q,'a+') as f:
        fcntl.flock(f,2); f.seek(0); L=f.read().splitlines(); 
        if not L: return None
        f.seek(0); f.truncate(); f.write('\n'.join(L[1:])+('\n' if L[1:] else '')); return L[0].strip()
K=fx2.Klein()
while True:
    j=pop()
    if j is None:
        if os.path.exists('/opt/ad/kstop'): break
        time.sleep(3); continue
    if not j: continue
    try:
        a=j.split(); k=a[0]; W,H=map(int,a[1].split('x')); s=int(a[2]); refs=[]; o=f'/opt/ad/img/{k}_{s}.png'
        for x in a[3:]:
            if x.startswith('ref='): refs=[cv2.imread(p)[:,:,::-1].astype('f4')/255 for p in x[4:].split(',')]
        if os.path.exists(o): continue
        importlib.reload(plates); t=time.time(); p=plates.P[k]+(plates.REAL if k not in getattr(plates,'RAW',()) else ''); import hashlib; c=fx2.text(p,k+'_'+hashlib.md5(p.encode()).hexdigest()[:6]); im=K(c,W,H,s,refs=refs,log=False); cv2.imwrite(o,(im[:,:,::-1]*255+.5).astype('u1')); K.slim(); print('DONE %s %s %.0fs  mem %.1f GB'%(k,s,time.time()-t,int(open('/proc/self/statm').read().split()[1])*4096/1e9),flush=True)
    except Exception: print('ERR',j,traceback.format_exc()[-400:],flush=True)
