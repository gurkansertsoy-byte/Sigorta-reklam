import sys; sys.path.insert(0,'/opt/ad/scenes')
from lib import *
# earthquake in a living room: shelf breaks loose, books fall, lamp swings, wall cracks. quake.py W H SPP outdir f0-f1[:step]
import numpy as np,random,bmesh
W,H,SPP=map(int,sys.argv[1:4]); outdir=sys.argv[4]; rng_=sys.argv[5]; os.makedirs(outdir,exist_ok=True); random.seed(8)
s=reset(); setup(s,W,H,SPP,thr=.05,bounces=6); s.cycles.diffuse_bounces=3
r=s.render.image_settings; r.file_format='OPEN_EXR'; r.color_mode='RGB'; r.color_depth='16'; r.exr_codec='ZIP'
F0,NF=12,84; FE=F0+NF+2; s.frame_start=1; s.frame_end=FE
def box(sz,loc,mat,bev=.003,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc,rotation=rot); o=bpy.context.object; o.scale=sz; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(mat)
    if bev: m=o.modifiers.new('b','BEVEL'); m.width=bev; m.segments=3; bpy.ops.object.shade_smooth_by_angle(angle=.6)
    return o
# --- wall with growing cracks
wm,wb=principled('wall',(.5,.46,.40),.8); nt=wm.node_tree; ge=node(nt,'ShaderNodeNewGeometry'); sp=node(nt,'ShaderNodeSeparateXYZ'); nt.links.new(ge.outputs['Position'],sp.inputs[0])
def M(op,a,b=None,clamp=False):
    n=node(nt,'ShaderNodeMath'); n.operation=op; n.use_clamp=clamp
    for i,v in enumerate((a,b)):
        if v is None: continue
        if isinstance(v,(int,float)): n.inputs[i].default_value=v
        else: nt.links.new(v,n.inputs[i])
    return n.outputs[0]
uv=node(nt,'ShaderNodeCombineXYZ'); nt.links.new(M('DIVIDE',M('ADD',sp.outputs[0],1.9),3.8),uv.inputs[0]); nt.links.new(M('DIVIDE',M('SUBTRACT',sp.outputs[2],.70),1.67),uv.inputs[1])
im=node(nt,'ShaderNodeTexImage'); im.image=bpy.data.images.load('/opt/ad/r/crack.png'); im.image.colorspace_settings.name='Non-Color'; im.extension='EXTEND'; im.interpolation='Cubic'; nt.links.new(uv.outputs[0],im.inputs[0]); ss=node(nt,'ShaderNodeSeparateColor'); nt.links.new(im.outputs[0],ss.inputs[0])
tv=node(nt,'ShaderNodeValue'); on=M('MULTIPLY',M('SUBTRACT',tv.outputs[0],ss.outputs[1]),14.,True); on2=M('MULTIPLY',M('SUBTRACT',M('SUBTRACT',tv.outputs[0],.10),ss.outputs[1]),40.,True); core=M('MULTIPLY',ss.outputs[0],on); flk=M('MULTIPLY',ss.outputs[2],on2)
n1=node(nt,'ShaderNodeTexNoise',in_Scale=2.6,in_Detail=8.); n2=node(nt,'ShaderNodeTexNoise',in_Scale=150.,in_Detail=5.); n3=node(nt,'ShaderNodeTexNoise',in_Scale=38.,in_Detail=7.)
for q in(n1,n2,n3): nt.links.new(ge.outputs['Position'],q.inputs['Vector'])
c0=node(nt,'ShaderNodeValToRGB'); c0.color_ramp.elements[0].color=(.50,.46,.395,1); c0.color_ramp.elements[1].color=(.60,.56,.49,1); c0.color_ramp.elements[0].position=.3; c0.color_ramp.elements[1].position=.7; nt.links.new(n1.outputs[0],c0.inputs[0])
bv=node(nt,'ShaderNodeCombineXYZ'); wob=M('MULTIPLY',M('SUBTRACT',n3.outputs[0],.5),.010); nt.links.new(M('ADD',sp.outputs[0],wob),bv.inputs[0]); nt.links.new(M('ADD',sp.outputs[2],wob),bv.inputs[1])
bt=node(nt,'ShaderNodeTexBrick',in_Scale=1.); bt.inputs['Color1'].default_value=(.34,.115,.060,1); bt.inputs['Color2'].default_value=(.235,.080,.045,1); bt.inputs['Mortar'].default_value=(.30,.275,.24,1); bt.inputs['Mortar Size'].default_value=.0075; bt.inputs['Mortar Smooth'].default_value=.25; bt.inputs['Brick Width'].default_value=.20; bt.inputs['Row Height'].default_value=.072; nt.links.new(bv.outputs[0],bt.inputs['Vector'])
dr=node(nt,'ShaderNodeMix'); dr.data_type='RGBA'; dr.blend_type='MULTIPLY'; dr.inputs['Factor'].default_value=.75; nt.links.new(bt.outputs['Color'],dr.inputs[6]); dc=node(nt,'ShaderNodeValToRGB'); dc.color_ramp.elements[0].color=(.38,.36,.34,1); dc.color_ramp.elements[1].color=(1,1,1,1); dc.color_ramp.elements[0].position=.34; dc.color_ramp.elements[1].position=.62; nt.links.new(n3.outputs[0],dc.inputs[0]); nt.links.new(dc.outputs[0],dr.inputs[7])
def mix(f,a,b):
    x=node(nt,'ShaderNodeMix'); x.data_type='RGBA'; nt.links.new(f,x.inputs['Factor'])
    for i,v in((6,a),(7,b)):
        if isinstance(v,tuple): x.inputs[i].default_value=v
        else: nt.links.new(v,x.inputs[i])
    return x.outputs[2]
nt.links.new(mix(core,mix(flk,c0.outputs[0],dr.outputs[2]),(.006,.005,.004,1)),wb.inputs['Base Color'])
hgt=M('SUBTRACT',M('ADD',M('MULTIPLY',n2.outputs[0],.045),M('MULTIPLY',M('MULTIPLY',n3.outputs[0],flk),.30)),M('ADD',core,M('MULTIPLY',flk,M('ADD',M('MULTIPLY',bt.outputs['Fac'],.35),1.15)))); bp=node(nt,'ShaderNodeBump'); bp.inputs['Strength'].default_value=1.; bp.inputs['Distance'].default_value=.014; nt.links.new(hgt,bp.inputs['Height']); nt.links.new(bp.outputs[0],wb.inputs['Normal'])
for f in(1,F0,FE): tv.outputs[0].default_value=(f-F0)/24.-.02; tv.outputs[0].keyframe_insert('default_value',frame=f)
for fc in nt.animation_data.action.layers[0].strips[0].channelbag(nt.animation_data.action_slot).fcurves: 
    for k in fc.keyframe_points: k.interpolation='LINEAR'
box((7,.1,4),(0,.05,1.6),wm,0); ce,_=principled('ceil',(.72,.70,.66),.8); box((7,6,.1),(0,-3,2.65),ce,0)
# --- shaking: smooth noise, strong from the first frame
g=np.random.default_rng(4); fr=np.arange(0,FE+3); 
def shake(amp,seed):
    q=np.random.default_rng(seed); t=fr/24.; e=np.clip(fr/F0,.15,1)*np.exp(-np.clip(t-1.6,0,None)*.55); return amp*e*sum(a*np.sin(2*np.pi*fq*t+q.uniform(0,6.28)) for fq,a in((2.3,.55),(3.7,.6),(5.9,.45),(8.3,.22)))
sx,sz,sy=shake(.021,1),shake(.012,2),shake(.010,3)
# --- shelf: right bracket gives way
wood,wbs=principled('oak',(.30,.17,.085),.42,**{'Coat Weight':.25}); nn=wood.node_tree; tn=node(nn,'ShaderNodeTexCoord'); mpn=node(nn,'ShaderNodeMapping'); mpn.inputs['Scale'].default_value=(1.2,16,16); nzz=node(nn,'ShaderNodeTexNoise',in_Scale=4.,in_Detail=7.); crr=node(nn,'ShaderNodeValToRGB'); crr.color_ramp.elements[0].color=(.17,.085,.036,1); crr.color_ramp.elements[1].color=(.36,.215,.11,1); crr.color_ramp.elements[0].position=.35; crr.color_ramp.elements[1].position=.66; nn.links.new(tn.outputs['Object'],mpn.inputs[0]); nn.links.new(mpn.outputs[0],nzz.inputs['Vector']); nn.links.new(nzz.outputs[0],crr.inputs[0]); nn.links.new(crr.outputs[0],wbs.inputs['Base Color'])
SX0,SX1,SZ,D=.22,1.46,1.47,.23; L=SX1-SX0; iron,_=principled('iron',(.02,.02,.022),.4,.9)
pv=bpy.data.objects.new('piv',None); s.collection.objects.link(pv); shelf=box((L,D,.034),(SX0+L/2,-D/2-.004,SZ-.017),wood,.004)
pv.location=(SX0,0,SZ-.034); bpy.context.view_layer.update(); mw=shelf.matrix_world.copy(); shelf.parent=pv; shelf.matrix_parent_inverse=pv.matrix_world.inverted(); br=F0+4
bk=[]
for xx in(SX0+.10,SX1-.12):
    a=box((.022,D-.03,.012),(xx,-(D-.03)/2-.002,SZ-.040),iron,.002); b=box((.022,.012,.15),(xx,-.008,SZ-.115),iron,.002); bk.append((a,b))
for a in bk[1]: pass
for f in fr[1:]:
    ph=0.
    if f>br: u=(f-br)/24.; ph=min(.60,6.2*u*u) if 6.2*u*u<.60 else .60-.075*math.exp(-(u-.311)*5.5)*abs(math.sin((u-.311)*17))
    pv.location=(SX0+sx[f],sy[f]*.4-.004,SZ-.034+sz[f]); pv.rotation_euler=(.05*sx[f]/.021,ph+.35*sz[f]/.12*.2,0); pv.keyframe_insert('location',frame=f); pv.keyframe_insert('rotation_euler',frame=f)
# --- books, vase, framed photo as rigid bodies
def mesh(name,parts):
    bm=bmesh.new(); mats=[]
    for (sz_,lo),mt in parts:
        if mt not in mats: mats.append(mt)
        n0=len(bm.faces); bmesh.ops.create_cube(bm,size=1,matrix=Matrix.Translation(lo)@Matrix.Diagonal((*sz_,1))); bm.faces.ensure_lookup_table()
        for q in bm.faces[n0:]: q.material_index=mats.index(mt)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); s.collection.objects.link(o); [me.materials.append(x) for x in mats]; md=o.modifiers.new('b','BEVEL'); md.width=.0014; md.segments=2; return o
pap,_=principled('pages',(.74,.69,.58),.85); gold,_=principled('gold',(.70,.50,.20),.32,1.); RB=[]
cols=[(.36,.018,.018),(.012,.030,.085),(.55,.50,.40),(.018,.060,.040),(.42,.20,.035),(.03,.03,.034),(.30,.045,.030),(.10,.17,.22),(.60,.56,.50),(.055,.018,.050),(.02,.05,.10),(.40,.022,.03)]
x=SX0+.055
for i,c in enumerate(cols):
    t=random.uniform(.022,.044); h_=random.uniform(.185,.262); d=random.uniform(.13,.172); cm,_=principled(f'cov{i}',c,.42,**{'Coat Weight':.18}); b=.0032
    P_=[((b,d,h_),(-t/2+b/2,0,0)),((b,d,h_),(t/2-b/2,0,0)),((t,b,h_),(0,-d/2+b/2,0))]; parts=[(q,cm) for q in P_]+[(((t-2*b,d-.007,h_-.009),(0,.001,0)),pap)]
    if i%2==0: parts+=[(((t*.99,.0008,.005),(0,-d/2-.0002,z_)),gold) for z_ in(h_*.33,h_*.27,-h_*.34)]
    o=mesh(f'bk{i}',parts); o.location=(x+t/2,-.022-d/2,SZ+h_/2+.0012); RB.append((o,.35+t*8,'BOX')); x+=t+.0016
def lathe(prof,mat,loc,name):
    bm=bmesh.new(); N=72; R_=[[bm.verts.new((r_*math.cos(2*math.pi*k/N),r_*math.sin(2*math.pi*k/N),z_)) for k in range(N)] for r_,z_ in prof]
    for a,b in zip(R_,R_[1:]):
        for k in range(N): bm.faces.new((a[k],a[(k+1)%N],b[(k+1)%N],b[k]))
    me=bpy.data.meshes.new(name); bm.normal_update(); bm.to_mesh(me); [setattr(p,'use_smooth',True) for p in me.polygons]; o=bpy.data.objects.new(name,me); s.collection.objects.link(o); me.materials.append(mat); o.location=loc; md=o.modifiers.new('s','SUBSURF'); md.levels=1; md.render_levels=1; return o
cer,_=principled('cer',(.58,.62,.62),.16,**{'Coat Weight':.8}); cer2,_=principled('cer2',(.05,.13,.20),.2,**{'Coat Weight':.7})
v1=lathe([(.001,-.11),(.045,-.11),(.052,-.10),(.074,-.045),(.078,0),(.066,.05),(.036,.085),(.030,.10),(.040,.118),(.037,.118),(.027,.10),(.03,.08),(.06,.04)],cer,(x+.115,-.115,SZ+.111),'vase'); RB.append((v1,.5,'CONVEX_HULL'))
v2=lathe([(.001,-.05),(.036,-.05),(.05,-.02),(.055,.02),(.050,.05),(.046,.05),(.050,.018),(.03,-.03)],cer2,(x+.262,-.12,SZ+.051),'bowl'); RB.append((v2,.3,'CONVEX_HULL'))
frm,_=principled('frm',(.030,.018,.010),.3,**{'Coat Weight':.5}); mat_,_=principled('mat_',(.62,.59,.53),.8); art,ab_=principled('art',(.13,.18,.20),.45); q_=art.node_tree; it=node(q_,'ShaderNodeTexImage'); it.image=bpy.data.images.load('/opt/ad/r/art.png'); it.extension='EXTEND'; tcq=node(q_,'ShaderNodeTexCoord'); spq=node(q_,'ShaderNodeSeparateXYZ'); q_.links.new(tcq.outputs['Object'],spq.inputs[0]); cbq=node(q_,'ShaderNodeCombineXYZ')
def aq(v,s_,o_,i): n=node(q_,'ShaderNodeMath'); n.operation='MULTIPLY_ADD'; n.inputs[1].default_value=s_; n.inputs[2].default_value=o_; q_.links.new(v,n.inputs[0]); q_.links.new(n.outputs[0],cbq.inputs[i])
aq(spq.outputs[0],1/.34,.5,0); aq(spq.outputs[2],1/.21,.5+.25/.21,1); q_.links.new(cbq.outputs[0],it.inputs[0]); q_.links.new(it.outputs[0],ab_.inputs['Base Color'])
art2,_=principled('art2',(.16,.12,.09),.6)
ph_=mesh('photo',[(((.15,.014,.20),(0,0,0)),frm),(((.126,.004,.176),(0,-.0065,0)),mat_),(((.085,.004,.125),(0,-.0078,0)),art2)]); ph_.location=(x+.395,-.10,SZ+.101); ph_.rotation_euler=(-.10,0,.12); RB.append((ph_,.25,'BOX'))
bpy.ops.rigidbody.world_add(); rw=s.rigidbody_world; rw.substeps_per_frame=24; rw.solver_iterations=30; rw.point_cache.frame_start=1; rw.point_cache.frame_end=FE
def rb(o,kind,mass,shape):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.rigidbody.object_add(); q=o.rigid_body; q.type=kind; q.mass=mass; q.collision_shape=shape; q.friction=.42; q.restitution=.12; q.use_margin=True; q.collision_margin=.0004; return q
rb(shelf,'PASSIVE',1,'BOX').kinematic=True; wallc=box((7,.1,4),(0,.052,1.6),wm,0); wallc.hide_render=True; rb(wallc,'PASSIVE',1,'BOX')
for o,m_,sh in RB: rb(o,'ACTIVE',m_,sh)
rec={o.name:[] for o,_,_ in RB}
for f in range(1,FE+1):
    s.frame_set(f); dg=bpy.context.evaluated_depsgraph_get()
    for o,_,_ in RB: rec[o.name].append(o.evaluated_get(dg).matrix_world.copy())
bpy.ops.rigidbody.world_remove()
for o,_,_ in RB:
    o.rotation_mode='QUATERNION'; pq=None
    for f,mt in enumerate(rec[o.name],1):
        lo,q,_s=mt.decompose(); 
        if pq and q.dot(pq)<0: q.negate()
        pq=q.copy(); o.location=lo; o.rotation_quaternion=q; o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_quaternion',frame=f)
print('FIZIK',[(n,round(v[-1].translation.z,2)) for n,v in rec.items()][:6])
# --- picture on the wall swings on its nail
pn=bpy.data.objects.new('nail',None); s.collection.objects.link(pn); pn.location=(-1.02,-.02,2.00); big=mesh('pic',[(((.56,.024,.42),(0,-.014,-.25)),frm),(((.50,.004,.36),(0,-.0265,-.25)),mat_),(((.34,.004,.21),(0,-.0285,-.25)),art)]); big.parent=pn
lp=bpy.data.objects.new('hook',None); s.collection.objects.link(lp); lp.location=(-.34,-.78,2.60)
for f in fr[1:]:
    t=(f-F0)/24.; pn.rotation_euler=(0,.17*math.sin(7.4*t+.6)*min(1,.35+max(0,t)*2)+.05,0); pn.keyframe_insert('rotation_euler',frame=f); lp.rotation_euler=(.10*math.sin(4.9*t+1.),.40*math.sin(4.45*t-.55),0); lp.keyframe_insert('rotation_euler',frame=f)
enam,_=principled('enam',(.020,.045,.038),.25,**{'Coat Weight':.7}); inn,_=principled('inn',(.80,.78,.72),.5); blk,_=principled('blk',(.01,.01,.01),.4)
Lc=.68
sh=lathe([(.022,.115),(.030,.10),(.045,.085),(.085,.060),(.125,.020),(.150,-.035),(.153,-.040)],enam,(0,0,-Lc),'shade'); si=lathe([(.020,.111),(.028,.097),(.043,.082),(.083,.057),(.122,.018),(.147,-.036),(.153,-.040)],inn,(0,0,-Lc),'shin')
bpy.ops.mesh.primitive_cylinder_add(radius=.0035,depth=Lc-.10,location=(0,0,-(Lc-.10)/2)); cord=bpy.context.object; cord.data.materials.append(blk)
bm_=bpy.data.materials.new('bulbm'); bm_.use_nodes=True; q=bm_.node_tree; q.nodes.clear(); ou=node(q,'ShaderNodeOutputMaterial'); em=node(q,'ShaderNodeEmission'); em.inputs[0].default_value=(1,.68,.36,1); em.inputs[1].default_value=26; q.links.new(em.outputs[0],ou.inputs[0]); bpy.ops.mesh.primitive_uv_sphere_add(radius=.032,location=(0,0,-Lc+.005)); bu=bpy.context.object; bu.data.materials.append(bm_); bpy.ops.object.shade_smooth(); bu.visible_shadow=False; bu.visible_diffuse=False
pl=bpy.data.lights.new('bulb','POINT'); pl.energy=30; pl.color=(1,.66,.36); pl.shadow_soft_size=.03; lo_=bpy.data.objects.new('bl',pl); s.collection.objects.link(lo_); lo_.location=(0,0,-Lc-.01)
for o in(sh,si,cord,bu,lo_): o.parent=lp
# --- plaster chips falling from the cracks
chm,_=principled('chip',(.52,.49,.44),.9); C=[]
for i in range(130):
    x_=random.uniform(-1.5,1.6); z_=random.uniform(1.5,2.5); t0=random.uniform(-.35,1.9); r_=random.uniform(.003,.0125)*(1.7 if random.random()<.10 else 1); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=r_); o=bpy.context.object; o.data.materials.append(chm)
    for v in o.data.vertices: v.co*=random.uniform(.55,1.25); v.co.y*=.55
    y_=-random.uniform(.01,.55) if i%3 else -random.uniform(.5,1.5); vx,vy=random.uniform(-.25,.25),-random.uniform(.05,.5); w_=[random.uniform(-14,14) for _ in range(3)]
    for f in fr[1:]:
        t=(f-F0)/24.-t0; tt=max(0,t); o.location=(x_+vx*tt,y_+vy*tt,z_-.5*9.4*tt*tt if t>0 else 5.); o.rotation_euler=[w*tt for w in w_]; o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_euler',frame=f)
        if t>0 and z_-.5*9.4*tt*tt<.2: break
    for fc in o.animation_data.action.layers[0].strips[0].channelbag(o.animation_data.action_slot).fcurves:
        for k in fc.keyframe_points: k.interpolation='LINEAR'
    C.append(o)
# bigger plaster shards break away where the wall opens up
PT=[(.26,2.28,.02),(.10,2.20,.05),(.02,2.12,.08),(-.10,2.00,.11),(-.24,1.80,.17),(-.36,1.75,.19),(-.46,1.62,.23),(-.58,1.47,.27),(-.72,1.40,.30),(-.80,1.24,.34),(-.95,1.10,.38),(.80,1.95,.20),(.98,1.90,.24),(1.12,1.78,.28),(1.30,1.64,.33)]
wsh,_=principled('shard',(.55,.51,.44),.85)
for i in range(46):
    px,pz,pt=PT[i%len(PT)]; x_=px+random.uniform(-.09,.09); z_=pz+random.uniform(-.09,.09); t0=pt+.09+random.uniform(0,.10)+(random.uniform(.2,1.4) if i>=30 else 0); R0=random.uniform(.016,.044)*(1 if i<30 else .6); n_=random.randint(5,8); bm=bmesh.new(); an=sorted(random.uniform(0,6.28) for _ in range(n_)); vs=[bm.verts.new((R0*random.uniform(.6,1.2)*math.cos(q),0,R0*random.uniform(.6,1.2)*math.sin(q))) for q in an]; bm.faces.new(vs); ex=bmesh.ops.extrude_face_region(bm,geom=list(bm.faces)); bmesh.ops.translate(bm,verts=[v for v in ex['geom'] if isinstance(v,bmesh.types.BMVert)],vec=(0,-.011,0)); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me=bpy.data.meshes.new('sh'); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new('sh',me); s.collection.objects.link(o); me.materials.append(wsh)
    vx,vy=random.uniform(-.22,.22),-random.uniform(.25,.9); w_=[random.uniform(-9,9),random.uniform(-4,4),random.uniform(-7,7)]
    for f in fr[1:]:
        t=(f-F0)/24.-t0; tt=max(0,t); o.location=(x_+vx*tt,-.004+vy*tt,(z_-.5*9.6*tt*tt) if t>-.021 else 6.); o.rotation_euler=[w*tt for w in w_]; o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_euler',frame=f)
        if t>0 and z_-.5*9.6*tt*tt<.2: break
    for fc in o.animation_data.action.layers[0].strips[0].channelbag(o.animation_data.action_slot).fcurves:
        for k in fc.keyframe_points: k.interpolation='LINEAR'
# --- light: cool window light from the left, lamp does the rest
area((-3.0,-2.6,2.3),(.2,0,1.5),1.7,34,color=(.62,.78,1.)); area((1.5,-4.2,1.9),(.4,0,1.5),2.4,7,color=(.70,.82,1.)); s.world=bpy.data.worlds.new('w'); s.world.use_nodes=True; s.world.node_tree.nodes['Background'].inputs[0].default_value=(.010,.013,.018,1)
cam=camera((.02,-3.3,1.55),(.02,0,1.66),92,3.2); cam.data.dof.focus_distance=3.15; s.render.use_motion_blur=True; s.render.motion_blur_shutter=.5
a,_,b=rng_.partition('-'); b,_,st=b.partition(':')
for f in range(int(a),int(b or a)+1,int(st or 1)):
    p=f'{outdir}/quake_a_{f:04d}.exr'
    if os.path.exists(p): continue
    s.frame_set(F0+f); render(p)
