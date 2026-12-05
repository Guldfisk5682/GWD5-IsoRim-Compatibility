"""Topology/self-intersection audit of preview props and composite part pairs."""
import sys,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
sys.path.insert(0,str(HERE))
from audit_batch2 import topology,self_intersections,pose
def main():
    stats=[]
    for p in sorted((HERE/'showcase_models').glob('*.obj')):
        st=topology(p);st['nonadjacent_self_intersection_pairs']=len(self_intersections(p));stats.append(st)
        assert not any(st[k] for k in ['non_manifold_edges','zero_area_faces','inconsistent_edges','negative_components','nonadjacent_self_intersection_pairs']),st
    mf=json.loads((HERE/'manifest_tesseron_orbit_showcase.json').read_text());hits,pairs=pose(mf,0,0)
    assert not hits,hits
    result=dict(passed=True,parts=stats,composite_pair_checks=pairs,composite_surface_intersections=0)
    (HERE/'audit_showcase.json').write_text(json.dumps(result,indent=2))
    print('SHOWCASE_AUDIT_PASS:',len(stats),'closed OBJ; 0 self intersections;',pairs,'composite part-pair checks, 0 overlaps.')
if __name__=='__main__':main()
