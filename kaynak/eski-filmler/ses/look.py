import sys; sys.path.insert(0,'/opt/ad/audio')
from snd import *
import cv2
from scipy.signal import stft
def panel(n,cuts):
    x,_=sf.read(f'/opt/ad/wav/{n}.wav'); m,_=sf.read(f'/opt/ad/wav/{n}_music.wav'); f,t,Z=stft(x.mean(1),SR,nperseg=4096,noverlap=3072); P=20*np.log10(np.abs(Z)+1e-7); fy=np.geomspace(35,16000,300); idx=np.searchsorted(f,fy).clip(0,len(f)-1); I=np.clip((P[idx][::-1]+95)/75,0,1); W=1500; I=cv2.resize((I*255).astype('uint8'),(W,300)); I=cv2.applyColorMap(I,cv2.COLORMAP_INFERNO)
    D=len(x)/SR; h=int(.1*SR); e=lambda y:20*np.log10(np.sqrt([np.mean(y[i:i+h]**2)+1e-9 for i in range(0,len(y)-h,h)])); a,b=e(x),e(m*.7); G=np.zeros((150,W,3),'uint8')
    for v,c in((a,(80,220,255)),(b,(120,120,120))): pts=np.array([[int(i*h/SR/D*W),int(150-(np.clip(q,-50,0)+50)*3)] for i,q in enumerate(v)]); cv2.polylines(G,[pts],False,c,1,cv2.LINE_AA)
    for q in (-10,-20,-30): cv2.line(G,(0,150-(q+50)*3),(W,150-(q+50)*3),(45,45,45),1)
    for c in cuts: X=int(c/D*W); cv2.line(I,(X,0),(X,300),(255,255,255),1); cv2.line(G,(X,0),(X,150),(255,255,255),1)
    for fr in(100,1000,10000): y=int(300-np.searchsorted(fy,fr)); cv2.putText(I,str(fr),(2,y),0,.4,(255,255,255),1)
    cv2.putText(I,n,(8,16),0,.5,(255,255,255),1); return np.vstack([I,G])
C={'01-tanitim':(1.25,2.5,5,7.5,10,12.5,15,17.5,20,22.5,23.75),'02-kasko':(1.25,2.5,5,7.5,12.5),'03-konut':(3.75,6.75,8.25,14.25),'04-isyeri':(2.5,5,12.5),'05-cocuk-sagligi':(3,6.75,11.25),'06-26-sirket':(2.5,3.75,7.5,10),'07-police-yenileme':(3.79,6.5,9.75),'08-kaza-aninda':(2.5,6.25,9.375,12.5,15.625,18.75)}
cv2.imwrite(sys.argv[1],np.vstack([panel(n,C[n]) for n in sys.argv[2:]]),[1,88])
