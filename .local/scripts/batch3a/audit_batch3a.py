"""Independent checks of actual exported triangles, including every rigid piece.

The builders' statistics are not used. BVHs use unmodified OBJ coordinates.
All articulated parts share the root upper yaw, so pairwise distances are
invariant over continuous yaw; explicit 5-degree poses verify that hierarchy.
"""
import sys,json,math,itertools,collections
from pathlib import Path
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'.local/scripts/batch1'))
from audit_batch1 import read_obj,topology
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree

def main():
    report={'method':'Independent exported OBJ topology, components, self-BVH and posed part BVHs','parts':[],'models':[],'issues':0}
    for key in ['observer','archo_hunter','firefly','mosquito']:
        mf=json.loads((HERE/f'manifest_{key}.json').read_text());meshes=[];total=0
        for p in [dict(model=mf['body'],motion='root')]+mf['parts']:
            path=ROOT/p['model'];vv,ff=read_obj(path);total+=len(ff)
            st=topology(path);st['unused_vertices']=len(vv)-len({i for face in ff for i in face});st['native_discard_faces']=sum((vv[b]-vv[a]).cross(vv[c]-vv[a]).length_squared<1e-12 for a,b,c in ff);tree=BVHTree.FromPolygons(vv,ff,all_triangles=True,epsilon=0)
            hits=[(a,b) for a,b in tree.overlap(tree) if a<b and not set(ff[a])&set(ff[b])]
            st['self_intersection_pairs']=len(hits);st['self_intersection_examples']=hits[:8]
            report['parts'].append(st);meshes.append((p,vv,ff))
            bad=any(st[n] for n in ['non_manifold_edges','zero_area_faces','inconsistent_edges','negative_components','self_intersection_pairs','unused_vertices','native_discard_faces']) or st['signed_volume']<=0 or st['bounds']['up'][0]<-1e-5
            report['issues']+=int(bad)
            if bad:print('BAD',json.dumps(st),flush=True)
        actual={p.as_posix() for p in (ROOT/'Models').glob(key+'*.obj')}
        expected={str(ROOT/mf['body'])}|{str(ROOT/p['model']) for p in mf['parts']}
        assert actual==expected,('unmanifested or missing assets',actual^expected)
        anchor_radius=max(Vector((v.x,v.y)).length for v in meshes[0][1]);anchor_top=max(v.z for v in meshes[0][1])
        continuous_anchor_clearance=[]
        for part,vv,ff in meshes[1:]:
            minz=min(v.z for v in vv)
            dx=max(min(v.x for v in vv),-max(v.x for v in vv),0)
            dy=max(min(v.y for v in vv),-max(v.y for v in vv),0)
            radial_bound=math.hypot(dx,dy)
            assert minz>anchor_top or radial_bound>anchor_radius,(part,'continuous anchor clearance')
            continuous_anchor_clearance.append(dict(part=part['model'],min_z=minz,horizontal_radius_lower_bound=radial_bound))
        failures=[];checks=0
        for yaw in range(0,360,5):
            transforms={};posed=[]
            for p,vv,ff in meshes:
                local=Matrix.Rotation(math.radians(yaw),4,'Z') if p['motion']=='upper' else Matrix.Identity(4)
                transform=transforms.get(p.get('parent'),Matrix.Identity(4))@local
                transforms[Path(p['model']).stem]=transform
                v=[transform@v for v in vv];posed.append((p['model'],BVHTree.FromPolygons(v,ff,all_triangles=True,epsilon=0)))
            for (a,ta),(b,tb) in itertools.combinations(posed,2):
                checks+=1;hits=ta.overlap(tb)
                if hits:failures.append(dict(yaw=yaw,a=a,b=b,pairs=len(hits)))
        info=dict(name=key,triangles=total,budget=mf['triangle_budget'],within_budget=total<=mf['triangle_budget'],pose_count=72,pair_checks=checks,overlap_pairs=len(failures),failures=failures,continuous_anchor_clearance=continuous_anchor_clearance)
        report['models'].append(info);report['issues']+=len(failures)+int(not info['within_budget'])
        print('MODEL',key,total,'of',mf['triangle_budget'],'overlaps',len(failures),flush=True)
        if failures:print('FIRST',json.dumps(failures[:15]),flush=True)
    report['notes']=['No intersecting part pairs excluded, including anchors.',
        'No weapon/recoil or independently swinging legs in these rigid insect/drone rigs.',
        'Continuous common-yaw preserves all inter-part distances; sampled poses additionally test parent composition.',
        'BVH detects surface intersections; topology signed components detect inverted shells.']
    (HERE/'audit_batch3a.json').write_text(json.dumps(report,indent=2))
    print('AUDIT_ISSUES',report['issues'],flush=True)
    if report['issues']:sys.exit(1)
if __name__=='__main__':main()
