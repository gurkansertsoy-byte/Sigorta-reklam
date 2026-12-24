import sys; sys.path.insert(0,'/opt/ad/scenes')
from car_common import *
import numpy as np
s,root,mn,mx,c=load_car(drops=False); bpy.context.view_layer.update()
for o in bpy.data.objects:
    if not o.name.startswith('Wheel'): continue
    print('OBJ',o.name,o.type,'parent',o.parent.name if o.parent else None,'children',[q.name for q in o.children],'loc',[round(v,3) for v in o.matrix_world.translation],'euler',[round(math.degrees(v),1) for v in o.matrix_world.to_euler()])
    if o.type=='MESH':
        V=np.array([v.co[:] for v in o.data.vertices]); P=[p for p in o.data.polygons]
        for i,ms in enumerate(o.material_slots):
            idx=sorted({v for p in P if p.material_index==i for v in p.vertices})
            if len(idx)<10: continue
            X=V[idx]; w,vec=np.linalg.eigh(np.cov(X.T)); ax=vec[:,0]; Wx=(np.array(o.matrix_world.to_3x3())@ax); Wx/=np.linalg.norm(Wx)
            print('  slot',i,ms.material.name,len(idx),'centre',X.mean(0).round(3),'ext',np.ptp(X,0).round(3),'thin axis world',Wx.round(3),'var',w.round(4))
