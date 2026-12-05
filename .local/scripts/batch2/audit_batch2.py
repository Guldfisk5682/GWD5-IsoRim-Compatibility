"""Independent audit of exported OBJ; no builder statistics used as evidence."""
import sys,json,math,itertools,collections
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'.local/scripts/batch1'))
from audit_batch1 import read_obj,topology
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree

def self_intersections(path):
    vv,ff=read_obj(path);tree=BVHTree.FromPolygons(vv,ff,all_triangles=True,epsilon=0)
    pairs=[]
    for a,b in tree.overlap(tree):
        if a>=b or set(ff[a])&set(ff[b]):continue
        pairs.append((a,b))
    return pairs

def pose(mf,yaw,recoil,leg_angle=0):
    parts=[dict(model=mf['body'],motion='root')]+mf['parts'];transforms={};meshes=[]
    for p in parts:
        vv,ff=read_obj(ROOT/p['model']);local=Matrix.Identity(4)
        px,pz,py=p.get('pivot',(0,0,0));pivot=Vector((px,py,pz))
        if p['motion']=='upper':local=Matrix.Translation(pivot)@Matrix.Rotation(math.radians(yaw),4,'Z')@Matrix.Translation(-pivot)
        if p['motion']=='weapon':local=Matrix.Translation((0,-recoil,0))@local
        if p['motion']=='leg':local=Matrix.Translation(pivot)@Matrix.Rotation(math.radians(leg_angle*(1 if p.get('beat',0)==0 else -1)),4,'X')@Matrix.Translation(-pivot)
        mat=transforms.get(p.get('parent'),Matrix.Identity(4))@local
        stem=Path(p['model']).stem;transforms[stem]=mat
        meshes.append((stem,BVHTree.FromPolygons([mat@v for v in vv],ff,all_triangles=True,epsilon=0)))
    hits=[]
    for (a,aa),(b,bb) in itertools.combinations(meshes,2):
        overlap=aa.overlap(bb)
        if overlap:hits.append(dict(a=a,b=b,triangle_pairs=len(overlap)))
    return hits,len(meshes)*(len(meshes)-1)//2

def main():
    report=dict(method='Independent exported OBJ topology, signed connected volumes and BVH surface intersections',parts=[],models=[],issues=0)
    paths=sorted([*ROOT.glob('Models/black_*.obj'),*ROOT.glob('Models/weapon_high_charge_lance.obj'),*ROOT.glob('Models/weapon_needle_launcher_defence.obj'),*ROOT.glob('Models/floating_cannon_*.obj')])
    for path in paths:
        st=topology(path);self_hits=self_intersections(path)
        st['nonadjacent_self_intersection_pairs']=len(self_hits);report['parts'].append(st)
        bad=any(st[k] for k in ('non_manifold_edges','zero_area_faces','inconsistent_edges','negative_components')) or st['signed_volume']<=0
        bad=bad or bool(self_hits)
        if bad:print('BAD_TOPOLOGY',st)
        report['issues']+=int(bad)
    for kind in ['militor','scyther','lancer','legionary','tesseron','apocriton']:
        p=HERE/f'manifest_black_{kind}.json'
        if not p.exists():print('MISSING',kind);report['issues']+=1;continue
        mf=json.loads(p.read_text());checks=[];pairs=0
        for yaw,recoil,leg in itertools.product(range(0,360,5),[0,.25,.5],[-10,0,10] if kind=='legionary' else [0]):
            hits,n=pose(mf,yaw,recoil,leg);pairs+=n
            if hits:checks.append(dict(yaw=yaw,recoil=recoil,leg_angle=leg,hits=hits))
        count=72*3*(3 if kind=='legionary' else 1)
        model=dict(name='black_'+kind,pose_count=count,pair_checks=pairs,overlap_poses=len(checks),failures=checks)
        report['models'].append(model);report['issues']+=len(checks)
        print('MODEL',kind,'tris',mf['total_triangles'],'poses',count,'overlaps',len(checks))
        if checks:print('FIRST',checks[0])
    (HERE/'audit_batch2.json').write_text(json.dumps(report,indent=2))
    print('AUDIT_ISSUES',report['issues'])
    if report['issues']:sys.exit(1)
if __name__=='__main__':main()
