import sys; sys.path.insert(0,'/opt/ad/scenes')
from lib import *
import numpy as np
# living room slowly flooding at night. room.py W H SPP outdir range [prev]
W,H,SPP=map(int,sys.argv[1:4]); outdir=sys.argv[4]; rng=sys.argv[5]; prev=len(sys.argv)>6; os.makedirs(outdir,exist_ok=True)
s=reset(); setup(s,W,H,SPP,thr=.05,bounces=7,exposure=0); s.cycles.diffuse_bounces=3
if not prev: s.render.image_settings.file_format='OPEN_EXR'; s.render.image_settings.color_mode='RGB'; s.render.image_settings.color_depth='16'; s.render.image_settings.exr_codec='ZIP'
A='/home/user/khronosgroup/gltf-sample-assets/Models/'
def imp(p,loc,h=None,rz=0,scale=None):
    old=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=A+p); new=[o for o in bpy.data.objects if o not in old]; 
    for o in list(new):
        if o.type in('LIGHT','CAMERA'): bpy.data.objects.remove(o); new.remove(o)
    bpy.context.view_layer.update(); pts=[o.matrix_world@Vector(c) for o in new if o.type=='MESH' for c in o.bound_box]; mn=Vector([min(q[i] for q in pts) for i in range(3)]); mx=Vector([max(q[i] for q in pts) for i in range(3)]); print(p,'dim',mx-mn)
    r=bpy.data.objects.new('R',None); s.collection.objects.link(r)
    for o in new:
        if o.parent is None: mw=o.matrix_world.copy(); o.parent=r; o.matrix_world=mw
    k=scale or (h/(mx.z-mn.z) if h else 1); r.scale=(k,)*3; c=(mn+mx)/2; r.rotation_euler=(0,0,rz); off=Matrix.Rotation(rz,3,'Z')@Vector((c.x*k,c.y*k,mn.z*k)); r.location=Vector(loc)-off; return r,new,(mx-mn)*k
N=76
# room shell : back wall y=0, floor z=0
def paint(name,col,rough,bump=.12,sc=180.):
    m,b=principled(name,col,rough); nt=m.node_tree; nz=node(nt,'ShaderNodeTexNoise',in_Scale=sc,in_Detail=4.); bp=node(nt,'ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.002; tc=node(nt,'ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'],nz.inputs['Vector']); nt.links.new(nz.outputs['Fac'],bp.inputs['Height']); nt.links.new(bp.outputs[0],b.inputs['Normal']); return m,b
wall,_=paint('wall',(.20,.185,.165),.75); white,_=paint('trim',(.62,.60,.56),.45,.03)
def box(sz,loc,mat,bev=.004,rz=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc,rotation=(0,0,rz)); o=bpy.context.object; o.scale=sz; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(mat); m=o.modifiers.new('b','BEVEL'); m.width=bev; m.segments=3; bpy.ops.object.shade_smooth_by_angle(angle=.6); return o
# back wall with a window hole (window x .55..1.65, z .85..2.25)
wx0,wx1,wz0,wz1=.62,1.72,.80,2.30
for sz,loc in(((5+wx0,.1,3.2),((-5+wx0)/2,.05,1.6)),((3.4-wx1,.1,3.2),((3.4+wx1)/2,.05,1.6)),((wx1-wx0,.1,wz0),((wx0+wx1)/2,.05,wz0/2)),((wx1-wx0,.1,3.2-wz1),((wx0+wx1)/2,.05,(3.2+wz1)/2))): box(sz,loc,wall,.001)
box((.1,8,3.2),(-3.2,-3.9,1.6),wall,.001); box((.1,8,3.2),(3.2,-3.9,1.6),wall,.001); box((8,8,.1),(0,-3.9,3.0),white,.001)
box((6.4,.018,.14),(0,-.009,.07),white)
for sz,loc in(((wx1-wx0+.16,.05,.08),((wx0+wx1)/2,-.02,wz1+.04)),((wx1-wx0+.24,.12,.05),((wx0+wx1)/2,-.05,wz0-.02)),((.08,.05,wz1-wz0),(wx0-.04,-.02,(wz0+wz1)/2)),((.08,.05,wz1-wz0),(wx1+.04,-.02,(wz0+wz1)/2)),((.045,.05,wz1-wz0),((wx0+wx1)/2,.05,(wz0+wz1)/2)),((wx1-wx0,.05,.045),((wx0+wx1)/2,.05,wz0+1.0)),((wx1-wx0,.05,.05),((wx0+wx1)/2,.05,wz0+.025)),((wx1-wx0,.05,.05),((wx0+wx1)/2,.05,wz1-.025)),((.05,.05,wz1-wz0),(wx0+.025,.05,(wz0+wz1)/2)),((.05,.05,wz1-wz0),(wx1-.025,.05,(wz0+wz1)/2))): box(sz,loc,white,.006)
# rain on the window glass
gm,gb=principled('glass',(1,1,1),.0,**{'Transmission Weight':1.,'IOR':1.45}); nt=gm.node_tree; tc=node(nt,'ShaderNodeTexCoord'); mp=node(nt,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,.45); v=node(nt,'ShaderNodeTexVoronoi',in_Scale=46.); mr=node(nt,'ShaderNodeMapRange'); mr.inputs['From Min'].default_value=.0; mr.inputs['From Max'].default_value=.32; mr.inputs['To Min'].default_value=1; mr.inputs['To Max'].default_value=0; bp=node(nt,'ShaderNodeBump'); bp.inputs['Strength'].default_value=.9; bp.inputs['Distance'].default_value=.004
nt.links.new(tc.outputs['Object'],mp.inputs[0]); nt.links.new(mp.outputs[0],v.inputs['Vector']); nt.links.new(v.outputs['Distance'],mr.inputs[0]); nt.links.new(mr.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],gb.inputs['Normal'])
bpy.ops.mesh.primitive_plane_add(size=1,location=((wx0+wx1)/2,.06,(wz0+wz1)/2),rotation=(math.radians(90),0,0)); g=bpy.context.object; g.scale=(wx1-wx0,wz1-wz0,1); g.data.materials.append(gm)
# picture frame
fr,_=principled('frame',(.03,.02,.015),.3,**{'Coat Weight':.5}); box((.62,.03,.46),(-.72,-.015,1.72),fr); pic,_=principled('pic',(.42,.36,.28),.6); box((.54,.006,.38),(-.72,-.033,1.72),pic,.001); art,_=principled('art',(.10,.12,.13),.6); box((.36,.004,.22),(-.72,-.037,1.72),art,.001)
fl,fb=principled('wood',(.13,.07,.035),.35); plane(9,(0,-3.6,0),fl)
sofa,so,sd=imp('GlamVelvetSofa/glTF/GlamVelvetSofa.gltf',(-.46,-.70,.0),rz=.10); 
plant,po,pd=imp('DiffuseTransmissionPlant/glTF/DiffuseTransmissionPlant.gltf',(1.32,-.55,.0),h=.95)
# floor lamp
brass,_=principled('brass',(.55,.38,.16),.25,1.); bl,_=principled('blkm',(.012,.012,.012),.35)
bpy.ops.mesh.primitive_cylinder_add(radius=.012,depth=1.52,location=(.58,-.50,.76)); bpy.context.object.data.materials.append(brass)
shd=bpy.data.materials.new('shade'); shd.use_nodes=True; nt=shd.node_tree; nt.nodes.clear(); ou=node(nt,'ShaderNodeOutputMaterial'); tr=node(nt,'ShaderNodeBsdfTranslucent'); tr.inputs[0].default_value=(.90,.70,.46,1); di=node(nt,'ShaderNodeBsdfDiffuse'); di.inputs[0].default_value=(.75,.62,.46,1); mx=node(nt,'ShaderNodeMixShader'); mx.inputs[0].default_value=.55; nt.links.new(di.outputs[0],mx.inputs[1]); nt.links.new(tr.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],ou.inputs[0])
bpy.ops.mesh.primitive_cone_add(radius1=.20,radius2=.13,depth=.27,end_fill_type='NOTHING',vertices=64,location=(.58,-.50,1.60)); o=bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(shd); shade_ob=o
pl=bpy.data.lights.new('bulb','POINT'); pl.energy=62; pl.color=(1,.62,.30); pl.shadow_soft_size=.045; bulb=bpy.data.objects.new('bulb',pl); s.collection.objects.link(bulb); bulb.location=(.58,-.50,1.60)
# floating things
import random; paper,_=principled('paper',(.75,.73,.68),.7); red,_=principled('book',(.42,.02,.02),.45); book=box((.15,.21,.022),(.25,-1.72,0),red,.002,.5); shoe=[]
cush,_=principled('cush',(.55,.52,.46),.85,**{'Sheen Weight':.4})
import bmesh
bm=bmesh.new(); M=48
def pz(a,b): return .085*max(0,(1-abs(a)**3.2)*(1-abs(b)**3.2))**.55
def pp(a,b): e=1-.10*(1-abs(a*b)); return a*.21*(1-.07*(1-b*b)), b*.21*(1-.07*(1-a*a))
vt=[[bm.verts.new((*pp(2*i/M-1,2*j/M-1),pz(2*i/M-1,2*j/M-1)+.004*math.sin(i*.7)*math.sin(j*.5)*(pz(2*i/M-1,2*j/M-1)/.085))) for j in range(M+1)] for i in range(M+1)]; vb=[[vt[i][j] if i in(0,M) or j in(0,M) else bm.verts.new((*pp(2*i/M-1,2*j/M-1),-pz(2*i/M-1,2*j/M-1))) for j in range(M+1)] for i in range(M+1)]
for i in range(M):
    for j in range(M): bm.faces.new((vt[i][j],vt[i+1][j],vt[i+1][j+1],vt[i][j+1])); bm.faces.new((vb[i][j+1],vb[i+1][j+1],vb[i+1][j],vb[i][j]))
me=bpy.data.meshes.new('cu'); bm.normal_update(); bm.to_mesh(me); cu=bpy.data.objects.new('cu',me); s.collection.objects.link(cu); cu.data.materials.append(cush); [setattr(p,'use_smooth',True) for p in me.polygons]
# water: displaced grid
bpy.ops.mesh.primitive_grid_add(x_subdivisions=420,y_subdivisions=520,size=1,location=(0,-3.2,0)); wa=bpy.context.object; wa.scale=(6.4,6.4,1); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); bpy.ops.object.shade_smooth()
wm,wb=principled('water',(.30,.24,.17),.02,**{'Transmission Weight':.82,'IOR':1.33}); wa.data.materials.append(wm); nv=len(wa.data.vertices); co=np.empty(nv*3,'f4'); wa.data.vertices.foreach_get('co',co); co=co.reshape(-1,3); X,Y=co[:,0].copy(),co[:,1].copy()-3.2
r=np.random.default_rng(3); WV=[(r.uniform(5,26),r.uniform(0,6.28),r.uniform(0,6.28)) for _ in range(22)]
def level(u): return .10+.27*u
def water(f):
    t=f/24.; z=np.zeros(nv,'f4')
    for k,a,p in WV: z+=(.0105/k**.95)*np.sin(k*(X*math.cos(a)+Y*math.sin(a))+p+t*math.sqrt(9.8*k)*.36)
    for (cx,cy) in((.58,-.50),(.62,-1.25),(.25,-1.72)): 
        d=np.hypot(X-cx,Y-cy); z+=.0022*np.sin(d*30-t*7)*np.exp(-d*2.6)
    co[:,2]=z; wa.data.vertices.foreach_set('co',co.reshape(-1)); wa.data.update(); u=f/(N-1); L=level(u); wa.location.z=L
    cu.location=(.62-.10*u,-1.30-.16*u,L+.030+.006*math.sin(t*2.2)); cu.rotation_euler=(.10+.05*math.sin(t*1.7),.06+.04*math.sin(t*2.1+1),.4+.18*u); book.location=(.22-.12*u,-1.86-.12*u,L+.003+.004*math.sin(t*2.6+2)); book.rotation_euler=(.03*math.sin(t*2),.03*math.sin(t*2.3+1),.5+.25*u)
world_hdri(s,'solitude_night',strength=.35,rot=30,tint=(.55,.75,1.25),cam_strength=.6)
moon=area((1.5,2.4,2.9),(.3,-1.6,.3),1.6,170,color=(.50,.68,1.0)); moon.visible_transmission=False; moon.visible_glossy=False
# night light after the power cut: soft blue window light, faint ceiling bounce, and a front wall so no stray sky light leaks in
wl=area(((wx0+wx1)/2,-.07,(wz0+wz1)/2),((wx0+wx1)/2-.55,-3.4,.15),wx1-wx0,float(os.environ.get('WL','26')),color=(.42,.60,1.0),size_y=wz1-wz0,name='win'); fi=area((-.2,-3.6,2.86),(-.1,-2.2,0),3.4,float(os.environ.get('FI','7')),color=(.34,.50,1.0),size_y=2.6,name='fill')
for l in(wl,fi): l.visible_transmission=False; l.visible_glossy=False
WLE,FIE=wl.data.energy,fi.data.energy
lk=bpy.data.collections.new('nolamp'); lk.objects.link(shade_ob); wl.light_linking.receiver_collection=lk
for c in lk.collection_objects: c.light_linking.link_state='EXCLUDE'
front=box((6.6,.1,3.3),(0,-7.95,1.6),wall,.001); front=front or bpy.context.object
cam=camera((0,-5,1.3),(0,0,1),36,3.5)
def camf(f): u=f/(N-1); v=u*u*(3-2*u); cam.location=(.30-.16*v,-5.15+.45*u,1.06-.02*u); look(cam,(.16-.03*v,0,.98)); cam.data.dof.focus_distance=4.2
if os.environ.get('VIEW')=='sel':   # low camera just above the water, lamp knocked over against the sofa, more things afloat
    N=60; lv=bpy.data.objects.new('lamp_piv',None); s.collection.objects.link(lv); lv.location=(.58,-.50,.02); bpy.context.view_layer.update()
    for o in bpy.data.objects:
        if o.name.startswith('bulb') or o==shade_ob or (o.type=='MESH' and o.data.materials and o.data.materials[0]==brass): mw=o.matrix_world.copy(); o.parent=lv; o.matrix_world=mw
    lv.rotation_euler=(-.10,-.50,0)
    def level(u): return .36+.05*u
    ball,_=principled('ball',(.60,.045,.03),.22,**{'Coat Weight':.6}); bpy.ops.mesh.primitive_uv_sphere_add(radius=.105,segments=64,ring_count=32); bo=bpy.context.object; bo.data.materials.append(ball); bpy.ops.object.shade_smooth(); wh,_=principled('ballw',(.72,.70,.66),.3,**{'Coat Weight':.6}); bo.data.materials.append(wh)
    for q in bo.data.polygons: q.material_index=1 if abs(q.center.z)<.024 else 0
    fr2,_=principled('frame2',(.045,.025,.014),.3,**{'Coat Weight':.5}); pf=box((.30,.22,.018),(0,0,0),fr2,.003); pm,_=principled('mat2',(.70,.67,.60),.5); q1=box((.26,.18,.004),(0,0,.0085),pm,.001); im_=bpy.data.materials.new('ph2'); im_.use_nodes=True; ti=node(im_.node_tree,'ShaderNodeTexImage'); ti.image=bpy.data.images.load('/opt/ad/r/art.png'); im_.node_tree.links.new(ti.outputs[0],im_.node_tree.nodes['Principled BSDF'].inputs['Base Color']); im_.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.12
    bpy.ops.mesh.primitive_plane_add(size=1); q2=bpy.context.object; q2.scale=(.19,.12,1); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); q2.location=(0,0,.0112); q2.data.materials.append(im_)
    for o in(q1,q2): o.parent=pf
    w0=water
    def water(f):
        w0(f); t=f/24.; u=f/(N-1); L=level(u); cu.location=(.30+.05*u,-1.95-.05*u,L+.034+.006*math.sin(t*2.2)); cu.rotation_euler=(.10+.05*math.sin(t*1.7),.06+.04*math.sin(t*2.1+1),-.35+.12*u); book.location=(-.62+.05*u,-1.45,L+.003+.004*math.sin(t*2.6+2))
        bo.location=(1.02-.06*u,-1.55-.05*u,L+.052+.006*math.sin(t*2.4+.7)); bo.rotation_euler=(.35+.10*math.sin(t*1.3),.5+.12*math.sin(t*1.1),.2); pf.location=(-.10+.04*u,-2.45-.04*u,L+.004+.004*math.sin(t*2.8)); pf.rotation_euler=(.05+.04*math.sin(t*2.2),.04*math.sin(t*1.9+1),.42+.10*u)
    cam.data.lens=88; cam.data.dof.aperture_fstop=3.2
    def camf(f): u=f/(N-1); cam.location=(.62-.10*u,-4.55+.12*u,.74); look(cam,(.18,-.9,.70)); cam.data.dof.focus_distance=2.75
bg_nodes=s.world.node_tree
def A_(): wl.data.energy=0; fi.data.energy=0; front.hide_render=True; pl.energy=62; moon.data.energy=0; bg_nodes.nodes[s.world['bg']].inputs[1].default_value=0; bg_nodes.nodes[s.world['bg2']].inputs[1].default_value=0
def B_(): wl.data.energy=WLE; fi.data.energy=FIE; front.hide_render=False; pl.energy=0; moon.data.energy=170; bg_nodes.nodes[s.world['bg']].inputs[1].default_value=.35; bg_nodes.nodes[s.world['bg2']].inputs[1].default_value=.6
a,_,b=rng.partition('-'); b,_,st=b.partition(':'); st=int(st or 1); fr=list(range(int(a),(N+st-1 if b=='999' else int(b or a)+1),st))
for f in fr:
    camf(f); water(f)
    for k,fn in(('a',A_),('b',B_)):
        if k not in os.environ.get('PASS','ab'): continue
        p=f'{outdir}/room_{k}_{f:04d}.{"png" if prev else "exr"}'
        if not prev and os.path.exists(p): continue
        fn(); render(p)
