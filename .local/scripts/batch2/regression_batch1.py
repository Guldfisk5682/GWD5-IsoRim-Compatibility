"""Run the original Batch 1 exported-OBJ checks without altering its scripts."""
from pathlib import Path
import sys,json,itertools,hashlib
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'.local/scripts/batch1'))
from audit_batch1 import topology,pose
def main():
    results=[];hashes=json.loads((HERE/'batch1_baseline.json').read_text())
    for name,digest in hashes.items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
    for name in hashes:
        if not name.endswith('.obj'):continue
        st=topology(ROOT/name)
        assert not any(st[k] for k in ('non_manifold_edges','zero_area_faces','inconsistent_edges','negative_components')),st
    for name in ['marine_lancer','recon_scyther','centipede_sword']:
        mf=json.loads((ROOT/'.local/scripts/batch1'/f'manifest_{name}.json').read_text())
        equip=mf.get('equipment_variants',[next((p.get('weapon') for p in mf['parts'] if p.get('weapon')),None)])
        count=0;pairs=0
        for eq,yaw,recoil,melee in itertools.product(equip,range(0,360,45),[0,.25,.5],[0,-.04,.04]):
            hits,n=pose(mf,eq,yaw,recoil,melee);assert not hits,(name,eq,yaw,recoil,melee,hits)
            count+=1;pairs+=n
        results.append(dict(model=name,poses=count,pair_checks=pairs,surface_intersections=0))
    report=dict(protected_hashes=len(hashes),all_hashes_unchanged=True,models=results)
    (HERE/'regression_batch1.json').write_text(json.dumps(report,indent=2));print('BATCH1_REGRESSION_PASS',report)
if __name__=='__main__':main()
