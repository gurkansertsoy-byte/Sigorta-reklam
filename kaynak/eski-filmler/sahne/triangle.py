import sys; sys.path.insert(0,'/opt/ad/scenes')
from car_common import *
import bmesh
W,H,SPP=map(int,sys.argv[1:4]); outdir=sys.argv[4]; rngs=sys.argv[5]; prev=len(sys.argv)>6; os.makedirs(outdir,exist_ok=True)
s,root,mn,mx,hc=load_car((.012,.013,.016),(.008,.008,.009),head=0,tail=1.0)
setup(s,W,H,SPP,thr=.05,exposure=0)
if not prev: s.render.image_settings.file_format='OPEN_EXR'; s.render.image_settings.color_mode='RGB'; s.render.image_settings.color_depth='16'; s.render.image_settings.exr_codec='ZIP'
for im in bpy.data.images:
    if im.name in('Tireside_C.png','Tireside_N.png'): im.filepath='/opt/ad/tex/'+im.name; im.reload()
z0=0.0
for m in bpy.data.materials:
    if m.name.startswith('Signallight'):
        b=[n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0]
        for k in ('Emission Color','Emission Strength'):
            for l in list(b.inputs[k].links): m.node_tree.links.remove(l)
        b.inputs['Emission Color'].default_value=(1,.32,.02,1); b.inputs['Emission Strength'].default_value=60
# car rear faces +Y ; place triangle behind the car
def tri_mesh(name,R,r,depth,loc,mat,bevel=.0015):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=depth/2; cu.bevel_depth=bevel; cu.bevel_resolution=3
    def ring(rad,cr,rev=False):
        pts=[]
        for k in range(3):
            a=math.radians(90+120*k); c=Vector((math.cos(a),math.sin(a)))*(rad-2*cr)
            for j in range(13):
                b=a-math.radians(60)+math.radians(120)*j/12; pts.append(c+Vector((math.cos(b),math.sin(b)))*cr)
        if rev: pts=pts[::-1]
        sp=cu.splines.new('POLY'); sp.points.add(len(pts)-1); sp.use_cyclic_u=True
        for i,p in enumerate(pts): sp.points[i].co=(p.x,p.y,0,1)
    ring(R,.022); 
    if r: ring(r,.012,True)
    o=bpy.data.objects.new(name,cu); s.collection.objects.link(o); o.data.materials.append(mat); o.location=loc; o.rotation_euler=(math.radians(84),0,0); return o
def retro(name,col,em):
    m,b=principled(name,col,.18); nt=m.node_tree; b.inputs['Coat Weight'].default_value=1
    tc=node(nt,'ShaderNodeTexCoord'); v=node(nt,'ShaderNodeTexVoronoi',in_Scale=420.,in_Randomness=.0); nt.links.new(tc.outputs['Object'],v.inputs['Vector'])
    bp=node(nt,'ShaderNodeBump'); bp.inputs['Strength'].default_value=.6; bp.inputs['Distance'].default_value=.001; nt.links.new(v.outputs['Distance'],bp.inputs['Height']); nt.links.new(bp.outputs[0],b.inputs['Normal'])
    b.inputs['Emission Color'].default_value=(*col,1); b.inputs['Emission Strength'].default_value=em; return m
P=Vector((-.55,6.2,0)); T=Vector((P.x,P.y,.235))
red=retro('retro',(.85,.012,.006),.9); inner=retro('fluo',(1,.10,.02),.55); blk,_=principled('blk',(.02,.02,.02),.35); wht=retro('white',(.8,.8,.8),.15)
a=tri_mesh('outer',.300,.205,.012,T,red); c=tri_mesh('inner',.200,.128,.008,T+Vector((0,.0,0)),inner); e=tri_mesh('frame',.312,.292,.018,T+Vector((0,-.004,0)),blk)
bpy.ops.mesh.primitive_cube_add(size=1,location=(P.x,P.y,.045)); f=bpy.context.object; f.scale=(.46,.035,.014); f.data.materials.append(blk)
for sx in(-1,1):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(P.x+sx*.17,P.y,.03),rotation=(0,0,math.radians(20*sx))); f=bpy.context.object; f.scale=(.02,.34,.012); f.data.materials.append(blk)
    bpy.ops.mesh.primitive_cylinder_add(radius=.006,depth=.09,location=(P.x+sx*.12,P.y,.075)); bpy.context.object.data.materials.append(blk)
plane(160,(0,0,z0),wet_asphalt(puddle=.49)); world_hdri(s,'hansaplatz',strength=.28,rot=150,cam_strength=.45)
N=66
L=[area(P+Vector((-.9,1.6,1.9)),T,.8,30,color=(.8,.88,1)),area(P+Vector((1.8,2.2,1.1)),T,.5,18)]
HZ=[area(Vector((sx*.78,2.12,.66)),Vector((sx*.85,4.4,-.05)),.22,16,color=(1,.30,.02),size_y=.10) for sx in(-1,1)]
cam=camera(P+Vector((.62,2.55,.34)),P+Vector((.02,0,.40)),66,2.2); SM=lambda u:u*u*(3-2*u)
def camf(f):
    u=f/(N-1); cam.location=P+Vector((.66-.30*SM(u),2.75-.28*u,.30+.02*u)); look(cam,P+Vector((.10,0,.42))); cam.data.dof.focus_distance=(Vector(cam.location)-T).length
def emis(name,v):
    for m in bpy.data.materials:
        if m.name.startswith(name): [setattr(n.inputs['Emission Strength'],'default_value',v) for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED']
def world(v,c):
    nt=s.world.node_tree; nt.nodes[s.world['bg']].inputs['Strength'].default_value=v; nt.nodes[s.world['bg2']].inputs['Strength'].default_value=c
def A_(): world(.30,.48); emis('Signallight',0); emis('Brakelight',1.2); emis('retro',.38); emis('fluo',.22); emis('white',.10); [setattr(l,'hide_render',False) for l in L]; [setattr(l,'hide_render',True) for l in HZ]
def B_(): world(0,0); emis('Signallight',60); emis('Brakelight',0); emis('retro',0); emis('fluo',0); emis('white',0); [setattr(l,'hide_render',True) for l in L]; [setattr(l,'hide_render',False) for l in HZ]
a,_,b=rngs.partition('-'); b,_,st=b.partition(':'); st=int(st or 1); fr=list(range(int(a),(N+st-1 if b=='999' else int(b or a)+1),st))
for f in fr:
    camf(f)
    for k,fn in(('a',A_),('b',B_)):
        p=f'{outdir}/tri_{k}_{f:04d}.{"png" if prev else "exr"}'
        if not prev and os.path.exists(p): continue
        fn(); render(p)
