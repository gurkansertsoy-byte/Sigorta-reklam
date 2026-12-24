import sys; sys.path.insert(0,'/opt/ad/scenes')
from car_common import *
# usage: shots_car.py shot W H SPP outdir a-b:step [prev]
shot=sys.argv[1]; W,H,SPP=map(int,sys.argv[2:5]); outdir=sys.argv[5]; rng=sys.argv[6]; prev=len(sys.argv)>7
os.makedirs(outdir,exist_ok=True)
red=((.42,.004,.010),(.010,.010,.012)); blk=((.012,.013,.016),(.008,.008,.009))
cfg=dict(head=(blk,0,.6),rig=(blk,45,1.2),tail=(blk,0,1.0),hero=(blk,60,1.2),top=(red,0,0),orbit=(red,0,0))[shot]
s,root,mn,mx,hc=load_car(*cfg[0],head=cfg[1] or .0001,tail=cfg[2] or .0001,drops=shot not in('top','orbit'))
for im in bpy.data.images:
    if im.name in('Tireside_C.png','Tireside_N.png'): im.filepath='/opt/ad/tex/'+im.name; im.reload()
ctr=Vector((0,(mn.y+mx.y)/2,.62)); F=Vector((0,-1,0)); R=Vector((-1,0,0))
setup(s,W,H,SPP,thr=.045,exposure=0)
if not prev: s.render.image_settings.file_format='OPEN_EXR'; s.render.image_settings.color_mode='RGB'; s.render.image_settings.color_depth='16'; s.render.image_settings.exr_codec='ZIP'
ext='png' if prev else 'exr'
def emis(name,v):
    for m in bpy.data.materials:
        if m.name.startswith(name):
            b=[n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0]; b.inputs['Emission Strength'].default_value=v
def world(v,c=None):
    nt=s.world.node_tree; nt.nodes[s.world['bg']].inputs['Strength'].default_value=v
    if 'bg2' in s.world: nt.nodes[s.world['bg2']].inputs['Strength'].default_value=v if c is None else c
cam=camera((0,-8,1),(0,0,.6),50,2.0)
def setcam(loc,tgt,foc,lens=None,f=None,roll=0):
    cam.location=loc; look(cam,tgt,roll); cam.data.dof.focus_distance=(Vector(loc)-Vector(foc)).length
    if lens: cam.data.lens=lens
    if f: cam.data.dof.aperture_fstop=f
E3=lambda u:u*u*(3-2*u)
wheels=[o for o in bpy.data.objects if o.name.startswith('Wheel')]
RW=.384
def wheel_setup(steer=0.):
    for n in ('WheelFrontL','WheelFrontR'):
        E=bpy.data.objects[n]; M=E.matrix_world.copy(); e=M.to_euler('XYZ'); E.matrix_world=Matrix.Translation(M.to_translation())@Matrix.Rotation(math.radians(steer),4,'Z')@Matrix.Rotation(e.x,4,'X')
    bpy.context.view_layer.update(); S=[]
    for o in bpy.data.objects:
        if o.parent and o.parent.name.startswith('Wheel') and 'BrakePad' not in o.name:
            o.rotation_mode='XYZ'; S.append((o,o.rotation_euler.x)); o.cycles.motion_steps=4
    return S
def spin(S,f0,ang):
    for o,x0 in S:
        o.animation_data_clear()
        for k in(-1,0,1): o.rotation_euler=(x0+ang(f0-100+k),0,0); o.keyframe_insert('rotation_euler',frame=f0+k)
        ac=o.animation_data.action
        try: cs=ac.fcurves
        except AttributeError: cs=[c for l in ac.layers for st in l.strips for cb in st.channelbags for c in cb.fcurves]
        for c in cs:
            for p in c.keyframe_points: p.interpolation='LINEAR'
G=None; L=[]
if shot in('head','tail','hero','rig'): G=plane(400,(0,0,0),wet_asphalt(puddle=.49 if shot!='rig' else .44))
if shot=='head':
    N=72; world_hdri(s,'hansaplatz',strength=.5,rot=20,cam_strength=.8); h=Vector((-.86,-2.12,.60)); L=[area(Vector((-1.5,-3.2,3.8)),h,1.2,90,size_y=3,color=(.85,.92,1))]
    def camf(u): setcam(h+Vector((-.62+.40*u,-1.50-.05*u,.17-.05*u)),h+Vector((.15+.06*u,0,-.045)),h+Vector((.05,-.10,0)),68,2.2)
    def A(): world(.5,.8); emis('Headlight',0); emis('Brakelight',0); [setattr(l,'hide_render',False) for l in L]
    def B(): world(0,0); emis('Headlight',45); [setattr(l,'hide_render',True) for l in L]
    P=dict(a=A,b=B)
if shot=='tail':
    N=60; world_hdri(s,'hansaplatz',strength=.5,rot=175,cam_strength=.7); t=Vector((0,1.95,.62)); L=[area(Vector((0,1.2,4.6)),ctr,2,150,size_y=6)]; RL=[area(Vector((sx*.62,2.16,.66)),Vector((sx*.75,4.2,-.1)),.42,34,color=(1,.012,.006),size_y=.10) for sx in(-1,1)]
    def camf(u): setcam(Vector((-1.75+.35*u,5.4-.9*u,.62-.04*u)),t+Vector((-.02,-.3,-.02)),t+Vector((-.3,0,0)),52,1.8)
    def A(): world(.5,.7); emis('Brakelight',.8); [setattr(l,'hide_render',False) for l in L]; [setattr(l,'hide_render',True) for l in RL]
    def B(): world(0,0); emis('Brakelight',26); [setattr(l,'hide_render',True) for l in L]; [setattr(l,'hide_render',False) for l in RL]
    P=dict(a=A,b=B)
if shot=='hero':
    N=84; world_hdri(s,'hansaplatz',strength=.34,rot=float(os.environ.get('ROT','60')),cam_strength=.42); rim=area((0,0,5),ctr,2,260,size_y=6); rim.parent=root; keyl=area((-3.5,-5.5,3.0),(0,-1.5,.5),1.4,120,size_y=2.6,color=(.8,.88,1)); keyl.parent=root; S_=wheel_setup(0.); CC=bpy.data.collections.new('carcol'); [CC.objects.link(o) for o in bpy.data.objects if o.type=='MESH' and o is not G]
    for l in(rim,keyl): l.light_linking.receiver_collection=CC
    s.render.use_motion_blur=True; s.render.motion_blur_shutter=.4
    def pos(u): return 16.0*max(0.,1-u)**1.9
    def camf(u): 
        setcam(Vector((-1.75,-8.3,.34)),Vector((-.25+.1*u,0+pos(u)*.35,.60)),Vector((-.3,pos(u)-2.0,.6)),46,2.0)
        root.rotation_mode='XYZ'; root.animation_data_clear(); f0=int(round(u*(N-1)))+100
        for k in(-1,0,1): root.location=(0,pos(max(0,min(1,(u*(N-1)+k)/(N-1)))),0); root.keyframe_insert('location',frame=f0+k)
        spin(S_,f0,lambda f:(16.0-pos(max(0,min(1,f/(N-1)))))/RW); s.frame_set(f0)
    P=dict(a=lambda:None)
if shot=='rig':
    N=60; world_hdri(s,'hansaplatz',strength=.5,rot=-35,cam_strength=.75); w=bpy.data.objects['WheelFrontL'].matrix_world.translation.copy(); s.render.use_motion_blur=True; s.render.motion_blur_shutter=.5; V=RW*math.radians(92)
    area(w+Vector((1.6,-1,2.6)),w,1.0,80,size_y=3); S_=wheel_setup(0.)
    def camf(u):
        setcam(w+Vector((2.15-.2*u,-1.75+.45*u,.10-.02*u)),w+Vector((0,.02+.1*u,.05)),w+Vector((.12,0,0)),58,2.0,roll=.03*math.sin(u*5)); f0=int(round(u*(N-1)))+100
        G.animation_data_clear(); 
        for k in(-1,0,1): G.location=(0,(f0-100+k)*V,0); G.keyframe_insert('location',frame=f0+k)
        spin(S_,f0,lambda f:f*V/RW)
        nt=s.world.node_tree; nt.nodes[s.world['mp']].inputs['Rotation'].default_value=(0,0,math.radians(-35+u*46)); s.frame_set(f0)
    P=dict(a=lambda:None)
if shot in('top','orbit'):
    world_color(s,(0,0,0),0); m,b=principled('floor',(.010,.010,.011),.10); CC=bpy.data.collections.new('carcol')
    for o in bpy.data.objects:
        if o.type=='MESH': CC.objects.link(o)
    FL=plane(120,(0,0,0),m); FC=bpy.data.collections.new('flc'); FC.objects.link(FL)
    def link(*ls,c=CC):
        for l in ls: l.light_linking.receiver_collection=c
if shot=='top':
    N=84; bar=area((0,0,3.0),(0,0,0),.55,420,size_y=4.4); bar2=area((0,-6,2.2),(0,0,0),5,150,size_y=1.5,color=(1,.92,.86)); f1=area((0,9,2.4),(0,0,0),6,150,size_y=1.2,color=(.8,.88,1))
    link(bar,bar2,f1); fl=spot((0,0,9),(0,0,0),900,angle=52,blend=1,radius=1.5); link(fl,c=FC)
    def camf(u):
        a=math.radians(-14+20*u); d=10.6-.6*u; setcam(Vector((math.sin(a)*.0,ctr.y,d)),Vector((0,ctr.y+.0001,.5)),Vector((0,ctr.y,1.1)),48,5); cam.rotation_mode='XYZ'; cam.rotation_euler=(0,0,a)
        y=-4.6+9.0*E3(u); bar.location=(0,y,2.9); bar.rotation_mode='XYZ'; bar.rotation_euler=(0,0,math.radians(90)); 
    P=dict(a=lambda:None)
if shot=='orbit':
    N=96; tl=area(ctr+Vector((0,-.2,3.0)),ctr+Vector((0,-.2,0)),.9,430,size_y=6.0); sl=area(ctr+Vector((-6,-5,1.9)),ctr,.6,260,size_y=3.4,color=(.82,.9,1)); rl=area(ctr+Vector((5.5,2.5,1.5)),ctr,.5,260,size_y=4.5,color=(1,.42,.36)); bk=area(ctr+Vector((0,7,2.6)),ctr+Vector((0,0,.4)),6,160,size_y=1.6,color=(1,.9,.85)); link(tl,sl,rl,bk)
    fl=spot((0,3.5,7),(0,1.5,0),700,angle=60,blend=1,radius=1.5,color=(1,.16,.13)); link(fl,c=FC)
    def camf(u):
        a=math.radians(-40+26*E3(u)); d=8.3-.7*u; c=ctr+Vector((math.sin(a)*d,-math.cos(a)*d,.02-.10*u)); setcam(c,ctr+Vector((0,-.1,.20)),ctr+Vector((-.5,-1.7,0)),36,3.2); tl.location=ctr+Vector((0,-3.4+5.6*E3(u),3.0))
    P=dict(a=lambda:None)
if rng=='info': print('N',N); sys.exit()
a,_,b=rng.partition('-'); b,_,st=b.partition(':'); fr=list(range(int(a),int(b or a)+1,int(st or 1)))
if '-' in rng and b=='999': fr=[f for f in range(int(a),N+int(st)-1,int(st))]
for f in fr:
    camf(min(1.2,f/(N-1)))
    for k,fn in P.items():
        p=f'{outdir}/{shot}_{k}_{f:04d}.{ext}'
        if not prev and os.path.exists(p): continue
        fn(); render(p)
