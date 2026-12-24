# bowmix.py view : lays the re-rendered window (bow, nose, mouth) over the earlier bear frames with a soft edge -> r/ted<view>_m
import os,sys,glob
import numpy as np,OpenEXR; sys.path.insert(0,'/opt/ad/comp'); import exr
def mix(old,new,feather=46):
    on=new.max(2)>0; ys,xs=np.where(on); H,W=on.shape
    if len(ys)==0: return old
    y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1; yy,xx=np.mgrid[0:H,0:W].astype('f4'); far=np.full((H,W),1e4,'f4')
    d=np.minimum.reduce([xx-x0 if x0>0 else far,x1-1-xx if x1<W else far,yy-y0 if y0>0 else far,y1-1-yy if y1<H else far]); m=np.clip(d/feather,0,1); m=(m*m*(3-2*m))[:,:,None]
    return old*(1-m)+new*m
if __name__=='__main__':
    for v in sys.argv[1:]:
        o=f'/opt/ad/r/ted{v}_m'; os.makedirs(o,exist_ok=True); n=0
        for f in sorted(glob.glob(f'/opt/ad/r/ted{v}/ted{v}_a_*.exr')):
            b=os.path.basename(f); q=f'/opt/ad/r/ted{v}_n/{b}'; a=exr.read(f); r=mix(a,exr.read(q)) if os.path.exists(q) else a; n+=os.path.exists(q)
            with OpenEXR.File({'compression':OpenEXR.ZIP_COMPRESSION,'type':OpenEXR.scanlineimage},{'RGB':np.ascontiguousarray(r.astype('f2'))}) as w: w.write(f'{o}/{b}')
        print(v,'karisan kare',n)
