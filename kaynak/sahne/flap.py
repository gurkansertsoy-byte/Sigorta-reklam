import sys; sys.path.insert(0,'/opt/ad/scenes')
from lib import *
# split-flap counter. usage flap.py mode W H SPP outdir range [prev]   mode: count26 | days
mode=sys.argv[1]; W,H,SPP=map(int,sys.argv[2:5]); outdir=sys.argv[5]; rng=sys.argv[6]; prev=len(sys.argv)>7; os.makedirs(outdir,exist_ok=True)
s=reset(); setup(s,W,H,SPP,thr=.04,bounces=5,exposure=0)
if not prev: s.render.image_settings.file_format='OPEN_EXR'; s.render.image_settings.color_mode='RGB'; s.render.image_settings.color_depth='16'; s.render.image_settings.exr_codec='ZIP'
img=bpy.data.images.load('/opt/ad/tex/digits.png')
fm,b=principled('flapm',(.02,.02,.02),.42,**{'Specular IOR Level':.45}); nt=fm.node_tree; uv=node(nt,'ShaderNodeUVMap'); t=node(nt,'ShaderNodeTexImage'); t.image=img; t.interpolation='Cubic'; nt.links.new(uv.outputs[0],t.inputs[0]); nt.links.new(t.outputs['Color'],b.inputs['Base Color'])
nz=node(nt,'ShaderNodeTexNoise',in_Scale=420.); bp=node(nt,'ShaderNodeBump'); bp.inputs['Strength'].default_value=.10; bp.inputs['Distance'].default_value=.0006; tc=node(nt,'ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'],nz.inputs['Vector']); nt.links.new(nz.outputs['Fac'],bp.inputs['Height']); nt.links.new(bp.outputs[0],b.inputs['Normal'])
edge,_=principled('edge',(.035,.035,.036),.5); house,_=principled('house',(.016,.016,.018),.30,**{'Coat Weight':.4,'Coat Roughness':.15}); metal,_=principled('metal',(.55,.55,.57),.25,1.)
CW,CH=.80,1.28; GAP=.012; TH=.010; R=.045
def half(k,top,flip=False):
    """mesh of half flap; local origin at hinge, x centred; front faces -Y"""
    import bmesh
    bm=bmesh.new(); w=CW/2; h=CH/2-GAP/2; z0=GAP/2; pts=[]
    def arc(cx,cz,a0,a1,n=7): return [(cx+R*math.cos(math.radians(a0+(a1-a0)*i/n)),cz+R*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
    nt_=.052; nw=.030 # notch near hinge
    pts=[(-w+nw,z0),(w-nw,z0),(w-nw,z0+nt_),(w,z0+nt_)]+arc(w-R,z0+h-R,0,90)+arc(-w+R,z0+h-R,90,180)+[(-w,z0+nt_),(-w+nw,z0+nt_)]
    if not top: pts=[(x,-z) for x,z in pts][::-1]
    uvl=bm.loops.layers.uv.new('UVMap')
    f=[bm.verts.new((x,-TH/2,z)) for x,z in pts]; g=[bm.verts.new((x,TH/2,z)) for x,z in pts]
    F=bm.faces.new(f); B=bm.faces.new(g[::-1]); F.material_index=0; B.material_index=1; n=len(pts)
    for i in range(n): q=bm.faces.new((f[(i+1)%n],f[i],g[i],g[(i+1)%n])); q.material_index=1
    for l in F.loops:
        x,z=l.vert.co.x,l.vert.co.z; l[uvl].uv=((k+ .5 + x/CW*.995)/10, .5+z/CH*.995)
    bm.normal_update(); me=bpy.data.meshes.new(f'h{k}{top}'); bm.to_mesh(me); me.materials.append(fm); me.materials.append(edge); return me
TOP=[half(k,True) for k in range(10)]; BOT=[half(k,False) for k in range(10)]
def ob(me,x,y=0):
    o=bpy.data.objects.new('f',me); s.collection.objects.link(o); m=o.modifiers.new('b','BEVEL'); m.width=.0022; m.segments=2; m.limit_method='ANGLE'; o.location=(x,y,0); return o
XS=(-.445,.445); cells=[]
for x in XS:
    c=dict(st=ob(TOP[0],x,.012),sb=ob(BOT[0],x,.012),ff=ob(TOP[0],x,0),fb=ob(BOT[0],x,0)); cells.append(c)
    for k in range(1,5): # stack of flaps behind, gives depth on the edges
        a=ob(TOP[8],x,.012+.011*k); a.location.z=.006*k; a=ob(BOT[8],x,.012+.011*k); a.location.z=-.006*k
    bpy.ops.mesh.primitive_cylinder_add(radius=.012,depth=CW+.06,location=(x,.012,0),rotation=(0,math.radians(90),0)); bpy.context.object.data.materials.append(metal)
    for sx in(-1,1):
        bpy.ops.mesh.primitive_cube_add(size=1,location=(x+sx*(CW/2+.003),.0,0)); o=bpy.context.object; o.scale=(.026,.05,.10); o.data.materials.append(metal); mo=o.modifiers.new('b','BEVEL'); mo.width=.12; mo.segments=3
def box(sz,loc,mat,bev=.03):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.scale=sz; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(mat); m=o.modifiers.new('b','BEVEL'); m.width=bev; m.segments=4; bpy.ops.object.shade_smooth_by_angle(angle=.6); return o
# housing frame around two windows + label strip
FW,FT,FB=1.10,.80,-1.14
box((2*FW,.05,FT-FB+.0),(0,.16,(FT+FB)/2),house) # back plate
box((2*FW,.26,.12),(0,.03,FT-.0),house); box((2*FW-.02,.26,.40),(0,.015,-.905),house); box((2*FW,.26,.06),(0,.03,FB),house); 
for x in(-FW+.105,FW-.105): box((.21,.26,FT-FB),(x,.03,(FT+FB)/2),house)
box((.085,.24,FT-FB),(0,.03,(FT+FB)/2),house,.02)
lab=bpy.data.images.load('/opt/ad/tex/'+('lbl_sirket' if mode=='count26' else 'lbl_gun')+'.png'); lm,lb=principled('lab',(.02,.02,.022),.35); nt=lm.node_tree; tt=node(nt,'ShaderNodeTexImage'); tt.image=lab; tt.image.colorspace_settings.name='Non-Color'; mx=node(nt,'ShaderNodeMix'); mx.data_type='RGBA'; nt.links.new(tt.outputs['Color'],mx.inputs[0]); mx.inputs[6].default_value=(.016,.016,.018,1); mx.inputs[7].default_value=(.86,.85,.82,1); nt.links.new(mx.outputs[2],lb.inputs['Base Color'])
bpy.ops.mesh.primitive_plane_add(size=1,location=(0,-.1162,-.905),rotation=(math.radians(90),0,0)); o=bpy.context.object; o.scale=(2.0,.25,1); o.data.materials.append(lm)
world_color(s,(.003,.003,.0035),1); gm,_=principled('gl',(.010,.010,.011),.09); G=plane(60,(0,0,FB-.06),gm)
wm,_=principled('wall',(.02,.02,.022),.55); bpy.ops.mesh.primitive_plane_add(size=60,location=(0,4,10),rotation=(math.radians(90),0,0)); bpy.context.object.data.materials.append(wm)
area((-1.5,-3.2,2.9),(0,0,.1),1.6,210,size_y=.8); area((.6,-6.4,.5),(0,0,0),2.4,52,size_y=1.6); area((3.4,-2.2,.6),(0,0,-.1),.6,42,size_y=2.6,color=(.82,.9,1)); area((0,2.6,.2),(0,4,.4),2.6,110,color=(1,.05,.04),size_y=.7); area((-3.2,-.6,-.2),(0,0,-.2),.3,32,size_y=2.2,color=(1,.3,.25))
s.render.use_motion_blur=True; s.render.motion_blur_shutter=.5
# timeline: list of (frame, value) at which flip to value starts
if mode=='count26':
    T=[]; f=6.0; 
    for n in range(2,27): T.append((f,n)); u=(n-2)/24; f+=1.55+ (0 if u<.62 else (u-.62)/.38)**2.2*6.5
    N=int(f)+22; start=1; DUR=lambda n:2.6 if n<18 else 3.6 if n<24 else 5.0
else:
    vals=list(range(5,-1,-1)); start=vals[0]; T=[(12+13*i,v) for i,v in enumerate(vals[1:])]; N=12+13*5+20; DUR=lambda n:5.0
print('N',N,'last flip',T[-1])
def value(f):
    cur=start; ang=None; nxt=None
    for ft,v in T:
        if f>=ft:
            d=DUR(v)
            if f<ft+d: return cur,v,(f-ft)/d
            cur=v
    return cur,cur,0.0
def place(o,me,x,rot,f):
    o.data=me; o.rotation_mode='XYZ'; o.location=(x,0,0)
def setframe(f):
    for ci,(c,x) in enumerate(zip(cells,XS)):
        dg=(lambda v:(v//10,v%10)[ci]); cur,nxt,u=value(f); a,b=dg(cur),dg(nxt); 
        if a==b: u=0
        c['st'].data=TOP[b]; c['sb'].data=BOT[a]; c['ff'].data=TOP[a]; c['fb'].data=BOT[b]
        # flap angle 0 (up) -> 180 (down)
        for o in(c['ff'],c['fb']): o.animation_data_clear(); o.rotation_mode='XYZ'
        for k in(-1,0,1):
            c2,n2,u2=value(f+k)
            if (c2,n2)!=(cur,nxt): u2=0 if k<0 else 1
            if a==b: u2=0
            e=u2**1.7 if u2<1 else 1.0
            if a!=b and k>0 and u==0: pass
            A=math.radians(180*e)
            c['ff'].rotation_euler=(A,0,0); c['ff'].keyframe_insert('rotation_euler',frame=200+k)
            c['fb'].rotation_euler=(A-math.pi,0,0); c['fb'].keyframe_insert('rotation_euler',frame=200+k)
        e=u**1.7; c['ff'].hide_render=(a==b and False); c['fb'].hide_render=(a==b); 
        if a==b: c['fb'].hide_render=True
    s.frame_set(200)
cam=camera((0,-6,0),(0,0,-.1),50,2.8)
def camf(f):
    u=min(1.2,f/(N-1)); v=u*u*(3-2*min(u,1)); cam.location=(-.95+.75*v,-6.9+.75*u,.42-.25*v); look(cam,(0,0,-.12)); cam.data.shift_y=.0; cam.data.dof.focus_distance=(Vector(cam.location)-Vector((0,-.05,.1))).length
fr=[]
for part in (rng.split(',') if rng[0].isdigit() else []):
    a,_,b=part.partition('-'); b,_,st=b.partition(':'); st=int(st or 1); fr+=list(range(int(a),(N if b=='999' else int(b or a)+1),st))
if rng=='auto' or rng=='list': # every frame while flipping, sparse keys while holding
    act=set(); [act.update(range(int(ft)-1,int(ft+DUR(v))+2)) for ft,v in T]; fr=sorted(act|set(range(0,N+5,6))|{0,N}); print('frames',len(fr))
if rng=='list': print(fr); sys.exit()
for f in fr:
    p=f'{outdir}/{mode}_a_{f:04d}.{"png" if prev else "exr"}'
    if not prev and os.path.exists(p): continue
    camf(f); setframe(f); render(p)
