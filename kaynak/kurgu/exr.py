import OpenEXR,numpy as np
def read(p):
    f=OpenEXR.File(p); c=f.channels()
    if 'RGB' in c: a=c['RGB'].pixels
    elif 'RGBA' in c: a=c['RGBA'].pixels[:,:,:3]
    else: a=np.stack([c[k].pixels for k in 'RGB'],2)
    return np.ascontiguousarray(a,dtype='f4')

def read4(p):
    """colour (premultiplied) + alpha"""
    f=OpenEXR.File(p); c=f.channels()
    if 'RGBA' in c: a=c['RGBA'].pixels
    else: a=np.stack([c[k].pixels for k in 'RGBA'],2)
    return np.ascontiguousarray(a,dtype='f4')
