# SRVGGNetCompact (realesr-general-x4v3, BSD-3) weights -> ONNX, without torch. Restricted unpickler: tensors only.
import zipfile,pickle,sys,io,numpy as np,collections,onnx
from onnx import helper as H,numpy_helper as N,TensorProto as T
src,dst=sys.argv[1:3]; Z=zipfile.ZipFile(src); names=Z.namelist(); pk=[n for n in names if n.endswith('data.pkl')][0]; root=pk[:-len('data.pkl')]
DT={'FloatStorage':'<f4','HalfStorage':'<f2','LongStorage':'<i8'}
class St:
    def __init__(s,n): s.n=n
def rebuild(st,off,size,stride,*a):
    n=int(np.prod(size)) if size else 1; return st[off:off+n].reshape(size)      # contiguous tensors only
class U(pickle.Unpickler):
    def find_class(s,m,n):
        if (m,n)==('collections','OrderedDict'): return collections.OrderedDict
        if (m,n)==('torch._utils','_rebuild_tensor_v2'): return rebuild
        if m=='torch' and n in DT: return St(n)
        raise pickle.UnpicklingError(f'blocked {m}.{n}')
    def persistent_load(s,p): _,t,key,_,_=p; return np.frombuffer(Z.read(root+'data/'+key),DT[t.n])
d=U(io.BytesIO(Z.read(pk))).load(); d=d.get('params_ema',d.get('params',d)); ks=list(d.keys()); print(len(ks),ks[:4],ks[-2:],d[ks[0]].shape)
nodes=[];init=[];x='in';i=0; idx=sorted({int(k.split('.')[1]) for k in ks})
for j in idx:
    w=d[f'body.{j}.weight'].astype('f4')
    if w.ndim==4: init+=[N.from_array(np.ascontiguousarray(w),f'k{j}'),N.from_array(np.ascontiguousarray(d[f'body.{j}.bias'].astype('f4')),f'b{j}')]; nodes.append(H.make_node('Conv',[x,f'k{j}',f'b{j}'],[f'c{j}'],kernel_shape=[3,3],pads=[1,1,1,1])); x=f'c{j}'; i+=1
    else: init.append(N.from_array(np.ascontiguousarray(w).reshape(-1,1,1),f'a{j}')); nodes.append(H.make_node('PRelu',[x,f'a{j}'],[f'p{j}'])); x=f'p{j}'
print('convs',i,'out channels',d[f'body.{idx[-1]}.weight'].shape)
nodes.append(H.make_node('DepthToSpace',[x],['d'],blocksize=4,mode='CRD'))
init.append(N.from_array(np.array([1,1,4,4],'f4'),'sc')); nodes.append(H.make_node('Resize',['in','','sc'],['r'],mode='nearest',coordinate_transformation_mode='asymmetric',nearest_mode='floor')); nodes.append(H.make_node('Add',['d','r'],['out']))
g=H.make_graph(nodes,'g',[H.make_tensor_value_info('in',T.FLOAT,[1,3,None,None])],[H.make_tensor_value_info('out',T.FLOAT,[1,3,None,None])],init); m=H.make_model(g,opset_imports=[H.make_opsetid('',13)]); m.ir_version=8; onnx.checker.check_model(m); onnx.save(m,dst); print('ok',dst)
