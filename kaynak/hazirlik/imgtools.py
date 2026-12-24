import numpy as np,cv2,onnxruntime as ort
_s={}
def sess(p):
    if p not in _s:
        o=ort.SessionOptions(); o.intra_op_num_threads=4; _s[p]=ort.InferenceSession(p,o,providers=['CPUExecutionProvider'])
    return _s[p]
def up4(img,tile=256,pad=16):
    """img uint8 BGR -> x4 uint8 BGR"""
    s=sess('/opt/ad/esrgan_x4.onnx'); f=img[:,:,::-1].astype('f4')/255; h,w=f.shape[:2]; out=np.zeros((h*4,w*4,3),'f4')
    P=np.pad(f,((pad,pad),(pad,pad),(0,0)),mode='reflect')
    for y in range(0,h,tile):
        for x in range(0,w,tile):
            th=min(tile,h-y); tw=min(tile,w-x); t=P[y:y+th+2*pad,x:x+tw+2*pad].transpose(2,0,1)[None]
            r=s.run(None,{'in':np.ascontiguousarray(t)})[0][0].transpose(1,2,0); out[y*4:(y+th)*4,x*4:(x+tw)*4]=r[pad*4:(pad+th)*4,pad*4:(pad+tw)*4]
    return (np.clip(out,0,1)[:,:,::-1]*255+.5).astype('uint8')
def lama(img,mask,box=None,size=512):
    """inpaint mask>0 in uint8 BGR image. box=(x0,y0,x1,y1) context window, resized to 512"""
    s=sess('/opt/ad/npm/lama/package/models/lama_inpaint.onnx'); h,w=img.shape[:2]
    x0,y0,x1,y1=box or (0,0,w,h); ci=img[y0:y1,x0:x1]; cm=mask[y0:y1,x0:x1]
    ri=cv2.resize(ci,(size,size),interpolation=cv2.INTER_AREA if (x1-x0)>size else cv2.INTER_CUBIC); rm=(cv2.resize(cm,(size,size),interpolation=cv2.INTER_NEAREST)>0).astype('f4')
    i=ri[:,:,::-1].astype('f4').transpose(2,0,1)[None]/255; o=s.run(None,{'image':np.ascontiguousarray(i),'mask':rm[None,None]})[0][0].transpose(1,2,0)
    if o.max()<=2: o=o*255
    o=np.clip(o,0,255)[:,:,::-1]; o=cv2.resize(o.astype('f4'),(x1-x0,y1-y0),interpolation=cv2.INTER_CUBIC)
    a=cv2.GaussianBlur((cm>0).astype('f4'),(0,0),1.2); a=np.maximum(a,(cm>0))[...,None]; r=img.copy(); r[y0:y1,x0:x1]=np.clip(ci*(1-a)+o*a,0,255).astype('uint8'); return r
