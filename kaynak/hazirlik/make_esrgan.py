import json,numpy as np,onnx
from onnx import helper as H, numpy_helper as N, TensorProto as T
base='/opt/ad/npm/up/package/models/realesrgan/general_fast-64/'
m=json.load(open(base+'model.json')); buf=open(base+'group1-shard1of1.bin','rb').read(); W={}; o=0
for w in m['weightsManifest'][0]['weights']:
    n=int(np.prod(w['shape'])) if w['shape'] else 1; q=w.get('quantization')
    dt=np.dtype('<f2') if q else np.dtype({'float32':'<f4','int32':'<i4'}[w['dtype']]); a=np.frombuffer(buf,dt,n,o).reshape(w['shape']); o+=n*dt.itemsize; W[w['name']]=a.astype('f4') if q or w['dtype']=='float32' else a
print(o,len(buf))
nodes=[];init=[];x='in';i=0
for n in m['modelTopology']['node']:
    if n['op']!='_FusedConv2D': continue
    inp=n['input']; k=W[inp[1]].transpose(3,2,0,1); b=W[inp[2]]
    init+=[N.from_array(np.ascontiguousarray(k),f'k{i}'),N.from_array(b,f'b{i}')]
    nodes.append(H.make_node('Conv',[x,f'k{i}',f'b{i}'],[f'c{i}'],kernel_shape=[3,3],pads=[1,1,1,1])); x=f'c{i}'
    if len(inp)>3: init.append(N.from_array(W[inp[3]].reshape(-1,1,1),f'a{i}')); nodes.append(H.make_node('PRelu',[x,f'a{i}'],[f'p{i}'])); x=f'p{i}'
    i+=1
print('convs',i)
nodes.append(H.make_node('DepthToSpace',[x],['d'],blocksize=4,mode='DCR'))
init.append(N.from_array(np.array([1,1,4,4],'f4'),'sc')); nodes.append(H.make_node('Resize',['in','','sc'],['r'],mode='nearest',coordinate_transformation_mode='asymmetric',nearest_mode='floor'))
nodes.append(H.make_node('Add',['d','r'],['out']))
g=H.make_graph(nodes,'g',[H.make_tensor_value_info('in',T.FLOAT,[1,3,None,None])],[H.make_tensor_value_info('out',T.FLOAT,[1,3,None,None])],init)
mm=H.make_model(g,opset_imports=[H.make_opsetid('',13)]); mm.ir_version=8; onnx.checker.check_model(mm); onnx.save(mm,'/opt/ad/esrgan_x4.onnx')
