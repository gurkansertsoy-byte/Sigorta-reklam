import sys; sys.path.insert(0,'/opt/ad/scenes')
from lib import *
import random, bmesh
# desk.py shot W H SPP outdir range [prev] ; shots: phone_call phone_112 phone_cam form cardback cardflip
shot=sys.argv[1]; W,H,SPP=map(int,sys.argv[2:5]); outdir=sys.argv[5]; rng=sys.argv[6]; prev=len(sys.argv)>7; os.makedirs(outdir,exist_ok=True)
s=reset(); setup(s,W,H,SPP,thr=.04,bounces=8,exposure=0)
if not prev: s.render.image_settings.file_format='OPEN_EXR'; s.render.image_settings.color_mode='RGB'; s.render.image_settings.color_depth='16'; s.render.image_settings.exr_codec='ZIP'
SM=lambda u:u*u*(3-2*u) if u<1 else 1
def rounded(w,h,r,depth,mat,bev=.0006,n=10,name='rr'):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=depth/2-bev; cu.bevel_depth=bev; cu.bevel_resolution=4; sp=cu.splines.new('POLY'); P=[]
    for cx,cy,a in((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
        for i in range(n+1): t=math.radians(a+90*i/n); P.append((cx+(r-bev)*math.cos(t),cy+(r-bev)*math.sin(t)))
    sp.points.add(len(P)-1); sp.use_cyclic_u=True
    for i,p in enumerate(P): sp.points[i].co=(*p,0,1)
    o=bpy.data.objects.new(name,cu); s.collection.objects.link(o); o.data.materials.append(mat); return o
def img_plane(tex,w,h,r,emit=0,name='img',rough=.35,**kw):
    me=bpy.data.meshes.new(name); bm=bmesh.new(); uvl=bm.loops.layers.uv.new('UVMap'); P=[]
    for cx,cy,a in((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
        for i in range(9): t=math.radians(a+90*i/8); P.append((cx+r*math.cos(t),cy+r*math.sin(t)))
    f=bm.faces.new([bm.verts.new((*p,0)) for p in P])
    for l in f.loops: l[uvl].uv=(l.vert.co.x/w+.5,l.vert.co.y/h+.5)
    bm.to_mesh(me); o=bpy.data.objects.new(name,me); s.collection.objects.link(o); m,b=principled(name,(.01,.01,.01),rough,**kw); nt=m.node_tree; t=node(nt,'ShaderNodeTexImage'); t.image=bpy.data.images.load(tex); t.interpolation='Cubic'; t.extension='EXTEND'
    if emit: nt.links.new(t.outputs['Color'],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=emit
    else: nt.links.new(t.outputs['Color'],b.inputs['Base Color'])
    me.materials.append(m); return o
def phone(tex,emit=1.0):
    root=bpy.data.objects.new('PH',None); s.collection.objects.link(root)
    fr,_=principled('frame',(.10,.10,.11),.22,1.); bk,_=principled('glassblk',(.004,.004,.005),.05,**{'Coat Weight':1.})
    a=rounded(.0716,.1476,.0118,.0080,fr,.0016,name='body'); g=rounded(.0702,.1462,.0112,.0012,bk,.0005,name='front'); g.location.z=.0038
    sc=img_plane(tex,.0660,.1430,.0092,emit,'screen',.05,**{'Coat Weight':1.,'Coat Roughness':.02}); sc.location.z=.00445
    isl=rounded(.0185,.0054,.0027,.0002,bk,.00005,name='isl'); isl.location=(0,.0655,.00452)
    for sx,y,l in((1,.022,.017),(-1,.034,.010),(-1,.016,.010)): b=rounded(.0010,l,.0004,.0030,fr,.0002,name='btn'); b.location=(sx*.0360,y,0)
    for o in(a,g,sc,isl,*[o for o in bpy.data.objects if o.name.startswith('btn')]): o.parent=root
    return root,sc
def droplets(n,area_,zf,seed=1,avoid=None,rmin=.0004,rmax=.0026,obj=None):
    r=random.Random(seed); m,b=principled('water',(1,1,1),.0,**{'Transmission Weight':1.,'IOR':1.33}); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=3,radius=1); base=bpy.data.meshes.new('dr'); bm.to_mesh(base); base.materials.append(m); [setattr(p,'use_smooth',True) for p in base.polygons]
    pts=[]
    for i in range(n*4):
        if len(pts)>=n: break
        x=r.uniform(*area_[0]); y=r.uniform(*area_[1]); q=rmin+(rmax-rmin)*r.random()**5
        if avoid and avoid(x,y,q): continue
        if any((x-a)**2+(y-b)**2<(q+c)**2*.8 for a,b,c in pts[-400:]): continue
        pts.append((x,y,q)); o=bpy.data.objects.new('dr',base); s.collection.objects.link(o); o.location=(x,y,zf(x,y)+q*.12); o.scale=(q*r.uniform(.9,1.15),q*r.uniform(.9,1.15),q*.55); o.rotation_euler=(0,0,r.uniform(0,3)); 
        if obj: o.parent=obj
    return pts
def paint_floor():
    m,b=principled('hood',(.006,.0065,.008),.30,.4,**{'Coat Weight':1.,'Coat Roughness':.03,'Coat IOR':1.6}); bpy.ops.mesh.primitive_grid_add(size=1.6,x_subdivisions=80,y_subdivisions=80); o=bpy.context.object; f=lambda x,y:-.22*(x*x)-.10*y*y
    for v in o.data.vertices: v.co.z=f(v.co.x,v.co.y)
    bpy.ops.object.shade_smooth(); o.data.materials.append(m); return f
cam=camera((0,-.3,.2),(0,0,0),60,2.8); foc=[None]
def setcam(loc,tgt,f,lens=60,fst=2.8,roll=0): cam.location=loc; look(cam,tgt,roll); cam.data.lens=lens; cam.data.dof.aperture_fstop=fst; cam.data.dof.focus_distance=(Vector(loc)-Vector(f)).length
upd=lambda f:None
if shot in('phone_call','phone_112'):
    N=66; zf=paint_floor(); root,sc=phone('/opt/ad/tex/ph_%s.png'%shot.split('_')[1],1.5 if shot=='phone_call' else 1.25); root.location=(0,0,.0045); root.rotation_euler=(0,0,math.radians(-9))
    ca,sa=math.cos(math.radians(9)),math.sin(math.radians(9)); inside=lambda x,y,q: abs(x*ca-y*sa)<.0358+q and abs(x*sa+y*ca)<.0738+q
    droplets(1500,((-.17,.17),(-.20,.42)),zf,3,inside,rmax=.0036); world_hdri(s,'hansaplatz',strength=.85,rot=60,cam_strength=.8); area((-.42,.62,.34),(0,.12,0),.5,4.2,size_y=.35,color=(.8,.88,1)); area((.34,.34,.10),(0.02,.05,0),.07,1.5,size_y=.4,color=(1,.12,.08)); area((-.30,-.05,.10),(0,.02,0),.05,.7,size_y=.4,color=(1,.12,.08))
    d2=[(.0125,.040,.0011),(-.021,-.052,.0016),(.026,-.060,.0009),(-.027,.012,.0008),(.0285,.006,.0013),(-.009,-.066,.0010)]; wm=bpy.data.materials['water']
    base=[m for m in bpy.data.meshes if m.name.startswith('dr')][0]
    for x,y,q in d2: o=bpy.data.objects.new('dp',base); s.collection.objects.link(o); o.parent=root; o.location=(x,y,.00455+q*.1); o.scale=(q,q,q*.5)
    def camf(f):
        u=f/(N-1); setcam(Vector((-.060+.045*SM(u),-.215+.025*u,.265-.028*u)),Vector((.0,-.002,0)),Vector((0,.02,.005)),54,3.6,roll=math.radians(-4+3*u))
        k=0; root.rotation_euler=(0,0,math.radians(-9+.22*k)); root.location.x=.00018*k
if shot=='phone_cam':
    N=66; root,sc=phone('/opt/ad/tex/ph_cam.png',1.0); root.rotation_euler=(math.radians(90),0,0); root.rotation_euler.rotate_axis('Z',math.radians(3))
    bg=bpy.data.images.load('/opt/ad/plates/crash2.png'); m=bpy.data.materials.new('bg'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); o_=node(nt,'ShaderNodeOutputMaterial'); e=node(nt,'ShaderNodeEmission'); e.inputs[1].default_value=.55; t=node(nt,'ShaderNodeTexImage'); t.image=bg; t.extension='EXTEND'; nt.links.new(t.outputs[0],e.inputs[0]); nt.links.new(e.outputs[0],o_.inputs[0])
    bpy.ops.mesh.primitive_plane_add(size=1,location=(.02,1.15,.03),rotation=(math.radians(90),0,0)); p=bpy.context.object; p.scale=(1.62*1024/858*.62,1.62*.62,1); p.data.materials.append(m)
    world_hdri(s,'cloudy_cliffside_road' ,strength=.35,rot=90); area((-.35,-.25,.35),(0,0,0),.2,.8,size_y=.5,color=(.86,.92,1))
    def camf(f): u=f/(N-1); setcam(Vector((-.050+.035*SM(u),-.340+.035*u,.012)),Vector((.0,0,-.006)),Vector((0,-.004,0)),62,2.2,roll=math.radians(-2.2+1.2*u)); root.location=(.0009*math.sin(f*.21),0,.0008*math.sin(f*.17+1)); root.rotation_euler=(math.radians(90),math.radians(.35*math.sin(f*.15)),math.radians(-4+.5*math.sin(f*.11)))
if shot=='form':
    N=66; m,b=principled('desk',(.012,.0115,.012),.34,**{'Coat Weight':.35,'Coat Roughness':.2}); nt=m.node_tree; nz=node(nt,'ShaderNodeTexNoise',in_Scale=900.); bp=node(nt,'ShaderNodeBump'); bp.inputs['Strength'].default_value=.25; bp.inputs['Distance'].default_value=.0003; tc=node(nt,'ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'],nz.inputs['Vector']); nt.links.new(nz.outputs['Fac'],bp.inputs['Height']); nt.links.new(bp.outputs[0],b.inputs['Normal']); plane(6,(0,0,-.0006),m)
    clip,_=principled('clip',(.030,.012,.010),.45); q=rounded(.232,.322,.008,.004,clip,.0006); q.location=(0,0,.0016)
    pg=img_plane('/opt/ad/tex/form.png',.210,.297,.0006,0,'paper',.62,**{'Sheen Weight':.1}); pg.location=(0,-.004,.0046)
    def pen():
        prof=[(0,0),(.0004,.0002),(.0006,.0028),(.0016,.0075),(.0021,.0120),(.0046,.0300),(.0052,.0420),(.0052,.0470),(.0056,.0475),(.0056,.0510),(.0052,.0515),(.0052,.1180),(.0056,.1186),(.0056,.1216),(.0047,.1222),(.0040,.1350),(.0026,.1385),(0,.1392)]
        bm=bmesh.new(); n=48; R=[]
        for r,z in prof: R.append([bm.verts.new((r*math.cos(2*math.pi*k/n),r*math.sin(2*math.pi*k/n),z)) for k in range(n)] if r>0 else [bm.verts.new((0,0,z))])
        lac,_=principled('lac',(.006,.006,.008),.12,**{'Coat Weight':1.}); chrome,_=principled('chr',(.78,.78,.80),.12,1.)
        for i in range(len(R)-1):
            a,b=R[i],R[i+1]
            for k in range(n):
                va=[a[k%len(a)],a[(k+1)%len(a)]] if len(a)>1 else [a[0]]; vb=[b[(k+1)%len(b)],b[k%len(b)]] if len(b)>1 else [b[0]]; f=bm.faces.new(va+vb); f.smooth=True; z=(prof[i][1]+prof[i+1][1])/2; f.material_index=1 if (z<.012 or .047<z<.0515 or z>.118) else 0
        me=bpy.data.meshes.new('pen'); bm.to_mesh(me); me.materials.append(lac); me.materials.append(chrome); o=bpy.data.objects.new('pen',me); s.collection.objects.link(o); c=rounded(.0024,.040,.0010,.0010,chrome,.0003,name='pclip'); c.parent=o; c.rotation_euler=(math.radians(90),0,0); c.location=(0,-.0064,.1000); return o
    pn=pen(); pn.rotation_euler=(math.radians(90),0,math.radians(148)); pn.location=(.005,-.103,.0104)
    world_hdri(s,'hansaplatz',strength=.16,rot=40); area((-.30,.30,.42),(0,-.05,0),.16,2.6,size_y=.3,color=(1,.87,.70)); area((.45,-.1,.30),(0,-.05,0),.2,.55,size_y=.5,color=(.7,.82,1))
    def camf(f): u=f/(N-1); setcam(Vector((-.105+.060*SM(u),-.290+.018*u,.165-.012*u)),Vector((.002+.012*u,-.106,.004)),Vector((.012,-.112,.006)),56,5.0,roll=math.radians(-3+2*u))
if shot in('cardback','cardback2','cardflip'):
    cm,_=principled('edge',(.85,.85,.85),.6); fm,b=principled('gl',(.007,.007,.008),.12)
    root=bpy.data.objects.new('CARD',None); s.collection.objects.link(root); c=rounded(.085,.055,.0009,.00042,cm,.00003); f=img_plane('/opt/ad/tex/card_front.png',.085,.055,.0009,0,'cf',.38,**{'Coat Weight':.25,'Coat Roughness':.22}); k=img_plane('/opt/ad/tex/card_back.png',.085,.055,.0009,0,'cb',.38,**{'Coat Weight':.25,'Coat Roughness':.22}); f.location.z=.00023; k.location.z=-.00023; k.rotation_euler=(0,math.pi,0)
    for o in(c,f,k): o.parent=root
    if shot=='cardback2':
        N=90; fm,_=principled('gl2',(.010,.0095,.0095),.30); plane(4,(0,0,0),fm); root.rotation_euler=(0,math.pi,0); root.location=(0,0,.0004); world_color(s,(.010,.010,.011),1); area((-.10,.20,.16),(0,0,0),.10,.52,size_y=.26); area((.25,-.05,.12),(0,0,0),.10,.16,size_y=.2,color=(.85,.92,1)); area((.06,.62,.16),(0,.25,0),.46,.27,size_y=.10,color=(1,.035,.028))
        def camf(f):
            u=f/(N-1); v=.72*u+.28*SM(u); p=Vector((-.018+.034*v,.008-.010*v,0)); c=setcam(p+Vector((-.012+.016*v,-.074-.006*v,.064+.006*v)),p+Vector((0,.002,0)),p+Vector((0,.0,.0004)),50,13.0,roll=math.radians(4-5*v)); s.camera.data.shift_y=.030+.120*v
    elif shot=='cardback':
        N=84; plane(4,(0,0,0),fm); root.rotation_euler=(0,math.pi,math.radians(0)); root.location=(0,0,.0004); world_color(s,(.012,.012,.013),1); area((-.10,.20,.16),(0,0,0),.10,.52,size_y=.26); area((.25,-.05,.12),(0,0,0),.10,.16,size_y=.2,color=(.85,.92,1)); area((0,.6,.12),(0,.2,0),.5,1.2,size_y=.12,color=(1,.05,.04))
        def camf(f): u=f/(N-1); v=.5*u+.5*SM(u); p=Vector((-.020+.040*v,.010-.020*v,0)); setcam(p+Vector((-.012+.018*v,-.072,.062)),p+Vector((0,.002,0)),p+Vector((0,.0,.0004)),52,8.0,roll=math.radians(5-7*v))
    else:
        N=72; plane(4,(0,0,-.036),fm); world_color(s,(.004,.004,.0045),1); area((-.13,-.22,.16),(0,0,0),.10,.60,size_y=.16); area((.20,-.16,.02),(0,0,0),.05,.20,size_y=.22,color=(.85,.92,1)); bk,_=principled('bk',(.02,.02,.021),.6); bpy.ops.mesh.primitive_plane_add(size=4,location=(0,.5,0),rotation=(math.radians(90),0,0)); bpy.context.object.data.materials.append(bk); area((0,.28,-.01),(0,.5,.03),.20,1.0,size_y=.06,color=(1,.045,.04)); s.render.use_motion_blur=True; s.render.motion_blur_shutter=.5
        ang=lambda f:(lambda u:180*(1-(1-min(1,max(0,u)))**2.6)-(8 if u>.0 else 0)*0)(f/40)
        def setrot(f): e=Euler((math.radians(90),0,0)); root.rotation_mode='QUATERNION'; a=180-ang(f)-10*min(1,f/40)*(1-.35*max(0,(f-40)/32)); q=Euler((0,0,math.radians(a))).to_quaternion()@Euler((math.radians(90),0,0)).to_quaternion(); root.rotation_quaternion=q
        def upd(f):
            root.animation_data_clear(); pq=None
            for k in(-1,0,1):
                setrot(max(0,f+k)); q=root.rotation_quaternion.copy()
                if pq is not None and q.dot(pq)<0: q=-q
                pq=q; root.rotation_quaternion=q; root.keyframe_insert('rotation_quaternion',frame=100+k)
            s.frame_set(100)
        def camf(f): u=f/(N-1); setcam(Vector((0,-.300+.022*u,.010)),Vector((0,0,.004)),Vector((0,-.001,0)),59,4.0)
fr=[]
for part in rng.split(','):
    a,_,b=part.partition('-'); b,_,st=b.partition(':'); st=int(st or 1); fr+=list(range(int(a),(N+st-1 if b=='999' else int(b or a)+1),st))
for f in fr:
    p=f'{outdir}/{shot}_a_{f:04d}.{"png" if prev else "exr"}'
    if not prev and os.path.exists(p): continue
    camf(f); upd(f); render(p)
