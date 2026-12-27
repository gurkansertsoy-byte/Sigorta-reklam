# enlarging: Real-ESRGAN x4plus (BSD-3, weights from the PyPI package realesrgan-ncnn-py 2.0.0) as an OpenVINO graph
import openvino as ov,numpy as np,cv2,os
from openvino import opset13 as O
_c={}; S_='/opt/models/kaynak/realesrgan-x4plus'; XML='/opt/models/x4plus.xml'; F=np.float32
def build(p=S_):
    """the network is written as a list of layers with a file of numbers next to it"""
    C=lambda v: O.constant(np.asarray(v,F)); I=lambda v: O.constant(np.asarray(v,np.int64)); b=np.memmap(p+'.bin','u1','r'); at=0; T={}; x=O.parameter([1,3,-1,-1],F,name='x')
    for l in open(p+'.param').read().split('\n')[2:]:
        a=l.split()
        if not a: continue
        k,_,ni,no=a[0],a[1],int(a[2]),int(a[3]); i=a[4:4+ni]; o=a[4+ni:4+ni+no]; q={int(s.split('=')[0]):s.split('=')[1] for s in a[4+ni+no:]}
        if k=='Input': y=x
        elif k=='Split': y=T[i[0]]
        elif k=='Concat': y=O.concat([T[j] for j in i],1)
        elif k=='BinaryOp': y=O.add(T[i[0]],T[i[1]])
        elif k=='Interp': y=O.interpolate(T[i[0]],C([2.,2.]),'nearest','scales',[0,0],[0,0],'asymmetric','floor',False,-.75,I([2,3]))
        elif k=='Eltwise': c=[float(v) for v in q[-23301].split(',')[1:]]; y=O.add(O.multiply(T[i[0]],C(c[0])),O.multiply(T[i[1]],C(c[1])))
        elif k=='Convolution':
            n=int(q[6]); no_=int(q[0]); assert int(b[at:at+4].view('<u4')[0])==0x01306B47,'half precision expected'; at+=4; w=b[at:at+2*n].view('<f2').astype('f4').reshape(no_,-1,3,3); at+=(2*n+3)//4*4; v=b[at:at+4*no_].copy().view('<f4'); at+=4*no_
            y=O.add(O.convolution(T[i[0]],C(w),[1,1],[1,1],[1,1],[1,1]),C(v.reshape(1,-1,1,1)))
            if q.get(9)=='2': y=O.prelu(y,C([.2]))
        for j in o: T[j]=y
    assert at==len(b); return ov.Model([T['output']],[x],'x4')
def hassas():
    """half precision only where the processor really has it (elsewhere it is imitated and slow)"""
    try: f=open('/proc/cpuinfo').read()
    except OSError: return 'f32'
    return 'bf16' if 'amx_bf16' in f or 'avx512_bf16' in f else 'f32'
def model(shape,prec=None,th=4):
    prec=prec or hassas()
    k=(shape,prec,th)
    if k not in _c:
        _c.clear(); c=ov.Core()
        if not os.path.exists(XML): ov.save_model(build(),XML,compress_to_fp16=True)
        m=c.read_model(XML); m.reshape(shape); _c[k]=c.compile_model(m,'CPU',{'INFERENCE_PRECISION_HINT':prec,'INFERENCE_NUM_THREADS':th,'PERFORMANCE_HINT':'LATENCY'}).create_infer_request()
    return _c[k]
def up4(rgb,prec=None,th=4,tile=256,pad=16):
    """rgb float 0..1 HxWx3 -> 4x, in overlapping tiles"""
    h,w=rgb.shape[:2]; o=np.zeros((h*4,w*4,3),'f4'); n=tile+2*pad; a=cv2.copyMakeBorder(rgb.astype('f4'),pad,pad+tile,pad,pad+tile,cv2.BORDER_REFLECT_101); r=model((1,3,n,n),prec,th)
    for y in range(0,h,tile):
        for x in range(0,w,tile): r.infer([a[y:y+n,x:x+n].transpose(2,0,1)[None]]); q=r.get_output_tensor(0).data[0].transpose(1,2,0)[pad*4:-pad*4,pad*4:-pad*4]; d=o[y*4:y*4+tile*4,x*4:x*4+tile*4]; d[:]=q[:d.shape[0],:d.shape[1]]
    return np.clip(o,0,1)
def up(rgb,W=1080,H=1920,mix=1.,prec=None,th=4):
    a=up4(rgb,prec,th); a=cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA)
    if mix<1: a=a*mix+cv2.resize(rgb.astype('f4'),(W,H),interpolation=cv2.INTER_CUBIC)*(1-mix)
    return a
