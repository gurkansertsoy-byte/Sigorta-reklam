import openvino as ov,numpy as np,cv2,os
_c={}
M='/opt/ad/../models/'
def model(p,shape=None,prec='bf16',th=4):
    k=(p,shape,prec,th)
    if k not in _c:
        c=ov.Core(); m=c.read_model(p)
        if shape: m.reshape(shape)
        _c[k]=c.compile_model(m,'CPU',{'INFERENCE_PRECISION_HINT':prec,'INFERENCE_NUM_THREADS':th,'PERFORMANCE_HINT':'LATENCY'}).create_infer_request()
    return _c[k]
def up4(rgb,prec='bf16',th=4):
    """rgb float 0..1 HxWx3 -> 4x"""
    h,w=rgb.shape[:2]; r=model(M+'esr_x4v3.onnx',(1,3,h,w),prec,th); r.infer([rgb.transpose(2,0,1)[None].astype('f4')]); return np.clip(r.get_output_tensor(0).data[0].transpose(1,2,0),0,1).copy()
def up(rgb,W=1080,H=1920,mix=1.,prec='bf16',th=4):
    a=up4(rgb,prec,th); a=cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA)
    if mix<1: a=a*mix+cv2.resize(rgb.astype('f4'),(W,H),interpolation=cv2.INTER_CUBIC)*(1-mix)
    return a
