# film 14: the ten-storey house as a 3D model, drawn with the camera of the plate. Every state is one picture with the same camera: k storeys high (the upper two in their formwork, then bare concrete, brickwork from below), and the finished house.
#   bina.py outdir state[,state] W SPP light(gun|firtina|aksam) [map]      state: s0..s10 (k storeys ; s0: only the foundation) | f (finished) ; map: instead of the picture the order in which its parts appear (R: 0..1 within the storey, G: storey/20, B: kind)
import sys; sys.path[:0]=['/opt/ad/scenes','/opt/ad/comp']
from lib import *
import numpy as np, olcu14 as O_
from olcu14 import *
rnd=np.random.default_rng(14)
class Ag:
    """many boxes in one mesh: quick to build and quick to draw"""
    Q=((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
    def __init__(s): s.v=[]; s.f=[]
    def kutu(s,x0,x1,y0,y1,z0,z1):
        n=len(s.v); s.v+=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]; s.f+=[tuple(n+i for i in q) for q in s.Q]; return s
    def levha(s,x0,y0,x1,y1,z0,z1):
        """one thin upright pane (a single face: a ray meets the glass once)"""
        n=len(s.v); s.v+=[(x0,y0,z0),(x1,y1,z0),(x1,y1,z1),(x0,y0,z1)]; s.f.append((n,n+1,n+2,n+3)); return s
    def cubuk(s,a,b,r,k=6):
        a,b=Vector(a),Vector(b); d=(b-a).normalized(); u=d.orthogonal().normalized(); w=d.cross(u); n=len(s.v)
        for p in(a,b): s.v+=[tuple(p+r*(math.cos(6.2832*i/k)*u+math.sin(6.2832*i/k)*w)) for i in range(k)]
        s.f+=[(n+i,n+(i+1)%k,n+k+(i+1)%k,n+k+i) for i in range(k)]+[tuple(range(n+k-1,n-1,-1)),tuple(range(n+k,n+2*k))]; return s
    def ol(s,ad,mat,kat,tur,pah=0.):
        if not s.v: return None
        m=bpy.data.meshes.new(ad); m.from_pydata(s.v,[],s.f); m.update(); o=bpy.data.objects.new(ad,m); bpy.context.scene.collection.objects.link(o); m.materials.append(mat); o.rotation_euler=(0,0,math.radians(ACI)); o.location=(KOSE[0],KOSE[1],0); o['kat']=kat; o['tur']=tur
        if pah: b=o.modifiers.new('b','BEVEL'); b.width=pah; b.segments=1; b.limit_method='ANGLE'
        return o
# ---------- materials (all in metres of the house, so nothing repeats from storey to storey)
def nd(m): return m.node_tree,m.node_tree.nodes['Principled BSDF'],m.node_tree.links.new
def gurultu(nt,L,co,olcek,det=5.,r=.55,esn=(1,1,1),kay=(0,0,0)): p=node(nt,'ShaderNodeMapping'); p.inputs['Scale'].default_value=esn; p.inputs['Location'].default_value=kay; L(co,p.inputs['Vector']); n=node(nt,'ShaderNodeTexNoise',in_Scale=olcek,in_Detail=det,in_Roughness=r); L(p.outputs[0],n.inputs['Vector']); return n.outputs['Fac']
def rampa(nt,L,f,*q):
    r=node(nt,'ShaderNodeValToRGB'); e=r.color_ramp.elements
    while len(e)<len(q): e.new(.5)
    for i,(p,c) in enumerate(q): e[i].position=p; e[i].color=(*c,1) if len(c)==3 else c
    L(f,r.inputs[0]); return r.outputs[0]
def karis(nt,L,a,b,f,tip='MIX'): m=node(nt,'ShaderNodeMix'); m.data_type='RGBA'; m.blend_type=tip; (L(f,m.inputs[0]) if hasattr(f,'links') else setattr(m.inputs[0],'default_value',f)); L(a,m.inputs[6]); (L(b,m.inputs[7]) if hasattr(b,'links') else setattr(m.inputs[7],'default_value',(*b,1))); return m.outputs[2]
def beton(ad='beton',taban=(.36,.35,.33),islak=0.):
    m,b=principled(ad,taban,.86); nt,b,L=nd(m); co=node(nt,'ShaderNodeTexCoord').outputs['Object']
    g=gurultu(nt,L,co,.55,6.,.6); c=rampa(nt,L,g,(.28,tuple(x*.80 for x in taban)),(.52,taban),(.75,tuple(min(1,x*1.16) for x in taban)))
    i=gurultu(nt,L,co,9.,4.,.7); c=karis(nt,L,c,rampa(nt,L,i,(.30,(.80,.80,.80)),(.62,(1.06,1.05,1.04))),.55,'MULTIPLY')
    a=gurultu(nt,L,co,1.1,4.,.6,(3.2,3.2,.16),(7,3,1)); c=karis(nt,L,c,rampa(nt,L,a,(.40,(1,1,1)),(.66,(.70,.69,.67))),.55+.35*islak,'MULTIPLY')      # what the rain has washed down
    w=node(nt,'ShaderNodeTexBrick'); w.inputs['Scale'].default_value=1.; w.inputs['Brick Width'].default_value=1.25; w.inputs['Row Height'].default_value=2.5; w.inputs['Mortar Size'].default_value=.008; w.inputs['Mortar Smooth'].default_value=.4; w.offset=0.
    for k,v in dict(Color1=(1,1,1,1),Color2=(.95,.95,.96,1),Mortar=(.72,.71,.70,1)).items(): w.inputs[k].default_value=v
    s=node(nt,'ShaderNodeSeparateXYZ'); L(co,s.inputs[0]); q=node(nt,'ShaderNodeMath'); q.operation='ADD'; L(s.outputs[0],q.inputs[0]); L(s.outputs[1],q.inputs[1]); k=node(nt,'ShaderNodeCombineXYZ'); L(q.outputs[0],k.inputs[0]); L(s.outputs[2],k.inputs[1]); L(k.outputs[0],w.inputs['Vector']); c=karis(nt,L,c,w.outputs['Color'],.8,'MULTIPLY')
    if islak:
        z=gurultu(nt,L,co,.9,5.,.65,(1.6,1.6,.35),(2,9,4)); c=karis(nt,L,c,rampa(nt,L,z,(.36,(.42,.43,.45)),(.66,(.86,.87,.88))),islak,'MULTIPLY'); r=rampa(nt,L,z,(.36,(.16,)*3),(.66,(.62,)*3)); L(r,b.inputs['Roughness'])
    L(c,b.inputs['Base Color']); bu=node(nt,'ShaderNodeBump'); bu.inputs['Strength'].default_value=.25; bu.inputs['Distance'].default_value=.02; L(i,bu.inputs['Height']); L(bu.outputs[0],b.inputs['Normal']); return m
def tugla(islak=0.):
    m,b=principled('tugla',(.4,.15,.08),.9); nt,b,L=nd(m); co=node(nt,'ShaderNodeTexCoord').outputs['Object']; s=node(nt,'ShaderNodeSeparateXYZ'); L(co,s.inputs[0]); q=node(nt,'ShaderNodeMath'); q.operation='ADD'; L(s.outputs[0],q.inputs[0]); L(s.outputs[1],q.inputs[1]); k=node(nt,'ShaderNodeCombineXYZ'); L(q.outputs[0],k.inputs[0]); L(s.outputs[2],k.inputs[1])
    w=node(nt,'ShaderNodeTexBrick'); w.inputs['Scale'].default_value=1.; w.inputs['Brick Width'].default_value=.40; w.inputs['Row Height'].default_value=.20; w.inputs['Mortar Size'].default_value=.011; w.inputs['Mortar Smooth'].default_value=.3; w.inputs['Bias'].default_value=-.1
    for a,v in dict(Color1=(.47,.150,.066,1),Color2=(.37,.115,.055,1),Mortar=(.40,.37,.33,1)).items(): w.inputs[a].default_value=v
    L(k.outputs[0],w.inputs['Vector']); c=karis(nt,L,w.outputs['Color'],rampa(nt,L,gurultu(nt,L,co,.7,5.,.6),(.3,(.74,.72,.70)),(.68,(1.10,1.10,1.10))),.8,'MULTIPLY')
    if islak: c=karis(nt,L,c,(.55,.55,.58),islak,'MULTIPLY'); b.inputs['Roughness'].default_value=.55
    L(c,b.inputs['Base Color']); return m
def ahsap(ad,c0,c1,olcek=2.,r=.6):
    m,b=principled(ad,c0,r); nt,b,L=nd(m); co=node(nt,'ShaderNodeTexCoord').outputs['Object']; g=gurultu(nt,L,co,olcek,5.,.6,(1.,.25,1.)); L(rampa(nt,L,g,(.3,c0),(.7,c1)),b.inputs['Base Color']); return m
def siva(ad,c,leke=.06):
    m,b=principled(ad,c,.82); nt,b,L=nd(m); co=node(nt,'ShaderNodeTexCoord').outputs['Object']; g=gurultu(nt,L,co,.35,4.,.6); a=gurultu(nt,L,co,.8,4.,.6,(2.6,2.6,.14),(4,1,7)); k=1-leke; L(karis(nt,L,rampa(nt,L,g,(.3,tuple(x*k for x in c)),(.7,c)),rampa(nt,L,a,(.42,(1,1,1)),(.72,(k,k,k*.99))),.8,'MULTIPLY'),b.inputs['Base Color'])
    bu=node(nt,'ShaderNodeBump'); bu.inputs['Strength'].default_value=.08; bu.inputs['Distance'].default_value=.01; L(gurultu(nt,L,co,40.,3.,.6),bu.inputs['Height']); L(bu.outputs[0],b.inputs['Normal']); return m
def yigin():
    """loose earth mixed with gravel"""
    m,b=principled('yigin',(.21,.155,.11),.95); nt,b,L=nd(m); co=node(nt,'ShaderNodeTexCoord').outputs['Object']; c=rampa(nt,L,gurultu(nt,L,co,1.3,6.,.7),(.30,(.15,.105,.072)),(.52,(.225,.165,.118)),(.72,(.30,.24,.185)))
    c=karis(nt,L,c,rampa(nt,L,gurultu(nt,L,co,9.,4.,.75),(.34,(.62,.60,.58)),(.50,(1.,1.,1.)),(.66,(1.45,1.42,1.38))),.85,'MULTIPLY'); L(c,b.inputs['Base Color']); bu=node(nt,'ShaderNodeBump'); bu.inputs['Strength'].default_value=.9; bu.inputs['Distance'].default_value=.10; L(gurultu(nt,L,co,7.,5.,.75),bu.inputs['Height']); L(bu.outputs[0],b.inputs['Normal']); return m
# ---------- the frame of one storey
def alan(kon=True):
    """rectangles of a slab: the house itself and its balconies"""
    R=[(-.25,AX[-1]+.25,-.25,AY[-1]+.25)]
    if kon:
        for a,b in KONX: R.append((AX[a]-(KON+.25 if a==0 else 0)-(.25 if a else 0),AX[b]+.25,-KON-.25,-.25))
        for a,b in KONY: R.append((-KON-.25,-.25,AY[a]-(.25),AY[b]+.25))
    return R
def cevre(z,adim=None):
    """outer edge of a slab as a line of points, from the far end of the left-hand front around the corner to the far end of the right-hand front"""
    e=-.25; k=-KON-.25; P=[(e,AY[-1]+.25)]
    for a,b in reversed(KONY): P+=[(e,AY[b]+.25),(k,AY[b]+.25),(k,AY[a]-.25)]+([(e,AY[a]-.25)] if a else [])
    P[-1]=(k,k) if KONY[0][0]==0 else P[-1]
    for i,(a,b) in enumerate(KONX): P+=([(AX[a]-.25,e),(AX[a]-.25,k)] if a else [])+[(AX[b]+.25,k),(AX[b]+.25,e)]
    P.append((AX[-1]+.25,e)); Q=[P[0]]
    for p in P[1:]:
        if abs(p[0]-Q[-1][0])+abs(p[1]-Q[-1][1])>1e-6: Q.append(p)
    return [(x,y,z) for x,y in Q]
PERDE=((12.,18.5,9.2,9.45),(12.,18.5,14.3,14.55),(12.,12.25,9.2,14.55),(18.25,18.5,9.2,12.8),(15.1,15.3,9.2,14.4))      # lift and staircase
def karkas(j,mb):
    z0,z1=Z[j-1],Z[j]; K=Ag(); w=.25
    for x in AX:
        for y in AY: K.kutu(x-w,x+w,y-w,y+w,z0,z1-.18)
    for a in PERDE: K.kutu(*a,z0,z1-.18)
    K.ol(f'kolon{j}',mb,j,0,.012); D=Ag()
    for r in alan(): D.kutu(*r,z1-.18,z1)
    for y in AY: D.kutu(-.25,AX[-1]+.25,y-.15,y+.15,z1-.55,z1-.17)
    for x in AX: D.kutu(x-.15,x+.15,-.25,AY[-1]+.25,z1-.551,z1-.171)
    D.ol(f'doseme{j}',mb,j,1,.012)
def korkuluk(j,z,mat,mt,tur=2,kat=None,balkon=False):
    """guard rail along the open edge of the slab at height z: posts, two rails, toe board ; balkon: only around the balconies (the walls stand already)"""
    P=cevre(z); K=Ag(); T=Ag()
    for (x0,y0,_),(x1,y1,_) in zip(P,P[1:]):
        L=math.hypot(x1-x0,y1-y0)
        if balkon and min(max(x0,x1),max(y0,y1))>-.3 and (y0==y1==-.25 or x0==x1==-.25): continue
        n=max(1,round(L/1.7)); sx,sy=(x1-x0)/L,(y1-y0)/L; ix,iy=-sy*.07,sx*.07      # a hand's breadth inside the edge
        c=((AX[-1]/2,AY[-1]/2)); s=1 if (c[0]-x0)*ix+(c[1]-y0)*iy>0 else -1; ix,iy=ix*s,iy*s
        for i in range(n+1): x,y=x0+(x1-x0)*i/n+ix,y0+(y1-y0)*i/n+iy; K.cubuk((x,y,z),(x,y,z+1.12),.021,5)
        for h in(.56,1.08): K.cubuk((x0+ix,y0+iy,z+h),(x1+ix,y1+iy,z+h),.020,5)
        x0,x1,y0,y1=min(x0,x1)+ix-.012,max(x0,x1)+ix+.012,min(y0,y1)+iy-.012,max(y0,y1)+iy+.012; T.kutu(x0,x1,y0,y1,z+.01,z+.17)
    K.ol(f'kork{j}',mat,kat or j,tur); T.ol(f'etek{j}',mt,kat or j,tur)
def kalip(j,mk,mh,md,mc):
    """formwork: panels under the slab, yellow timber beams, props, panels around the columns"""
    z0,z1=Z[j-1],Z[j]; P=Ag(); H=Ag(); D=Ag(); C=Ag(); R=alan()
    for x0,x1,y0,y1 in R: P.kutu(x0,x1,y0,y1,z1-.215,z1-.183)
    for y in AY: P.kutu(-.28,AX[-1]+.28,y-.18,y+.18,z1-.58,z1-.186)
    for x in AX: P.kutu(x-.181,x+.181,-.28,AY[-1]+.28,z1-.581,z1-.187)
    e=cevre(z1)      # boards along the edge
    for (x0,y0,_),(x1,y1,_) in zip(e,e[1:]): P.kutu(min(x0,x1)-.03,max(x0,x1)+.03,min(y0,y1)-.03,max(y0,y1)+.03,z1-.26,z1+.05)
    P.ol(f'kalip{j}',mk,j,1)
    for i in range(len(AX)-1):
        for x in np.arange(AX[i]+.45,AX[i+1]-.3,.62): H.kutu(x-.04,x+.04,-KON+.1 if any(a<=i<b for a,b in KONX) else .3,AY[-1]-.2,z1-.415,z1-.216)
    for l in range(len(AY)-1):
        if any(a<=l<b for a,b in KONY): [H.kutu(-KON+.1,-.35,y-.04,y+.04,z1-.415,z1-.216) for y in np.arange(AY[l]+.3,AY[l+1]-.1,.62)]
    H.ol(f'kiris{j}',mh,j,1); x_=[-KON+.25]+[a+f for a in AX[:-1] for f in(1.25,2.5,3.75)]; y_=[-KON+.25]+[a+f for a in AY[:-1] for f in(1.2,2.4,3.6)]
    for x in x_:
        for y in y_:
            i=np.searchsorted(AX,x)-1; l=np.searchsorted(AY,y)-1
            if y<0 and not any(a<=max(i,0)<b for a,b in KONX) or x<0 and not any(a<=max(l,0)<b for a,b in KONY): continue
            if any(a[0]-.1<x<a[1]+.1 and a[2]-.1<y<a[3]+.1 for a in PERDE): continue
            D.cubuk((x,y,z0),(x,y,z0+1.55),.036,6); D.cubuk((x,y,z0+1.5),(x,y,z1-.42),.026,6); D.kutu(x-.09,x+.09,y-.09,y+.09,z0,z0+.02); D.kutu(x-.05,x+.05,y-.05,y+.05,z0+1.46,z0+1.58)
    D.ol(f'dikme{j}',md,j,1)
    for x in AX:
        for y in AY: C.kutu(x-.29,x+.29,y-.29,y+.29,z0+.02,z1-.58)
    C.ol(f'kolkal{j}',mk,j,0); B=Ag()
    for x in AX:
        for y in AY: [B.kutu(x-.335,x+.335,y-.335,y+.335,z0+h,z0+h+.075) for h in(.35,.95,1.6,2.2)]
    B.ol(f'kusak{j}',mc,j,0)
def filiz(j,md):
    B=Ag(); z=Z[j]; r=np.random.default_rng(j)
    for x in AX:
        for y in AY:
            for dx,dy in((-.18,-.18),(0,-.19),(.18,-.18),(.19,0),(.18,.18),(0,.19),(-.18,.18),(-.19,0)): h=.95+r.uniform(-.10,.10); B.cubuk((x+dx,y+dy,z-.05),(x+dx+r.normal(0,.02),y+dy+r.normal(0,.02),z+h),.017,5)
            [B.kutu(x-.2,x+.2,y-.2,y+.2,z+h,z+h+.02) for h in(.25,.5)] if 0 else None
    B.ol(f'filiz{j}',md,j,3)
# openings of the outer walls, the same in the brickwork and in the finished house: (bay, middle within the bay, width, sill, height)
def bosluk(cephe,i,j):
    kon=any(a<=i<b for a,b in (KONX if cephe=='x' else KONY)); g=(AX if cephe=='x' else AY); L=g[i+1]-g[i]
    if j==1: return [(L/2,L-1.1,.12,2.95)]
    return [(L/2,3.2,.03,2.32)] if kon else [(L/2,2.3,.85,1.5)]
def duvar(j,mt,mb,kal=.19):
    z0,z1=Z[j-1],Z[j]-.55; K=Ag(); L=Ag()
    for cephe,g in(('x',AX),('y',AY)):
        for i in range(len(g)-1):
            s0,s1=g[i]+.25,g[i+1]-.25; q=[(g[i]+m-w/2,g[i]+m+w/2,z0+a,z0+a+h) for m,w,a,h in bosluk(cephe,i,j)]; k=lambda a,b,c,d,A=K: A.kutu(a,b,-.18,-.18+kal,c,d) if cephe=='x' else A.kutu(-.18,-.18+kal,a,b,c,d)
            for a,b,c,d in q:
                k(s0,a,z0,z1); k(b,s1,z0,z1)
                if c>z0+.05: k(a,b,z0,c)
                if d<z1-.02: k(a-.0,b+.0,d+.18,z1); k(a-.2,b+.2,d,d+.18,L)
    for g,yon in((AY,'y'),(AX,'x')):      # the two fronts one does not see from outside: through the openings one sees their brickwork, not the sky
        for i in range(len(g)-1):
            a,b=g[i]+.25,g[i+1]-.25; o=[] if j==1 or (i+j)%2 else [((a+b)/2-.75,(a+b)/2+.75)]; k=lambda p,q,c,d: K.kutu(AX[-1]-.05,AX[-1]+.14,p,q,c,d) if yon=='y' else K.kutu(p,q,AY[-1]-.05,AY[-1]+.14,c,d)
            if o: (p,q),=o; k(a,p,z0,z1); k(q,b,z0,z1); k(p,q,z0,z0+.9); k(p,q,z0+2.25,z1)
            else: k(a,b,z0,z1)
    for y in(4.8,14.4,19.2): K.kutu(.3,11.9,y-.09,y+.09,z0,z1)      # partition walls further inside
    for x in(5.,15.,25.): K.kutu(x-.09,x+.09,.3,9.1,z0,z1)
    K.ol(f'duvar{j}',mt,j,4); L.ol(f'lento{j}',mb,j,4)
def malzeme(j,mt,ma,r):
    """pallets of bricks and boards that wait on the floors"""
    K=Ag(); A=Ag(); z0=Z[j-1]
    for _ in range(3): x,y=r.uniform(1.5,20),r.uniform(.8,3.2); K.kutu(x,x+1.1,y,y+1.,z0+.12,z0+r.uniform(.7,1.25)); A.kutu(x-.05,x+1.15,y-.05,y+1.05,z0,z0+.12)
    for _ in range(2): x,y=r.uniform(.8,3.),r.uniform(5.5,15); K.kutu(x,x+1.,y,y+1.1,z0+.12,z0+r.uniform(.7,1.25)); A.kutu(x-.05,x+1.05,y-.05,y+1.15,z0,z0+.12)
    K.ol(f'palet{j}',mt,j,4); A.ol(f'paleta{j}',ma,j,4)
def iskelet(k,islak=0.):
    """k storeys high: the two youngest in their formwork, two bare ones with rails, brickwork below them"""
    mb=beton(islak=islak); mt=tugla(islak); mk=ahsap('panel',(.40,.215,.085),(.52,.30,.13),2.2); mh=ahsap('kirisler',(.62,.36,.06),(.72,.45,.10),1.5); md,_=principled('dikme',(.42,.07,.025),.5); mc,_=principled('kusak',(.10,.13,.17),.45,.4); ms,_=principled('korkuluk',(.70,.40,.03),.5); mo=ahsap('etek',(.50,.33,.16),(.60,.42,.22)); mf,_=principled('filiz',(.12,.075,.055),.6,.5)
    if islak:
        for m in(mk,mh,md,mc,ms,mo,mf): b=m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value*=.5
    r=np.random.default_rng(5)
    for j in range(1,k+1):
        yas=k-j; karkas(j,mb)
        if yas<2: kalip(j,mk,mh,md,mc)
        orulu=yas>=4 or (k==N and j<=6)
        if orulu: duvar(j,mt,mb)
        if j>1: korkuluk(j,Z[j-1],ms,mo,balkon=orulu)
        if 2<=yas<7: malzeme(j,mt,mo,r)
    korkuluk(99,Z[k],ms,mo,3,k); filiz(k,mf)
def santiye():
    """foundation slab with the starter bars of the columns, site hut, pallets, timber, a heap of gravel: there from the first day"""
    mb=beton('temel',(.40,.39,.37)); mt=tugla(); mo=ahsap('kereste',(.50,.33,.16),(.62,.44,.24)); mf,_=principled('demir',(.12,.075,.055),.6,.5); bey=siva('kulube',(.66,.67,.66),.08); koy,_=principled('kulubekoyu',(.05,.07,.10),.4); cak=yigin()
    D=Ag(); D.kutu(-.9,AX[-1]+.9,-.9,AY[-1]+.9,-.05,.22); D.ol('radye',mb,0,1,.02); B=Ag(); r=np.random.default_rng(3)
    for x in AX:
        for y in AY:
            for dx,dy in((-.18,-.18),(0,-.19),(.18,-.18),(.19,0),(.18,.18),(0,.19),(-.18,.18),(-.19,0)): h=1.15+r.uniform(-.1,.1); B.cubuk((x+dx,y+dy,.1),(x+dx+r.normal(0,.02),y+dy+r.normal(0,.02),.22+h),.018,5)
    B.ol('bas',mf,0,3)
    K=Ag(); a,b=-7.4,14.6; K.kutu(a,a+2.4,b,b+6.,.15,2.75); K.ol('kulube',bey,0,5,.02); W=Ag(); W.kutu(a-.03,a+.02,b+1.2,b+2.6,1.15,2.15); W.kutu(a-.03,a+.02,b+4.,b+4.9,.28,2.3); W.kutu(a+.5,a+1.7,b-.03,b+.02,1.15,2.15); W.kutu(a-.05,a+2.45,b-.05,b+6.05,2.72,2.82); W.kutu(a,a+2.4,b,b+.3,0,.16); W.kutu(a,a+2.4,b+5.7,b+6.,0,.16); W.ol('kulubep',koy,0,5)
    T=Ag(); A=Ag()
    for x,y,h in((3.,-5.2,1.2),(4.6,-5.4,1.2),(6.2,-5.1,.8),(-6.5,3.,1.2),(-6.7,4.7,.95)): T.kutu(x,x+1.15,y,y+1.05,.14,.14+h); A.kutu(x-.04,x+1.19,y-.04,y+1.09,0,.14)
    for k in range(7): A.kutu(12.,16.,-5.4+.02*(k%2),-4.3,.12+k*.115,.12+k*.115+.10)
    for q in(12.4,15.4): A.kutu(q,q+.1,-5.5,-4.2,0,.12)
    T.ol('tuglapalet',mt,0,5); A.ol('kereste',mo,0,5); R=Ag(); [R.cubuk((19.+.03*k,-5.2+.05*(k%9),.12+.045*(k//9)),(26.+.05*(k%4),-5.1+.05*(k%9),.12+.045*(k//9)),.02,5) for k in range(45)]; R.ol('demirbag',mf,0,5)
    # a heap of excavated earth and gravel: a flat cone with a ragged foot, lumps and furrows where it has slipped
    from mathutils import noise as mn, Vector as Vc
    n=190; R=np.linspace(-1.35,1.35,n); X,Y=np.meshgrid(R,R); aa=np.arctan2(Y,X); f=lambda x,y,z,k,o=5: np.array([[mn.fractal(Vc((a_*k,b_*k,z)),1.,2.1,o) for a_,b_ in zip(p_,q_)] for p_,q_ in zip(x,y)],'f4')
    d=np.hypot(X,Y)*(1+.16*f(np.cos(aa),np.sin(aa),3.,1.1,3)); z=np.clip(1-d,0,None); z=z*.94+.06*(1-np.exp(-z*9))-.07*np.exp(-(d/.16)**2); fur=f(aa*1.0,d*.25,1.,2.6,3); z=z*(1+.10*fur)+np.clip(z*7,0,1)*(.030*f(X,Y,7.,5.)+.016*f(X,Y,2.,17.,4)); z=np.where(d<1.02,z,-.03)
    a,b=-9.3,-.6; V=[(a+2.95*x_,b+2.6*y_,1.72*z_) for x_,y_,z_ in zip(X.ravel(),Y.ravel(),z.ravel())]; me=bpy.data.meshes.new('yigin'); me.from_pydata(V,[],[(r_*n+c_,r_*n+c_+1,(r_+1)*n+c_+1,(r_+1)*n+c_) for r_ in range(n-1) for c_ in range(n-1)]); [setattr(q_,'use_smooth',True) for q_ in me.polygons]; me.materials.append(cak); o=bpy.data.objects.new('yigin',me); bpy.context.scene.collection.objects.link(o)
    o.location=(KOSE[0],KOSE[1],0); o.rotation_euler=(0,0,math.radians(ACI)); o['kat']=0; o['tur']=5
# ---------- the finished house
def seffaf(ad='korkulukcam',renk=(.80,.90,.90),yans=(.75,.07)):
    """thin glass: one sees through it (renk) and it mirrors the sky, the more the flatter one looks at it"""
    m=bpy.data.materials.new(ad); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); o=node(nt,'ShaderNodeOutputMaterial'); t=node(nt,'ShaderNodeBsdfTransparent'); t.inputs[0].default_value=(*renk,1); g=node(nt,'ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.02; g.inputs[0].default_value=(.9,.95,1,1); f=node(nt,'ShaderNodeLayerWeight'); f.inputs[0].default_value=.22; a=node(nt,'ShaderNodeMath'); a.operation='MULTIPLY_ADD'; a.inputs[1].default_value,a.inputs[2].default_value=yans; nt.links.new(f.outputs['Fresnel'],a.inputs[0]); x=node(nt,'ShaderNodeMixShader'); nt.links.new(a.outputs[0],x.inputs[0]); nt.links.new(t.outputs[0],x.inputs[1]); nt.links.new(g.outputs[0],x.inputs[2]); nt.links.new(x.outputs[0],o.inputs[0]); return m
def bitmis():
    beyaz=siva('beyaz',(.74,.73,.70)); koyu=siva('antrasit',(.085,.090,.098),.10); tas=siva('tas',(.23,.215,.195),.10); ah=ahsap('ahsapkap',(.27,.135,.055),(.36,.19,.085),1.2,.5); cer,_=principled('cerceve',(.022,.024,.027),.35); cm=seffaf('pencere',(.42,.47,.49),(.90,.10)); kc=seffaf(); al,_=principled('al',(.55,.56,.57),.28,.8); gun,_=principled('perde',(.80,.78,.72),.9); ic,_=principled('ic',(.20,.17,.14),.9); dos=siva('tavan',(.70,.69,.66),.03); isik=bpy.data.materials.new('isik'); isik.use_nodes=True; b=isik.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(1,.82,.58,1); b.inputs['Emission Strength'].default_value=1.4
    R=np.random.default_rng(21); d0=-.33      # face of the outer wall
    for j in range(1,N+1):
        z0,z1=Z[j-1],Z[j]; W=Ag(); D=Ag(); F_=Ag(); C=Ag(); G=Ag(); A=Ag(); P=Ag(); I=Ag(); T=Ag(); E=Ag(); S=Ag(); X=Ag()
        for r in alan()[1:]: S.kutu(r[0]-(.06 if r[1]<=-.2 else 0),r[1]+(.0 if r[1]<=-.2 else 0),r[2]-(.06 if r[3]<=-.2 and r[0]>-1 or r[2]<-1 else 0),r[3],z1-.24,z1+.02)      # balconies
        for cephe,g in(('x',AX),('y',AY)):
            K=lambda A_,a,b,p,q,c,d: A_.kutu(a,b,p,q,c,d) if cephe=='x' else A_.kutu(p,q,a,b,c,d)      # along the front from a to b, from depth p to q
            for i in range(len(g)-1):
                kon=any(a<=i<b for a,b in (KONX if cephe=='x' else KONY)); a0=g[i]-(.33 if i==0 else 0); a1=g[i+1]+(.33 if i==len(g)-2 else 0); (m,w,s,h),=bosluk(cephe,i,j); a,b=g[i]+m-w/2,g[i]+m+w/2; c,d=z0+s,z0+s+h; zem=j==1
                Y=(D if zem else E if kon else W); y0,y1=(d0,-.05)
                K(Y,a0,a,y0,y1,z0,z1); K(Y,b,a1,y0,y1,z0,z1); K(Y,a,b,y0,y1,d,z1)
                if s>.05: K(Y,a,b,y0,y1,z0,c)
                gp=-.16      # glass
                C.levha(a,gp,b,gp,c,d) if cephe=='x' else C.levha(gp,a,gp,b,c,d); f=.055; K(F_,a,a+f,gp-.05,gp+.02,c,d); K(F_,b-f,b,gp-.05,gp+.02,c,d); K(F_,a,b,gp-.05,gp+.02,d-f,d); K(F_,a,b,gp-.05,gp+.02,c,c+f)
                n=2 if w<2.5 else 3; [K(F_,a+(b-a)*q/n-f/2,a+(b-a)*q/n+f/2,gp-.05,gp+.02,c,d) for q in range(1,n)]
                if not kon and not zem: K(X,a-.05,b+.05,d0-.05,d0+.02,c-.05,c)      # window sill
                if not zem: q=R.uniform(.12,.46); K(P,a,a+(b-a)*q,-.06,-.04,c,d); K(P,b-(b-a)*R.uniform(.10,.38),b,-.06,-.04,c,d)      # curtains
            # bands between the storeys
            K(W,-.33 if cephe=='x' else -.33,g[-1]+.33,d0-.05,d0+.05,z1-.30,z1+.02) if j>1 else K(W,-.33,g[-1]+.33,d0-.10,d0+.05,z1-.45,z1+.02)
        W.ol(f'w{j}',beyaz,j,1); D.ol(f'd{j}',tas,j,1); E.ol(f'e{j}',ah if 1 else koyu,j,1); F_.ol(f'f{j}',cer,j,1); C.ol(f'c{j}',cm,j,1); P.ol(f'p{j}',gun,j,1); S.ol(f's{j}',beyaz,j,1,.01); X.ol(f'x{j}',al,j,1)
        if j<N or 1:      # glass rails of the balconies that belong to storey j (they stand on slab j-1)
            if j>1: camkork(j,z0,kc,al,G,A); G.ol(f'g{j}',kc,j,1); A.ol(f'a{j}',al,j,1)
        I.kutu(1.2,1.3,.2,AY[-1],z0,z1); I.kutu(.2,AX[-1],1.2,1.3,z0,z1); I.ol(f'i{j}',ic,j,1)      # it is dark behind the panes
        Sl=Ag(); Sl.kutu(-.25,AX[-1]+.25,-.25,AY[-1]+.25,z1-.18,z1-.02); Sl.ol(f'sl{j}',dos,j,1)
        L=Ag()
        for a,b in KONX: L.kutu((AX[a]+AX[b])/2-.09,(AX[a]+AX[b])/2+.09,-KON/2-.34,-KON/2-.16,z1-.262,z1-.238)
        for a,b in KONY: L.kutu(-KON/2-.34,-KON/2-.16,(AY[a]+AY[b])/2-.09,(AY[a]+AY[b])/2+.09,z1-.262,z1-.238)
        if j<N or 1: L.ol(f'l{j}',isik,j,1)
    # upright strips of anthracite between the windows, roof
    V=Ag()
    for i in(1,3,5): V.kutu(AX[i]+.35,AX[i]+1.0,d0-.03,d0+.02,Z[1]+.02,Z[N]-.3); V.kutu(AX[i+1]-1.0,AX[i+1]-.35,d0-.03,d0+.02,Z[1]+.02,Z[N]-.3)
    for i in(1,3): V.kutu(d0-.03,d0+.02,AY[i]+.35,AY[i]+.95,Z[1]+.02,Z[N]-.3); V.kutu(d0-.03,d0+.02,AY[i+1]-.95,AY[i+1]-.35,Z[1]+.02,Z[N]-.3)
    V.ol('serit',koyu,5,5); z=Z[N]; p=Ag()
    p.kutu(d0-.06,AX[-1]+.36,d0-.06,-.1,z,z+.95); p.kutu(d0-.06,-.1,d0-.06,AY[-1]+.36,z,z+.95); p.kutu(d0-.06,AX[-1]+.36,AY[-1]+.1,AY[-1]+.36,z,z+.95); p.kutu(AX[-1]+.1,AX[-1]+.36,d0-.06,AY[-1]+.36,z,z+.95); p.kutu(11.,20.,8.,16.,z,z+3.2); p.ol('parapet',beyaz,N,6)
    h=Ag(); h.kutu(d0-.12,AX[-1]+.42,d0-.12,-.04,z+.95,z+1.02); h.kutu(d0-.12,-.04,d0-.12,AY[-1]+.42,z+.95,z+1.02); h.kutu(10.9,20.1,7.9,16.1,z+3.2,z+3.3); h.ol('harpusta',koyu,N,6)
    # canopy over the entrance
    s=Ag(); s.kutu(5.4,9.6,-1.9,d0,3.05,3.25); s.ol('sacak',koyu,1,5); 
def camkork(j,z,kc,al,G,A):
    e=-.25; k=-KON-.25
    def par(P):
        for (x0,y0),(x1,y1) in zip(P,P[1:]):
            L=math.hypot(x1-x0,y1-y0); n=max(1,round(L/1.45)); 
            G.levha(x0,y0,x1,y1,z+.06,z+1.02); A.kutu(min(x0,x1)-.025,max(x0,x1)+.025,min(y0,y1)-.025,max(y0,y1)+.025,z+1.02,z+1.07)
            for i in range(n+1): x,y=x0+(x1-x0)*i/n,y0+(y1-y0)*i/n; A.kutu(x-.018,x+.018,y-.018,y+.018,z+.02,z+1.03)
    i=.05; 
    for a,b in KONY: par([(e-.08,AY[b]+.25-i),(k+i,AY[b]+.25-i),(k+i,AY[a]-.25+i)]+([(e-.08,AY[a]-.25+i)] if a else [])) if a else par([(e-.08,AY[b]+.25-i),(k+i,AY[b]+.25-i),(k+i,k+i),(AX[KONX[0][1]]+.25-i,k+i),(AX[KONX[0][1]]+.25-i,e-.08)])
    for a,b in KONX:
        if a: par([(AX[a]-.25+i,e-.08),(AX[a]-.25+i,k+i),(AX[b]+.25-i,k+i),(AX[b]+.25-i,e-.08)])
# ---------- light, camera
ISIK=dict(gun=dict(gunes=(-.45,-.66,.60),guc=4.2,renk=(1.,.93,.83),aci=.6,gok=(.40,.56,.85),gokg=.95),firtina=dict(gunes=(-.3,-.5,.8),guc=.35,renk=(.80,.90,1.),aci=50,gok=(.30,.38,.50),gokg=.55),aksam=dict(gunes=(-.52,-.62,.50),guc=4.4,renk=(1.,.90,.76),aci=.6,gok=(.42,.56,.82),gokg=.95))
def kamera(s):
    d=bpy.data.cameras.new('C'); c=bpy.data.objects.new('C',d); s.collection.objects.link(c); s.camera=c; c.location=(0,0,H0); c.rotation_euler=(math.radians(90),0,0); d.sensor_fit='HORIZONTAL'; d.sensor_width=36; d.lens=F/PW*36; d.shift_x=(PW/2-CX)/PW; d.shift_y=(CY-PH/2)/PW; d.clip_end=900; return c
def gokyuzu(s,q,bulut=True):
    """sky for the light and for the reflections in the panes: pale at the horizon, blue above, soft clouds"""
    w=bpy.data.worlds.new('W'); s.world=w; w.use_nodes=True; nt=w.node_tree; nt.nodes.clear(); L=nt.links.new; o=node(nt,'ShaderNodeOutputWorld'); b=node(nt,'ShaderNodeBackground'); b.inputs[1].default_value=q['gokg']; g=node(nt,'ShaderNodeTexCoord').outputs['Generated']; x=node(nt,'ShaderNodeSeparateXYZ'); L(g,x.inputs[0]); c=q['gok']; ust=tuple(v*.72 for v in c); alt=tuple(min(1.6,v*1.35+.22) for v in c)
    r=rampa(nt,L,x.outputs[2],(.0,(.20,.18,.15)),(.02,alt),(.30,c),(.9,ust))
    if bulut: r=karis(nt,L,r,(1.25,1.25,1.27),rampa(nt,L,gurultu(nt,L,g,2.4,6.,.6,(1,1,2.6)),(.52,(0,0,0)),(.70,(.85,.85,.85))))
    L(r,b.inputs[0]); L(b.outputs[0],o.inputs[0])
def harita():
    """instead of the picture: when does which part appear"""
    for o in bpy.context.scene.objects:
        if o.type!='MESH' or 'kat' not in o: continue
        k,t=int(o['kat']),int(o['tur']); m=bpy.data.materials.new('h'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); L=nt.links.new; e=node(nt,'ShaderNodeEmission'); u=node(nt,'ShaderNodeOutputMaterial'); L(e.outputs[0],u.inputs[0]); s=node(nt,'ShaderNodeSeparateXYZ'); L(node(nt,'ShaderNodeTexCoord').outputs['Object'],s.inputs[0]); M=lambda op,a,b: (lambda n: ([(L(v,n.inputs[i]) if hasattr(v,'links') else setattr(n.inputs[i],'default_value',v)) for i,v in enumerate((a,b))],n.outputs[0])[1])(node(nt,'ShaderNodeMath',operation=op))
        if t in(0,4): v=M('DIVIDE',M('SUBTRACT',s.outputs[2],Z[k-1]),Z[k]-Z[k-1])      # columns, walls: from below
        else: v=M('DIVIDE',M('ADD',M('MAXIMUM',s.outputs[0],0.),M('MAXIMUM',s.outputs[1],0.)),30.)      # slabs: from the corner to both ends
        c=node(nt,'ShaderNodeCombineXYZ'); L(v,c.inputs[0])
        if t in(5,6): L(M('DIVIDE',M('ADD',s.outputs[2],0.),Z[N]),c.inputs[1]); c.inputs[2].default_value=.9      # parts that belong to no storey: height/height of the house
        else: c.inputs[1].default_value=k/20.; c.inputs[2].default_value=t/10.
        L(c.outputs[0],e.inputs[0]); o.data.materials.clear(); o.data.materials.append(m)
if __name__=='__main__':
    out,dur,W,SPP,hava=sys.argv[1:6]; har='map' in sys.argv[6:]; W=int(W); os.makedirs(out,exist_ok=True)
    for d in dur.split(','):
        p=f'{out}/{d}_{hava}{"_h" if har else ""}.{"exr" if har else "png"}'
        if os.path.exists(p): continue
        t=time.time(); s=reset(); setup(s,W,round(W*PH/PW),int(SPP),thr=.03,bounces=5,film_transparent=True,look='AgX - Medium High Contrast'); q=ISIK[hava]; kamera(s); gokyuzu(s,q,hava!='firtina')
        if d=='f': bitmis()
        else: santiye(); int(d[1:]) and iskelet(int(d[1:]),1. if hava=='firtina' else 0.)
        g=plane(900,(0,60,-.02),principled('yer',(.20,.135,.095),.95)[0]); g.is_shadow_catcher=not har; g.hide_render=har
        l=bpy.data.lights.new('S','SUN'); l.energy=q['guc']; l.angle=math.radians(q['aci']); l.color=q['renk']; o=bpy.data.objects.new('S',l); s.collection.objects.link(o); o.rotation_euler=(-Vector(q['gunes'])).to_track_quat('-Z','Y').to_euler()
        U=[px(x,y,z) for x in(-14.,AX[-1]+.5) for y in(-6.,AY[-1]+.4) for z in(0.,2.)]+[px(-1.7,-1.7,Z[N]+1.4)]+[(PW,CY)]; r=s.render; r.use_border=True; r.border_min_x=max(0,min(u[0] for u in U)/PW-.01); r.border_max_x=min(1,max(u[0] for u in U)/PW+.01); r.border_min_y=max(0,1-(CY+185)/PH); r.border_max_y=min(1,1-min(u[1] for u in U)/PH+.01)
        if har: harita(); s.view_settings.view_transform='Raw'; s.cycles.use_denoising=False; s.cycles.samples=16; s.cycles.use_adaptive_sampling=False; r.image_settings.file_format='OPEN_EXR'; r.image_settings.color_depth='16'
        r.filepath=p; print('kuruldu %.0fs'%(time.time()-t),len(s.objects),flush=True); bpy.ops.render.render(write_still=True); print('RENDERED',p,'%.0fs'%(time.time()-t),flush=True)
