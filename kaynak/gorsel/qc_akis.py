# is the motion even?  qc_akis.py film.mp4 t0 t1 [t0 t1 …] : movement between neighbouring frames (optical flow, 270 px wide); a stutter shows as a high unevenness
import sys,cv2,numpy as np,subprocess
f=sys.argv[1]; T=[float(x) for x in sys.argv[2:]]
for a,b in zip(T[::2],T[1::2]):
    r=subprocess.run(['ffmpeg','-v','error','-threads','1','-ss',str(a),'-t',str(b-a),'-i',f,'-vf','scale=270:480','-pix_fmt','gray','-f','rawvideo','-'],capture_output=True).stdout; v=np.frombuffer(r,'u1').reshape(-1,480,270); D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); m=[]
    for x,y in zip(v,v[1:]): q=D.calc(x,y,None); n=np.linalg.norm(q,axis=2); m.append(np.sort(n.ravel())[-n.size//10:].mean())
    m=np.array(m); s=np.convolve(m,np.ones(5)/5,'same')[2:-2]; e=np.abs(m[2:-2]-s)/(s+.05); print(f'{f.split("/")[-1]} {a:.2f}-{b:.2f}s  movement {m.mean():.2f} px  unevenness {e.mean():.2f}  largest {e.max():.2f}  still frames {(m<.02).sum()}')
