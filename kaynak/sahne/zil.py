import sys; sys.path.insert(0,'/opt/ad/scenes')
from logo3d import *
# apartment bell panel, one row per company (names: tex/sirketler.json). zil.py pass scale spp out [z0 z1]   pass: a (daylight) | b (lit labels only) | c (moving sheen)
ps,SC,SPP,out=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
import json; P=.36; N=len(json.load(open('/opt/ad/tex/sirketler.json'))); LW,LH=1.50,.27; LX=-.95; BX=.80; TOP=2.55; BOT=.42; PW=2.10; PH=TOP+N*P+BOT   # panel height, z=0 is the panel top
VW=2.90; VT,VB=.65,.65
s=reset(); w=int(VW*SC); h=int((PH+VT+VB)*SC); setup(s,w,h,SPP,thr=.02,bounces=5,exposure=0)
s.render.image_settings.file_format='OPEN_EXR'; s.render.image_settings.color_mode='RGB'; s.render.image_settings.color_depth='16'; s.render.image_settings.exr_codec='ZIP'
L=lambda nt,a,b: nt.links.new(a,b)
# --- materials
def steel(name,base=(.60,.595,.585),rough=.30):
    m,b=principled(name,base,rough,1.0); nt=m.node_tree; tc=node(nt,'ShaderNodeTexCoord'); mp=node(nt,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.2,260.,260.); L(nt,tc.outputs['Object'],mp.inputs['Vector'])
    n=node(nt,'ShaderNodeTexNoise',in_Scale=3.0,in_Detail=6.,in_Roughness=.62); L(nt,mp.outputs[0],n.inputs['Vector']); r=node(nt,'ShaderNodeMapRange'); L(nt,n.outputs['Fac'],r.inputs['Value']); r.inputs['To Min'].default_value=rough-.09; r.inputs['To Max'].default_value=rough+.12; L(nt,r.outputs[0],b.inputs['Roughness'])
    c=node(nt,'ShaderNodeMapRange'); L(nt,n.outputs['Fac'],c.inputs['Value']); c.inputs['To Min'].default_value=.86; c.inputs['To Max'].default_value=1.10; mx=node(nt,'ShaderNodeVectorMath'); mx.operation='SCALE'; mx.inputs[0].default_value=base; L(nt,c.outputs[0],mx.inputs['Scale']); L(nt,mx.outputs[0],b.inputs['Base Color'])
    bp=node(nt,'ShaderNodeBump'); bp.inputs['Strength'].default_value=.16; bp.inputs['Distance'].default_value=.002; L(nt,n.outputs['Fac'],bp.inputs['Height']); L(nt,bp.outputs[0],b.inputs['Normal'])
    b.inputs['Anisotropic'].default_value=.55; return m
st=steel('steel'); st2=steel('steel2',(.50,.497,.49),.22)
blk,_=principled('blk',(.012,.012,.014),.12,**{'Coat Weight':1.,'Coat Roughness':.04}); hole,_=principled('hole',(.004,.004,.004),.9)
# wall: honed travertine slabs with joints
wl,wb=principled('wall',(.50,.45,.38),.55); nt=wl.node_tree; tc=node(nt,'ShaderNodeTexCoord'); mp=node(nt,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.55,1,3.2); L(nt,tc.outputs['Object'],mp.inputs['Vector'])
n1=node(nt,'ShaderNodeTexNoise',in_Scale=1.5,in_Detail=9.,in_Roughness=.62); L(nt,mp.outputs[0],n1.inputs['Vector']); n2=node(nt,'ShaderNodeTexNoise',in_Scale=26.,in_Detail=5.,in_Roughness=.7); L(nt,mp.outputs[0],n2.inputs['Vector'])
cr=node(nt,'ShaderNodeValToRGB'); e=cr.color_ramp.elements; e[0].position=.30; e[0].color=(.34,.29,.23,1); e[1].position=.68; e[1].color=(.60,.55,.47,1); L(nt,n1.outputs['Fac'],cr.inputs[0])
pit=node(nt,'ShaderNodeMapRange'); pit.interpolation_type='SMOOTHSTEP'; L(nt,n2.outputs['Fac'],pit.inputs['Value']); pit.inputs['From Min'].default_value=.30; pit.inputs['From Max'].default_value=.40
mu=node(nt,'ShaderNodeMix'); mu.data_type='RGBA'; L(nt,pit.outputs[0],mu.inputs[0]); mu.inputs[6].default_value=(.20,.165,.125,1); L(nt,cr.outputs[0],mu.inputs[7]); L(nt,mu.outputs[2],wb.inputs['Base Color'])
bp=node(nt,'ShaderNodeBump'); bp.inputs['Strength'].default_value=.5; bp.inputs['Distance'].default_value=.02; L(nt,pit.outputs[0],bp.inputs['Height']); L(nt,bp.outputs[0],wb.inputs['Normal'])
# --- geometry (X right, Z up, camera looks along +Y)
def rbox(sz,loc,mat,bev=.02,seg=4):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.scale=sz; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(mat); m=o.modifiers.new('b','BEVEL'); m.width=bev; m.segments=seg; bpy.ops.object.shade_smooth_by_angle(angle=.6); return o
SL=3.4
for i in range(-1,6): rbox((8.,.3,SL-.022),(0,.19,1.1-i*SL-SL/2),wl,.012)
bpy.ops.mesh.primitive_plane_add(size=60,location=(0,.10,0),rotation=(math.radians(90),0,0)); bpy.context.object.data.materials.append(hole)
rbox((PW+.10,.10,PH+.10),(0,.0,-PH/2),st2,.035)          # frame
rbox((PW,.10,PH),(0,-.035,-PH/2),st,.022)                # face plate, front at y=-.085
F=-.085
def cyl(r,d,loc,mat,bev=0,seg=64):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=d,vertices=seg,location=loc,rotation=(math.radians(90),0,0)); o=bpy.context.object; o.data.materials.append(mat)
    if bev: m=o.modifiers.new('b','BEVEL'); m.width=bev; m.segments=4; m.limit_method='ANGLE'
    bpy.ops.object.shade_smooth_by_angle(angle=.6); return o
for x in(-PW/2+.09,PW/2-.09):
    for z in(-.09,-PH+.09): cyl(.038,.02,(x,F-.006,z),st2,.008); cyl(.014,.004,(x,F-.0165,z),hole)
# camera eye + speaker
cyl(.215,.03,(-.62,F-.01,-.43),st2,.012); cyl(.185,.03,(-.62,F-.016,-.43),blk,.01); cyl(.075,.02,(-.62,F-.030,-.43),blk,.01); 
for a in range(6): cyl(.011,.006,(-.62+.135*math.cos(a*math.pi/3),F-.0325,-.43+.135*math.sin(a*math.pi/3)),hole,0,16)
for i in range(15):
    for j in range(7): cyl(.0165,.004,(-.22+i*.075,F-.0005,-.205-j*.075),hole,0,18)
# brand plate (logo in relief)
ink,_=principled('ink',(.018,.017,.018),.35); root,parts=build_logo(.16,text_mat=ink); x0,x1=root['tx']; k=.40; cx=(-1.035+x1)/2; k=min(.40,(PW-.34)/(x1+1.035)); root.scale=(k,)*3; root.rotation_euler=(math.radians(90),0,0); root.location=(-cx*k,F-.012,-1.62); print('logo width',(x1+1.035)*k)
# rows
im=bpy.data.images.load('/opt/ad/tex/zil_isim.png'); im.colorspace_settings.name='Non-Color'
lm=bpy.data.materials.new('label'); lm.use_nodes=True; nt=lm.node_tree; b=nt.nodes['Principled BSDF']; uv=node(nt,'ShaderNodeUVMap'); tx=node(nt,'ShaderNodeTexImage'); tx.image=im; tx.interpolation='Cubic'; tx.extension='EXTEND'; L(nt,uv.outputs[0],tx.inputs[0])
mx=node(nt,'ShaderNodeMix'); mx.data_type='RGBA'; L(nt,tx.outputs['Color'],mx.inputs[0]); mx.inputs[6].default_value=(.012,.012,.014,1); mx.inputs[7].default_value=(.66,.655,.63,1); L(nt,mx.outputs[2],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.38; b.inputs['Coat Weight'].default_value=.6; b.inputs['Coat Roughness'].default_value=.08
if ps=='b':
    g=node(nt,'ShaderNodeMath'); g.operation='POWER'; L(nt,tx.outputs['Color'],g.inputs[0]); g.inputs[1].default_value=2.2; b.inputs['Emission Color'].default_value=(1.,.90,.74,1); ml=node(nt,'ShaderNodeMath'); ml.operation='MULTIPLY'; L(nt,g.outputs[0],ml.inputs[0]); ml.inputs[1].default_value=2.2; L(nt,ml.outputs[0],b.inputs['Emission Strength'])
led,lb=principled('led',(.30,.02,.02),.35); 
if ps=='b': lb.inputs['Emission Color'].default_value=(1.,.018,.02,1); lb.inputs['Emission Strength'].default_value=9.
import bmesh
for i in range(N):
    z=-(TOP+P*(i+.5)); xc=LX+LW/2
    rbox((LW+.035,.03,LH+.035),(xc,F-.006,z),st2,.010,3)
    bm=bmesh.new(); r=.028; X0,X1,Z0,Z1=LX,LX+LW,z-LH/2,z+LH/2; pts=[]
    for (cxx,czz,a0) in((X1-r,Z1-r,0),(X0+r,Z1-r,90),(X0+r,Z0+r,180),(X1-r,Z0+r,270)):
        for q in range(7): a=math.radians(a0+15*q); pts.append((cxx+r*math.cos(a),czz+r*math.sin(a)))
    ul=bm.loops.layers.uv.new('UVMap'); vs=[bm.verts.new((x,F-.0235,zz)) for x,zz in pts]; f=bm.faces.new(vs[::-1]) 
    for l in f.loops: l[ul].uv=((l.vert.co.x-X0)/LW,1-(i+(Z1-l.vert.co.z)/LH)/N)
    bm.normal_update(); me=bpy.data.meshes.new('lab'); bm.to_mesh(me); me.materials.append(lm); o=bpy.data.objects.new('lab',me); s.collection.objects.link(o)
    cyl(.128,.03,(BX,F-.008,z),st2,.010); cyl(.112,.03,(BX,F-.0125,z),led,.004); cyl(.094,.05,(BX,F-.016,z),st,.014)
# --- lights
zc=-PH/2
if ps=='a': world_color(s,(.62,.72,.86),.20); area((-4.6,-4.2,1.8),(0,0,zc+1.0),3.2,560,size_y=7,color=(1.,.95,.88)); area((3.8,-5.0,zc),(0,0,zc),1.2,120,size_y=12,color=(.82,.90,1.))
elif ps=='b': world_color(s,(0,0,0),0)
else: world_color(s,(0,0,0),0); area((0,-3.4,-TOP-3.0),(0,0,-TOP-3.0),2.6,200,size_y=.5,color=(1.,.97,.92))
d=bpy.data.cameras.new('C'); d.type='ORTHO'; d.ortho_scale=PH+VT+VB; d.sensor_fit='VERTICAL'; o=bpy.data.objects.new('C',d); s.collection.objects.link(o); o.location=(0,-20,(VT-PH-VB)/2); o.rotation_euler=(math.radians(90),0,0); s.camera=o
print('size',w,h,'PH',PH)
if len(sys.argv)>6:
    z0,z1=map(float,sys.argv[5:7]); s.render.use_border=True; s.render.use_crop_to_border=True; T=PH+VT+VB; s.render.border_min_x=0; s.render.border_max_x=1; s.render.border_min_y=(z0+PH+VB)/T; s.render.border_max_y=(z1+PH+VB)/T
render(out)
