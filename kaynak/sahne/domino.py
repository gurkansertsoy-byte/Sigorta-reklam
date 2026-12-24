import sys; sys.path.insert(0,'/opt/ad/scenes')
from lib import *
import pickle
W,H,SPP=map(int,sys.argv[1:4]); outdir=sys.argv[4]; frames=sys.argv[5]; view=sys.argv[6] if len(sys.argv)>6 else 'front'; prev=len(sys.argv)>7; os.makedirs(outdir,exist_ok=True)
s=reset(); setup(s,W,H,SPP,thr=.05,exposure=0,bounces=5)
if not prev: s.render.image_settings.file_format='OPEN_EXR'; s.render.image_settings.color_mode='RGB'; s.render.image_settings.color_depth='16'; s.render.image_settings.exr_codec='ZIP'
w_,t_,h_=.50,.085,1.0; N=15; gap=.40; END=N*gap
# chain runs along -Y toward camera, gentle S curve
def path(i):
    y=END-i*gap; x=.55*math.sin((y)/END*2.6)*(y/END)**1.0; return Vector((x,y,0))
def heading(i): a=path(i-.5); b=path(i+.5); d=(b-a).normalized(); return math.atan2(d.x,-d.y)
blk,b=principled('blk',(.013,.013,.015),.24,**{'Coat Weight':.6,'Coat Roughness':.08})
def label_mat(tex,base,txt,rough=.24):
    m,b=principled('lab',base,rough,**{'Coat Weight':.6,'Coat Roughness':.08}); nt=m.node_tree; uv=node(nt,'ShaderNodeUVMap'); t=node(nt,'ShaderNodeTexImage'); t.image=bpy.data.images.load(tex); t.image.colorspace_settings.name='Non-Color'; t.extension='CLIP'; nt.links.new(uv.outputs[0],t.inputs[0]); mx=node(nt,'ShaderNodeMix'); mx.data_type='RGBA'; nt.links.new(t.outputs['Color'],mx.inputs[0]); mx.inputs[6].default_value=(*base,1); mx.inputs[7].default_value=(*txt,1); nt.links.new(mx.outputs[2],b.inputs['Base Color']); return m
def block(name,size,loc,rz,mat,label=None):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(loc.x,loc.y,size[2]/2)); o=bpy.context.object; o.name=name; o.scale=size; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.rotation_euler=(0,0,rz)
    me=o.data; uv=me.uv_layers.active.data; me.materials.append(mat)
    if label:
        me.materials.append(label)
        for p in me.polygons:
            if p.normal.y<-.9:
                p.material_index=1
                for li in p.loop_indices:
                    v=me.vertices[me.loops[li].vertex_index].co; uv[li].uv=(v.x/size[0]+.5,v.z/size[2]+.5)
    mo=o.modifiers.new('b','BEVEL'); mo.width=.008; mo.segments=3; bpy.ops.object.shade_smooth_by_angle(angle=.5); return o
labs=[label_mat(f'/opt/ad/tex/dom_{i}.png',(.013,.013,.015),(.86,.86,.84)) for i in range(7)]
D=[]; order={14:0,13:1,12:2,11:3,10:4,9:5,8:6}
for i in range(N): D.append(block(f'd{i:02d}',(w_,t_,h_),path(i),heading(i),blk,labs[order[i]] if i in order else None))
redm=label_mat('/opt/ad/tex/dom_logo.png',(.50,.004,.008),(.92,.92,.92),.22); rp,_=principled('redp',(.50,.004,.008),.22,**{'Coat Weight':1.})
RB=block('red',(.62,.20,1.16),Vector((path(N-1).x*1.0,-.02-.12,0)),0,rp,redm)
fm,fb=principled('floor',(.030,.030,.032),.14); g=plane(60,(0,0,0),fm); 
cache='/opt/ad/out/domino_sim.pkl'
if frames=='sim':
    bpy.ops.rigidbody.world_add(); rw=s.rigidbody_world; rw.substeps_per_frame=30; rw.solver_iterations=40; rw.time_scale=1.0
    col=bpy.data.collections.new('rb'); s.collection.children.link(col); rw.collection=col
    for o in D+[RB,g]:
        col.objects.link(o); o.rigid_body.type='ACTIVE' if o in D else 'PASSIVE'; o.rigid_body.collision_shape='BOX'; o.rigid_body.friction=.32; o.rigid_body.restitution=.02; o.rigid_body.use_margin=True; o.rigid_body.collision_margin=.001; 
        if o in D: o.rigid_body.mass=1
    D[0].rotation_mode='XYZ'; D[0].rotation_euler=(math.radians(-0),0,heading(0)); 
    # tip the first block
    D[0].rigid_body.kinematic=True; D[0].keyframe_insert('rigid_body.kinematic',frame=1); q=D[0]
    for f,a in((1,0),(5,-.05),(9,-.20)): q.rotation_euler=(a*-1,0,heading(0)); q.location=(path(0).x,path(0).y-math.sin(abs(a))*h_/2+0,math.cos(a)*h_/2+math.sin(abs(a))*t_/2); q.keyframe_insert('rotation_euler',frame=f); q.keyframe_insert('location',frame=f)
    q.keyframe_insert('rigid_body.kinematic',frame=9); q.rigid_body.kinematic=False; q.keyframe_insert('rigid_body.kinematic',frame=10)
    s.frame_start=1; s.frame_end=130; rw.point_cache.frame_end=130; R={}
    for f in range(1,131):
        s.frame_set(f); dg=bpy.context.evaluated_depsgraph_get(); R[f]=[[list(r) for r in o.evaluated_get(dg).matrix_world] for o in D]
    pickle.dump(R,open(cache,'wb')); 
    tilt=lambda f:[round(math.degrees(math.acos(max(-1,min(1,R[f][i][2][2]))))) for i in range(N)]
    for f in (1,10,20,30,40,50,60,70,80,100,130): print('SIM',f,tilt(f))
    sys.exit()
R=pickle.load(open(cache,'rb')); world_color(s,(.004,.004,.005),1)
area((-2.6,1.2,3.4),(0,1.6,.3),2.2,520,size_y=5,color=(.92,.96,1)); area((3.2,3.5,1.7),(0,2.2,.5),.7,240,size_y=4,color=(1,.93,.86)); area((1.4,-3.4,2.0),(0,-.1,.6),1.2,95); area((0,9.5,1.4),(0,4,.8),3.4,420,color=(1,.06,.05),size_y=1.4)
cam=camera((1.02,-4.55,1.95),(.06,.95,.44),52,2.4); SM=lambda u:u*u*(3-2*u)
if view=='top':
    area((.2,-2.6,3.6),(0,2.0,.5),1.8,170,size_y=1.0)
    for o in bpy.data.objects:
        if o.type=='LIGHT' and o.location.y>9: o.data.energy*=.35
def camf(f):
    if view=='front': u=max(0,min(1.1,(f-34)/60)); cam.location=(1.02-.42*SM(min(1,u)),-4.75+.45*u,1.95-.25*u); look(cam,(.06,.95,.44)); cam.data.dof.focus_distance=(Vector(cam.location)-Vector((0,-.2,.6))).length
    else: u=max(0,min(1.1,(f-4)/48)); y=1.9-1.5*SM(min(1,u)); cam.location=(-.95+.35*u,y-3.0,3.05-.35*u); look(cam,(.10,y+.35,.42)); cam.data.lens=42; cam.data.dof.aperture_fstop=3.5; cam.data.dof.focus_distance=(Vector(cam.location)-Vector((.1,y+.1,.85))).length
s.render.use_motion_blur=True; s.render.motion_blur_shutter=.5
for o in D: o.rotation_mode='QUATERNION'
FR=[]
for part in frames.split(','):
    a,_,b=part.partition('-'); b,_,st=b.partition(':'); FR+=list(range(int(a),int(b or a)+1,int(st or 1)))
for f in FR:
    for i,o in enumerate(D):
        o.animation_data_clear()
        for k in(-1,0,1):
            M=Matrix(R[min(130,max(1,f+k))][i]); o.location=M.to_translation(); q=M.to_quaternion()
            if k>-1 and q.dot(pq)<0: q=-q
            pq=q; o.rotation_quaternion=q; o.keyframe_insert('location',frame=f+k); o.keyframe_insert('rotation_quaternion',frame=f+k)
    camf(f); s.frame_set(f); p=f'{outdir}/dom{view}_a_{f:04d}.{"png" if prev else "exr"}'
    if prev or not os.path.exists(p): render(p)
