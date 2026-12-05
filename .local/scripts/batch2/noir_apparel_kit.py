"""Reusable solid tailoring, in metres: +X wearer right, +Y front, +Z up.

Public apparel primitives accept independent dimensions and no mech-specific
coordinates. Phase 2 can use fedora(), coat_panel(), lapels(), belt(), and
pocket() around a human torso. Every patch has paired skins and bridged edges.
Waist seams must be placed in a horizontal clearance band for free upper yaw.
"""
import sys, math, types, hashlib, json
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT/'.local/scripts/batch1'))
sys.path.insert(0, str(ROOT/'.local/tools'))
from batch1_common import Surface, rect, circle, stroke, bounds, entry, fuse_components
from iso_export import *
from mathutils import Vector, Matrix
import bpy, bmesh

PALETTE = dict(noir_shell=(.62,.63,.56), noir_shade=(.49,.51,.44),
    noir_dark=(.17,.17,.19), noir_under=(.12,.12,.14), noir_visor=(.08,.08,.09),
    noir_cloth=(.14,.14,.16), noir_trim=(.22,.22,.25), noir_lining=(.29,.29,.31),
    noir_hat=(.14,.14,.16), noir_band=(.34,.34,.36), noir_leather=(.38,.22,.12),
    noir_brass=(.72,.58,.24), noir_steel=(.68,.70,.69), noir_blade=(.81,.83,.82),
    noir_blade_edge=(.38,.41,.40), noir_pack=(.47,.49,.48), noir_pack_dark=(.29,.31,.30),
    glow_noir_cyan=(.44,.76,.80), glow_noir_white=(.91,.93,.91),
    glow_noir_yellow=(.87,.82,.20), glow_noir_red=(.86,.17,.13),
    noir_flower=(.94,.95,.90), noir_stem=(.28,.38,.14), noir_gun_body=(.47,.45,.39),
    noir_gun_dark=(.20,.21,.22), noir_gun_steel=(.49,.51,.50))

def mats(): return make_materials(PALETTE)
def surface(): return Surface('noir')

def solid_patch(s, grid, thickness=.025, material='cloth', edge='trim', inward=None):
    """Closed rectangular parametric patch, including inner skin and all hems.

    grid rows may curve/fold; inward(p) returns an inward unit direction.
    Default thickness is radial toward Z axis, suitable for torso garments.
    """
    nr,nc=len(grid),len(grid[0]); outer=[]; inner=[]
    for row in grid:
        a=[];b=[]
        for p in row:
            p=Vector(p)
            d=Vector(inward(p) if inward else (-p.x,-p.y,0)).normalized()
            a.append(s.vertex(p));b.append(s.vertex(p+d*thickness))
        outer.append(a);inner.append(b)
    for j in range(nr-1):
        for i in range(nc-1):
            ids=((j,i),(j,i+1),(j+1,i+1),(j+1,i))
            s.face([outer[a][b] for a,b in ids],material)
            s.face([inner[a][b] for a,b in reversed(ids)],material)
    perimeter=[(0,i) for i in range(nc)]+[(j,nc-1) for j in range(1,nr)]+[(nr-1,i) for i in reversed(range(nc-1))]+[(j,0) for j in reversed(range(1,nr-1))]
    for a,b in zip(perimeter,perimeter[1:]+perimeter[:1]):
        s.face((outer[a[0]][a[1]],outer[b[0]][b[1]],inner[b[0]][b[1]],inner[a[0]][a[1]]),edge)

def coat_panel(s, profiles, *, opening=32, thickness=.028, folds=.009,
               sweep=0, sectors=20, material='cloth', edge='trim', hem_wave=.012):
    """Open duster shell. profiles: (height, half_width, front_depth, back_depth).

    Bottom-to-top profiles permit bell skirts, straight human windbreakers,
    shoulder capelets and high collars. sweep shifts only the bottom rearward.
    opening is the half-angle of the exposed chest wedge, in degrees.
    """
    grid=[]; z0,z1=profiles[0][0],profiles[-1][0]
    for z,rx,rf,rb in profiles:
        t=(z-z0)/max(.001,z1-z0);row=[]
        for i in range(sectors+1):
            a=math.radians(opening+(360-2*opening)*i/sectors)
            wave=folds*math.cos(a*6)*(1-.45*t)
            r=rf if math.cos(a)>0 else rb
            row.append(((rx+wave)*math.sin(a),(r+wave)*math.cos(a)-sweep*(1-t),z+hem_wave*(1-t)*math.cos(3*a)))
        grid.append(row)
    solid_patch(s,grid,thickness,material,edge)

def lapels(s, waist, shoulder, width, depth, *, spread=.14, thickness=.022):
    """Paired solid notched lapels, pointed down toward the open placket."""
    for sign in (-1,1):
        poly=[(sign*spread,waist),(sign*(width*.94),shoulder-.08),
              (sign*(width*.75),shoulder+.035),(sign*(width*.32),shoulder-.025),
              (sign*(width*.52),shoulder-.105)]
        before=len(s.vertices)
        s.slab(poly,depth-thickness,depth,'trim',min(.005,thickness*.20),axis='y',side_mat='cloth')
        for j in range(before,len(s.vertices)):
            x,y,z=s.vertices[j];s.vertices[j]=(x,y-.10*(z-waist),z)

def fedora(s, center, radii, *, crown=.15, brim=.075, band=.045,
           tilt=(0,0,0), flat=False, segments=24, hollow=False, thickness=.025):
    """Solid sculpted brim + crown, integrated grey ribbon faces, closed base.

    A depressed centre and pinched front form the fedora crease. flat=True
    builds a flat-crowned gentleman's homburg with a softly rolled brim.
    hollow=True adds a closed inner crown and open head cavity for Phase 2.
    """
    cx,cy,cz=center;rx,ry=radii;start=len(s.vertices);rr=[]
    stations=[(-.012,rx+brim*.80,ry+brim*.80),(.002,rx+brim,ry+brim),
              (.025,rx+brim*.88,ry+brim*.88),(.020,rx,ry),
              (.030,rx*.99,ry*.99),(.030+band,rx*.96,ry*.96),
              (crown*.78,rx*.88,ry*.87),(crown,rx*.72,ry*.73),
              (crown+.004,rx*.45,ry*.48)]
    for k,(z,w,d) in enumerate(stations):
        pts=[]
        for i in range(segments):
            a=math.tau*i/segments;co,si=math.cos(a),math.sin(a)
            pinch=1-(.13*max(0,co)**3 if k>=6 and not flat else 0)
            zz=z
            if k<=2:zz+=.020*abs(si)**3-.014*max(0,co)
            if k>=7 and not flat:zz+=.025*abs(si)**2-.013*max(0,co)
            pts.append((w*si*pinch,d*co,zz))
        rr.append(s.ring(pts))
    if hollow:
        opening=s.ring(((rx-thickness)*math.sin(i*math.tau/segments),(ry-thickness)*math.cos(i*math.tau/segments),-.012) for i in range(segments))
        s.bridge(rr[0],opening,'hat');inner=[opening]
        for outer in rr[4:]:
            inner.append(s.ring((s.vertices[i][0]*(1-thickness/rx),s.vertices[i][1]*(1-thickness/ry),s.vertices[i][2]-thickness) for i in outer))
        for a,b in zip(inner,inner[1:]):s.bridge(a,b,'hat')
        s.cap(inner[-1],(0,0,crown+(.002 if flat else -.026)-thickness),'hat')
    else:s.cap(rr[0],(0,0,-.012),'hat')
    for k,(a,b) in enumerate(zip(rr,rr[1:])):s.bridge(a,b,'band' if k==4 else 'hat')
    s.cap(rr[-1],(0,0,crown+(.002 if flat else -.026)),'hat')
    rot=Matrix.Rotation(math.radians(tilt[2]),4,'Z')@Matrix.Rotation(math.radians(tilt[1]),4,'Y')@Matrix.Rotation(math.radians(tilt[0]),4,'X')
    for j in range(start,len(s.vertices)):s.vertices[j]=tuple(rot@Vector(s.vertices[j])+Vector(center))

def belt(s, z, rx, ry, width=.04, twin=True):
    grid=[]
    for zz in (z-width/2,z+width/2):
        grid.append([(rx*math.sin(i*math.tau/24),ry*math.cos(i*math.tau/24),zz) for i in range(25)])
    # Explicit closed annular belt uses a periodic patch without duplicate end walls.
    rings=[]
    for rrx,rry,zz in ((rx,ry,z-width/2),(rx,ry,z+width/2),(rx-.014,ry-.014,z+width/2),(rx-.014,ry-.014,z-width/2)):
        rings.append(s.ring((rrx*math.sin(i*math.tau/24),rry*math.cos(i*math.tau/24),zz) for i in range(24)))
    for a,b in zip(rings,rings[1:]+rings[:1]):s.bridge(a,b,'leather')
    for x in ((-rx*.57,rx*.57) if twin else (0,)):
        y=ry*math.sqrt(1-(x/rx)**2)
        s.slab(rect(x-.030,x+.030,z-.022,z+.022),y-.004,y+.018,'brass',.003,
               [(rect(x-.019,x+.019,z-.011,z+.011),'leather')],axis='y')

def pocket(s, side, x, y, z, width=.12, height=.15):
    poly=[(y-width/2,z),(y+width/2,z),(y+width*.44,z+height),(y-width*.42,z+height)]
    s.slab(poly,side*x-.012,side*x+.012,'cloth',.006)
    flap=[(y-width*.52,z+height*.80),(y,z+height*.70),(y+width*.52,z+height*.80),(y+width*.5,z+height*1.04),(y-width*.5,z+height*1.04)]
    s.slab(flap,side*x-.019,side*x+.019,'trim',.005)

def cog(s, center, radius=.115, thickness=.018):
    """Eight-tooth closed annular cog, hollow bore, gentle low relief."""
    cx,cy,cz=center;rr=[];n=32
    for y,rim in ((cy-thickness/2,True),(cy+thickness/2,True),(cy+thickness/2,False),(cy-thickness/2,False)):
        rr.append(s.ring((cx+(radius*(1 if i%4 in (1,2) else .77) if rim else radius*.35)*math.sin(i*math.tau/n),
                         y,cz+(radius*(1 if i%4 in (1,2) else .77) if rim else radius*.35)*math.cos(i*math.tau/n)) for i in range(n)))
    for a,b in zip(rr,rr[1:]+rr[:1]):s.bridge(a,b,'shell')

def lily(s, center, *, tilt=(0,0,0), scale=1., stem_tuck=.02):
    """White peace-lily spathe: curved closed petal and central pale spadix."""
    start=len(s.vertices)
    s.tube((-stem_tuck,0,-.08),(0,0,.04),.006,'stem',6)
    s.egg((.012,.022,.053),(.055,.031,.077),'flower',12,(-60,-25,20,55))
    s.tube((0,.053,.019),(.005,.058,.105),.008,'shell',6)
    rot=Matrix.Rotation(math.radians(tilt[2]),4,'Z')@Matrix.Rotation(math.radians(tilt[1]),4,'Y')@Matrix.Rotation(math.radians(tilt[0]),4,'X')
    for i in range(start,len(s.vertices)):s.vertices[i]=tuple(Vector(center)+rot@Vector(s.vertices[i])*scale)

def mount_waist_weapon(gun,body,upper,pivot,target_height,waist_pivot,materials,kind,roll=0):
    """Compact waist sleeve and inward fitting against the complete yaw envelope.

    Body yaw is inverted into the upper frame. All 72 body headings and three
    recoil positions constrain fitting; a 16mm outward margin keeps clearance.
    """
    from mathutils.bvhtree import BVHTree
    dz=target_height-pivot[2]
    for p in gun.data.vertices:p.co.z+=dz
    low=min(p.co.x for p in gun.data.vertices)
    if roll:
        # Clock the broad receiver against the hip while keeping +Y aim intact.
        c=Vector((pivot[0],pivot[1],target_height));rotation=Matrix.Rotation(math.radians(roll),4,'Y')
        for p in gun.data.vertices:p.co=c+rotation@(p.co-c)
        gun.data.calc_loop_triangles()
        tree=BVHTree.FromPolygons([p.co for p in gun.data.vertices],[tuple(t.vertices) for t in gun.data.loop_triangles],all_triangles=True,epsilon=0)
        hit,_,_,_=tree.ray_cast(Vector((-2,-.02,target_height)),Vector((1,0,0)))
        low=hit.x if hit is not None else min(p.co.x for p in gun.data.vertices)
    s=surface();s.slab(rect(-.065,.025,target_height-.023,target_height+.023),low-.038,low+.023,'gun_dark',.005)
    gun=solid(join([gun,s.object('compact_waist_sleeve',materials)],gun.name))
    for ob in (gun,body,upper):ob.data.calc_loop_triangles()
    ff=[tuple(t.vertices) for t in gun.data.loop_triangles];vv=[p.co.copy() for p in gun.data.vertices]
    bodyff=[tuple(t.vertices) for t in body.data.loop_triangles]
    bp=Vector(waist_pivot);body_trees=[]
    for yaw in range(0,360,5):
        transform=Matrix.Translation(bp)@Matrix.Rotation(math.radians(-yaw),4,'Z')@Matrix.Translation(-bp)
        body_trees.append(BVHTree.FromPolygons([transform@p.co for p in body.data.vertices],bodyff,all_triangles=True,epsilon=0))
    up=BVHTree.FromPolygons([p.co for p in upper.data.vertices],[tuple(t.vertices) for t in upper.data.loop_triangles],all_triangles=True,epsilon=0)
    left=min(p.x for p in vv)
    def clips(x):
        for recoil in (0,.25,.5):
            tree=BVHTree.FromPolygons([p+Vector((x-left,-recoil,0)) for p in vv],ff,all_triangles=True,epsilon=0)
            if tree.overlap(up) or any(tree.overlap(t) for t in body_trees):return True
        return False
    candidate=.85
    while candidate>.17:
        trial=candidate-.004
        if clips(trial):break
        candidate=trial
    candidate+=.016
    assert not clips(candidate),(kind,'waist weapon clearance')
    dx=candidate-left
    for p in gun.data.vertices:p.co.x+=dx
    actual=tuple(Vector(pivot)+Vector((dx,0,dz)))
    print('WAIST_MOUNT',kind,actual,'inboard_x',candidate,'sleeve_margin',.016)
    return gun,actual

def cane(s, x=.73, y=.10, z=.26, height=.95):
    s.tube((x,y,z),(x,y,z+height),.018,'visor',8)
    s.tube((x,y,z),(x,y,z+.048),.020,'steel',8)
    s.tube((x,y,z+height-.06),(x,y,z+height-.005),.021,'steel',8)
    # Oval silver T/crook, smoothly swept and capped as one continuous tube.
    pts=[(x+.075*math.cos(math.pi*i/8),y,z+height+.055*math.sin(math.pi*i/8)) for i in range(9)]
    rings=[]
    for i,p in enumerate(pts):
        tangent=(Vector(pts[min(i+1,8)])-Vector(pts[max(0,i-1)])).normalized()
        u=Vector((0,1,0));v=tangent.cross(u).normalized()
        rings.append([Vector(p)+.019*(u*math.cos(j*math.tau/6)+v*math.sin(j*math.tau/6)) for j in range(6)])
    s.loft(rings,pts[0],pts[-1],['steel']*(len(rings)+1))

def library(kind):
    files=dict(militor='militor/build_militor.py',scyther='mantis/build_scyther.py',
        lancer='mantis/build_lancer.py',legionary='legionary/build_legionary.py',
        tesseron='tesseron/build_tesseron.py',apocriton='apocriton/build_apocriton.py')
    p=Path('/home/txc_king/dev/MechModel/.local/scripts')/files[kind]
    module=types.ModuleType('readonly_'+kind);module.__file__=str(p)
    exec(compile(p.read_text(),str(p),'exec'),module.__dict__)
    # Force shared local tooling to win; imported builders themselves never run main().
    return module

def remap(obj, materials):
    mapping=dict(shell='shell',shell_shade='shade',faction='shell',dark='dark',under='under',wheel='dark',
        visor='visor',lens='visor',mid='shade',head_groove='visor',head_rib='dark',
        blade='blade',blade_edge='blade_edge',pack='pack',pack_dark='pack_dark',
        sensor_teal='cyan',crimson='red',antenna='pack',gun_body='gun_body',gun_breech='shade',
        gun_dark='gun_dark',gun_steel='gun_steel',gun_trim='pack_dark',gun_core='cyan')
    for i,mat in enumerate(list(obj.data.materials)):
        raw=mat.name.split('.')[0];suffix=raw.split('_',1)[1]
        key=mapping.get(suffix,'dark')
        target=('glow_' if key in ('red','cyan','white','yellow') else '')+'noir_'+key
        obj.data.materials[i]=materials[target]
    return obj

def join(objects,name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objects:o.select_set(True)
    bpy.context.view_layer.objects.active=objects[0]
    bpy.ops.object.join();obj=objects[0];obj.name=name
    return obj

def solid(obj):
    """Union all intersecting components, removing invisible internal skins."""
    obj=fuse_components(obj)
    bm=bmesh.new();bm.from_mesh(obj.data)
    bmesh.ops.triangulate(bm,faces=bm.faces[:])
    bmesh.ops.dissolve_degenerate(bm,dist=.00004,edges=bm.edges[:])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(obj.data);bm.free()
    return obj

def difference(obj, cutter):
    """Exact Blender manifold CSG; used only to clear articulation envelopes."""
    bpy.context.view_layer.objects.active=obj
    mod=obj.modifiers.new('articulation_clearance','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cutter
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cutter,do_unlink=True)
    return obj

def waist_clip(obj,z,below=True):
    """Close a cross-section at the waist; no shrinking of visible chassis."""
    bm=bmesh.new();bm.from_mesh(obj.data)
    geom=[*bm.verts,*bm.edges,*bm.faces]
    result=bmesh.ops.bisect_plane(bm,geom=geom,dist=1e-7,plane_co=(0,0,z),plane_no=(0,0,1),clear_outer=below,clear_inner=not below)
    edges=[e for e in result['geom_cut'] if isinstance(e,bmesh.types.BMEdge) and e.is_boundary]
    if edges:bmesh.ops.holes_fill(bm,edges=edges,sides=0)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(obj.data);bm.free()
    return obj

def clip_slope(obj,point,normal):
    """Keep a closed solid on the negative side of an angled cutting plane."""
    bm=bmesh.new();bm.from_mesh(obj.data)
    result=bmesh.ops.bisect_plane(bm,geom=[*bm.verts,*bm.edges,*bm.faces],dist=1e-7,
        plane_co=point,plane_no=normal,clear_outer=True,clear_inner=False)
    edges=[e for e in result['geom_cut'] if isinstance(e,bmesh.types.BMEdge) and e.is_boundary]
    if edges:bmesh.ops.holes_fill(bm,edges=edges,sides=0)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(obj.data);bm.free()
    return obj

def export_model(name,objects,body,parts,head_z,extra=None,ground=True):
    # CSG seam triangulation is simplified within the sprite-scale error budget.
    # Keep small feature meshes intact, spend reductions on the long cloth skins.
    limit=5500 if name=='black_apocriton' else 3800 if name.startswith('black_') else 1200
    counts=[]
    for ob in objects:ob.data.calc_loop_triangles();counts.append(len(ob.data.loop_triangles))
    total=sum(counts);large=sum(c for c in counts if c>700)
    if total>limit and large and name!='black_apocriton':
        ratio=max(.5,1-(total-limit+45)/large)
        for ob,c in zip(objects,counts):
            if c<=700:continue
            bpy.context.view_layer.objects.active=ob
            # Protect material seams: ordinary collapse can turn rectangular
            # radio screens and ribbons into arbitrary diagonal triangles.
            group=ob.vertex_groups.new(name='cloth_simplification')
            eligible=set(range(len(ob.data.vertices)));touched={i:set() for i in eligible}
            for poly in ob.data.polygons:
                material=ob.data.materials[poly.material_index].name
                for i in poly.vertices:
                    touched[i].add(material)
                    if material not in ('noir_cloth','noir_hat','noir_shell','noir_dark','noir_shade','noir_under'):eligible.discard(i)
            eligible={i for i in eligible if len(touched[i])==1}
            if name=='black_militor' and ob==body:
                # Keep the native curved wheel well exact; its inner lining
                # has a close mechanical clearance that collapse can consume.
                eligible={i for i in eligible if ob.data.vertices[i].co.z>.37}
            if name=='black_apocriton':
                # Preserve the close back-emblem relief and its cloth backing.
                eligible={i for i in eligible if not (abs(ob.data.vertices[i].co.x)<.18 and ob.data.vertices[i].co.y<-.30 and .84<ob.data.vertices[i].co.z<1.26)}
            group.add(list(eligible),1.,'REPLACE')
            mod=ob.modifiers.new('silhouette_budget','DECIMATE');mod.ratio=ratio
            mod.vertex_group=group.name;mod.vertex_group_factor=1.0
            mod.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier=mod.name)
        for _ in range(4):
            for ob in objects:ob.data.calc_loop_triangles()
            total=sum(len(ob.data.loop_triangles) for ob in objects)
            if total<=limit:break
            candidates=[ob for ob in objects if ob.vertex_groups.get('cloth_simplification') and not (name=='black_militor' and ob==body)]
            ob=max(candidates,key=lambda o:len(o.data.loop_triangles));c=len(ob.data.loop_triangles)
            bpy.context.view_layer.objects.active=ob
            mod=ob.modifiers.new('protected_budget_finish','DECIMATE');mod.ratio=max(.80,1-(total-limit+55)/c)
            mod.vertex_group='cloth_simplification';mod.vertex_group_factor=1.0;mod.use_collapse_triangulate=True
            bpy.ops.object.modifier_apply(modifier=mod.name)
    stats=[]
    for o in objects:
        bm=bmesh.new();bm.from_mesh(o.data)
        bmesh.ops.triangulate(bm,faces=bm.faces[:])
        bmesh.ops.dissolve_degenerate(bm,dist=.00018 if name=='black_apocriton' else .00005,edges=bm.edges[:])
        # Dissolving a sliver may leave a quad with three collinear corners.
        # Beauty triangulation chooses its valid diagonal before OBJ export.
        bmesh.ops.triangulate(bm,faces=bm.faces[:],quad_method='BEAUTY',ngon_method='BEAUTY')
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(o.data);bm.free()
        st=finalize_and_validate(o,clamp_ground=False);o.data.calc_loop_triangles()
        st['zero_area_faces']=sum(t.area<1e-10 for t in o.data.loop_triangles)
        if st['zero_area_faces']:
            print('ZERO_TRIANGLES',[(t.polygon_index,len(o.data.polygons[t.polygon_index].vertices),[tuple(o.data.vertices[i].co) for i in t.vertices]) for t in o.data.loop_triangles if t.area<1e-10])
        if st['non_manifold_edges']:
            probe=bmesh.new();probe.from_mesh(o.data)
            print('BAD_EDGE_DETAILS',[(tuple(e.verts[0].co),tuple(e.verts[1].co),len(e.link_faces)) for e in probe.edges if not e.is_manifold]);probe.free()
        assert st['non_manifold_edges']==0 and st['zero_area_faces']==0 and st['volume']>0,st
        if ground:assert st['bounds_blender']['z_up'][0]>=-1e-5,st
        stats.append(st);export_obj_clean(o,str(ROOT/'Models'/(o.name+'.obj')),'black_mech.mtl')
    write_mtl(str(ROOT/'Models/black_mech.mtl'),PALETTE,comment='Batch 2 fixed noir palette; no faction tint; sRGB Kd.')
    assert sum(st['triangles'] for st in stats)<=limit,(name,'triangle budget',sum(st['triangles'] for st in stats),limit)
    m=dict(model_dir=str(ROOT/'Models'),mtl='black_mech.mtl',body='Models/'+body.name+'.obj',parts=parts,
           smoothShading=True,stats=stats,total_triangles=sum(s['triangles'] for s in stats),bounds_blender=bounds(stats),
           preview=dict(outline_mode='isorim',head_target=[0,0,head_z],head_ortho_scale=.66))
    if extra:m.update(extra)
    save_manifest(str(HERE/('manifest_'+name+'.json')),m)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/(name+'.blend')))
    print('BUILT',name,m['total_triangles'],[(s['name'],s['triangles']) for s in stats])
    return m

def standalone(source,name):
    obj=source.copy();obj.data=source.data.copy();obj.name=name;bpy.context.collection.objects.link(obj)
    vv=[v.co.copy() for v in obj.data.vertices];center=Vector(tuple((min(p[i] for p in vv)+max(p[i] for p in vv))/2 for i in range(3)))
    for v in obj.data.vertices:
        p=v.co-center;v.co=(p.y,-p.x,p.z)
    export_model(name,[obj],obj,[],0,dict(centered_weapon=True),False)
    bpy.data.objects.remove(obj,do_unlink=True)
