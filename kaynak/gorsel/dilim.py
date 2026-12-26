# Do still lines of a room move together with the people?  One row of the picture, drawn downwards over time, for every shot with people: a still line must run straight down, a line that waves is being bent.
#   dilim.py [-d] out.jpg film.mp4 [film.mp4 ...]      the shots come from filmler.py ; four rows for each shot, taken from the upper half of its clip ; -d: four columns instead (level lines ; drawn from left to right over time, turned upright)
import sys,json,os,re; sys.path[:0]=['/opt/ad/src','/opt/ad/comp']
import numpy as np,cv2,filmler,parca
def shots(n):
    L=getattr(filmler,f'F{n}')().shots
    for q,nx in zip(L,L[1:]+[None]):
        for a in getattr(q[2],'klip',()):
            f=f'/opt/ad/clip/{a}_60.json'
            c=parca.P[a]; yield a,q[0]+(q[3][1] if len(q)>3 and q[3][0]=='x' else 0),q[1],json.load(open(f)) if os.path.exists(f) else dict(x=c['x'],y=c['y'],w=c['w'],h=c['w']*c['H']/c['W'])
def dilim(mp4,adim=2,en=600,dik=False):
    n=int(re.match(r'(\d+)',os.path.basename(mp4)).group(1)); c=cv2.VideoCapture(mp4); O=[]
    for a,t0,t1,j in shots(n):
        c.set(1,int(np.ceil(t0*60))); R=[int(np.clip(960+((j['y']+j['h']*r)/1.0984-960)*1.04,0,1919)) for r in (.03,.12,.24,.40)] if not dik else [int(np.clip(540+((j['x']+j['w']*r)/1.1-540)*1.04,0,1079)) for r in (.06,.30,.68,.94)]; Y0,Y1=(int(np.clip(960+((j['y']+v)/1.0984-960)*1.04,0,1919)) for v in (-120,j['h']+120)); S=[[] for _ in R]
        for i in range(int(np.ceil(t0*60)),int(t1*60)):
            ok,g=c.read()
            if not ok: break
            if i%adim==0:
                for s,y in zip(S,R): s.append(cv2.resize(g[y:y+1] if not dik else g[Y0:Y1,y:y+1].transpose(1,0,2),(en,1),interpolation=cv2.INTER_AREA)[0])
        if not S[0]: continue
        q=np.hstack([np.pad(np.array(s),((0,3),(0,4),(0,0))) for s in S]); cv2.putText(q,f'{a} {t0:.1f}-{t1:.1f}  {"x" if dik else "y"} {R}',(4,13),0,.42,(0,0,255),1,cv2.LINE_AA); O.append(q)
    return O
if __name__=='__main__':
    A=[a for a in sys.argv[1:] if a!='-d']; O=[q for f in A[1:] for q in dilim(f,dik='-d' in sys.argv)]; w=np.vstack(O); cv2.imwrite(A[0],w,[1,93]); print(w.shape,len(O),'shots')
