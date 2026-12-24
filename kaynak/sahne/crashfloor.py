# Wet road in front of the crash photo: asphalt, puddles, broken glass and plastic, ray traced with the photo as the reflected scene.
# usage: crashfloor.py scale spp out_prefix
import sys; sys.path[:0]=['/opt/ad/scenes','/opt/ad/comp']
import numpy as np,cv2,math,os
S,SPP,OUT=float(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; OX,OY=(float(v) for v in (sys.argv[4] if len(sys.argv)>4 else '0,0').split(','))
PW,PH,SEAM,HZ,F,CZ=1843,2304,1614,1115,2600.,.90      # plate size, last photo row, horizon row, focal length in px, camera height
T='/opt/ad/r/cf/'
def prep():
    a=cv2.imread('/opt/ad/sets/crash2_x4.png')[:,:,::-1].astype('f4')/255; a=cv2.resize(a,(PW,1544),interpolation=cv2.INTER_AREA); p=np.zeros((SEAM,PW,3),'f4'); p[70:]=a; p[:70]=cv2.GaussianBlur(a[:70][::-1],(0,0),6)
    def polym(ps): m=np.zeros((SEAM,PW),'u1'); cv2.fillPoly(m,[np.round((np.array(ps)*1.8+(0,70))*8).astype('i4')],255,cv2.LINE_AA,3); return m.astype('f4')/255
    L=polym([(-20,276),(90,277),(190,284),(262,300),(308,330),(338,385),(368,450),(392,497),(425,480),(500,478),(508,500),(440,540),(470,640),(466,760),(440,870),(-20,870)]); R=polym([(1040,298),(940,330),(860,372),(760,430),(690,508),(628,505),(626,545),(668,560),(676,590),(600,640),(566,700),(572,790),(600,850),(690,870),(1040,870)])
    m=np.maximum(L,R); cv2.imwrite(T+'cars.png',np.dstack([(p[:,:,::-1]*255),cv2.GaussianBlur(m,(0,0),1.5)*255]).round().astype('u1'))
    w=1-cv2.dilate(m,np.ones((25,25))); lin=np.where(p<=.04045,p/12.92,((p+.055)/1.055)**2.4); n=cv2.GaussianBlur(lin*w[:,:,None],(0,0),70)/(cv2.GaussianBlur(w,(0,0),70)[:,:,None]+1e-4); far=lin*w[:,:,None]+n*(1-w[:,:,None])
    lu=far.mean(2); hot=np.clip((lu-.62)/.3,0,1); hot[:900]=0; far=far*(1+7*cv2.GaussianBlur(hot,(0,0),2)[:,:,None]); cv2.imwrite(T+'far.hdr',far[:,:,::-1].astype('f4'))
prep()
import bpy
from lib import *
s=reset(); setup(s,int(PW*S),int(PH*S),SPP,.012,bounces=8,film_transparent=True); s.view_settings.view_transform='Standard'; s.view_settings.look='None'
s.cycles.sample_clamp_indirect=4; world_color(s,(.30,.33,.37),1.)
def link(o): s.collection.objects.link(o); return o
# camera: level, horizon at the photo's horizon
cd=bpy.data.cameras.new('C'); cam=link(bpy.data.objects.new('C',cd)); s.camera=cam; cd.sensor_fit='HORIZONTAL'; cd.sensor_width=36; cd.lens=F/PW*36; cd.shift_y=-(PH/2-HZ)/PW; cam.location=(0,0,CZ); cam.rotation_euler=(math.pi/2,0,0); cd.clip_start=.05; cd.clip_end=500
cd.dof.use_dof=True; cd.dof.focus_distance=4.6; cd.dof.aperture_fstop=2.4
def emi(name,path,alpha):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); o=node(nt,'ShaderNodeOutputMaterial'); t=node(nt,'ShaderNodeTexImage'); t.image=bpy.data.images.load(path); t.extension='EXTEND'; e=node(nt,'ShaderNodeEmission'); nt.links.new(t.outputs[0],e.inputs[0])
    if alpha: x=node(nt,'ShaderNodeMixShader'); nt.links.new(t.outputs[1],x.inputs[0]); nt.links.new(node(nt,'ShaderNodeBsdfTransparent').outputs[0],x.inputs[1]); nt.links.new(e.outputs[0],x.inputs[2]); nt.links.new(x.outputs[0],o.inputs[0])
    else: nt.links.new(e.outputs[0],o.inputs[0])
    return m
def card(x0,x1,D,mat,r0=0,r1=SEAM):
    P=lambda x,r:((x-PW/2)/F*D,D,CZ-(r-HZ)/F*D); me=bpy.data.meshes.new('card'); me.from_pydata([P(x0,r1),P(x1,r1),P(x1,r0),P(x0,r0)],[],[(0,1,2,3)]); uv=me.uv_layers.new(); 
    for k,(x,r) in enumerate(((x0,r1),(x1,r1),(x1,r0),(x0,r0))): uv.data[k].uv=(x/PW,1-r/SEAM)
    o=link(bpy.data.objects.new('card',me)); me.materials.append(mat); o.visible_camera=False; return o
cars=emi('cars',T+'cars.png',True); card(0,742,4.06,cars); card(742,935,4.69,cars); card(935,PW,4.5,cars); card(-1600,PW+1600,60.,emi('far',T+'far.hdr',False),-600,HZ+45)
def box(sz,loc,mat):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.scale=sz; o.data.materials.append(mat); o.visible_camera=False; return o
blk,_=principled('blk',(.004,.004,.005),.6); X=lambda x,D:(x-PW/2)/F*D
box((2.4,3.4,1.),(X(742,4.06)-1.2,4.10+1.7,.15+.5),blk); box((.19,.62,.62),(X(792,4.69),4.70+.31,.315),blk)      # body and front wheel of the dark car
box((2.6,2.2,1.),(X(1240,4.5)+1.3,4.56+1.1,.24+.5),blk); box((.2,.6,.6),(X(1130,4.9),4.93+.30,.30),blk)           # body and front wheel of the white car
box((2.6,2.6,.5),(X(742,4.06)-1.3,4.80+1.3,.25),blk); box((2.4,2.2,.5),(X(1240,4.5)+1.2,5.0+1.1,.25),blk)      # nothing bright shows through under the cars
# ground: the asphalt of the other car shots plus a water film that mirrors more towards the photo, so the light carries over
ga=wet_asphalt('ga',puddle=.455,scale=1.0,base=(.020,.021,.024),dry_rough=.33,wet_rough=.030,bump=.42); nt=ga.node_tree; Lk=nt.links.new; pb=nt.nodes['Principled BSDF']; out=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0]
gl=node(nt,'ShaderNodeBsdfAnisotropic') if hasattr(bpy.types,'ShaderNodeBsdfAnisotropic') else node(nt,'ShaderNodeBsdfGlossy'); gl.inputs['Color'].default_value=(.92,.97,1.0,1); Lk(pb.inputs['Normal'].links[0].from_socket,gl.inputs['Normal']); Lk(pb.inputs['Roughness'].links[0].from_socket,gl.inputs['Roughness'])
geo=node(nt,'ShaderNodeNewGeometry'); sep=node(nt,'ShaderNodeSeparateXYZ'); Lk(geo.outputs['Position'],sep.inputs[0]); mr=node(nt,'ShaderNodeMapRange'); mr.interpolation_type='SMOOTHSTEP'; Lk(sep.outputs['Y'],mr.inputs['Value'])
for k,v in (('From Min',2.0),('From Max',4.9),('To Min',.05),('To Max',.46)): mr.inputs[k].default_value=v
mx=node(nt,'ShaderNodeMixShader'); Lk(mr.outputs[0],mx.inputs[0]); Lk(pb.outputs[0],mx.inputs[1]); Lk(gl.outputs[0],mx.inputs[2]); Lk(mx.outputs[0],out.inputs[0])
vo=[n for n in nt.nodes if n.type=='TEX_VORONOI'][0]; bw=node(nt,'ShaderNodeSeparateColor'); Lk(vo.outputs['Color'],bw.inputs[0]); mm=node(nt,'ShaderNodeMapRange'); Lk(bw.outputs[0],mm.inputs['Value']); mm.inputs['From Min'].default_value=.35; mm.inputs['To Min'].default_value=.45; mm.inputs['To Max'].default_value=3.6
sc=node(nt,'ShaderNodeVectorMath'); sc.operation='SCALE'; Lk(pb.inputs['Base Color'].links[0].from_socket,sc.inputs[0]); Lk(mm.outputs[0],sc.inputs['Scale']); Lk(sc.outputs[0],pb.inputs['Base Color'])
G=plane(40,(OX,5.5+OY,0),ga)
for x,z,c,e in((958,1.55,(1,.62,.30),46),(890,1.50,(1,.78,.55),20),(1028,2.9,(1,.10,.05),20)): area((X(x,30.),30.,z),(X(x,30.)*.3,3.,0),.3,e,c,shape='DISK',name='amb')
# debris -------------------------------------------------------------
R=np.random.default_rng(11)
def rot(a,b,c): return np.array(Euler((a,b,c)).to_matrix())
def shard(n,r,th,asp=1.):
    """broken plastic: jagged outline, gently curved skin, uneven thickness"""
    n=int(n)*3; an=(np.arange(n)+R.uniform(-.38,.38,n))/n*2*np.pi; k=R.uniform(0,6.28,3); rr=r*(.72+.14*np.cos(2*an+k[0])+.12*np.cos(3*an+k[1])+R.normal(0,.055,n)); rr=np.where(R.random(n)<.16,rr*.80,rr); p=np.c_[np.cos(an)*rr*asp**.5,np.sin(an)*rr/asp**.5]; q=p*.52; c=R.choice([-1,1])*R.uniform(.10,.24)/r; h=lambda a:c*(a[:,0]**2-.4*a[:,1]**2)*.5+R.uniform(-.12,.12)*a[:,0]
    up=lambda a,dz:np.c_[a,h_(a)+dz]; a1,a2=R.uniform(-.10,.10),c*.5; h_=lambda a:a2*(a[:,0]**2-.4*a[:,1]**2)+a1*a[:,0]; z=np.zeros((1,2)); v=np.r_[up(p*.985,th/2),up(q,th/2),up(z,th/2),up(p,-th/2),up(q,-th/2),up(z,-th/2)]; f=[]; m=2*n+1
    for i in range(n): j=(i+1)%n; f+=[(i,j,n+j,n+i),(n+i,n+j,2*n),(m+i,m+n+i,m+n+j,m+j),(m+n+i,m+2*n,m+n+j),(i,m+i,m+j,j)]
    return v,f
def cube(q): v=np.array([(x,y,z) for x in(-1,1) for y in(-1,1) for z in(-1,1)],'f8')*q*.5*(R.uniform(.6,1.25,(8,3))); return v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
def stone(q):
    t=(1+5**.5)/2; v=np.array([(-1,t,0),(1,t,0),(-1,-t,0),(1,-t,0),(0,-1,t),(0,1,t),(0,-1,-t),(0,1,-t),(t,0,-1),(t,0,1),(-t,0,-1),(-t,0,1)],'f8'); v=v/np.linalg.norm(v[0])*q*.5*R.uniform(.7,1.25,(12,1))*np.array([R.uniform(.8,1.3),R.uniform(.7,1.),R.uniform(.45,.8)])
    return v,[(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]
def scatter(name,mat,items,bev,seg=2,sub=0):
    V,Fc,k=[],[],0
    for (v,f),(x,y),tilt in items:
        q=v@rot(R.normal(0,tilt),R.normal(0,tilt),R.uniform(0,6.28)).T; q[:,2]-=q[:,2].min()+.0004; q[:,0]+=x; q[:,1]+=y; V.append(q); Fc+=[tuple(i+k for i in g) for g in f]; k+=len(v)
    me=bpy.data.meshes.new(name); me.from_pydata(np.concatenate(V).tolist(),[],Fc); me.update(); o=link(bpy.data.objects.new(name,me)); me.materials.append(mat)
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=seg; b.limit_method='ANGLE'
    if name[:2] in('sh','bi','re','ch'): [setattr(p,'use_smooth',True) for p in me.polygons]; e_=o.modifiers.new('e','EDGE_SPLIT'); e_.split_angle=.6
    if sub: u=o.modifiers.new('s','SUBSURF'); u.levels=u.render_levels=sub; [setattr(p,'use_smooth',True) for p in me.polygons]
    return o
def spot_(kind):      # where the pieces lie: a band along the cars, thickest between them, thinning out towards the camera
    u=R.random()
    if u<.42: x,y=R.normal(X(925,4.7),.13),4.66-abs(R.normal(0,.22))
    elif u<.64: x,y=R.uniform(X(150,4.0),X(800,4.0)),3.98-abs(R.normal(0,.20))
    elif u<.80: x,y=R.uniform(X(1010,4.6),X(1700,4.5)),4.46-abs(R.normal(0,.20))
    else: x,y=R.normal(-.05,.62),R.uniform(2.5,4.3)
    return x,y
pl,_=principled('plastic',(.006,.006,.007),.34); pl2,_=principled('plastic2',(.012,.0125,.014),.52); gm,_=principled('glassy',(.80,.93,.90),.04,0,**{'Transmission Weight':.86,'IOR':1.5}); st,_=principled('stone',(.045,.043,.041),.32); re_,_=principled('red',(.55,.02,.012),.10,0,**{'Transmission Weight':.45}); ch,_=principled('chrome',(.62,.64,.67),.16,1.)
D=[scatter('glass',gm,[(cube(R.uniform(.0028,.0075)),spot_(0),.5) for _ in range(1500)],0),
   scatter('stones',st,[(stone(R.uniform(.005,.022)**1.),spot_(1),.4) for _ in range(700)],0,sub=1),
   scatter('sh1',pl,[(shard(R.integers(4,7),R.uniform(.010,.040),R.uniform(.002,.0032),R.uniform(1,2.4)),spot_(2),.10) for _ in range(96)],.0004),
   scatter('sh2',pl2,[(shard(R.integers(5,8),R.uniform(.03,.062),R.uniform(.002,.0032),R.uniform(1,2.6)),spot_(2),.08) for _ in range(16)],.0005),
   scatter('big',pl,[(shard(8,.115,.0035,2.3),(X(345,4.),3.86),.04),(shard(7,.085,.0032,2.0),(X(650,4.),3.93),.05),(shard(7,.070,.003,2.4),(X(935,4.6),4.55),.05),(shard(7,.075,.003,2.0),(X(1345,4.4),4.32),.05),(shard(6,.060,.003,2.4),(X(500,3.6),3.46),.05)],.0006),
   scatter('red',re_,[(shard(3,R.uniform(.008,.022),.0025,1.3),spot_(3),.14) for _ in range(34)],.0004),
   scatter('chr',ch,[(shard(4,R.uniform(.02,.045),.0022,R.uniform(4,8)),spot_(4),.06) for _ in range(7)],.0006)]
r=s.render; r.use_border=True; r.use_crop_to_border=False; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=(0,1,1-1960/PH,1-1520/PH) if S<1 and SPP<40 else (0,1,0,1-1500/PH) if S<1 else (240/PW,1620/PW,1-2230/PH,1-1500/PH)   # full size: only what the film can see
r.image_settings.file_format='OPEN_EXR'; r.image_settings.color_mode='RGBA'; r.image_settings.color_depth='32'
render(OUT+'_a.exr')
G.is_holdout=True; s.cycles.samples=max(24,SPP//4); s.cycles.use_denoising=False; render(OUT+'_m.exr')      # coverage of the debris alone
