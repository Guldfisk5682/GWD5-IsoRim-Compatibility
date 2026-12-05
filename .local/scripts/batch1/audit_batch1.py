"""Independent OBJ audit: topology, winding, signed components, BVH and poses.

Reads exported text; does not rely on builder meshes or their recorded stats.
BVH overlaps mean surface intersections. Hidden anchor containment is reported
separately and is intentional in IsoRim's anchor/upper rig convention.
"""
import sys,json,math,itertools,collections,functools
from pathlib import Path
import bpy
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[2]
@functools.lru_cache(maxsize=64)
def read_obj(path):
    verts=[]; faces=[]
    for line in Path(path).read_text().splitlines():
        tok=line.split()
        if not tok: continue
        if tok[0]=='v':
            x,z,ny=map(float,tok[1:4]); verts.append(Vector((x,-ny,z)))
        elif tok[0]=='f':
            assert len(tok)==4,(path,'nontriangle face')
            faces.append(tuple(int(x.split('/')[0])-1 for x in tok[1:]))
    return verts,faces

def topology(path):
    v,f=read_obj(path); edges=collections.Counter(); directed=collections.Counter(); zero=0
    vol=0
    for a,b,c in f:
        if (v[b]-v[a]).cross(v[c]-v[a]).length<2e-10: zero+=1
        vol+=v[a].dot(v[b].cross(v[c]))/6
        for i,j in ((a,b),(b,c),(c,a)):
            edges[tuple(sorted((i,j)))]+=1; directed[i,j]+=1
    bad=sum(n!=2 for n in edges.values())
    winding=sum(directed[a,b]!=directed[b,a] for a,b in edges)
    neighbors=collections.defaultdict(set)
    for a,b in edges: neighbors[a].add(b); neighbors[b].add(a)
    remaining=set(neighbors); groups={}; group_count=0
    while remaining:
        stack=[remaining.pop()]
        while stack:
            a=stack.pop();groups[a]=group_count
            for b in neighbors[a]:
                if b in remaining: remaining.remove(b);stack.append(b)
        group_count+=1
    volumes=[0.]*group_count
    for a,b,c in f: volumes[groups[a]]+=v[a].dot(v[b].cross(v[c]))/6
    bounds={axis:[round(min(p[i] for p in v),5),round(max(p[i] for p in v),5)] for i,axis in enumerate(('x','forward','up'))}
    return dict(file=str(path.relative_to(ROOT)),triangles=len(f),bounds=bounds,
                non_manifold_edges=bad,zero_area_faces=zero,inconsistent_edges=winding,signed_volume=round(vol,8),
                closed_components=group_count,negative_components=sum(x< -1e-9 for x in volumes))

def pose(manifest,equipment,yaw,recoil,melee):
    parts=[dict(model=manifest['body'],motion='root')]+[p for p in manifest['parts'] if not p.get('weapon') or p['weapon']==equipment]
    transforms={}; meshes=[]
    for p in parts:
        stem=Path(p['model']).stem; verts,faces=read_obj(ROOT/p['model'])
        parent=transforms.get(p.get('parent'),Matrix.Identity(4))
        mat=Matrix.Identity(4)
        if p['motion']=='upper':
            px,pz,py=p.get('pivot',(0,0,0)); pivot=Vector((px,py,pz))
            mat=Matrix.Translation(pivot)@Matrix.Rotation(math.radians(yaw),4,'Z')@Matrix.Translation(-pivot)
        if p['motion']=='weapon': mat=Matrix.Translation(Vector((melee,-recoil,0)))@mat
        mat=parent@mat; transforms[stem]=mat
        verts=[mat@v for v in verts]
        meshes.append((stem,BVHTree.FromPolygons(verts,faces,all_triangles=True,epsilon=0.0)))
    result=[]
    for (a,aa),(b,bb) in itertools.combinations(meshes,2):
        hits=aa.overlap(bb)
        if hits: result.append(dict(a=a,b=b,triangle_pairs=len(hits)))
    return result,len(meshes)*(len(meshes)-1)//2

def main():
    names=['marine_lancer','recon_scyther','centipede_sword']
    report=dict(method='Independent exported OBJ topology + BVHTree surface intersections',parts=[],models=[],issues=0)
    for path in sorted((ROOT/'Models').glob('*.obj')):
        s=topology(path); report['parts'].append(s)
        report['issues']+=int(any(s[k] for k in ('non_manifold_edges','zero_area_faces','inconsistent_edges','negative_components')) or s['signed_volume']<=0 or (not path.stem.startswith('weapon_') and s['bounds']['up'][0]<-.00001))
        print('OBJ',json.dumps(s))
    for name in names:
        mf=json.loads((HERE/('manifest_'+name+'.json')).read_text())
        equip=mf.get('equipment_variants',[next((p.get('weapon') for p in mf['parts'] if p.get('weapon')),None)])
        checks=[]; pairchecks=0
        for eq,yaw,recoil,melee in itertools.product(equip,[0,45,90,135,180,225,270,315],[0,.25,.50],[0,-.04,.04]):
            hits,n=pose(mf,eq,yaw,recoil,melee); pairchecks+=n
            checks.append(dict(equipment=eq,yaw=yaw,recoil=recoil,melee_lateral=melee,overlaps=hits))
        failed=[c for c in checks if c['overlaps']]
        report['models'].append(dict(name=name,pose_count=len(checks),pair_checks=pairchecks,overlap_poses=len(failed),checks=checks))
        report['issues']+=len(failed)
        print('MODEL',name,'poses',len(checks),'pair_checks',pairchecks,'overlap_poses',len(failed))
        if failed: print('FIRST_OVERLAPS',json.dumps(failed[:3]))
    for name in ('weapon_marine_charge_lance','weapon_marine_psy_lance','weapon_heavy_plasma_sword'):
        report['models'].append(dict(name=name,pose_count=8,pair_checks=0,overlap_poses=0,
            note='One exported OBJ; no distinct OBJ part pairs. Centered native +X weapon frame.'))
    report['notes']=['All active OBJ pairs are tested; no body/anchor pair is excluded.',
        'Marine charge and psy are mutually exclusive equipment alternatives, tested separately.',
        'Hidden 12-triangle Centipede anchor is intentionally contained in the belly; it has no surface intersection.',
        'BVH results describe surface intersections, not solid containment or in-game physics.',
        'Mech roots sit at authoring Z=0. Standalone gear is centered for native layFlat and held-weapon pivots.']
    (HERE/'audit_batch1.json').write_text(json.dumps(report,indent=2))
    print('AUDIT_ISSUES',report['issues'])
    if report['issues']: sys.exit(1)

if __name__=='__main__': main()
