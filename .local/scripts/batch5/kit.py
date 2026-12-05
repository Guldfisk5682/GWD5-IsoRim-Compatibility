"""Batch 5 closed hard-surface kit. Authoring axes: X east, Y north, Z up.

Only iso_export writes mesh files. All pieces are world anchored, except the
two turret heads, which have origin at their turntable and point north.
"""
import sys
sys.dont_write_bytecode = True
from pathlib import Path
import math
import json
import bpy
import bmesh
from mathutils import Vector, Matrix

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MODELS = ROOT / 'Models'
RENDERS = ROOT / '.local/renders/batch5'
sys.path.insert(0, str(ROOT / '.local/tools'))
from iso_export import finalize_and_validate, export_obj_clean, write_mtl

PALETTE = {
    'armor': (.90,.89,.86), 'armor_hi': (.98,.98,.96),
    'armor_edge': (.69,.70,.69), 'armor_shade': (.56,.58,.58),
    'steel': (.32,.34,.35), 'steel_hi': (.47,.49,.50),
    'dark': (.19,.205,.215), 'under': (.125,.14,.15),
    'recess': (.065,.075,.08), 'lens': (.105,.12,.125),
    'lens_glint': (.29,.33,.34), 'glow_energy': (28/255,232/255,1.),
    'bronze': (.59,.52,.45), 'bronze_edge': (.40,.35,.31),
    'capacitor': (.81,.83,.81), 'rust': (.34,.18,.105),
    'scorch': (.18,.15,.125), 'chip': (.44,.42,.36), 'glow_dead': (.70,.12,.065),
}
ANCIENT = dict(PALETTE, armor=(.65,.67,.56), armor_hi=(.78,.79,.66),
    armor_edge=(.48,.50,.41), armor_shade=(.39,.41,.34),
    steel=(.28,.29,.26), steel_hi=(.41,.42,.35),
    glow_energy=(56/255,216/255,238/255), chip=(.39,.33,.24))
MATS = {}
STATS = {}
PIVOTS = {'lf':(2.40,-.85,2.56),'lm':(2.90,.35,2.40),'lh':(2.90,2.60,2.65)}
for key in list(PIVOTS):
    PIVOTS['r'+key[1]] = (-PIVOTS[key][0], PIVOTS[key][1], PIVOTS[key][2])
MOUNTS = {'lf':(2.85,-.62,4.22),'rf':(-2.85,-.62,4.22),
          'lh':(2.65,3.65,4.65),'rh':(-2.65,3.65,4.65)}
FOOT_CENTERS={'lf':(3.35,-4.20),'lm':(4.35,.35),'lh':(3.50,3.70)}
AXES={}
for key in ('lf','lm','lh'):
    r=Vector((FOOT_CENTERS[key][0]-PIVOTS[key][0],FOOT_CENTERS[key][1]-PIVOTS[key][1],0)).normalized()
    AXES[key]=(r.y,-r.x,0)
    AXES['r'+key[1]]=(r.y,r.x,0)
FOLD_DEGREES=18
FOLD_ANGLES={'lf':18,'rf':18,'lm':18,'rm':18,'lh':18,'rh':18}

def preserved(stem):
    """Import an approved v2 asset without rewriting its delivered OBJ/MTL.

    Apply the native OBJ importer conversion into authoring X/east, Y/north,
    Z/up. Closed components and material names survive the round trip.
    """
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.wm.obj_import(filepath=str(HERE/'snapshot_v2/Models'/(stem+'.obj')))
    objects=list(bpy.context.selected_objects)
    for o in objects:
        o.data.transform(o.matrix_world);o.matrix_world=Matrix.Identity(4)
        for slot in o.material_slots:
            if slot.material:
                name=slot.material.name.split('.')[0]
                if name in MATS:slot.material=MATS[name]
    return join(stem,objects) if len(objects)>1 else objects[0]

def gimbal(name,center,radius=.25,material='dark'):
    """32-triangle spherical bushing inside the radial 0.29 C-cup.

    A sphere retains radial clearance while the lower limb folds in its own
    bracing plane. Unlike the old cylindrical axle, it permits a new hinge
    direction without rotating or rebuilding the approved shoulder armor.
    """
    c=Vector(center);n=8;v=[tuple(c+Vector((0,0,-radius)))]
    for elevation in (-math.pi/6,math.pi/6):
        for i in range(n):
            a=i*math.tau/n
            v.append(tuple(c+Vector((radius*math.cos(elevation)*math.cos(a),radius*math.cos(elevation)*math.sin(a),radius*math.sin(elevation)))))
    v.append(tuple(c+Vector((0,0,radius))))
    f=[]
    for i in range(n):
        j=(i+1)%n
        f.extend([(0,1+j,1+i),(1+i,1+j,1+n+j,1+n+i),(len(v)-1,1+n+i,1+n+j)])
    return mesh(name,v,f,material)

def leg_pose(key,tuck):
    p=Vector(PIVOTS[key])
    return Matrix.Translation(p)@Matrix.Rotation(math.radians(FOLD_ANGLES[key]*tuck),4,Vector(AXES[key]))@Matrix.Translation(-p)

def clip_polygon(poly,origin,direction,limit,keep_greater=True):
    """Half-plane clipping in the sprite's world-cell XY plane."""
    result=[]
    def value(p):return (p[0]-origin[0])*direction[0]+(p[1]-origin[1])*direction[1]-limit
    for a,b in zip(poly,poly[1:]+poly[:1]):
        da,db=value(a),value(b);inside=(da>=-1e-8) if keep_greater else (da<=1e-8)
        other=(db>=-1e-8) if keep_greater else (db<=1e-8)
        if inside:result.append(tuple(a))
        if inside!=other:
            t=da/(da-db);result.append((a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1])))
    clean=[]
    for p in result:
        if not clean or (Vector(p)-Vector(clean[-1])).length>1e-5:clean.append(p)
    if len(clean)>2 and (Vector(clean[0])-Vector(clean[-1])).length<1e-5:clean.pop()
    return clean

def hinge_collar(name,pivot,radial,material='steel'):
    """Closed C bearing: 0.29 inner radius around a 0.25 leg axle.

    Opening spans the entire grounded-to-folded stem sweep. The axle rotates
    about the collar's invariant centre with no translational separation.
    """
    r=Vector((radial[0],radial[1],0));axis=Vector((r.y,-r.x,0));p=Vector(pivot)
    n=8;vertices=[]
    for radius,depth in ((.40,-.38),(.40,.38),(.29,.38),(.29,-.38)):
        for i in range(n):
            a=math.radians(30+210*i/(n-1))
            vertices.append(tuple(p+r*(radius*math.cos(a))+Vector((0,0,radius*math.sin(a)))+axis*depth))
    faces=[]
    for j in range(4):
        for i in range(n-1):faces.append((j*n+i,j*n+i+1,((j+1)%4)*n+i+1,((j+1)%4)*n+i))
    faces += [(0,n,2*n,3*n),(n-1,4*n-1,3*n-1,2*n-1)]
    return mesh(name,vertices,faces,material)

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MATS.clear()
    for name, col in PALETTE.items():
        mat=bpy.data.materials.new(name)
        mat.diffuse_color=(*col,1)
        MATS[name]=mat

def mesh(name, verts, faces, material='armor', face_materials=None):
    data=bpy.data.meshes.new(name)
    data.from_pydata(verts, [], faces)
    data.update()
    obj=bpy.data.objects.new(name,data)
    bpy.context.collection.objects.link(obj)
    for mat in MATS.values(): data.materials.append(mat)
    keys=list(MATS)
    for i,p in enumerate(data.polygons):
        p.material_index=keys.index(face_materials[i] if face_materials else material)
    bm=bmesh.new(); bm.from_mesh(data)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(data); bm.free()
    return obj

def slab(name, poly, bottom, top, material='armor', bevel=.06, edge='armor_edge'):
    """Closed four-ring chamfered plate, including sloping top height field."""
    n=len(poly); c=Vector((sum(p[0] for p in poly)/n,sum(p[1] for p in poly)/n))
    def zf(fn,x,y): return fn(x,y) if callable(fn) else fn
    bevel=min(bevel,min(zf(top,x,y)-zf(bottom,x,y) for x,y in poly)*.24)
    if bevel == 0:
        v=[(x,y,zf(fn,x,y)) for fn in (bottom,top) for x,y in poly]
        f=[tuple(reversed(range(n))),tuple(range(n,2*n))]
        f += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
        return mesh(name,v,f,material)
    v=[]
    for ring in range(4):
        for x,y in poly:
            p=Vector((x,y)); direction=(c-p).normalized()
            if ring in (0,3): p+=direction*bevel
            lo,hi=zf(bottom,p.x,p.y),zf(top,p.x,p.y)
            z=(lo if ring==0 else lo+bevel if ring==1 else hi-bevel if ring==2 else hi)
            v.append((p.x,p.y,z))
    f=[tuple(reversed(range(n)))]; mats=[edge]
    for j in range(3):
        for i in range(n):
            f.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
            mats.append(edge if j!=1 else material)
    f.append(tuple(range(3*n,4*n))); mats.append(material)
    return mesh(name,v,f,face_materials=mats)

def box(name, center, size, material='steel', bevel=.035, rotation=0):
    x,y,z=center; a,b,h=(q/2 for q in size)
    poly=[(-a,-b),(a,-b),(a,b),(-a,b)]
    o=slab(name,poly,-h,h,material,bevel,material if material in ('dark','recess','under','glow_energy','rust','scorch') else 'armor_edge' if material.startswith('armor') else 'steel_hi')
    transform(o,Matrix.Translation(Vector(center))@Matrix.Rotation(rotation,4,'Z'))
    return o

def cylinder(name,center,radius,depth,material='dark',n=10,axis=(0,0,1),r2=None):
    r2=radius if r2 is None else r2
    v=[(r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),z)
       for z,r in ((-depth/2,radius),(depth/2,r2)) for i in range(n)]
    f=[tuple(reversed(range(n))),tuple(range(n,2*n))]
    f += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    o=mesh(name,v,f,material)
    q=Vector((0,0,1)).rotation_difference(Vector(axis).normalized())
    transform(o,Matrix.Translation(Vector(center))@q.to_matrix().to_4x4())
    return o

def ring(name,center,outer,inner,depth,material='steel',n=12,axis=(0,0,1)):
    v=[(r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),z)
       for r,z in ((outer,-depth/2),(outer,depth/2),(inner,depth/2),(inner,-depth/2)) for i in range(n)]
    f=[]
    for k in range(4):
        for i in range(n):
            f.append((k*n+i,k*n+(i+1)%n,((k+1)%4)*n+(i+1)%n,((k+1)%4)*n+i))
    o=mesh(name,v,f,material)
    q=Vector((0,0,1)).rotation_difference(Vector(axis).normalized())
    transform(o,Matrix.Translation(Vector(center))@q.to_matrix().to_4x4())
    return o

def beam(name,a,b,width,thickness,material='steel',bevel=.04):
    a,b=Vector(a),Vector(b); c=(a+b)/2
    o=box(name,(0,0,0),(width,thickness,(b-a).length),material,bevel)
    q=Vector((0,0,1)).rotation_difference((b-a).normalized())
    transform(o,Matrix.Translation(c)@q.to_matrix().to_4x4())
    return o

def transform(o,mat):
    o.data.transform(mat); o.data.update()
    return o

def mirror(o,name):
    copy=o.copy(); copy.data=o.data.copy(); copy.name=name
    bpy.context.collection.objects.link(copy)
    transform(copy,Matrix.Diagonal((-1,1,1,1)))
    bm=bmesh.new();bm.from_mesh(copy.data)
    bmesh.ops.reverse_faces(bm,faces=list(bm.faces));bm.to_mesh(copy.data);bm.free()
    return copy

def join(name,objects):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objects: o.select_set(True)
    bpy.context.view_layer.objects.active=objects[0]
    bpy.ops.object.join()
    obj=objects[0];obj.name=name
    return obj

def clone(o,name,mat=None):
    c=o.copy();c.data=o.data.copy();c.name=name;bpy.context.collection.objects.link(c)
    if mat is not None: transform(c,mat)
    return c

def export(obj,stem,ancient=True):
    stats=finalize_and_validate(obj,clamp_ground=False)
    if stats['non_manifold_edges']: raise ValueError(stats)
    # Validate every disconnected closed component, not just summed volume.
    bm=bmesh.new();bm.from_mesh(obj.data)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    tiny=[f for f in bm.faces if f.calc_area()<1e-5]
    if tiny: raise ValueError((stem,'faces below conservative loader safety area',len(tiny)))
    bm.free()
    damaged=stem in ('annihilator_torso_dmg','annihilator_corpse')
    textures={}
    if damaged:
        # Opaque corrosion-only crop of the installed GWD5 texture, resolved
        # by native content path. No source or root Textures files are written.
        uv=obj.data.uv_layers.active or obj.data.uv_layers.new(name='GWD5Corrosion')
        # Map each closed armor plate separately: the 96px patch retains fine
        # scratches on slender ridges rather than blurring across a 9-cell hull.
        adjacent={v.index:set() for v in obj.data.vertices}
        for e in obj.data.edges:
            a,b=e.vertices;adjacent[a].add(b);adjacent[b].add(a)
        unseen=set(adjacent);ranges={};component_number=0
        while unseen:
            seed=unseen.pop();todo=[seed];component=[seed]
            while todo:
                for w in adjacent[todo.pop()]:
                    if w in unseen:unseen.remove(w);component.append(w);todo.append(w)
            xs=[obj.data.vertices[i].co.x for i in component];ys=[obj.data.vertices[i].co.y for i in component]
            r=(min(xs),max(max(xs)-min(xs),.001),min(ys),max(max(ys)-min(ys),.001),component_number%4)
            for i in component:ranges[i]=r
            component_number+=1
        for loop in obj.data.loops:
            v=obj.data.vertices[loop.vertex_index].co
            xmin,xspan,ymin,yspan,turn=ranges[loop.vertex_index]
            u,w=(v.x-xmin)/xspan,(v.y-ymin)/yspan
            for _ in range(turn):u,w=1-w,u
            uv.data[loop.index].uv=(370/1024+u*96/1024,(1-652/1024)+w*96/1024)
        textures={name:'Annihilator/Torso/Torso_Damaged' for name in PALETTE if name.startswith('armor')}
    mtl=stem+'.mtl'
    export_obj_clean(obj,str(MODELS/(stem+'.obj')),mtl)
    write_mtl(str(MODELS/mtl),PALETTE,textures=textures,comment='Batch 5 Player palette; world-cell scale. Damage uses original GWD5 corrosion UV crop.')
    STATS[stem]=stats
    if ancient:
        # Explicit source palette; no reliance on age-based tinting or faction RGB hacks.
        ap=MODELS/(stem+'_ancient.obj')
        ap.write_text((MODELS/(stem+'.obj')).read_text().replace('mtllib '+mtl,'mtllib '+stem+'_ancient.mtl'))
        write_mtl(str(MODELS/(stem+'_ancient.mtl')),ANCIENT,textures=textures,comment='Batch 5 Ancient palette; muted cyan live energy, weathered olive armor.')
    return stats

def station_shell(name,stations,material='armor',segments=8):
    """Closed faceted ellipsoidal loft, not a subdivision sphere."""
    verts=[]
    for y,width,bottom,top in stations:
        for i in range(segments):
            a=2*math.pi*i/segments
            verts.append((width*math.cos(a),y,(bottom+top)/2+(top-bottom)/2*math.sin(a)))
    faces=[tuple(reversed(range(segments)))]
    for j in range(len(stations)-1):
        for i in range(segments):
            faces.append((j*segments+i,j*segments+(i+1)%segments,(j+1)*segments+(i+1)%segments,(j+1)*segments+i))
    faces.append(tuple(range((len(stations)-1)*segments,len(stations)*segments)))
    return mesh(name,verts,faces,material)

def ground(obj):
    transform(obj,Matrix.Translation((0,0,-min(v.co.z for v in obj.data.vertices))))
    return obj
