# film 14: a tower crane that really turns, drawn with the camera of the photo of the building site and laid between the neighbouring houses and the building.
#   vinc.py outdir name frames(a-b[:step]) W H SPP mood(gun|firtina)      picture i: angle, trolley and rope from yol(name,i/60) ; RGBA PNG, straight colours (view "Standard")
#   frames 'sabit': the mast with its foot and its shadow on the earth ({name}_sabit.png, once) ; the numbered pictures hold only what moves
import sys; sys.path[:0]=['/opt/ad/scenes','/opt/ad/comp']
from lib import *
from olcu14 import F as F_,CX,CY,PW,PH,H0,VINC as MAST,Z      # the camera of the plate, place of the mast (right, away) and height of the jib, storeys of the house
def tup(a,b,r,mat,kare=False):
    a,b=Vector(a),Vector(b); d=b-a; bpy.ops.mesh.primitive_cube_add(size=1) if kare else bpy.ops.mesh.primitive_cylinder_add(radius=1,depth=1,vertices=8); o=bpy.context.object; o.scale=(r*2,r*2,d.length) if kare else (r,r,d.length); o.location=(a+b)/2; o.rotation_mode='QUATERNION'; o.rotation_quaternion=d.to_track_quat('Z','Y'); o.data.materials.append(mat); return o
def kutu(c,s,mat): bpy.ops.mesh.primitive_cube_add(size=1,location=c); o=bpy.context.object; o.scale=s; o.data.materials.append(mat); return o
def birles(L,ad):
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active=L[0]; bpy.ops.object.join(); o=bpy.context.object; o.name=ad; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); return o
def kur(yuklu=True):      # in a storm nothing hangs on the hook, the trolley stands near the mast and the jib turns freely with the wind
    sari,_=principled('sari',(.80,.42,.015),.45); koyu,_=principled('koyu',(.05,.05,.055),.5); gri,_=principled('gri',(.36,.35,.33),.85); cam_,_=principled('cam',(.02,.03,.04),.08); celik,_=principled('celik',(.10,.10,.11),.4); ahsap,_=principled('ahsap',(.42,.24,.09),.7)
    mx,my,hz=MAST; w=.85; L=[]
    for sx in(-w,w):
        for sy in(-w,w): L.append(tup((sx,sy,.5),(sx,sy,hz-1.),.085,sari,True))
    kai=kutu((mx,my,.35),(5.2,5.2,.7),principled('kaide',(.33,.32,.30),.9)[0]); kai.name='kaide'; kai.rotation_euler=(0,0,math.radians(40))      # concrete foot
    n=int((hz-1)/1.7); h=(hz-1.)/n
    for i in range(n):
        z0,z1=i*h,(i+1)*h
        for k,(p,q) in enumerate((((-w,-w),(w,-w)),((w,-w),(w,w)),((w,w),(-w,w)),((-w,w),(-w,-w)))):
            L.append(tup((*p,z1),(*q,z1),.035,sari)); a,b=(p,q) if (i+k)%2 else (q,p); L.append(tup((*a,z0),(*b,z1),.035,sari))
    mast=birles(L,'mast'); mast.location=(mx,my,0)
    # everything that turns, the jib along +X
    R=[]; bpy.ops.mesh.primitive_cylinder_add(radius=1.25,depth=.7,vertices=32,location=(0,0,-.6)); o=bpy.context.object; o.data.materials.append(koyu); R.append(o)
    R.append(kutu((0,0,.1),(2.1,2.1,.8),sari)); T=7.2
    for sx in(-.8,.8):
        for sy in(-.8,.8): R.append(tup((sx,sy,.4),(0,sy*.25,T),.085,sari,True))
    for z in(2.,3.6,5.2):
        k=1-z/T; e=[(-.8*k,-.8*k-.2*(1-k)),(.8*k,-.8*k-.2*(1-k)),(.8*k,.8*k+.2*(1-k)),(-.8*k,.8*k+.2*(1-k))]; [R.append(tup((*e[i],z),(*e[(i+1)%4],z),.04,sari)) for i in range(4)]
    R.append(kutu((1.5,-1.75,-.15),(1.86,1.26,1.9),cam_)); R.append(kutu((1.5,-1.75,.86),(2.05,1.45,.14),sari)); R.append(kutu((1.5,-1.75,-.95),(1.98,1.38,.55),sari)); R.append(kutu((.62,-1.75,-.15),(.50,1.38,2.),sari)); [R.append(kutu((x,y,-.05),(.07,.07,1.85),koyu)) for x in(1.62,2.43) for y in(-2.38,-1.12)]
    J=31.; m=22; d=J/m; yy=.62; zt=1.15; z0=.35      # jib: two chords below, one above
    for sy in(-yy,yy): R.append(tup((1.,sy,z0),(1+J,sy,z0),.075,sari,True))
    R.append(tup((1.,0,z0+zt),(1+J-d,0,z0+zt),.075,sari,True))
    for i in range(m):
        x0,x1=1+i*d,1+(i+1)*d; xm=(x0+x1)/2; R.append(tup((x1,-yy,z0),(x1,yy,z0),.03,sari)); R.append(tup((x0,-yy if i%2 else yy,z0),(x1,yy if i%2 else -yy,z0),.025,sari))
        for sy in(-yy,yy):
            R.append(tup((x0,sy,z0),(xm,0,z0+zt),.032,sari))
            R.append(tup((xm,0,z0+zt),(x1,sy,z0),.032,sari))
    G=11.
    for sy in(-.7,.7): R.append(tup((-1.,sy,z0),(-1-G,sy,z0),.10,sari,True)); R.append(tup((-1.,sy,z0+1.05),(-1-G,sy,z0+1.05),.025,sari)); [R.append(tup((-1-G*k/6,sy,z0),(-1-G*k/6,sy,z0+1.05),.025,sari)) for k in range(7)]
    for k in range(9): R.append(tup((-1-G*k/8,-.7,z0),(-1-G*k/8,.7,z0),.04,sari))
    for k in range(4): R.append(kutu((-G+.1-k*.48+.9,0,-.55),(.42,1.35,2.5),gri))
    R.append(kutu((-5.2,0,.85),(1.7,1.1,.95),koyu))
    for x in(12.5,24.): R.append(tup((0,0,T),(1+x,0,z0+zt),.045,celik))
    for sy in(-.6,.6): R.append(tup((0,0,T),(-G+.6,sy,z0),.045,celik))
    don=birles(R,'don'); don.location=(mx,my,hz)
    ar=birles([kutu((0,0,0),(1.5,1.35,.30),koyu)],'araba'); ar.parent=don; ha=birles([tup((-.18,-.18,0),(-.18,-.18,-1),.022,celik),tup((.18,.18,0),(.18,.18,-1),.022,celik)],'halat'); ha.parent=don
    Y=[kutu((0,0,-.35),(.42,.22,.7),sari),tup((0,0,-.7),(0,0,-1.05),.07,koyu)]
    if yuklu: Y+=[tup((0,0,-.7),(-1.5,0,-2.3),.018,celik),tup((0,0,-.7),(1.5,0,-2.3),.018,celik)]+[kutu((0,0,-2.42-k*.16),(4.2,1.2,.13),ahsap) for k in range(5)]
    yk=birles(Y,'yuk'); yk.parent=don; return don,ar,ha,yk
def tepe(t):
    """height of the house at second t of the opening (ten storeys, one every 5/24 s ; the same times as in sahne14.durum)"""
    k=t*24/5; i=int(max(0,min(9,k))); return Z[i]+(Z[i+1]-Z[i])*min(1,max(0,k-i))
def yol(ad,t):
    """angle of the jib (degrees, 0 = to the right, 90 = away from the camera), distance of the trolley, length of the rope, angle of the load"""
    if ad=='gun':      # time-lapse: quick swings, to and fro, never quite still ; the load always hangs a storey or two above the newest slab
        P=((-.4,170.),(.35,162.),(1.05,204.),(1.75,176.),(2.45,205.),(3.2,197.)); i=max(0,min(len(P)-2,sum(t>=p[0] for p in P)-1)); (a,x),(b,y)=P[i],P[i+1]; u=min(1,max(0,(t-a)/(b-a))); u=u*u*(3-2*u); g=x+(y-x)*u; h=MAST[2]-3.4-(tepe(t)+5.2+1.8*math.sin(t*3.4+1)); return g,17+5*math.sin(t*2.6),max(3.5,h),g*.6
    return 190+5.5*math.sin(t*.8+.3)+.7*math.sin(t*5.1),6.5,3.2+.05*math.sin(t*4),(190+22*math.sin(t*1.3))*1.
if __name__=='__main__':
    out,ad,rng,W,H,SPP,hava=sys.argv[1:8]; W,H,SPP=int(W),int(H),int(SPP); os.makedirs(out,exist_ok=True); s=reset(); setup(s,W,H,SPP,thr=.06,bounces=3,film_transparent=True); s.view_settings.view_transform='Standard'; s.view_settings.look='None'
    don,ar,ha,yk=kur(hava=='gun'); mx,my,hz=MAST
    d=bpy.data.cameras.new('C'); c=bpy.data.objects.new('C',d); s.collection.objects.link(c); s.camera=c; c.location=(0,0,H0); c.rotation_euler=(math.radians(90),0,0); d.sensor_fit='HORIZONTAL'; d.sensor_width=36; d.lens=F_/PW*36; d.shift_x=(PW/2-CX)/PW; d.shift_y=(CY-PH/2)/PW; d.clip_end=500
    sabit=rng=='sabit'; mst=[o_ for o_ in bpy.data.objects if o_.name=='mast' or o_.name.startswith('kaide')]; [setattr(o_,'hide_render',(o_ in mst)!=sabit) for o_ in bpy.data.objects if o_.type=='MESH']
    gun=hava=='gun'; world_color(s,(.42,.58,.85) if gun else (.17,.20,.25),.95 if gun else 1.0)
    l=bpy.data.lights.new('S','SUN'); l.energy=3.4 if gun else .25; l.angle=math.radians(.6 if gun else 40); l.color=(1.,.94,.84) if gun else (.8,.9,1.); o=bpy.data.objects.new('S',l); s.collection.objects.link(o); o.rotation_euler=Vector((.62,.55,-.62)).to_track_quat('-Z','Y').to_euler()
    g=bpy.ops.mesh.primitive_plane_add(size=600,location=(0,60,0)); g=bpy.context.object; g.data.materials.append(principled('yer',(.20,.135,.095),.95)[0]); g.is_shadow_catcher=True; g.hide_render=not sabit      # its shadow on the earth
    r=s.render; r.use_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=0,1,1-2000/PH,1      # below that is the fence
    if sabit: r.filepath=f'{out}/{ad}_sabit.png'; bpy.ops.render.render(write_still=True); print('RENDERED',r.filepath,flush=True); sys.exit()
    a,_,b=rng.partition('-'); b,_,st=b.partition(':'); a,b=int(a),int(b or a); r.use_motion_blur=True; r.motion_blur_shutter=.55; r.border_min_x,r.border_min_y,r.border_max_y=(250/PW,1-1760/PH,1-180/PH) if gun else (330/PW,1-800/PH,1-180/PH); s.cycles.use_denoising=False; s.cycles.use_adaptive_sampling=False
    for i in range(a-1,b+2):      # keys for every picture: with them the quick swings get their motion blur
        g,x,r,y=yol(ad,i/60); don.rotation_euler=(0,0,math.radians(g)); ar.location=(x,0,.12); ha.location=(x,0,0); ha.scale=(1,1,r); yk.location=(x,0,-r); yk.rotation_euler=(0,0,math.radians(y-g))
        for o,k in ((don,'rotation_euler'),(ar,'location'),(ha,'location'),(ha,'scale'),(yk,'location'),(yk,'rotation_euler')): o.keyframe_insert(k,frame=i)
    for i in range(a,b+1,int(st or 1)):
        p=f'{out}/{ad}_{i:04d}.png'
        if os.path.exists(p): continue
        s.frame_set(i); t=time.time(); s.render.filepath=p; bpy.ops.render.render(write_still=True); print('RENDERED',p,'%.1fs'%(time.time()-t),flush=True)
