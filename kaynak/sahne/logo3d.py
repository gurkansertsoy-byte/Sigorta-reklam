import sys; sys.path.insert(0,'/opt/ad/scenes')
from lib import *
import json
J=json.load(open('/opt/ad/plates/logo.json'))
def poly_curve(name,polys,depth,bevel,mat,res=3):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=depth/2; cu.bevel_depth=bevel; cu.bevel_resolution=res
    for p in polys:
        sp=cu.splines.new('POLY'); sp.points.add(len(p)-1); sp.use_cyclic_u=True
        for i,q in enumerate(p): sp.points[i].co=(q[0],q[1],0,1)
    o=bpy.data.objects.new(name,cu); bpy.context.scene.collection.objects.link(o); o.data.materials.append(mat); return o
def polys_of(k):
    v=J[k]; out=[]
    def rec(a):
        if len(a) and isinstance(a[0][0],(int,float)): out.append(a)
        else: [rec(b) for b in a]
    rec(v); return out
def disc_mesh(r,depth,mat,edge=.03,seg=192):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=depth,vertices=seg); o=bpy.context.object; o.data.materials.append(mat); m=o.modifiers.new('b','BEVEL'); m.width=edge; m.segments=6; m.limit_method='ANGLE'; bpy.ops.object.shade_smooth_by_angle(angle=.7); return o
def build_logo(red_rough=.16,layout='h',text_mat=None):
    """logo lies in local XY plane, facing +Z, disc radius 1 at origin; returns parent empty"""
    root=bpy.data.objects.new('LOGO',None); bpy.context.scene.collection.objects.link(root)
    redm,_=principled('enamel',(.60,.006,.010),red_rough,**{'Coat Weight':1.,'Coat Roughness':.03}); chrome,_=principled('chrome',(.80,.80,.82),.14,1.0); wht,_=principled('white',(.90,.90,.90),.28,**{'Coat Weight':.7,'Coat Roughness':.05})
    d=disc_mesh(1.0,.16,redm,.035); d.location=(0,0,0); 
    rim=disc_mesh(1.035,.12,chrome,.03); rim.location=(0,0,-.03)
    w=poly_curve('w',polys_of('white'),.05,.008,wht); w.location=(0,0,.095)
    t=poly_curve('t',polys_of('text'),.12,.010,text_mat or wht); t.location=(0,0,.02)
    for o in(d,rim,w,t): o.parent=root
    xs=[q[0] for p in polys_of('text') for q in p]; ys=[q[1] for p in polys_of('text') for q in p]; root['tx']=(min(xs),max(xs)); root['ty']=(min(ys),max(ys)); return root,(d,rim,w,t)
