# finished film: does the sharpness of something that moves pulse from picture to picture (dissolved or doubled in-between pictures)?  nabiz.py film.mp4 ...
# (only below the lines of text, from y=800 on) for every place: the strongest fine contrast within 26 pixels, now against the three pictures before AND the three after ; a dip = sharp before, dissolved now, sharp again
import sys,cv2,numpy as np
def felder(f):
    v=cv2.VideoCapture(f); O=[]; k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13))
    while 1:
        ok,a=v.read()
        if not ok: break
        g=cv2.resize(a,(540,960),interpolation=cv2.INTER_AREA).astype('f4').max(2); s=cv2.GaussianBlur(np.abs(g-cv2.GaussianBlur(g,(0,0),1.6)),(0,0),2.4); O.append(cv2.dilate(s,k)[::4,::4].astype('f2'))
    return np.array(O).astype('f4')
if __name__=='__main__':
    for f in sys.argv[1:]:
        D=felder(f); n=len(D); L=[]
        for i in range(3,n-3):
            r=np.minimum(D[i-3:i].max(0),D[i+1:i+4].max(0)); d=np.where(r>5,(r-D[i])/np.maximum(r,1),0); d=cv2.GaussianBlur(d,(0,0),1.2); d[:100]=0; q=int(d.argmax()); L.append((float(d.flat[q]),i,q%d.shape[1]*8,q//d.shape[1]*8))
        G=[]
        for e,i,x,y in sorted(L,reverse=True):      # one line per moment and place
            if e<.30: break
            if all(abs(i-b)>12 or abs(x-c)+abs(y-d)>160 for _,b,c,d in G): G.append((e,i,x,y))
        print('NABIZ',f.split('/')[-1],'usual %.2f'%np.median([l[0] for l in L]),'moments:',[(round(e,2),round(i/60,2),x,y) for e,i,x,y in sorted(G[:16],key=lambda a:a[1])],flush=True)
