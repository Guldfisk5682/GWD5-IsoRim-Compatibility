"""Exercise the portable tailoring primitives at human and mech dimensions."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from noir_apparel_kit import *
from mathutils.bvhtree import BVHTree
def main():
    clear_scene();m=mats();results=[]
    for scale in (.72,1.,1.35):
        for flat in (False,True):
            s=surface();fedora(s,(0,0,1.8*scale),(.19*scale,.21*scale),crown=.16*scale,brim=.075*scale,band=.043*scale,hollow=True,flat=flat,thickness=.025*scale)
            o=s.object(f'wearable_hat_{scale}_{flat}',m);st=finalize_and_validate(o,False)
            assert st['non_manifold_edges']==0 and st['volume']>0,st
            o.data.calc_loop_triangles();ff=[tuple(t.vertices) for t in o.data.loop_triangles];vv=[p.co for p in o.data.vertices]
            tree=BVHTree.FromPolygons(vv,ff,all_triangles=True,epsilon=0)
            assert not any(a<b and not(set(ff[a])&set(ff[b])) for a,b in tree.overlap(tree)),o.name
            results.append(st)
        for opening in (18,42):
            s=surface();coat_panel(s,[(.18*scale,.32*scale,.25*scale,.27*scale),(.65*scale,.22*scale,.18*scale,.19*scale),(1.32*scale,.30*scale,.20*scale,.20*scale)],opening=opening,thickness=.026*scale)
            o=s.object(f'human_windbreaker_{scale}_{opening}',m);st=finalize_and_validate(o,False)
            assert st['non_manifold_edges']==0 and st['volume']>0,st
            results.append(st)
    save_manifest(str(HERE/'apparel_kit_validation.json'),dict(cases=results,passed=True))
    print('APPAREL_KIT_PASS:',len(results),'closed human/mech-sized hats and windbreaker shells; hollow crowns are self-intersection free.')
if __name__=='__main__':main()
