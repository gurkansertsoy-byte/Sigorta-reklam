# after a change that touches only some seconds of a film: the other kept pictures stay valid, so that film.py draws only these seconds again.   tazele.py number t0 t1 [t0 t1 ...]
import sys,json,random; sys.path.insert(0,'/opt/ad/comp'); import engine,filmler; from engine import *
film=getattr(filmler,'F'+sys.argv[1])(); R=[float(x) for x in sys.argv[2:]]; R=list(zip(R[::2],R[1::2])); engine.FILM=film; engine.CODE=engine._code(film); C=f'{engine.FC}{film.name}/'; ok=[]
for i in range(film.N):
    if any(a<=i/FPS<=b for a,b in R) or not os.path.exists(f'{C}{i:04d}.k'): continue
    ok.append(i)
random.seed(5); schlecht=[]
for i in random.sample(ok,8):      # test first: some of these pictures drawn anew must be the same as the kept ones
    d=np.abs(film.frame(i).astype('f4')-cv2.imread(f'{C}{i:04d}.jpg')[:,:,::-1].astype('f4')).mean(); print('picture %d (%.2f s): difference %.2f'%(i,i/FPS,d),flush=True); schlecht+=[i] if d>2.5 else []
if schlecht: raise SystemExit('these pictures have changed too: %s'%schlecht)
for i in ok: p=f'{C}{i:04d}.k'; k=json.load(open(p)); k['c']=engine._key(i); json.dump(k,open(p,'w'))
print(film.name,len(ok),'pictures stay,',film.N-len(ok),'are drawn again')
