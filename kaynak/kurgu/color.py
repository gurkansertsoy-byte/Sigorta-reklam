import numpy as np, PyOpenColorIO as O, cv2, os, glob
os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
CFG=glob.glob('/opt/ad/*venv/lib/python3*/site-packages/bpy/*/datafiles/colormanagement/config.ocio')[0]
_p={}
def proc(look='AgX - Medium High Contrast'):
    if look not in _p:
        c=O.Config.CreateFromFile(CFG); src=c.getRoleColorSpace('scene_linear') or 'Linear Rec.709'; g=O.GroupTransform()
        if look: g.appendTransform(O.LookTransform(src='Linear Rec.709',dst='Linear Rec.709',looks=look))
        g.appendTransform(O.DisplayViewTransform(src='Linear Rec.709',display='sRGB',view='AgX')); _p[look]=c.getProcessor(g).getDefaultCPUProcessor()
    return _p[look]
def agx(img,exposure=0.,look='AgX - Medium High Contrast'):
    a=np.ascontiguousarray(img,dtype=np.float32)
    a=a*np.float32(2.**exposure) if exposure else a.copy()
    proc(look).applyRGB(a); return np.clip(a,0,1)
