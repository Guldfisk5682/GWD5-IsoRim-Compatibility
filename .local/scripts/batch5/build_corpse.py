"""V2 dense wreck: tilted armored bastions and three massive fallen limbs."""
from kit import *

def build(torso,joints,legs,stumps):
    hull=clone(torso,'ruin_hull')
    # Crushed bearing cups disappear beneath the pile; the large cubic truss
    # joints remain exposed. Remove whole closed cups, never open mesh cuts.
    bm=bmesh.new();bm.from_mesh(hull.data);unseen=set(bm.verts);drop=[]
    unseen=set(bm.verts)
    while unseen:
        seed=unseen.pop();todo=[seed];component=[seed]
        while todo:
            v=todo.pop()
            for e in v.link_edges:
                w=e.other_vert(v)
                if w in unseen:unseen.remove(w);component.append(w);todo.append(w)
        center=sum((v.co for v in component),Vector())/len(component)
        if len(component)==32 and min((center-Vector(p)).length for p in PIVOTS.values())<.35:drop+=component
    bmesh.ops.delete(bm,geom=drop,context='VERTS');bm.to_mesh(hull.data);bm.free()
    collapse=Matrix.Rotation(math.radians(-9),4,'Y')@Matrix.Diagonal((.71,.70,.51,1))
    transform(hull,collapse)
    lower=min(v.co.z for v in hull.data.vertices)
    ground(hull);transform(hull,Matrix.Translation((0,.25,.08)))
    objs=[hull]
    for key in ('lf','rf','lh','rh'):
        p=Vector(PIVOTS[key]);axis=Vector(AXES[key]);radial=Vector((-axis.y,axis.x,0))
        q=collapse@(p-radial*.35+Vector((0,0,.65)))+Vector((0,.25,.08-lower))
        objs.append(box('exposed_cracked_cubic_joint',q,(.74,.68,.64),'steel',.065,math.atan2(radial.y,radial.x)))
    chassis=clone(joints,'broken_chassis',Matrix.Diagonal((.76,.70,.43,1)))
    ground(chassis);transform(chassis,Matrix.Translation((0,.2,.04)));objs.append(chassis)
    # Three wide fractured greaves lie inward and overlap across the torso.
    for key,angle,at,scale in [('lf',-48,(-1.0,-1.30,.05),.91),('rf',66,(.90,-1.7,.05),.91),('lm',-34,(.45,.1,1.86),.79)]:
        o=clone(legs[key],'fallen_'+key)
        vs=[v.co for v in o.data.vertices]
        center=Vector(tuple((min(v[i] for v in vs)+max(v[i] for v in vs))/2 for i in range(3)))
        transform(o,Matrix.Translation(Vector(at))@Matrix.Rotation(math.radians(angle),4,'Z')@Matrix.Diagonal((scale,scale,.27,1))@Matrix.Translation(-center))
        if key!='lm':ground(o);transform(o,Matrix.Translation((0,0,.05)))
        # The dead leg's original cyan strip becomes a subdued red indicator.
        glow_vertices=set()
        for p in o.data.polygons:
            if o.data.materials[p.material_index].name=='glow_energy':
                glow_vertices.update(p.vertices);p.material_index=list(MATS).index('glow_dead')
        if glow_vertices:
            center=sum((o.data.vertices[i].co for i in glow_vertices),Vector())/len(glow_vertices)
            for i in glow_vertices:
                v=o.data.vertices[i];v.co.x=center.x+(v.co.x-center.x)*.65;v.co.y=center.y+(v.co.y-center.y)*.65
        objs.append(o)
    ruin=join('annihilator_corpse',objs)
    # Dark ruin vents and scorched perimeter edge chips; fine rust comes from
    # the verified opaque crop of the read-only GWD5 damaged texture.
    names=[m.name for m in ruin.data.materials]
    for p in ruin.data.polygons:
        name=names[p.material_index]
        if name=='glow_energy':p.material_index=names.index('recess')
        elif name.startswith('armor') and p.area<.14 and math.sin(p.center.x*21+p.center.y*17)>.65:
            p.material_index=names.index('rust')
    ground(ruin)
    xs=[v.co.x for v in ruin.data.vertices];ys=[v.co.y for v in ruin.data.vertices]
    transform(ruin,Matrix.Diagonal((6.84/(max(xs)-min(xs)),6.84/(max(ys)-min(ys)),1,1)))
    xs=[v.co.x for v in ruin.data.vertices];ys=[v.co.y for v in ruin.data.vertices]
    transform(ruin,Matrix.Translation((-(min(xs)+max(xs))/2,-(min(ys)+max(ys))/2,0)))
    return ruin
