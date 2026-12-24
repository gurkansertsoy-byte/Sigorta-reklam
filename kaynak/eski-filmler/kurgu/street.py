# lays the ray-traced wet street under the house / office photo; its light follows the windows, the sky and the lightning of the shot
import numpy as np,cv2,os,exr
W,H=1080,1920; R0=dict(villa=1784-34,office=1744-34); PRE=dict(villa='v',office='o'); PW,PH=1296,2304; _l={}
oetf=lambda x:np.where(x<=.0031308,x*12.92,1.055*np.clip(x,1e-6,None)**(1/2.4)-.055).astype('f4')
lin=lambda x:np.where(x<=.04045,x/12.92,((np.clip(x,0,None)+.055)/1.055)**2.4).astype('f4')
def lay(n):
    if n not in _l:
        k='f' if os.path.exists(f'/opt/ad/r/ff/f{PRE[n]}_sky.exr') and not os.environ.get('DRAFT') else 'd'; d={}
        for p in('on','off','sky'):
            a=np.clip(exr.read4(f'/opt/ad/r/ff/{k}{PRE[n]}_{p}.exr'),0,None); a=cv2.resize(a,(PW,PH),interpolation=cv2.INTER_CUBIC) if a.shape[0]!=PH else a; a=np.clip(a[R0[n]:],0,None).astype('f4'); d[p]=np.ascontiguousarray(a[:,:,:3]); d['a']=np.clip(a[:,:,3],0,1)
        _l[n]=d
    return _l[n]
def put(o,n,cx,cy,z,gm,sky,L=0.):
    d=lay(n); c=d['on']*gm+d['off']*((1-gm)*(1+1.1*L))+d['sky']*np.asarray(sky,'f4'); a=d['a']; q=oetf(c/np.maximum(a,1e-3)[:,:,None])*a[:,:,None]; y0=max(0,int((R0[n]-cy)*z+H/2)-2)
    M=np.array([[z,0,W/2-cx*z],[0,z,H/2-(cy-R0[n])*z-y0]],'f4'); q=cv2.warpAffine(q,M,(W,H-y0),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT); a=cv2.warpAffine(a,M,(W,H-y0),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)[:,:,None]; o=o.copy(); o[y0:]=o[y0:]*(1-a)+q; return o
