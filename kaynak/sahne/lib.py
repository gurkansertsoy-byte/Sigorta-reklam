import bpy, math, sys, time, os
from mathutils import Vector, Matrix, Euler
def reset(blend=None):
    if blend: bpy.ops.wm.open_mainfile(filepath=blend)
    else: bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene
def setup(s,w=540,h=960,spp=48,thr=0.03,bounces=6,look='AgX - Medium High Contrast',exposure=0,film_transparent=False,persistent=True):
    s.render.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=thr; c.adaptive_min_samples=8
    c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'
    for k,v in dict(denoising_input_passes='RGB_ALBEDO_NORMAL',denoising_prefilter='FAST').items():
        try: setattr(c,k,v)
        except Exception as e: print('dn',e)
    c.max_bounces=bounces; c.diffuse_bounces=2; c.glossy_bounces=4; c.transmission_bounces=bounces; c.transparent_max_bounces=12; c.volume_bounces=0
    c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=6; c.sample_clamp_direct=0; c.blur_glossy=0.5; c.use_light_tree=True
    r=s.render; r.resolution_x=w; r.resolution_y=h; r.resolution_percentage=100; r.use_persistent_data=persistent; r.film_transparent=film_transparent; r.fps=24
    r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGBA' if film_transparent else 'RGB'; r.image_settings.color_depth='16'; r.image_settings.compression=15
    s.view_settings.view_transform='AgX'; 
    try: s.view_settings.look=look
    except Exception as e: print(e)
    s.view_settings.exposure=exposure
def node(nt,t,loc=(0,0),**kw):
    n=nt.nodes.new(t); n.location=loc
    for k,v in kw.items():
        if k.startswith('in_'): n.inputs[k[3:].replace('__',' ')].default_value=v
        else: setattr(n,k,v)
    return n
def world_hdri(s,name,strength=1.0,rot=0.0,cam_strength=None,tint=None,sat=1.0,cam_sat=None):
    w=bpy.data.worlds.new('W'); s.world=w; w.use_nodes=True; nt=w.node_tree; nt.nodes.clear()
    out=node(nt,'ShaderNodeOutputWorld'); tc=node(nt,'ShaderNodeTexCoord'); mp=node(nt,'ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(0,0,math.radians(rot))
    env=node(nt,'ShaderNodeTexEnvironment'); env.image=bpy.data.images.load(f'/opt/ad/hdri/{name}/environment_4k.hdr')
    nt.links.new(tc.outputs['Generated'],mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'],env.inputs['Vector'])
    hs=node(nt,'ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=sat; nt.links.new(env.outputs['Color'],hs.inputs['Color'])
    bg=node(nt,'ShaderNodeBackground'); bg.inputs['Strength'].default_value=strength
    col=hs.outputs['Color']
    if tint:
        mx=node(nt,'ShaderNodeVectorMath'); mx.operation='MULTIPLY'; nt.links.new(col,mx.inputs[0]); mx.inputs[1].default_value=tint; col=mx.outputs[0]
    nt.links.new(col,bg.inputs['Color'])
    if cam_strength is not None:
        bg2=node(nt,'ShaderNodeBackground'); bg2.inputs['Strength'].default_value=cam_strength; nt.links.new(col,bg2.inputs['Color'])
        lp=node(nt,'ShaderNodeLightPath'); mix=node(nt,'ShaderNodeMixShader'); nt.links.new(lp.outputs['Is Camera Ray'],mix.inputs[0]); nt.links.new(bg.outputs[0],mix.inputs[1]); nt.links.new(bg2.outputs[0],mix.inputs[2]); nt.links.new(mix.outputs[0],out.inputs[0])
        w['bg2']=bg2.name
    else: nt.links.new(bg.outputs[0],out.inputs[0])
    w['bg']=bg.name; w['mp']=mp.name
    return w
def world_color(s,col=(0,0,0),strength=1):
    w=bpy.data.worlds.new('W'); s.world=w; w.use_nodes=True; nt=w.node_tree; nt.nodes.clear(); o=node(nt,'ShaderNodeOutputWorld'); b=node(nt,'ShaderNodeBackground'); b.inputs[0].default_value=(*col,1); b.inputs[1].default_value=strength; nt.links.new(b.outputs[0],o.inputs[0]); return w
def principled(name,col=(.8,.8,.8),rough=.5,metal=0,**kw):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    for k,v in kw.items():
        b.inputs[k].default_value=v
    return m,b
def area(loc,target,size,energy,color=(1,1,1),size_y=None,shape=None,name='L',spread=math.pi,cam_vis=False):
    d=bpy.data.lights.new(name,'AREA'); d.energy=energy; d.color=color; d.size=size; d.spread=spread
    if size_y: d.shape='RECTANGLE'; d.size_y=size_y
    if shape: d.shape=shape
    o=bpy.data.objects.new(name,d); bpy.context.scene.collection.objects.link(o); o.location=loc; look(o,target); o.visible_camera=cam_vis
    return o
def spot(loc,target,energy,angle=40,blend=.4,color=(1,1,1),radius=.05,name='S'):
    d=bpy.data.lights.new(name,'SPOT'); d.energy=energy; d.spot_size=math.radians(angle); d.spot_blend=blend; d.color=color; d.shadow_soft_size=radius
    o=bpy.data.objects.new(name,d); bpy.context.scene.collection.objects.link(o); o.location=loc; look(o,target); return o
def look(o,target,roll=0):
    d=Vector(target)-Vector(o.location); q=d.to_track_quat('-Z','Y'); o.rotation_mode='QUATERNION'; o.rotation_quaternion=q@Euler((0,0,roll)).to_quaternion()
def camera(loc,target,lens=50,fstop=None,focus=None,sensor=36,roll=0):
    d=bpy.data.cameras.new('C'); d.sensor_fit='VERTICAL'; d.sensor_height=sensor; d.lens=lens; o=bpy.data.objects.new('C',d); s=bpy.context.scene; s.collection.objects.link(o); o.location=loc; look(o,target,roll); s.camera=o
    d.clip_start=.01; d.clip_end=5000
    if fstop: d.dof.use_dof=True; d.dof.aperture_fstop=fstop; d.dof.focus_distance=focus if focus else (Vector(target)-Vector(loc)).length; d.dof.aperture_blades=0
    return o
def plane(size=60,loc=(0,0,0),mat=None,name='G'):
    bpy.ops.mesh.primitive_plane_add(size=size,location=loc); o=bpy.context.object; o.name=name
    if mat: o.data.materials.append(mat)
    return o
def wet_asphalt(name='asphalt',puddle=.52,scale=1.0,base=(.018,.018,.020),dry_rough=.42,wet_rough=.05,bump=.35):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; L=nt.links.new
    tc=node(nt,'ShaderNodeTexCoord'); g=tc.outputs['Object']
    n1=node(nt,'ShaderNodeTexNoise',in_Scale=.55*scale,in_Detail=5.,in_Roughness=.55); L(g,n1.inputs['Vector'])
    r1=node(nt,'ShaderNodeMapRange'); r1.interpolation_type='SMOOTHSTEP'; L(n1.outputs['Fac'],r1.inputs['Value']); r1.inputs['From Min'].default_value=puddle-.07; r1.inputs['From Max'].default_value=puddle+.05
    wet=r1.outputs['Result']
    n2=node(nt,'ShaderNodeTexVoronoi',in_Scale=130.*scale); L(g,n2.inputs['Vector'])
    n3=node(nt,'ShaderNodeTexNoise',in_Scale=260.*scale,in_Detail=3.); L(g,n3.inputs['Vector'])
    n4=node(nt,'ShaderNodeTexNoise',in_Scale=9.*scale,in_Detail=8.,in_Roughness=.65); L(g,n4.inputs['Vector'])
    add=node(nt,'ShaderNodeMath'); add.operation='MULTIPLY_ADD'; L(n2.outputs['Distance'],add.inputs[0]); add.inputs[1].default_value=-.9; L(n3.outputs['Fac'],add.inputs[2])
    inv=node(nt,'ShaderNodeMath'); inv.operation='SUBTRACT'; inv.inputs[0].default_value=1; L(wet,inv.inputs[1])
    st=node(nt,'ShaderNodeMath'); st.operation='MULTIPLY_ADD'; L(inv.outputs[0],st.inputs[0]); st.inputs[1].default_value=bump*.92; st.inputs[2].default_value=bump*.05
    bp=node(nt,'ShaderNodeBump'); bp.inputs['Distance'].default_value=.004; L(st.outputs[0],bp.inputs['Strength']); L(add.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal'])
    mr=node(nt,'ShaderNodeMapRange'); L(wet,mr.inputs['Value']); mr.inputs['To Min'].default_value=dry_rough; mr.inputs['To Max'].default_value=wet_rough
    ad2=node(nt,'ShaderNodeMath'); ad2.operation='MULTIPLY_ADD'; L(n4.outputs['Fac'],ad2.inputs[0]); ad2.inputs[1].default_value=.16; ad2.inputs[2].default_value=-.08
    ad3=node(nt,'ShaderNodeMath'); ad3.operation='ADD'; ad3.use_clamp=True; L(mr.outputs[0],ad3.inputs[0]); 
    ml=node(nt,'ShaderNodeMath'); ml.operation='MULTIPLY'; L(ad2.outputs[0],ml.inputs[0]); L(inv.outputs[0],ml.inputs[1]); L(ml.outputs[0],ad3.inputs[1]); L(ad3.outputs[0],b.inputs['Roughness'])
    mc=node(nt,'ShaderNodeMix'); mc.data_type='RGBA'; L(n4.outputs['Fac'],mc.inputs[0]); mc.inputs[6].default_value=(*[c*.55 for c in base],1); mc.inputs[7].default_value=(*[c*1.7 for c in base],1); L(mc.outputs[2],b.inputs['Base Color'])
    b.inputs['Specular IOR Level'].default_value=.55
    return m
def render(path,frame=None):
    s=bpy.context.scene
    if frame is not None: s.frame_set(frame)
    s.render.filepath=path; t=time.time(); bpy.ops.render.render(write_still=True); print('RENDERED %s %.1fs'%(path,time.time()-t),flush=True)
def hide_logos():
    pass
