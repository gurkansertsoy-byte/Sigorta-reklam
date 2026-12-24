from lib import *
def load_car(paint1=(.32,.004,.008),paint2=(.012,.012,.014),head=60,tail=6,drops=True):
    s=reset('/opt/ad/car.blend'); D=bpy.data
    pts=[]; 
    for o in D.objects:
        if o.type=='MESH': pts+=[o.matrix_world@Vector(c) for c in o.bound_box]
    mn=Vector([min(p[i] for p in pts) for i in range(3)]); mx=Vector([max(p[i] for p in pts) for i in range(3)])
    print('car bbox',mn,mx)
    # paint
    def paint(m,col,metal,coat=1):
        nt=m.node_tree; b=[n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'][0]
        for inp in ('Base Color',):
            for l in list(b.inputs[inp].links): nt.links.remove(l)
        b.inputs['Base Color'].default_value=(*col,1); b.inputs['Metallic'].default_value=metal; 
        for l in list(b.inputs['Roughness'].links): nt.links.remove(l)
        b.inputs['Roughness'].default_value=.32; b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.02; b.inputs['Coat IOR'].default_value=1.55
        for l in list(b.inputs['Normal'].links): nt.links.remove(l)
        if drops:
            tc=node(nt,'ShaderNodeTexCoord'); v=node(nt,'ShaderNodeTexVoronoi',in_Scale=62.,in_Randomness=1.); nt.links.new(tc.outputs['Object'],v.inputs['Vector'])
            v2=node(nt,'ShaderNodeTexVoronoi',in_Scale=125.,in_Randomness=1.); nt.links.new(tc.outputs['Object'],v2.inputs['Vector'])
            def drop(vn,r):
                sep=node(nt,'ShaderNodeSeparateColor'); nt.links.new(vn.outputs['Color'],sep.inputs[0])
                rad=node(nt,'ShaderNodeMath'); rad.operation='MULTIPLY'; nt.links.new(sep.outputs[0],rad.inputs[0]); rad.inputs[1].default_value=r
                q=node(nt,'ShaderNodeMath'); q.operation='DIVIDE'; nt.links.new(vn.outputs['Distance'],q.inputs[0]); nt.links.new(rad.outputs[0],q.inputs[1])
                p=node(nt,'ShaderNodeMath'); p.operation='POWER'; nt.links.new(q.outputs[0],p.inputs[0]); p.inputs[1].default_value=2
                su=node(nt,'ShaderNodeMath'); su.operation='SUBTRACT'; su.use_clamp=True; su.inputs[0].default_value=1; nt.links.new(p.outputs[0],su.inputs[1])
                sq=node(nt,'ShaderNodeMath'); sq.operation='SQRT'; nt.links.new(su.outputs[0],sq.inputs[0])
                h=node(nt,'ShaderNodeMath'); h.operation='MULTIPLY'; nt.links.new(sq.outputs[0],h.inputs[0]); nt.links.new(rad.outputs[0],h.inputs[1]); return h.outputs[0]
            a=node(nt,'ShaderNodeMath'); a.operation='ADD'; nt.links.new(drop(v,.42),a.inputs[0]); nt.links.new(drop(v2,.34),a.inputs[1])
            bp=node(nt,'ShaderNodeBump'); bp.inputs['Strength'].default_value=.55; bp.inputs['Distance'].default_value=.006; nt.links.new(a.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],b.inputs['Coat Normal'])
    for m in D.materials:
        if m.name.startswith('Paint 1'): paint(m,paint1,.75)
        if m.name.startswith('Paint 2'): paint(m,paint2,.3)
        b=[n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'] if m.node_tree else []
        if not b: continue
        b=b[0]
        def em(col,st):
            for k in ('Emission Color','Emission Strength'):
                for l in list(b.inputs[k].links): m.node_tree.links.remove(l)
            b.inputs['Emission Color'].default_value=(*col,1); b.inputs['Emission Strength'].default_value=st
        if m.name.startswith('Headlight'): em((.86,.93,1),head)
        if m.name.startswith('Brakelight'): em((1,.02,.01),tail)
        if m.name.startswith('License'):
            for l in list(b.inputs['Base Color'].links): m.node_tree.links.remove(l)
            b.inputs['Base Color'].default_value=(.02,.02,.02,1)
    root=D.objects.new('CAR',None); s.collection.objects.link(root)
    for o in D.objects:
        if o.parent is None and o is not root: 
            mw=o.matrix_world.copy(); o.parent=root; o.matrix_world=mw
    hl=D.objects['BodyHeadlights']; c=sum(((hl.matrix_world@Vector(v)) for v in hl.bound_box),Vector())/8
    print('headlight center',c)
    return s,root,mn,mx,c
