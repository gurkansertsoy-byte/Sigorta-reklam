import sys; sys.path.insert(0,'/opt/ad/scenes')
from lib import *
import bmesh, numpy as np
# tear-off calendar on a kitchen wall. takvim.py W H SPP outdir frames [prev]   units: 1 = 10 cm ; frames count 60 a second (KARE=60, default) while the movement itself is written in 24ths of a second
W_,H_,SPP=map(int,sys.argv[1:4]); outdir=sys.argv[4]; rng=sys.argv[5]; prev=len(sys.argv)>6; os.makedirs(outdir,exist_ok=True)
s=reset(); setup(s,W_,H_,SPP,thr=.03,bounces=6,exposure=0); L=lambda nt,a,b: nt.links.new(a,b)
if not prev: s.render.image_settings.file_format='OPEN_EXR'; s.render.image_settings.color_mode='RGB'; s.render.image_settings.color_depth='16'; s.render.image_settings.exr_codec='ZIP'
KARE=float(os.environ.get('KARE','60')); Q=24/KARE
PW,PH=1.50,2.05; TOPZ=0.; FD=13; STEP=13       # one page every 13 frames (0.54 s)
FLIPS=[(12+STEP*i,5-i) for i in range(5)]; DUR=12
# ---- materials
def paper(k):
    m,b=principled(f'pg{k}',(.9,.88,.82),.72); nt=m.node_tree; uv=node(nt,'ShaderNodeUVMap'); t=node(nt,'ShaderNodeTexImage'); t.image=bpy.data.images.load(f'/opt/ad/tex/tak_{k}.png'); t.interpolation='Cubic'; t.extension='EXTEND'; L(nt,uv.outputs[0],t.inputs[0])
    geo=node(nt,'ShaderNodeNewGeometry'); mx=node(nt,'ShaderNodeMix'); mx.data_type='RGBA'; L(nt,geo.outputs['Backfacing'],mx.inputs[0]); L(nt,t.outputs['Color'],mx.inputs[6]); mx.inputs[7].default_value=(.82,.79,.72,1)
    hs=node(nt,'ShaderNodeVectorMath'); hs.operation='SCALE'; L(nt,mx.outputs[2],hs.inputs[0]); hs.inputs['Scale'].default_value=.86; L(nt,hs.outputs[0],b.inputs['Base Color'])
    tl=node(nt,'ShaderNodeBsdfTranslucent'); L(nt,hs.outputs[0],tl.inputs[0]); ms=node(nt,'ShaderNodeMixShader'); ms.inputs[0].default_value=.16; out=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0]; L(nt,b.outputs[0],ms.inputs[1]); L(nt,tl.outputs[0],ms.inputs[2]); L(nt,ms.outputs[0],out.inputs[0]); return m
PG={k:paper(k) for k in range(6)}
wall,wb=principled('wall',(.60,.52,.40),.85); nt=wall.node_tree; tc=node(nt,'ShaderNodeTexCoord'); n=node(nt,'ShaderNodeTexNoise',in_Scale=5.,in_Detail=9.,in_Roughness=.66); L(nt,tc.outputs['Object'],n.inputs['Vector']); bp=node(nt,'ShaderNodeBump'); bp.inputs['Strength'].default_value=.22; bp.inputs['Distance'].default_value=.02; L(nt,n.outputs['Fac'],bp.inputs['Height']); L(nt,bp.outputs[0],wb.inputs['Normal'])
n2=node(nt,'ShaderNodeTexNoise',in_Scale=.55,in_Detail=3.); L(nt,tc.outputs['Object'],n2.inputs['Vector']); mr=node(nt,'ShaderNodeMapRange'); L(nt,n2.outputs['Fac'],mr.inputs['Value']); mr.inputs['To Min'].default_value=.90; mr.inputs['To Max'].default_value=1.06; sc=node(nt,'ShaderNodeVectorMath'); sc.operation='SCALE'; sc.inputs[0].default_value=(.60,.52,.40); L(nt,mr.outputs[0],sc.inputs['Scale']); L(nt,sc.outputs[0],wb.inputs['Base Color'])
card,_=principled('card',(.16,.012,.016),.55); edge,_=principled('edge',(.80,.77,.68),.85); metal,_=principled('metal',(.62,.60,.57),.24,1.); wood,wdb=principled('wood',(.23,.11,.045),.42,**{'Coat Weight':.25,'Coat Roughness':.25})
nt=wood.node_tree; tc=node(nt,'ShaderNodeTexCoord'); mp=node(nt,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.35,5.,5.); L(nt,tc.outputs['Object'],mp.inputs['Vector']); w=node(nt,'ShaderNodeTexNoise',in_Scale=3.2,in_Detail=9.,in_Roughness=.6,in_Distortion=1.1); L(nt,mp.outputs[0],w.inputs['Vector']); cr=node(nt,'ShaderNodeValToRGB'); e=cr.color_ramp.elements; e[0].position=.30; e[0].color=(.105,.043,.016,1); e[1].position=.72; e[1].color=(.36,.19,.085,1); L(nt,w.outputs['Fac'],cr.inputs[0]); L(nt,cr.outputs[0],wdb.inputs['Base Color'])
def rbox(sz,loc,mat,bev=.02,seg=3):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.scale=sz; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(mat); m=o.modifiers.new('b','BEVEL'); m.width=bev; m.segments=seg; bpy.ops.object.shade_smooth_by_angle(angle=.6); return o
# ---- wall, backing card, pad
bpy.ops.mesh.primitive_plane_add(size=40,location=(0,.075,0),rotation=(math.radians(90),0,0)); bpy.context.object.data.materials.append(wall)
CZ=-PH/2+.0; rbox((PW+.26,.028,PH+.46),(0,.045,CZ-.02),card,.012); rbox((PW+.03,.05,.13),(0,-.03,.085),metal,.018)
bpy.ops.mesh.primitive_torus_add(major_radius=.055,minor_radius=.010,location=(0,.03,.25),rotation=(math.radians(90),0,0)); bpy.context.object.data.materials.append(metal)
bpy.ops.mesh.primitive_cylinder_add(radius=.017,depth=.14,location=(0,.0,.30),rotation=(math.radians(90),0,0)); bpy.context.object.data.materials.append(metal)
NS=26; r=np.random.default_rng(4); T=.0052      # the block of remaining pages, slightly uneven
for i in range(NS): rbox((PW+r.uniform(-.006,.004),T*.72,PH+r.uniform(-.006,.004)),(r.uniform(-.003,.003),.028-i*T*.95,-PH/2+r.uniform(-.003,.002)),edge,.0008,1)
F0=.028-NS*T*.95-.002
GX,GZ=22,46
def sheet(name,k):
    bm=bmesh.new(); ul=bm.loops.layers.uv.new('UVMap'); V=[[bm.verts.new((PW*(i/GX-.5),0,-PH*j/GZ)) for i in range(GX+1)] for j in range(GZ+1)]
    for j in range(GZ):
        for i in range(GX):
            f=bm.faces.new((V[j+1][i],V[j+1][i+1],V[j][i+1],V[j][i])); f.smooth=True
            for l,(a,b) in zip(f.loops,((i,j+1),(i+1,j+1),(i+1,j),(i,j))): l[ul].uv=(a/GX,1-b/GZ)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); me.materials.append(PG[k]); o=bpy.data.objects.new(name,me); s.collection.objects.link(o); return o
base=sheet('base',5); fly=sheet('fly',5); X0=np.array([PW*(i/GX-.5) for j in range(GZ+1) for i in range(GX+1)]); S0=np.array([PH*j/GZ for j in range(GZ+1) for i in range(GX+1)])
def curl(u,seed=0):
    """u 0..1 : page peels from the lower right corner, comes off the perforation, flies up to the left"""
    if u<=0: return np.stack([X0,np.full_like(X0,F0-.006),-S0],1)
    a=math.radians(17); R=.30+.30*u; d=S0*math.cos(a)+(X0)*math.sin(a); dm=PH*math.cos(a)+PW/2*math.sin(a); dn=-PW/2*math.sin(a); p=min(1,u/.62); p=p*p*(3-2*p)*.55+p*.45; c=dm+.02-(dm-dn+.25)*p        # curl line along the peel direction
    over=np.maximum(0,d-c); th=over/R; m=th<math.pi*.92; tm=math.pi*.92; y=np.where(m,R*(1-np.cos(np.minimum(th,tm))),R*(1-math.cos(tm))+(over-R*tm)*math.sin(tm)); al=np.where(m,R*np.sin(np.minimum(th,tm)),R*math.sin(tm)+(over-R*tm)*math.cos(tm)); nd=np.where(over>0,c+al,d)-d
    X=X0+nd*math.sin(a); Z=-(S0+nd*math.cos(a)); Y=F0-.008-y; q=max(0,(u-.50)/.50); q=q**1.55
    P=np.stack([X,Y,Z],1); ang=-1.05*q; ca,sa=math.cos(ang),math.sin(ang); cx,cz=-PW*.35,-.1; x,z=P[:,0]-cx,P[:,2]-cz; P[:,0]=cx+x*ca-z*sa-2.1*q; P[:,2]=cz+x*sa+z*ca+2.0*q-.2*q*q; P[:,1]-=1.35*q; return P
def put(o,P): o.data.vertices.foreach_set('co',P.astype('f4').ravel()); o.data.update()
flat=np.stack([X0,np.full_like(X0,F0-.003),-S0],1); put(base,flat)
def state(f):
    cur=5; fl=None
    for ft,v in FLIPS:
        if f>=ft: cur=v-1; fl=(v,(f-ft)/DUR) if f<ft+DUR else None
    return cur,fl
# ---- shelf with a glass of tea and a car key
SH=-3.02; rbox((7.4,1.05,.13),(1.0,-.42,SH),wood,.02)
def lathe(prof,loc,mat,seg=72):
    bm=bmesh.new(); vs=[[bm.verts.new((r_*math.cos(2*math.pi*i/seg),r_*math.sin(2*math.pi*i/seg),z)) for i in range(seg)] for r_,z in prof]
    for j in range(len(prof)-1):
        for i in range(seg): f=bm.faces.new((vs[j][i],vs[j][(i+1)%seg],vs[j+1][(i+1)%seg],vs[j+1][i])); f.smooth=True
    me=bpy.data.meshes.new('l'); bm.to_mesh(me); me.materials.append(mat); o=bpy.data.objects.new('l',me); s.collection.objects.link(o); o.location=loc; return o
glass=bpy.data.materials.new('glass'); glass.use_nodes=True; g=glass.node_tree.nodes['Principled BSDF']; g.inputs['Transmission Weight'].default_value=1; g.inputs['Roughness'].default_value=.0; g.inputs['IOR'].default_value=1.45; g.inputs['Base Color'].default_value=(1,1,1,1)
tea=bpy.data.materials.new('tea'); tea.use_nodes=True; g=tea.node_tree.nodes['Principled BSDF']; g.inputs['Transmission Weight'].default_value=1; g.inputs['Roughness'].default_value=.0; g.inputs['IOR'].default_value=1.33; g.inputs['Base Color'].default_value=(.62,.10,.012,1)
porc,_=principled('porc',(.84,.83,.80),.18,**{'Coat Weight':.8}); TX,TY,TZ=.98,-.52,SH+.065; K=1.0
def cr_(pts,n=9):
    o=[]
    for i in range(len(pts)-1):
        p0,p1,p2,p3=[np.array(pts[max(0,min(len(pts)-1,i+k))]) for k in(-1,0,1,2)]
        for t in np.linspace(0,1,n,endpoint=False): o.append(tuple(.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t**3)))
    o.append(tuple(pts[-1])); return o
out=cr_([(.001,.0),(.17,.0),(.235,.05),(.262,.18),(.215,.42),(.200,.55),(.238,.74),(.268,.86)]); inn=cr_([(.254,.86),(.224,.74),(.187,.55),(.202,.42),(.246,.19),(.215,.085),(.15,.055),(.001,.05)]); lathe(out+inn,(TX,TY,TZ+.055),glass)
fil=[(r_-.003 if r_>.01 else r_,z) for r_,z in inn[::-1] if z<=.70]; fil+=[(.001,fil[-1][1])]; lathe(fil,(TX,TY,TZ+.055),tea)
lathe(cr_([(.001,.012),(.20,.012),(.24,.02),(.40,.065),(.47,.10),(.475,.112),(.40,.085),(.25,.045),(.22,.04),(.001,.04)]),(TX,TY,TZ),porc)
# car key: black fob + blade + ring
fob,_=principled('fob',(.010,.010,.011),.34,**{'Coat Weight':.2}); KX,KY,KZ=-.72,-.60,SH+.065
o=rbox((.46,.25,.085),(KX,KY,KZ+.045),fob,.038,5); o.rotation_euler=(0,0,.42)
for i,xx in enumerate((-.08,.03,.14)):
    b_=rbox((.075,.12,.02),(KX+xx*math.cos(.42),KY+xx*math.sin(.42),KZ+.09),fob,.008); b_.rotation_euler=(0,0,.42)
b_=rbox((.40,.07,.022),(KX-.42*math.cos(.42),KY-.42*math.sin(.42),KZ+.045),metal,.006); b_.rotation_euler=(0,0,.42)
bpy.ops.mesh.primitive_torus_add(major_radius=.115,minor_radius=.010,location=(KX+.33*math.cos(.42),KY+.33*math.sin(.42),KZ+.02),rotation=(.10,.06,0)); bpy.context.object.data.materials.append(metal)
rt,_=principled('redtag',(.55,.008,.014),.30,**{'Coat Weight':.6}); bpy.ops.mesh.primitive_cylinder_add(radius=.13,depth=.03,vertices=64,location=(KX+.57*math.cos(.42)+.02,KY+.57*math.sin(.42)-.02,KZ+.02)); o=bpy.context.object; o.data.materials.append(rt); m=o.modifiers.new('b','BEVEL'); m.width=.008; m.segments=3
# ---- light: morning sun through a window with bars, soft room fill
world_color(s,(.70,.80,1.),.34)
sd=bpy.data.lights.new('sun','SUN'); sd.energy=4.6; sd.angle=math.radians(1.6); sd.color=(1.,.86,.66); so=bpy.data.objects.new('sun',sd); s.collection.objects.link(so); so.location=(-6,-8,6); look(so,(0,0,-1.2))
gob,_=principled('gob',(.02,.02,.02),.9); d=(Vector((0,0,-1.2))-Vector((-6,-8,6))).normalized(); q=d.to_track_quat('-Z','Y'); ctr=Vector((0,0,-1.1))-d*7.0
def bar(cx,cy,w,h):
    bpy.ops.mesh.primitive_plane_add(size=1); o=bpy.context.object; o.scale=(w,h,1); o.rotation_mode='QUATERNION'; o.rotation_quaternion=q; o.location=ctr+q@Vector((cx,cy,0)); o.data.materials.append(gob); o.visible_camera=False; o.visible_glossy=False; o.visible_diffuse=False
bar(-11.9,0,20,40); bar(12.6,0,20,40); bar(0,12.9,60,20); bar(0,-13.0,60,20); bar(.55,0,.16,12); bar(0,.95,12,.13)
area((3.8,-6.,2.4),(0,0,-1.),3.2,72,color=(.86,.92,1.)); area((-1.5,-6.5,-3.0),(0,0,-1.2),3.,26,color=(1.,.90,.78))
s.render.use_motion_blur=True; s.render.motion_blur_shutter=.45
cam=camera((0,-9.6,-.6),(0,0,-.6),50,2.4)
SABIT=os.environ.get('SABIT')      # SABIT=45: the camera stands still at this moment (../gorsel/takvim_is.py moves the picture instead)
def camf(f):
    v=(float(SABIT) if SABIT else f)/90.; cam.location=(.72-.30*v,-7.55+.28*v,-.30-.05*v); look(cam,(.05,0,-.62)); cam.data.shift_y=.0; cam.data.dof.focus_distance=(Vector(cam.location)-Vector((0,-.1,-1.0))).length
# motion blur of the deforming page: shape keys at f-1,f,f+1
fly.shape_key_add(name='B'); K1=fly.shape_key_add(name='p'); K2=fly.shape_key_add(name='n')
def setf(f):
    cur,fl=state(f); base.data.materials[0]=PG[cur]
    if fl:
        fly.hide_render=False; fly.data.materials[0]=PG[fl[0]]; A,B,C=curl((f-.5*Q-(FLIPS[5-fl[0]][0]))/DUR),curl(fl[1]),curl((f+.5*Q-(FLIPS[5-fl[0]][0]))/DUR)
        for kb,P in((fly.data.shape_keys.key_blocks['B'],B),(K1,A),(K2,C)): kb.data.foreach_set('co',P.astype('f4').ravel())
        fly.data.vertices.foreach_set('co',B.astype('f4').ravel())
        for kb,vals in((K1,(1,0,0)),(K2,(0,0,1))):
            for df,v in zip((-.5,0,.5),vals): kb.value=v; kb.keyframe_insert('value',frame=200+df)
        fly.data.update()
    else: fly.hide_render=True
    s.frame_set(200)
fr=[]
for part in rng.split(',') if not rng.endswith('.json') else ():
    a,_,b=part.partition('-'); fr+=list(range(int(a),int(b or a)+1))
if rng.endswith('.json'):      # list of jobs from ../gorsel/takvim_is.py: [picture, file, part of the picture x0,y0,x1,y1 (0..1, from the top left) or nothing]
    import json; R=s.render; R.use_crop_to_border=True
    for f,o,k in json.load(open(rng)):
        if os.path.exists(o): continue
        R.use_border=bool(k)
        if k: R.border_min_x,R.border_max_x,R.border_min_y,R.border_max_y=k[0],k[2],1-k[3],1-k[1]
        camf(f*Q); setf(f*Q); render(o[:-4]+'.part.exr'); os.replace(o[:-4]+'.part.exr',o)
for f in fr:
    p=f'{outdir}/tak_a_{f:04d}.{"png" if prev else "exr"}'
    if not prev and os.path.exists(p): continue
    camf(f*Q); setf(f*Q); render(p)
