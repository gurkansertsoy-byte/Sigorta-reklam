# a piece of cloth that comes into sight during a clip and has another colour than the rest of the garment gets the colour of the garment ; folds and seams stay.   used by bolge60.py for entries of parca.py with  boya=dict(…)
import numpy as np,cv2
def boya(V,kare,alan,hedef,parlak=(.13,.52),mor=(-.14,.05),koyu=1.,yum=1.6):
    """kare: from which to which picture (the colour comes in over 3 pictures) ; alan: outline in pixels of the clip ; hedef: mean colour of the right cloth, 0..255 ; parlak: brightness and mor: red minus blue of the wrong cloth (outside of it nothing is painted)"""
    s=lambda u: (lambda q: q*q*(3-2*q))(np.clip(u,0,1)); h,w=V.shape[1:3]; m=np.zeros((h,w),'u1'); cv2.fillPoly(m,[np.array(alan,'i4')],1); m=cv2.GaussianBlur(cv2.erode(m,np.ones((5,5),'u1')).astype('f4'),(0,0),4); x,y,bw,bh=cv2.boundingRect(np.array(alan,'i4')); x,y=max(0,x-8),max(0,y-8); bw,bh=min(w-x,bw+16),min(h-y,bh+16); m=m[y:y+bh,x:x+bw]; T=np.array(hedef,'f4')/255; O=np.array(V)
    ref=[]
    for i in range(max(0,kare[0]),min(len(V),kare[1]+1)):
        p=O[i,y:y+bh,x:x+bw].astype('f4')/255; q=cv2.GaussianBlur(p,(0,0),1.2); l=q@np.array((.3,.59,.11),'f4'); d=q[:,:,0]-q[:,:,2]
        k=s((d-mor[0])/.07)*(1-s((d-mor[1])/.05))*s((l-parlak[0])/.05)*(1-s((l-parlak[1])/.08))*m; k=cv2.GaussianBlur(cv2.morphologyEx(k.astype('f4'),cv2.MORPH_CLOSE,np.ones((5,5),'u1')),(0,0),yum); ref.append((i,p,k,l))
    L0=np.median(np.concatenate([l[k>.8] for _,_,k,l in ref if (k>.8).any()]))      # one brightness for the whole stretch, so that nothing flickers
    lt=float(T@np.array((.3,.59,.11),'f4'))
    for i,p,k,l in ref:
        g=p@np.array((.3,.59,.11),'f4'); n=(g/L0)[:,:,None]**.9*T*koyu; a=min(1,(i-kare[0]+1)/3); O[i,y:y+bh,x:x+bw]=(np.clip(p*(1-k[:,:,None]*a)+n*k[:,:,None]*a,0,1)*255+.5).astype('u1')
    print('  painted: brightness %.2f -> %.2f, at most %d pixels'%(L0,lt*koyu,max(int((k>.5).sum()) for _,_,k,_ in ref)),flush=True); return O
