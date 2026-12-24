# Wet street with a stone kerb in front of the house / office photo. Three light layers: building lit, building dark, sky.
# usage: frontfloor.py villa|office scale spp out_prefix [ox,oy]
import sys; sys.path[:0]=['/opt/ad/scenes','/opt/ad/comp']
import numpy as np,cv2,math
NM,S,SPP,OUT=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; OX,OY=(float(v) for v in (sys.argv[5] if len(sys.argv)>5 else '0,0').split(','))
# horizon row, last photo row, camera height, distance of the building, row where the building stands
C=dict(villa=dict(hz=1514,yb=1784,h=1.42,D=10.6,base=1690),office=dict(hz=1458,yb=1744,h=2.50,D=21.5,base=1612))[NM]; HZ,SEAM,CZ,DC,BASE=C['hz'],C['yb'],C['h'],C['D'],C['base']
PW,PH,F=1296,2304,1250.; T='/opt/ad/r/ff/'; DK=F*CZ/(SEAM-HZ)-.10      # kerb front face
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def prep():
    f=np.load(f'/opt/ad/sets/{NM}_fg.npy').astype('f4'); c,a=f[:,:,:3],f[:,:,3]; L=c@np.array((.2126,.7152,.0722),'f4'); m=np.clip((c[:,:,0]-c[:,:,2]-.10)*3.2,0,1)*np.clip((L-.30)*3.,0,1)*a; m=cv2.GaussianBlur(m,(0,0),1.6); hal=np.clip(cv2.GaussianBlur(m,(0,0),60)*2.2,0,1)
    lin=lambda x:np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4).astype('f4'); on=lin(np.clip(c,0,1))*(1+2.6*m[:,:,None]*ss(.55,.95,L)[:,:,None]); cold=(c*.35+L[:,:,None]*.65)*np.array((.30,.36,.47),'f4')*(1-hal[:,:,None]*.45); off=lin(np.clip(cold*(1-m[:,:,None]*.8),0,1))
    a=a*(1-ss(BASE-4,BASE+4,np.arange(PH,dtype='f4'))[:,None])
    for n,x in(('on',on),('off',off)): cv2.imwrite(f'{T}{NM}_{n}.hdr',x[:BASE+6,:,::-1])
    cv2.imwrite(f'{T}{NM}_a.png',(np.clip(a[:BASE+6],0,1)*255).round().astype('u1'))
prep()
import bpy
from lib import *
s=reset(); setup(s,int(PW*S),int(PH*S),SPP,.012,bounces=7,film_transparent=True); s.view_settings.view_transform='Standard'; s.view_settings.look='None'; s.cycles.sample_clamp_indirect=6
W=world_color(s,(1,1,1),0.); bgn=[n for n in W.node_tree.nodes if n.type=='BACKGROUND'][0]
def link(o): s.collection.objects.link(o); return o
cd=bpy.data.cameras.new('C'); cam=link(bpy.data.objects.new('C',cd)); s.camera=cam; cd.sensor_fit='HORIZONTAL'; cd.sensor_width=36; cd.lens=F/PW*36; cd.shift_y=-(PH/2-HZ)/PW; cam.location=(0,0,CZ); cam.rotation_euler=(math.pi/2,0,0); cd.clip_start=.05; cd.clip_end=500
cd.dof.use_dof=True; cd.dof.focus_distance=DK*1.05; cd.dof.aperture_fstop=4.
P=lambda x,r,D:((x-PW/2)/F*D,D,CZ-(r-HZ)/F*D)
me=bpy.data.meshes.new('card'); R0=BASE+6; me.from_pydata([P(0,R0,DC),P(PW,R0,DC),P(PW,0,DC),P(0,0,DC)],[],[(0,1,2,3)]); uv=me.uv_layers.new()
for k,q in enumerate(((0,0),(1,0),(1,1),(0,1))): uv.data[k].uv=q
card=link(bpy.data.objects.new('card',me)); card.visible_camera=False; cm=bpy.data.materials.new('card'); me.materials.append(cm); cm.use_nodes=True; nt=cm.node_tree; nt.nodes.clear(); o_=node(nt,'ShaderNodeOutputMaterial'); im={k:bpy.data.images.load(f'{T}{NM}_{k}.hdr') for k in('on','off')}; ti=node(nt,'ShaderNodeTexImage'); ti.image=im['on']; ta=node(nt,'ShaderNodeTexImage'); ta.image=bpy.data.images.load(f'{T}{NM}_a.png'); ta.image.colorspace_settings.name='Non-Color'; em=node(nt,'ShaderNodeEmission'); nt.links.new(ti.outputs[0],em.inputs[0]); mx=node(nt,'ShaderNodeMixShader'); nt.links.new(ta.outputs[0],mx.inputs[0]); nt.links.new(node(nt,'ShaderNodeBsdfTransparent').outputs[0],mx.inputs[1]); nt.links.new(em.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],o_.inputs[0])
# street
ga=wet_asphalt('ga',puddle=.47,scale=1.0 if NM=='villa' else .72,base=(.020,.021,.023),dry_rough=.32,wet_rough=.030,bump=.40); nt=ga.node_tree; Lk=nt.links.new; pb=nt.nodes['Principled BSDF']; out=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0]
gl=node(nt,'ShaderNodeBsdfAnisotropic') if hasattr(bpy.types,'ShaderNodeBsdfAnisotropic') else node(nt,'ShaderNodeBsdfGlossy'); gl.inputs['Color'].default_value=(.94,.98,1.0,1); Lk(pb.inputs['Normal'].links[0].from_socket,gl.inputs['Normal']); Lk(pb.inputs['Roughness'].links[0].from_socket,gl.inputs['Roughness'])
geo=node(nt,'ShaderNodeNewGeometry'); sep=node(nt,'ShaderNodeSeparateXYZ'); Lk(geo.outputs['Position'],sep.inputs[0]); mr=node(nt,'ShaderNodeMapRange'); mr.interpolation_type='SMOOTHSTEP'; Lk(sep.outputs['Y'],mr.inputs['Value'])
for k,v in (('From Min',DK*.33),('From Max',DK),('To Min',.07),('To Max',.34)): mr.inputs[k].default_value=v
mg=node(nt,'ShaderNodeMixShader'); Lk(mr.outputs[0],mg.inputs[0]); Lk(pb.outputs[0],mg.inputs[1]); Lk(gl.outputs[0],mg.inputs[2]); Lk(mg.outputs[0],out.inputs[0])
vo=[n for n in nt.nodes if n.type=='TEX_VORONOI'][0]; bw=node(nt,'ShaderNodeSeparateColor'); Lk(vo.outputs['Color'],bw.inputs[0]); mm=node(nt,'ShaderNodeMapRange'); Lk(bw.outputs[0],mm.inputs['Value']); mm.inputs['From Min'].default_value=.35; mm.inputs['To Min'].default_value=.45; mm.inputs['To Max'].default_value=3.6; sc=node(nt,'ShaderNodeVectorMath'); sc.operation='SCALE'; Lk(pb.inputs['Base Color'].links[0].from_socket,sc.inputs[0]); Lk(mm.outputs[0],sc.inputs['Scale']); Lk(sc.outputs[0],pb.inputs['Base Color'])
bpy.ops.mesh.primitive_grid_add(x_subdivisions=1,y_subdivisions=1,size=1,location=(0,0,0)); G=bpy.context.object; G.scale=(40,DK+.02,1); G.location=(0,(DK+.02)/2,0); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); G.data.materials.append(ga); G.location=(0,(DK+.02)/2,0)
for v in G.data.vertices: v.co.x+=OX; v.co.y+=OY      # shifts the texture, not the street
G.location.x-=OX; G.location.y-=OY
# kerb: granite blocks with open joints
gr,gb_=principled('granite',(.15,.148,.142),.34); nt=gr.node_tree; tc=node(nt,'ShaderNodeTexCoord'); n1=node(nt,'ShaderNodeTexNoise',in_Scale=170.,in_Detail=4.); nt.links.new(tc.outputs['Object'],n1.inputs['Vector']); n2=node(nt,'ShaderNodeTexNoise',in_Scale=5.,in_Detail=5.); nt.links.new(tc.outputs['Object'],n2.inputs['Vector']); cr=node(nt,'ShaderNodeMix'); cr.data_type='RGBA'; ml=node(nt,'ShaderNodeMath'); ml.operation='MULTIPLY_ADD'; nt.links.new(n1.outputs['Fac'],ml.inputs[0]); ml.inputs[1].default_value=1.6; ml.inputs[2].default_value=-.35; nt.links.new(ml.outputs[0],cr.inputs[0]); cr.inputs[6].default_value=(.045,.045,.046,1); cr.inputs[7].default_value=(.24,.235,.225,1); nt.links.new(cr.outputs[2],gb_.inputs['Base Color']); rr=node(nt,'ShaderNodeMapRange'); nt.links.new(n2.outputs['Fac'],rr.inputs['Value']); rr.inputs['From Min'].default_value=.35; rr.inputs['From Max'].default_value=.65; rr.inputs['To Min'].default_value=.12; rr.inputs['To Max'].default_value=.45; nt.links.new(rr.outputs[0],gb_.inputs['Roughness']); bp=node(nt,'ShaderNodeBump'); bp.inputs['Distance'].default_value=.002; bp.inputs['Strength'].default_value=.5; nt.links.new(n1.outputs['Fac'],bp.inputs['Height']); nt.links.new(bp.outputs[0],gb_.inputs['Normal'])
KH=.115 if NM=='villa' else .15; KD=.17 if NM=='villa' else .30; Rn=np.random.default_rng(7); x=-DK*.62; ks=1.0
while x<DK*.62:
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x+ks/2,DK+KD/2,KH/2-.03)); o=bpy.context.object; o.scale=(ks-.008,KD,KH+.06); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); b=o.modifiers.new('b','BEVEL'); b.width=.011; b.segments=4; o.data.materials.append(gr); o.location.z+=Rn.normal(0,.0015); o.rotation_euler=(Rn.normal(0,.004),Rn.normal(0,.002),Rn.normal(0,.0016)); [setattr(p,'use_smooth',True) for p in o.data.polygons]; x+=ks
# leaves and twigs left by the storm
R=np.random.default_rng(23)
def leaf(r):
    n=22; t=np.arange(n)/n*2*np.pi; w=r*.46*(np.sin(t))*(1-.35*np.cos(t)); l=r*np.cos(t); l=l+R.normal(0,.02*r,n); w=w*(1+R.normal(0,.07,n)); c=R.uniform(.6,2.2)/r*R.choice([-1,1]); z=c*w*w+R.uniform(-.8,.8)/r*l*l*.35; v=np.r_[np.c_[l,w,z],np.c_[l*.45,w*.12,z*.2+.0004]]; f=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(range(n,2*n))]; return v,f
def lay(nm,mat,N,r0,r1):
    V,Fc,k=[],[],0
    for _ in range(N):
        v,f=leaf(R.uniform(r0,r1)); q=v@np.array(Euler((R.normal(0,.10),R.normal(0,.10),R.uniform(0,6.28))).to_matrix()).T; q[:,2]-=q[:,2].min()-.0012; y=DK-abs(R.normal(0,.55)) if R.random()<.62 else R.uniform(DK*.36,DK*.95); q[:,0]+=R.uniform(-.52,.52)*DK; q[:,1]+=min(y,DK-.03); V.append(q); Fc+=[tuple(i+k for i in g) for g in f]; k+=len(v)
    me=bpy.data.meshes.new(nm); me.from_pydata(np.concatenate(V).tolist(),[],Fc); me.update(); o=link(bpy.data.objects.new(nm,me)); me.materials.append(mat); [setattr(p,'use_smooth',True) for p in me.polygons]
for i,(c,n) in enumerate((((.17,.085,.018),26),((.085,.050,.016),30),((.050,.060,.016),20))): m_,_=principled(f'leaf{i}',c,.30); lay(f'leaf{i}',m_,n if NM=='villa' else n//2,.026,.052)
r=s.render; r.use_border=True; r.use_crop_to_border=False; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=0,1,0,1-(SEAM-34)/PH; r.image_settings.file_format='OPEN_EXR'; r.image_settings.color_mode='RGBA'; r.image_settings.color_depth='32'
for p in('on','off','sky'):
    ti.image=im['on' if p=='on' else 'off']; em.inputs[1].default_value=0. if p=='sky' else 1.; bgn.inputs[1].default_value=1. if p=='sky' else 0.; render(f'{OUT}_{p}.exr')
