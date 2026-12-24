import sys; sys.path.insert(0,'/opt/ad/scenes')
from lib import *
import os
import numpy as np, bmesh
from mathutils import kdtree
view=sys.argv[1]; W,H,SPP=map(int,sys.argv[2:5]); outdir=sys.argv[5]; rngs=sys.argv[6]; prev=len(sys.argv)>7; os.makedirs(outdir,exist_ok=True); NH=230000
rng=np.random.default_rng(7)
s=reset(); setup(s,W,H,SPP,thr=.05,exposure=0,bounces=8)
if not prev: s.render.image_settings.file_format='OPEN_EXR'; s.render.image_settings.color_mode='RGB'; s.render.image_settings.color_depth='16'; s.render.image_settings.exr_codec='ZIP'
def ell(c,r,rot=(0,0,0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=24,radius=1,location=c,rotation=rot); o=bpy.context.object; o.scale=r; return o
def capsule(a,b,ra,rb,n=9): 
    a,b=Vector(a),Vector(b); return [ell(a.lerp(b,i/(n-1)),(ra+(rb-ra)*i/(n-1),)*3) for i in range(n)]
P=[ell((0,0,.118),(.083,.074,.108)),ell((0,-.006,.150),(.070,.062,.075)),ell((0,-.018,.274),(.084,.074,.076)),ell((0,-.045,.262),(.058,.052,.050))]
for sx in(-1,1):
    P+=[ell((sx*.064,-.004,.340),(.031,.017,.031),(0,sx*.35,0))]
    P+=capsule((sx*.070,-.012,.196),(sx*.112,-.070,.112),.034,.033)
    P+=capsule((sx*.050,-.030,.050),(sx*.088,-.150,.046),.046,.041)
    P+=[ell((sx*.094,-.178,.058),(.041,.026,.054),(0,sx*.18,0))]
bpy.ops.object.select_all(action='DESELECT')
for o in P: o.select_set(True)
bpy.context.view_layer.objects.active=P[0]; bpy.ops.object.join(); body=bpy.context.object; body.name='body'
bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
m=body.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=.0042; bpy.ops.object.modifier_apply(modifier='r')
m=body.modifiers.new('s','SMOOTH'); m.factor=.5; m.iterations=9; bpy.ops.object.modifier_apply(modifier='s'); bpy.ops.object.shade_smooth()
skin,_=principled('skin',(.30,.17,.085),1); body.data.materials.clear(); body.data.materials.append(skin)
# ---- fur
me=body.data; me.calc_loop_triangles(); nv=len(me.vertices); co=np.empty(nv*3,'f4'); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); no=np.empty(nv*3,'f4'); me.vertices.foreach_get('normal',no); no=no.reshape(-1,3)
nt=len(me.loop_triangles); T=np.empty(nt*3,'i4'); me.loop_triangles.foreach_get('vertices',T); T=T.reshape(-1,3); A=np.linalg.norm(np.cross(co[T[:,1]]-co[T[:,0]],co[T[:,2]]-co[T[:,0]]),axis=1); 
f=rng.choice(nt,NH,p=A/A.sum()); u=rng.random((NH,2)); fl=u.sum(1)>1; u[fl]=1-u[fl]; b=np.stack([1-u.sum(1),u[:,0],u[:,1]],1)
root=(co[T[f]]*b[:,:,None]).sum(1); nor=(no[T[f]]*b[:,:,None]).sum(1); nor/=np.linalg.norm(nor,axis=1,keepdims=True)
def inell(c,r): return (((root-np.array(c))/np.array(r))**2).sum(1)<1
muz=inell((0,-.092,.254),(.041,.034,.031)); sole=np.zeros(NH,bool); ear=np.zeros(NH,bool)
for sx in(-1,1):
    sole|=inell((sx*.096,-.203,.058),(.030,.012,.040)); ear|=inell((sx*.064,-.022,.340),(.020,.012,.020))
eye=np.zeros(NH,bool)
for sx in(-1,1): eye|=inell((sx*.031,-.088,.291),(.0115,.016,.0115))
nose=inell((0,-.100,.272),(.016,.016,.011)); keep=~(eye|nose); 
root,nor,muz,sole,ear=[a[keep] for a in(root,nor,muz,sole,ear)]; n=len(root)
L=np.full(n,.0165)*rng.uniform(.75,1.2,n); L[muz]=.0052; L[sole]=.0032; L[ear]=.006
face=(root[:,1]<-.05)&(root[:,2]>.235)&~muz; L[face]*=.62
nc=n//60; ci=rng.choice(n,nc,replace=False); kd=kdtree.KDTree(nc)
for i,c in enumerate(ci): kd.insert(root[c],i)
kd.balance(); near=np.array([kd.find(r)[1] for r in root]); C=ci[near]
cd=nor[ci]+rng.normal(0,.42,(nc,3)); cd[:,2]-=.30; cd/=np.linalg.norm(cd,axis=1,keepdims=True); d=cd[near]; d=np.where((muz|sole)[:,None],nor+rng.normal(0,.3,(n,3)),d); d/=np.linalg.norm(d,axis=1,keepdims=True)
a1=np.cross(cd,np.array([.3,.5,.8])); a1/=np.linalg.norm(a1,axis=1,keepdims=True); a2=np.cross(cd,a1); ph=rng.uniform(0,6.28,nc)[near]+rng.normal(0,.35,n); turns=rng.uniform(.7,1.5,nc)[near]*6.28; hand=rng.choice([-1,1],nc)[near]
NP=9; t=np.linspace(0,1,NP); pts=np.zeros((n,NP,3),'f4'); cr=np.where(muz|sole|ear,.0002,.0034)*rng.uniform(.7,1.25,n)
for k,tt in enumerate(t):
    conv=(root[C]-root)*(tt**1.3*.62)[...] if False else (root[C]-root)*(tt**1.3*.62)
    conv[muz|sole]=0; ang=ph+turns*tt*hand; e=tt**.8; pts[:,k]=root+nor*(.0025*min(tt*4,1))+d*(L*tt)[:,None]+conv+((a1[near]*(np.cos(ang)-np.cos(ph))[:,None]+a2[near]*(np.sin(ang)-np.sin(ph))[:,None])*(cr*e)[:,None])+rng.normal(0,.00025,(n,3))*tt
cu=bpy.data.hair_curves.new('fur'); cu.add_curves([NP]*n); cu.attributes['position'].data.foreach_set('vector',pts.reshape(-1)); rad=np.tile(np.array([1,1,1,.95,.9,.8,.65,.45,.2]),n)*.000085*max(1,(230000/NH)**.5); at=cu.attributes.get('radius') or cu.attributes.new('radius','FLOAT','POINT'); at.data.foreach_set('value',rad.astype('f4'))
base=np.array([.50,.315,.165]); col=np.tile(base,(n,1))*(1+rng.normal(0,.10,(nc,1))[near]); col[muz]=(.80,.66,.47); col[sole]=(.74,.58,.40); col[ear]=(.70,.52,.34)
ca=cu.attributes.new('hc','FLOAT_COLOR','CURVE'); ca.data.foreach_set('color',np.concatenate([np.clip(col,0,1),np.ones((n,1))],1).astype('f4').reshape(-1))
hm=bpy.data.materials.new('hair'); hm.use_nodes=True; nt_=hm.node_tree; nt_.nodes.clear(); o_=node(nt_,'ShaderNodeOutputMaterial'); h=node(nt_,'ShaderNodeBsdfHairPrincipled'); h.model='CHIANG'; h.parametrization='COLOR'; at_=node(nt_,'ShaderNodeAttribute'); at_.attribute_name='hc'; nt_.links.new(at_.outputs['Color'],h.inputs['Color']); h.inputs['Roughness'].default_value=.42; h.inputs['Radial Roughness'].default_value=.55; h.inputs['Random Roughness'].default_value=.2; nt_.links.new(h.outputs[0],o_.inputs[0]); cu.materials.append(hm)
fo=bpy.data.objects.new('fur',cu); s.collection.objects.link(fo); s.cycles_curves.shape='RIBBONS' if hasattr(s,'cycles_curves') else None
# ---- eyes, nose, mouth, bow
em,_=principled('eye',(.012,.006,.003),.06,**{'Coat Weight':1.}); nm,nb=principled('nose',(.075,.030,.016),.42,**{'Sheen Weight':.4})
w=node(nm.node_tree,'ShaderNodeTexWave',in_Scale=260.); bp=node(nm.node_tree,'ShaderNodeBump'); bp.inputs['Strength'].default_value=.6; bp.inputs['Distance'].default_value=.0006; tc=node(nm.node_tree,'ShaderNodeTexCoord'); nm.node_tree.links.new(tc.outputs['Object'],w.inputs['Vector']); nm.node_tree.links.new(w.outputs['Fac'],bp.inputs['Height']); nm.node_tree.links.new(bp.outputs[0],nb.inputs['Normal'])
def add(o,mat): o.data.materials.append(mat); 
for sx in(-1,1):
    o=ell((sx*.031,-.0905,.291),(.0092,)*3); add(o,em); bpy.ops.object.shade_smooth()
o=ell((0,-.1205,.2700),(.0148,.0078,.0096)); add(o,nm); bpy.ops.object.shade_smooth()
def nose():
    """satin stitch: some thirty threads laid side by side over a small pad"""
    g=np.random.default_rng(21); tm,_=principled('thread',(.050,.020,.011),.48,**{'Sheen Weight':.25,'Specular IOR Level':.4}); c=bpy.data.curves.new('ns','CURVE'); c.dimensions='3D'; c.bevel_depth=.00060; c.bevel_resolution=2; c.materials.append(tm)
    top=lambda x:.2700+.0100*(1-(abs(x)/.0162)**3.4)**.6; bot=lambda x:.2700-.0112*(1-(abs(x)/.0162)**1.45)**.85; Y=lambda x,z:-.1205-.0092*max(1-(x/.0176)**2-((z-.2700)/.0132)**2,0)**.5
    def line(P,r=1.,cyc=False):
        sp=c.splines.new('POLY'); sp.points.add(len(P)-1); sp.use_cyclic_u=cyc
        for i,p in enumerate(P): sp.points[i].co=(*p,1); sp.points[i].radius=r
    for x in np.arange(-.0144,.0145,.00090):
        a,b=top(x)+g.normal(0,.0001),bot(x)+g.normal(0,.0001); line([(x+g.normal(0,.00005),Y(x,z)+g.normal(0,.00005),z) for z in np.linspace(a,b,11)])
    th=np.linspace(0,2*math.pi,72,endpoint=False); O=[]
    for q in th:
        x=.0150*math.cos(q); z=top(x) if math.sin(q)>=0 else bot(x); w=abs(math.sin(q))**.5; z=.2700+(z-.2700)*(w if abs(x)>.0135 else 1); O.append((x,Y(x,z)+.0002,z))
    O=np.array(O); O=(np.roll(O,1,0)+O*2+np.roll(O,-1,0))/4; line([tuple(p) for p in O],1.25,True)
    s.collection.objects.link(bpy.data.objects.new('ns',c))
nose()
def stitch(ps,r=.00115):
    c=bpy.data.curves.new('m','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=3; sp=c.splines.new('NURBS'); sp.points.add(len(ps)-1); sp.use_endpoint_u=True; sp.order_u=3
    for i,p in enumerate(ps): sp.points[i].co=(*p,1)
    q=bpy.data.objects.new('m',c); s.collection.objects.link(q); c.materials.append(nm)
stitch([(0,-.1275,.262),(0,-.1300,.252),(0,-.1290,.244)]); 
for sx in(-1,1): stitch([(0,-.1290,.244),(sx*.008,-.1280,.2385),(sx*.018,-.1225,.2400),(sx*.0245,-.1150,.2465)])
# ---- grosgrain ribbon bow, tied by hand: two loops, two tails and a wrapped, pleated knot
s01=lambda x:(lambda q:q*q*(3-2*q))(min(1.,max(0.,x))); CR=[]
rib,rb=principled('ribbon',(.36,.006,.013),.56,**{'Sheen Weight':.45,'Sheen Roughness':.45,'Specular IOR Level':.30})
RIBC=dict(close=.9,frame=.5,wide=.22)[view]
def _rib():
    nt=rib.node_tree; um=node(nt,'ShaderNodeUVMap'); um.uv_map='m'; un=node(nt,'ShaderNodeUVMap'); un.uv_map='n'; wv=node(nt,'ShaderNodeTexWave',in_Scale=330.); nt.links.new(um.outputs[0],wv.inputs['Vector'])
    cr=node(nt,'ShaderNodeValToRGB'); e=cr.color_ramp.elements; k=RIBC; e[0].color=(.300-.100*k,.0058-.0028*k,.0118-.0048*k,1); e[1].color=(.300+.100*k,.0058+.0027*k,.0118+.0047*k,1); nt.links.new(wv.outputs['Fac'],cr.inputs['Fac'])
    sx=node(nt,'ShaderNodeSeparateXYZ'); nt.links.new(un.outputs[0],sx.inputs[0]); a=node(nt,'ShaderNodeMath'); a.operation='MULTIPLY_ADD'; a.inputs[1].default_value=2; a.inputs[2].default_value=-1; nt.links.new(sx.outputs['Y'],a.inputs[0]); b=node(nt,'ShaderNodeMath'); b.operation='ABSOLUTE'; nt.links.new(a.outputs[0],b.inputs[0])
    ed=node(nt,'ShaderNodeValToRGB'); q=ed.color_ramp; q.elements[0].position=.86; q.elements[0].color=(1,1,1,1); q.elements[1].position=.885; q.elements[1].color=(.42,.42,.42,1); z=q.elements.new(.915); z.color=(.42,.42,.42,1); z=q.elements.new(.935); z.color=(1,1,1,1); nt.links.new(b.outputs[0],ed.inputs['Fac'])
    mx=node(nt,'ShaderNodeVectorMath'); mx.operation='MULTIPLY'; nt.links.new(cr.outputs[0],mx.inputs[0]); nt.links.new(ed.outputs[0],mx.inputs[1]); nt.links.new(mx.outputs[0],rb.inputs['Base Color'])
    bp=node(nt,'ShaderNodeBump'); bp.inputs['Strength'].default_value=.55*RIBC; bp.inputs['Distance'].default_value=.00016; nt.links.new(wv.outputs['Fac'],bp.inputs['Height']); nz=node(nt,'ShaderNodeTexNoise',in_Scale=120.); nt.links.new(um.outputs[0],nz.inputs['Vector']); b2=node(nt,'ShaderNodeBump'); b2.inputs['Strength'].default_value=.25; b2.inputs['Distance'].default_value=.0012; nt.links.new(nz.outputs[0],b2.inputs['Height']); nt.links.new(bp.outputs[0],b2.inputs['Normal']); nt.links.new(b2.outputs[0],rb.inputs['Normal'])
_rib()
def strip(fn,nu,nv,lu,lv,par,tf=lambda u,v:u):
    """a strip of cloth: fn(u 0..1, v -1..1) gives the point; lu, lv = real length and width (m), so the weave keeps its size"""
    V=[fn(i/nu,2*j/nv-1) for i in range(nu+1) for j in range(nv+1)]; F=[(i*(nv+1)+j,(i+1)*(nv+1)+j,(i+1)*(nv+1)+j+1,i*(nv+1)+j+1) for i in range(nu) for j in range(nv)]
    me=bpy.data.meshes.new('rb'); me.from_pydata(V,[],F); me.update(); A,B=me.uv_layers.new(name='m'),me.uv_layers.new(name='n')
    for l in me.loops: i,j=divmod(l.vertex_index,nv+1); A.data[l.index].uv=(tf(i/nu,2*j/nv-1)*lu,j/nv*lv); B.data[l.index].uv=(i/nu,j/nv)
    me.materials.append(rib); [setattr(p,'use_smooth',True) for p in me.polygons]; o=bpy.data.objects.new('rb',me); s.collection.objects.link(o); o.parent=par
    q=o.modifiers.new('t','SOLIDIFY'); q.thickness=.0007; q.offset=0; q=o.modifiers.new('s','SUBSURF'); q.levels=0; q.render_levels=1; CR.append(o); return o
def loop(sx,X,Wd,rise,drop,ph,par):
    def fn(u,v):
        c=.5-.5*math.cos(2*math.pi*u); fr=u<.5; o=s01(c*1.25); hw=(.0056+(Wd-.0056)*o**.85)*(1-.17*s01((c-.70)/.30)); pl=1-s01(c*.95); sg=-1 if fr else 1
        x=.0040+X*c**.92+.0016*math.cos(math.pi*1.1*v+ph)*c; y=-.0150*math.sin(2*math.pi*u)*c**.45*(1 if fr else .7)
        f=(.0021*math.cos(math.pi*(2.6*v+ph))+.0012*math.cos(math.pi*(4.7*v-1.7*ph)))*pl+.0010*math.sin(5*c+2.4*v+3*ph)*c; y+=sg*(f+.0024*(1-v*v)*c*math.sin(math.pi*min(1,2*u if fr else 2-2*u)))+.0040*v*c
        z=hw*v+(0 if fr else .0055*s01((u-.5)*3)*o)-drop*c**1.7+rise*c; return (sx*x,y,z)
    strip(fn,96,30,X*2.15,Wd*2,par)
def tail(sx,ang,Ln,Wd,ph):
    cut=lambda u,v:u*(1-.17*(1-abs(v)))
    def fn(u,v):
        u=cut(u,v); t=u*Ln; a=ang+.16*math.sin(2.6*u+ph)*u; o=s01(u*2.7); hw=.0050+(Wd-.0050)*o; pl=1-s01(u*1.6)
        y=-.0010-.0032*math.sin(5.2*u+ph)*u-(.0018*math.cos(math.pi*(2.3*v+ph))+.0010*math.cos(math.pi*(4.1*v-ph)))*pl+.0034*v*math.sin(3.4*u+.6*ph)*u-.0012*(1-v*v)*u
        return (sx*(.0026+math.sin(a)*t+math.cos(a)*hw*v),-.0945+y,.1940-math.cos(a)*t+math.sin(a)*hw*v)
    strip(fn,72,24,Ln,Wd*2,None,cut)
def knot(par):
    def fn(u,v):
        th=2*math.pi*u+math.pi; e=1-.24*abs(v)**4; pr=.0011*math.cos(math.pi*(2.2*v+.4))+.0006*math.cos(math.pi*(4.6*v+1.1+.3*math.sin(th))); return ((.0082+.0008*math.cos(2*th))*v+.0007*math.sin(th+1),-.0036-(.0080*e+pr)*math.cos(th),(.0113*e+pr*.7)*math.sin(th)+.0009*v)
    strip(fn,64,28,.060,.0164,par)
BW=bpy.data.objects.new('BW',None); s.collection.objects.link(BW); BW.location=(0,-.0945,.198); BW.rotation_euler=(math.radians(-9),math.radians(2.5),0)
loop(1,.0560,.0225,-.001,.0045,.35,BW); loop(-1,.0590,.0235,.000,.0060,.85,BW); knot(BW); tail(1,math.radians(23),.074,.0165,.5); tail(-1,math.radians(29),.081,.0170,1.7)
# ---- set: linen bed + wooden blocks
def linen():
    m,b=principled('linen',(.80,.77,.73),.85,**{'Sheen Weight':.35}); nt=m.node_tree; tc=node(nt,'ShaderNodeTexCoord'); w1=node(nt,'ShaderNodeTexWave',in_Scale=420.); w2=node(nt,'ShaderNodeTexWave',in_Scale=420.); w2.bands_direction='Y'; nt.links.new(tc.outputs['Object'],w1.inputs['Vector']); nt.links.new(tc.outputs['Object'],w2.inputs['Vector']); a=node(nt,'ShaderNodeMath'); a.operation='ADD'; nt.links.new(w1.outputs['Fac'],a.inputs[0]); nt.links.new(w2.outputs['Fac'],a.inputs[1]); bp=node(nt,'ShaderNodeBump'); bp.inputs['Strength'].default_value=.35; bp.inputs['Distance'].default_value=.0005; nt.links.new(a.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],b.inputs['Normal']); return m
bpy.ops.mesh.primitive_grid_add(x_subdivisions=420,y_subdivisions=420,size=2.6,location=(0,.55,0)); bed=bpy.context.object; v=bed.data.vertices; c=np.empty(len(v)*3,'f4'); v.foreach_get('co',c); c=c.reshape(-1,3); X,Y=c[:,0],c[:,1]+.55
z=.0065*np.sin(9*X+3.1*Y+1.3*np.sin(7*Y))+.005*np.sin(-6*X+15*Y+2*np.sin(5*X))+.0035*np.sin(23*X+9*Y); dip=np.exp(-((X/.15)**2+((Y+.05)/.16)**2)); c[:,2]=z*(1-dip*.85)-.012*dip-.004; v.foreach_set('co',c.reshape(-1)); bpy.ops.object.shade_smooth(); bed.data.materials.append(linen())
def block(loc,rz,tex,size=.046):
    bpy.ops.mesh.primitive_cube_add(size=size,location=loc,rotation=(0,0,rz)); o=bpy.context.object; mo=o.modifiers.new('b','BEVEL'); mo.width=.0028; mo.segments=4
    m,b=principled('wood',(.62,.42,.24),.5,**{'Coat Weight':.15}); nt=m.node_tree; t=node(nt,'ShaderNodeTexImage'); t.image=bpy.data.images.load(tex,check_existing=True); nt.links.new(t.outputs['Color'],b.inputs['Base Color']); o.data.materials.append(m); bpy.ops.object.shade_smooth_by_angle(angle=.6); 
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.reset(); bpy.ops.object.mode_set(mode='OBJECT'); return o
import os
if view!='frame':
    block((.205,-.115,.0245),.35,'/opt/ad/tex/block_heart.png'); block((.232,-.060,.0245),-.22,'/opt/ad/tex/block_plus.png'); block((.217,-.090,.0705),.12,'/opt/ad/tex/block_star.png')

# ---- framed photograph (unaltered print) standing behind the bear
def framed(loc,rz,tilt,w=.150,h=.136):
    root=bpy.data.objects.new('FR',None); s.collection.objects.link(root); oak,_=principled('oak',(.30,.155,.065),.42,**{'Coat Weight':.25,'Coat Roughness':.25}); mat,_=principled('mat',(.86,.85,.82),.85); m,b=principled('print',(.8,.8,.8),.35,**{'Coat Weight':.35,'Coat Roughness':.12}); nt=m.node_tree; t=node(nt,'ShaderNodeTexImage'); t.image=bpy.data.images.load('/opt/ad/tex/kids_photo.png'); t.interpolation='Cubic'; nt.links.new(t.outputs['Color'],b.inputs['Base Color'])
    B=.016; M=.012; W2,H2=w+2*M,h+2*M
    def bx(sz,l,mt,bev=.0015):
        bpy.ops.mesh.primitive_cube_add(size=1,location=l); o=bpy.context.object; o.scale=sz; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(mt); q=o.modifiers.new('b','BEVEL'); q.width=bev; q.segments=3; o.parent=root; bpy.ops.object.shade_smooth_by_angle(angle=.6); return o
    zc=B+H2/2; bx((W2+2*B,.020,B),(0,0,B/2),oak); bx((W2+2*B,.020,B),(0,0,B+H2+B/2),oak); bx((B,.020,H2),(-W2/2-B/2,0,zc),oak); bx((B,.020,H2),(W2/2+B/2,0,zc),oak); bx((W2,.004,H2),(0,.004,zc),mat,.0002)
    bpy.ops.mesh.primitive_plane_add(size=1,location=(0,.0016,zc),rotation=(math.radians(90),0,0)); p=bpy.context.object; p.scale=(w,h,1); p.data.materials.append(m); p.parent=root; root.location=loc; root.rotation_euler=(tilt,0,rz); return root
if view=='frame': framed((.222,.055,.003),math.radians(-13),math.radians(-9))
N=72
w=world_hdri(s,'lebombo',strength=.80,rot=200,cam_strength=.72); area((-.9,-.55,.75),(0,-.05,.2),.45,11,color=(1,.84,.64)); area((.75,.65,.65),(0,0,.25),.5,7,color=(1,.90,.76))
cam=camera((.10,-1.62,.33),(.022,0,.205),62,2.4); SM=lambda u:u*u*(3-2*u)
def camf(f):
    u=f/(N-1)
    if view=='wide': cam.location=(.16-.10*SM(u),-1.74+.16*u,.36-.03*u); look(cam,(.030,0,.215)); cam.data.lens=62; cam.data.dof.aperture_fstop=2.4; cam.data.dof.focus_distance=(Vector(cam.location)-Vector((0,-.10,.24))).length
    if view=='close': cam.location=(-.24+.13*SM(u),-.80+.05*u,.31); look(cam,(.004,-.06,.262)); cam.data.lens=62; cam.data.dof.aperture_fstop=2.4; cam.data.dof.focus_distance=(Vector(cam.location)-Vector((-.012,-.105,.285))).length
    if view=='frame':
        v=SM(min(1,max(0,(u-.10)/.62))); a=Vector((.045,-.98,.255)); b2=Vector((.208,-.585,.150)); cam.location=a.lerp(b2,v); ta=Vector((.075,0,.185)); tb=Vector((.217,.05,.100)); look(cam,ta.lerp(tb,v)); cam.data.lens=58; cam.data.dof.aperture_fstop=2.6; f1=(Vector(cam.location)-Vector((0,-.10,.27))).length; f2=(Vector(cam.location)-Vector((.205,.04,.09))).length; w2=SM(min(1,max(0,(u-.12)/.34))); cam.data.dof.focus_distance=f1+(f2-f1)*w2
fr=[]
a,_,b=rngs.partition('-'); b,_,st=b.partition(':'); st=int(st or 1); fr=list(range(int(a),(N+st-1 if b=='999' else int(b or a)+1),st))
for f in fr:
    p=f'{outdir}/ted{view}_a_{f:04d}.{"png" if prev else "exr"}'
    if not prev and os.path.exists(p): continue
    camf(f)
    if os.environ.get('CROP'):
        from bpy_extras.object_utils import world_to_camera_view as wc
        bpy.context.view_layer.update(); Q=[wc(s,cam,o.matrix_world@v.co) for o in CR for v in list(o.data.vertices)[::9]]+[wc(s,cam,Vector((x,-.125,z))) for x in(-.028,.028) for z in(.236,.284)]; X=[q.x for q in Q]; Z=[q.y for q in Q]; s.render.use_border=True; s.render.use_crop_to_border=False; s.render.border_min_x=max(0,min(X)-.09); s.render.border_max_x=min(1,max(X)+.09); s.render.border_min_y=max(0,min(Z)-.05); s.render.border_max_y=min(1,max(Z)+.05)
        if s.render.border_max_x-s.render.border_min_x<.03: print('SKIP',f); continue
        print('BORDER',f,s.render.border_min_x,s.render.border_max_x,s.render.border_min_y,s.render.border_max_y)
    render(p)
