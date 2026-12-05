"""Self-contained Burner-parity six-segment Centipede with GWD5 plasma chainsaw.

The source carapace, face and faction stripes are vendored without redesign.
Only hidden mating surfaces may be trimmed to eliminate exported part crossings.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from batch1_common import *
from batch1_weapons import sword
import vanilla_burner as V
sys.path.insert(0,str(ROOT/'.local/tools/_deps'))
import numpy as np
import manifold3d as m3d

F='centipede_sword'
WF='plasma_sword'
MOUNT=(.88,.10,.63)

MATERIAL_IDS={}

def solid(obj,clearance=0):
    obj.data.calc_loop_triangles()
    coords=np.array([tuple(v.co+v.normal*clearance) for v in obj.data.vertices],dtype=np.float32)
    grouped={}
    for tri in obj.data.loop_triangles:
        mat=obj.data.polygons[tri.polygon_index].material_index
        grouped.setdefault(mat,[]).append(tuple(tri.vertices))
    ids=[]; runs=[0]; triangles=[]
    first=m3d.Manifold.reserve_ids(len(grouped))
    for j,(mat,faces) in enumerate(grouped.items()):
        ids.append(first+j); MATERIAL_IDS[first+j]=obj.data.materials[mat]
        triangles.extend(faces); runs.append(3*len(triangles))
    result=m3d.Manifold(m3d.Mesh(coords,np.array(triangles,dtype=np.uint32),
        run_index=np.array(runs,dtype=np.uint32),run_original_id=np.array(ids,dtype=np.uint32)))
    assert result.status()==m3d.Error.NoError,(obj.name,result.status())
    # Resolve intersecting positive components (embedded optics and tusks).
    chunks=result.decompose()
    if len(chunks)>1:
        result=chunks[0]
        for c in chunks[1:]: result=result+c
    return result

def subtract_hidden(target,cutter):
    """Trim only material hidden inside the next overlapping source shell.

    A convex internal cutter with 40 mm clearance protects the outline hull too.
    No visible dome, mask edge, sensor or external silhouette is redesigned.
    """
    # A filled convex cutter removes the hidden inner skirt as well as the
    # crossing skin. Uniform growth about an interior point strictly contains
    # the original hull, unlike averaged-normal offsets at concave seams.
    cut=solid(cutter).hull()
    mesh=cut.to_mesh(); coords=[Vector(p) for p in mesh.vert_properties[:,:3]]
    nn=[[] for p in coords]
    from itertools import combinations
    for a,b,c in mesh.tri_verts:
        n=(coords[b]-coords[a]).cross(coords[c]-coords[a]).normalized()
        for vi in (a,b,c):
            if not any(n.dot(o)>.99999 for o in nn[vi]): nn[vi].append(n)
    expanded=[]
    for p,normals in zip(coords,nn):
        candidates=list(normals)
        for a,b in combinations(normals,2):
            if a.dot(b)>-.9999: candidates.append((a+b)/(1+a.dot(b)))
        for a,b,c in combinations(normals,3):
            matrix=Matrix((a,b,c))
            if abs(matrix.determinant())>1e-6: candidates.append(matrix.inverted()@Vector((1,1,1)))
        feasible=[d for d in candidates if all(d.dot(n)>=.9999 for n in normals)]
        assert feasible,'Convex cutter offset must have an exterior solution'
        d=min(feasible,key=lambda v:v.length_squared)
        expanded.append(tuple(p+d*.04))
    cut=m3d.Manifold(m3d.Mesh(np.array(expanded,dtype=np.float32),np.array(mesh.tri_verts,dtype=np.uint32))).hull()
    result=(solid(target)-cut).simplify(.0001)
    assert result.status()==m3d.Error.NoError,(target.name,cutter.name,result.status())
    mesh=result.to_mesh(); data=bpy.data.meshes.new(target.name+'_clearance')
    data.from_pydata(mesh.vert_properties[:,:3].tolist(),[],mesh.tri_verts.tolist())
    slots={}
    for run,mid in enumerate(mesh.run_original_id):
        material=MATERIAL_IDS.get(mid,target.data.materials[0])
        if material.name not in slots:
            slots[material.name]=len(data.materials); data.materials.append(material)
        for i in range(mesh.run_index[run]//3,mesh.run_index[run+1]//3):
            data.polygons[i].material_index=slots[material.name]
    target.data=data

def main():
    clear_scene(); V.PREFIX=F+'_'
    pal=dict(V.PALETTE); pal.update(palette(WF)); mats=make_materials(pal)
    ref=V.Surface(); V.build_burner_hood(ref); body=ref.object('body',mats)
    ref=V.Surface(); V.belly(ref); belly=ref.object('belly_build',mats)
    objects=[body]; parts=[entry(body,'upper')]
    for i,(width,spring,rise,center,lean) in enumerate(V.TILES,2):
        ref=V.Surface()
        V.build_burner_tile(ref,i,width,spring,rise,center,lean,
            width_offsets=V.SEG2_WIDTH_OFFSETS if i==2 else None,inner_crown_drop=.035 if i==5 else 0)
        ob=ref.object('seg'+str(i),mats); objects.append(ob); parts.append(entry(ob,'fixed',(0,center,spring),parent=body.name))
    ref=V.Surface(); V.build_burner_tail(ref); tail=ref.object('seg6',mats)
    objects.append(tail); parts.append(entry(tail,'fixed',(0,-.92,.45),parent=body.name))
    ref=V.Surface(); V.build_burner_head(ref); head=ref.object('head',mats)
    objects.append(head); parts.append(entry(head,'fixed',V.HEAD_CENTER,parent=body.name))
    for ob in objects+[belly]:
        finalize_and_validate(ob,clamp_ground=False)
        bm=bmesh.new(); bm.from_mesh(ob.data)
        bmesh.ops.triangulate(bm,faces=bm.faces)
        bm.to_mesh(ob.data); bm.free()
    # The old builder intentionally overlapped armor. Keep the outermost plate
    # in each joint and remove only the underlying, invisible mating material.
    for i,ob in enumerate(objects):
        for prior in objects[:i]: subtract_hidden(ob,prior)
    for ob in objects: subtract_hidden(belly,ob)
    bpy.ops.object.select_all(action='DESELECT')
    body.select_set(True); belly.select_set(True); bpy.context.view_layer.objects.active=body
    bpy.ops.object.join()
    # Same shape and relative spacing; translate the full source assembly to Z=0.
    ground=min(v.co.z for o in objects for v in o.data.vertices)
    for ob in objects:
        for v in ob.data.vertices: v.co.z-=ground
    for p in parts:
        if p['motion']!='upper': p['pivot'][1]-=ground
    anchor=Surface(WF)
    vv=[anchor.vertex((x,y,z)) for z in (.063,.087) for y in (-.012,.012) for x in (-.012,.012)]
    for f in [(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]: anchor.face([vv[i] for i in f],'dark')
    a=anchor.object(F+'_anchor',mats)
    gun=sword(WF,mats,F+'_weapon',x=MOUNT[0],y=MOUNT[1],z=MOUNT[2])
    parts.append(entry(gun,'weapon',MOUNT,parent=body.name,weapon='HeavyPlasmaSword'))
    finish([a]+objects+[gun],pal,F+'.mtl',F,a,parts,['centipede_faction'],
        preview={'front_ortho_scale':2.85,'head_target':(0,.85,.66-ground),'head_ortho_scale':1.30},
        extra={'defName':'R3D_GWD5_CentipedeSword','thingDef':'Mech_CentipedeSword',
               'source_body_ground_translation':-ground,'body_parity':'Burner source geometry; no exterior redesign'})
    standalone(gun,'weapon_heavy_plasma_sword',F+'.mtl',pal,WF)

if __name__=='__main__': main()
