# raw pixel contours -> unit-disc coordinates (centre 0,0 radius 1, y up) used by the 3D logo
import json,os,numpy as np
R='/opt/ad/plates/'
if not os.path.exists(R+'logo_raw.json'): os.rename(R+'logo.json',R+'logo_raw.json')
J=json.load(open(R+'logo_raw.json')); E=[np.array(p) for p in J['emblem']]; T=[np.array(p) for p in J['text']]
c=(E[0].min(0)+E[0].max(0))/2; r=(E[0].max(0)-E[0].min(0)).mean()/2; print('centre',c,'radius',r)
def simp(p,tol=.0011):
    import cv2; q=cv2.approxPolyDP((p*4096).round().astype('i4').reshape(-1,1,2),tol*4096,True).reshape(-1,2)/4096.; return q
n=lambda p: simp(np.stack([(p[:,0]-c[0])/r,-(p[:,1]-c[1])/r],1)).round(5).tolist()
d=dict(white=[n(E[1])],text=[n(p) for p in T]); print([len(p) for p in d['white']],[len(p) for p in d['text']]); json.dump(d,open(R+'logo.json','w'))
