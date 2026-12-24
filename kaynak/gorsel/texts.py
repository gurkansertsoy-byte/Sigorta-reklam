# text states for every queued plate, one after another (before the picture model is loaded)
import sys,hashlib,time,os; sys.path.insert(0,'/opt/ad/src'); import fx2,plates
def key(k): p=plates.P[k]+(plates.REAL if k not in plates.RAW else ''); return p,k+'_'+hashlib.md5(p.encode()).hexdigest()[:6]
if __name__=='__main__':
    L=[l.split()[0] for l in open('/opt/ad/kq.txt') if l.strip()]
    for k in dict.fromkeys(L):
        p,c=key(k)
        if os.path.exists(f'/opt/ad/cond/{c}.npy'): continue
        t=time.time()
        for a in range(3):
            try: fx2.text(p,c); break
            except Exception as e: print('retry',k,str(e)[-120:],flush=True); time.sleep(4)
        print(k,'%.0fs'%(time.time()-t),flush=True)
    print('TEXTDONE',flush=True)
