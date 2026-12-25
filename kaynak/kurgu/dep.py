import openvino as ov,numpy as np,cv2
_r={}; MODEL='/opt/ad/../models/depth/depth_anything_v2_vits_dynamic.onnx'
def depth(rgb,S=756):
    """relative inverse depth 0 (far) .. 1 (near), same size as the picture"""
    h,w=rgb.shape[:2]; k=S/max(h,w); hh,ww=[max(14,int(round(v*k/14))*14) for v in(h,w)]
    if (hh,ww) not in _r:
        c=ov.Core(); m=c.read_model(MODEL); m.reshape([1,3,hh,ww]); _r[(hh,ww)]=c.compile_model(m,'CPU',{'INFERENCE_PRECISION_HINT':'f32'}).create_infer_request()
    x=cv2.resize(rgb.astype('f4'),(ww,hh),interpolation=cv2.INTER_AREA); x=(x-np.array((.485,.456,.406),'f4'))/np.array((.229,.224,.225),'f4'); r=_r[(hh,ww)]; r.infer([x.transpose(2,0,1)[None].astype('f4')]); d=np.squeeze(r.get_output_tensor(0).data).copy(); d=(d-d.min())/(d.max()-d.min()+1e-6); return cv2.resize(d.astype('f4'),(w,h),interpolation=cv2.INTER_CUBIC)
