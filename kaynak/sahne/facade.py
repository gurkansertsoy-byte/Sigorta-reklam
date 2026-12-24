import sys; sys.path.insert(0,'/opt/ad/scenes')
from lib import *
# facade.py W H SPP out_prefix : night facade with a burnt-out window. pass a = light of the fire, pass b = cool night light. alpha = 0 where the flames show through
import random
W,H,SPP=map(int,sys.argv[1:4]); out=sys.argv[4]; s=reset(); setup(s,W,H,SPP,thr=.03,bounces=6,film_transparent=True)
r=s.render.image_settings; r.file_format='OPEN_EXR'; r.color_mode='RGBA'; r.color_depth='16'; r.exr_codec='ZIP'
def box(sz,loc,mat,bev=.004,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc,rotation=rot); o=bpy.context.object; o.scale=sz; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(mat); m=o.modifiers.new('b','BEVEL'); m.width=bev; m.segments=3; bpy.ops.object.shade_smooth_by_angle(angle=.6); return o
X0,X1,Z0,Z1=-.95,1.55,.28,1.72
# plaster, darkened by soot above and beside the opening
wm,wb=principled('ren',(.4,.37,.33),.88); nt=wm.node_tree; ge=node(nt,'ShaderNodeNewGeometry'); n1=node(nt,'ShaderNodeTexNoise',in_Scale=2.3,in_Detail=9.,in_Roughness=.62); n2=node(nt,'ShaderNodeTexNoise',in_Scale=75.,in_Detail=5.); n3=node(nt,'ShaderNodeTexVoronoi',in_Scale=46.); 
for n_ in(n1,n2,n3): nt.links.new(ge.outputs['Position'],n_.inputs['Vector'])
def M(op,a,b=None,c=None,clamp=False):
    n=node(nt,'ShaderNodeMath'); n.operation=op; n.use_clamp=clamp
    for i,v in enumerate((a,b,c)):
        if v is None: continue
        if isinstance(v,(int,float)): n.inputs[i].default_value=v
        else: nt.links.new(v,n.inputs[i])
    return n.outputs[0]
sp=node(nt,'ShaderNodeSeparateXYZ'); nt.links.new(ge.outputs['Position'],sp.inputs[0]); px,pz=sp.outputs[0],sp.outputs[2]; nz=n1.outputs[0]
dx=M('MAXIMUM',M('SUBTRACT',M('ABSOLUTE',M('SUBTRACT',px,(X0+X1)/2)),(X1-X0)/2-.12),0.); up=M('MAXIMUM',M('SUBTRACT',pz,Z1-.12),0.)
dist=M('ADD',M('MULTIPLY',dx,2.6),M('MULTIPLY',M('SUBTRACT',nz,.5),1.5)); soot=M('MULTIPLY',M('SUBTRACT',1.0,dist,clamp=True),M('MINIMUM',M('MULTIPLY',up,4.5),1.),clamp=True); near=M('MULTIPLY',M('SUBTRACT',1.,M('ADD',M('MULTIPLY',dx,5.),M('MULTIPLY',M('SUBTRACT',nz,.5),1.2)),clamp=True),.45); so=M('MAXIMUM',soot,near)
cr=node(nt,'ShaderNodeValToRGB'); cr.color_ramp.elements[0].color=(.27,.245,.215,1); cr.color_ramp.elements[1].color=(.47,.44,.39,1); cr.color_ramp.elements[0].position=.3; cr.color_ramp.elements[1].position=.7; nt.links.new(nz,cr.inputs[0])
mx=node(nt,'ShaderNodeMix'); mx.data_type='RGBA'; nt.links.new(M('MULTIPLY',so,.93),mx.inputs['Factor']); nt.links.new(cr.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(.012,.010,.009,1); nt.links.new(mx.outputs[2],wb.inputs['Base Color'])
hh=M('ADD',M('MULTIPLY',n2.outputs[0],.6),M('ADD',M('MULTIPLY',n3.outputs[0],.35),M('MULTIPLY',nz,1.3))); bp=node(nt,'ShaderNodeBump'); bp.inputs['Strength'].default_value=.8; bp.inputs['Distance'].default_value=.006; nt.links.new(hh,bp.inputs['Height']); nt.links.new(bp.outputs[0],wb.inputs['Normal'])
tim,tb=principled('timber',(.030,.020,.013),.55); st,sb=principled('stone',(.36,.33,.29),.8); rail,_=principled('iron',(.012,.012,.013),.42,)
for sz,loc in(((5.,.34,5),(X0-2.5,.17,1)),((5.,.34,5),(X1+2.5,.17,1)),((X1-X0,.34,2.4),((X0+X1)/2,.17,Z1+1.2)),((X1-X0,.34,2.4),((X0+X1)/2,.17,Z0-1.2))): box(sz,loc,wm,.001)
box((X1-X0+.26,.46,.075),((X0+X1)/2,.13,Z0-.02),st,.01)
for xx in(X0-.07,X1+.07): box((.15,.06,Z1-Z0+.18),(xx,-.02,(Z0+Z1)/2+.06),st,.01)
box((X1-X0+.36,.08,.17),((X0+X1)/2,-.03,Z1+.09),st,.01); box((X1-X0+.46,.14,.05),((X0+X1)/2,-.05,Z1+.20),st,.01)
# timber frame: three lights, a cracked transom bar, one casement hanging open
yf=.12; w3=(X1-X0)/3
for xx,wd in((X0+.04,.08),(X1-.04,.08),(X0+w3,.085),(X0+2*w3,.085)): box((wd,.09,Z1-Z0),(xx,yf,(Z0+Z1)/2),tim)
for zz,wd in((Z0+.045,.09),(Z1-.045,.09)): box((X1-X0,.085,wd),((X0+X1)/2,yf-.002,zz),tim)
box((w3,.07,.055),(X0+w3*.5,yf,Z1-.45),tim); box((w3,.07,.055),(X0+w3*1.5,yf,Z1-.45),tim); box((w3*.62,.07,.055),(X0+w3*2.33,yf,Z1-.47),tim,rot=(0,.16,0))
# broken glass left in the frame
gl=bpy.data.materials.new('glass'); gl.use_nodes=True; g=gl.node_tree; g.nodes.clear(); o_=node(g,'ShaderNodeOutputMaterial'); gg=node(g,'ShaderNodeBsdfGlass'); gg.inputs['IOR'].default_value=1.45; gg.inputs['Color'].default_value=(.75,.82,.8,1); g.links.new(gg.outputs[0],o_.inputs[0])
random.seed(3)
# holdout: the opening itself becomes transparent
ho=bpy.data.materials.new('hold'); ho.use_nodes=True; g=ho.node_tree; g.nodes.clear(); o_=node(g,'ShaderNodeOutputMaterial'); hh_=node(g,'ShaderNodeHoldout'); g.links.new(hh_.outputs[0],o_.inputs[0])
bpy.ops.mesh.primitive_plane_add(size=1,location=((X0+X1)/2,.345,(Z0+Z1)/2),rotation=(math.pi/2,0,0)); pl=bpy.context.object; pl.scale=(X1-X0,Z1-Z0,1); pl.data.materials.append(ho); pl.visible_diffuse=False; pl.visible_glossy=False; pl.visible_shadow=False; pl.visible_transmission=False
FL=[]
for xx,e in((X0+.45,26),((X0+X1)/2,40),(X1-.5,34)):
    o=area((xx,.62,.78),(xx,-2.,.9),.62,e,color=(1.,.40,.10),name='fire'); FL.append(o)
    o2=area((xx,-.30,Z1+.02),(xx,.5,Z1+.5),.5,e*.05,color=(1.,.42,.12),name='lick'); FL.append(o2)
N=[area((-3.2,-3.6,3.6),(0,0,1),2.6,48,color=(.40,.56,1.),name='sky'),area((3.5,-4,1.2),(0,0,1),2.,8,color=(.55,.66,1.),name='fill')]
s.world=bpy.data.worlds.new('w'); s.world.use_nodes=True; s.world.node_tree.nodes['Background'].inputs[0].default_value=(0,0,0,1)
cam=camera((-1.05,-3.35,.74),(-.17,0,1.05),74,5.6); cam.data.dof.focus_distance=3.5
for k in 'ab':
    for o in FL: o.hide_render=(k!='a')
    for o in N: o.hide_render=(k!='b')
    s.render.filepath=f'{out}_{k}.exr'; t=time.time(); bpy.ops.render.render(write_still=True); print('RENDERED',k,'%.1fs'%(time.time()-t),flush=True)
