import sys; sys.path.insert(0,'/opt/ad/scenes')
from logo3d import *
# end card: glossy black studio, logo standing on a mirror floor, light sweep
W,H,SPP=map(int,sys.argv[1:4]); outdir=sys.argv[4]; rng=sys.argv[5]; prev=len(sys.argv)>6; os.makedirs(outdir,exist_ok=True)
s=reset(); setup(s,W,H,SPP,thr=.03,bounces=6,exposure=0)
if not prev: s.render.image_settings.file_format='OPEN_EXR'; s.render.image_settings.color_mode='RGB'; s.render.image_settings.color_depth='16'; s.render.image_settings.exr_codec='ZIP'
root,(d,rim,w,t)=build_logo(); x0,x1=root['tx']; y0,y1=root['ty']; print('text',x0,x1,y0,y1)
SC=.5; cx=(-1.035+x1)/2; root.scale=(SC,)*3; root.rotation_euler=(math.radians(90),0,0); root.location=(-cx*SC,0,1.035*SC+.0)
N=104; world_color(s,(.002,.002,.0025),1)
fm,fb=principled('floor',(.006,.006,.007),.085); FL=plane(80,(0,0,0),fm)
bm,_=principled('back',(.012,.012,.013),.6); bpy.ops.mesh.primitive_plane_add(size=80,location=(0,9,20),rotation=(math.radians(90),0,0)); bpy.context.object.data.materials.append(bm)
C=(0,0,1.035*SC)
key=area((-2.6,-3.4,3.0),C,1.2,130,size_y=2.4); fill=area((3.2,-3.0,1.2),C,.8,45,size_y=2.4,color=(.85,.92,1)); top=area((0,.2,3.4),C,3.4,70,size_y=.5); glow=area((0,6.0,.6),(0,9,1.6),3.2,150,color=(1,.045,.04),size_y=1.0); rimr=area((2.8,1.6,1.4),C,.4,60,size_y=2,color=(1,.2,.15)); riml=area((-2.8,1.6,1.4),C,.4,60,size_y=2)
bar=area((-3,-1.9,1.0),(0,0,.52),.16,95,size_y=2.2)
SM=lambda u:u*u*(3-2*u)
cam=camera((0,-7.6,.92),(0,0,.86),50,4.0)
def camf(u):
    v=1-(1-min(u,1))**2.2; cam.location=(.5*(1-v),-8.75+.42*v+.25*u,.74+.10*v); look(cam,(0,0,.60)); cam.data.shift_y=-.235; cam.data.dof.focus_distance=(Vector(cam.location)-Vector((0,0,.55))).length
    x=-3.6+7.4*SM(min(1,u*1.75)); bar.location=(x,-2.0,1.1); look(bar,(x*.45,0,.52),0)
a,_,b=rng.partition('-'); b,_,st=b.partition(':'); fr=list(range(int(a),int(b or a)+1,int(st or 1)))
if b=='999': fr=[f for f in range(int(a),N+int(st)-1,int(st))]
for f in fr:
    p=f'{outdir}/logo_a_{f:04d}.{"png" if prev else "exr"}'
    if not prev and os.path.exists(p): continue
    camf(f/(N-1)); render(p)
