# folding phone in the size of the Galaxy Z Fold7 (closed 72.8 x 158.4 x 8.9 mm, open 143.2 x 158.4 x 4.2 mm, 6.5" 21:9 outside, 8" 2184x1968 inside). No lettering.
#   fold.py cam.json W H SPP outdir "0-75" [prev]      cam.json: {"K":[f,cx,cy] in pixels,"R":3x3,"t":3 (cm), "phi":[angle of the cover half per picture], "tex":"/dir/%s_%04d.png"}
# coordinates in cm: the open screen lies in the XY plane, +Z looks at the viewer, the hinge is the Y axis, the right half (with the cameras behind) never moves
import sys,json; sys.path.insert(0,'/opt/ad/scenes'); from lib import *
import bmesh
HW,HH,TH,GAP=7.16,15.84,.42,.05; AX=(0,0,GAP/2)
def outline(x0,x1,y0,y1,r,n=14):
    """corner radii r=(left bottom, right bottom, right top, left top), counter-clockwise"""
    o=[]
    for (cx,cy),q,a in (((x0,y0),r[0],180),((x1,y0),r[1],270),((x1,y1),r[2],0),((x0,y1),r[3],90)):
        mx=cx+q if cx==x0 else cx-q; my=cy+q if cy==y0 else cy-q
        for i in range(n+1): b=math.radians(a+90*i/n); o.append((mx+q*math.cos(b),my+q*math.sin(b)))
    return o
def slab(name,pts,z0,z1,mat,bevel=0.,seg=5,uv=None):
    m=bpy.data.meshes.new(name); b=bmesh.new(); lo=[b.verts.new((x,y,z0)) for x,y in pts]; hi=[b.verts.new((x,y,z1)) for x,y in pts]; b.faces.new(lo[::-1]); f=b.faces.new(hi)
    for i in range(len(pts)): j=(i+1)%len(pts); b.faces.new((lo[i],lo[j],hi[j],hi[i]))
    if uv:
        L=b.loops.layers.uv.new('uv'); u0,v0,u1,v1=uv
        for l in f.loops: l[L].uv=((l.vert.co.x-u0)/(u1-u0),(l.vert.co.y-v0)/(v1-v0))
    b.normal_update(); b.to_mesh(m); b.free(); o=bpy.data.objects.new(name,m); bpy.context.scene.collection.objects.link(o); m.materials.append(mat)
    if bevel: d=o.modifiers.new('b','BEVEL'); d.width=bevel; d.segments=seg; d.limit_method='ANGLE'; d.angle_limit=math.radians(50); d.harden_normals=True
    for p in m.polygons: p.use_smooth=len(p.vertices)==4
    return o
def screen_mat(name,strength=1.):
    """switched-off glass plus a picture that glows"""
    m,b=principled(name,(.004,.004,.005),.07,**{'Specular IOR Level':.45}); nt=m.node_tree; t=node(nt,'ShaderNodeTexImage'); t.interpolation='Cubic'; t.extension='EXTEND'; im=bpy.data.images.new(name+'_i',8,8); t.image=im; nt.links.new(t.outputs['Color'],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=strength; return m,t,b
def build():
    metal,_=principled('metal',(.055,.085,.150),.30,1.0); hing,_=principled('hinge',(.040,.062,.110),.24,1.0); bez,_=principled('bezel',(.0035,.0035,.004),.16,**{'Specular IOR Level':.45}); hole,_=principled('hole',(.001,.001,.0012),.04); ring,_=principled('ring',(.012,.012,.014),.2)
    inn,ti,bi=screen_mat('inner'); cov,tc,bc=screen_mat('cover'); R=.46; r=.10; root=bpy.data.objects.new('COVERHALF',None); bpy.context.scene.collection.objects.link(root); root.location=AX; P=[]
    b2=HH/2
    # right half: body, black rim, its half of the big screen
    slab('B',outline(.012,HW,-b2,b2,(r,R,R,r)),-TH,-.012,metal,.045); slab('Bz',outline(.012,HW-.075,-b2+.075,b2-.075,(.02,R-.07,R-.07,.02)),-.03,.004,bez,.012,3)
    X,Y=13.6/2,15.09/2; S1=slab('Bs',outline(.0,X,-Y,Y,(0.001,.25,.25,.001)),.0,.0062,inn,uv=(-X,-Y,X,Y))
    # left half (moves): same, seen from its hinge
    A=[slab('A',outline(-HW,-.012,-b2,b2,(R,r,r,R)),-TH,-.012,metal,.045),slab('Az',outline(-HW+.075,-.012,-b2+.075,b2-.075,(R-.07,.02,.02,R-.07)),-.03,.004,bez,.012,3),slab('As',outline(-X,0,-Y,Y,(.25,.001,.001,.25)),.0,.0062,inn,uv=(-X,-Y,X,Y))]
    # its outside: glass with the narrow screen (seen when the phone is closed; mirrored in x)
    cx=-HW/2; A.append(slab('Ag',outline(-HW+.06,-.05,-b2+.06,b2-.06,(R-.06,.06,.06,R-.06)),-TH-.004,-TH+.03,bez,.012,3)); w,h=6.50/2,15.17/2; q=slab('Ac',outline(cx-w,cx+w,-h,h,(.27,.27,.27,.27)),-TH-.0075,-TH,cov); A.append(q)
    me=q.data; me.uv_layers.new(name='uv'); L=me.uv_layers['uv'].data
    for p in me.polygons:
        for l in p.loop_indices: c=me.vertices[me.loops[l].vertex_index].co; L[l].uv=(1-(c.x-(cx-w))/(2*w),(c.y+h)/(2*h))
    def cam(x,y,z,s,par):
        for rr,zz,mt in((.215,0,ring),(.185,.0008*s,hole)):
            bpy.ops.mesh.primitive_cylinder_add(radius=rr,depth=.0016,vertices=48,location=(x,y,z+zz)); o=bpy.context.object; o.data.materials.append(mt)
            if par: A.append(o)
    cam(HW/2+.05,Y-.42,.0066,1,False); cam(cx,h-.42,-TH-.0080,-1,True)
    for o in A: o.parent=root; o.matrix_parent_inverse=Matrix.Translation(Vector(AX)).inverted()
    # spine: half a round bar that turns by half the angle
    n=28; pts=[(.405*math.sin(math.radians(a)),-.405*math.cos(math.radians(a))) for a in np_lin(-88,88,n)]; m=bpy.data.meshes.new('spine'); b=bmesh.new(); hh=b2-.10; lo=[b.verts.new((x,-hh,z)) for x,z in pts]; hi=[b.verts.new((x,hh,z)) for x,z in pts]
    for i in range(n-1): b.faces.new((lo[i],lo[i+1],hi[i+1],hi[i]))
    b.faces.new(lo); b.faces.new(hi[::-1]); b.normal_update(); b.to_mesh(m); b.free(); sp=bpy.data.objects.new('SPINE',m); bpy.context.scene.collection.objects.link(sp); sp.location=AX; m.materials.append(hing)
    for p in m.polygons: p.use_smooth=len(p.vertices)==4
    return root,sp,(ti,bi),(tc,bc)
def np_lin(a,b,n): return [a+(b-a)*i/(n-1) for i in range(n)]
def fold(root,sp,phi):
    """phi: 0 open flat .. 180 closed"""
    root.rotation_euler=(0,math.radians(phi),0); sp.rotation_euler=(0,math.radians(phi/2),0)
def set_cam(q,W,H):
    """pinhole camera from OpenCV values (x right, y down, z into the picture)"""
    f,cx,cy=q['K']; R=Matrix(q['R']); t=Vector(q['t']); d=bpy.data.cameras.new('C'); d.sensor_fit='HORIZONTAL'; d.sensor_width=36; d.lens=f*36/W; d.shift_x=(W/2-cx)/W; d.shift_y=(cy-H/2)/W; d.clip_start=.5; d.clip_end=500; o=bpy.data.objects.new('C',d); bpy.context.scene.collection.objects.link(o); bpy.context.scene.camera=o
    F_=Matrix(((1,0,0),(0,-1,0),(0,0,-1))); Rw=R.transposed()@F_; c=-(R.transposed()@t); o.matrix_world=Matrix.Translation(c)@Rw.to_4x4(); return o
if __name__=='__main__':
    q=json.load(open(sys.argv[1])); W,H,SPP=map(int,sys.argv[2:5]); out=sys.argv[5]; a,_,b=sys.argv[6].partition('-'); os.makedirs(out,exist_ok=True); s=reset(); setup(s,W,H,SPP,thr=.02,bounces=5,film_transparent=True)
    s.view_settings.view_transform='Standard'
    try: s.view_settings.look='None'
    except Exception: pass
    root,sp,(ti,bi),(tc,bc)=build(); set_cam(q,W,H); world_color(s,(.55,.58,.62),.55); top=area((0,22,26),(0,0,0),26,5200,color=(.93,.96,1.),size_y=14); area((-26,4,16),(0,0,0),14,900,size_y=22,color=(.95,.97,1.)); area((20,-14,10),(0,0,0),10,260,color=(1.,.96,.92))
    for j,v in enumerate(q['phi']):      # the whole movement as key frames, so that the quick part gets real motion blur
        fold(root,sp,v); root.keyframe_insert('rotation_euler',frame=j+1); sp.keyframe_insert('rotation_euler',frame=j+1)
    s.render.use_motion_blur=True; s.render.motion_blur_shutter=q.get('shutter',.5)
    for i in range(int(a),int(b or a)+1):
        p=f'{out}/{i:04d}.png'
        if os.path.exists(p): continue
        s.frame_set(min(i,len(q['phi'])-1)+1)
        for t,b_,n in((ti,bi,'inner'),(tc,bc,'cover')):
            f=q['tex']%(n,i) if q.get('tex') else ''
            if f and os.path.exists(f): im=bpy.data.images.load(f,check_existing=True); im.colorspace_settings.name='sRGB'; t.image=im; b_.inputs['Emission Strength'].default_value=q.get('glow',1.)
            else: b_.inputs['Emission Strength'].default_value=0
        s.render.filepath=p; bpy.ops.render.render(write_still=True); print('FOLD',i,flush=True)
