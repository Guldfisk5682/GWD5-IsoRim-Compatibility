"""Surgical v3 build: export exactly three OBJs, preserving every other byte."""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import json,hashlib,math
import build_batch7 as builder
from kit_batch7 import HERE,ROOT,STATS,reset

CHANGED={'Models/turret_gwd5_giant_top_inferno.obj','Models/turret_gwd5_mech_inferno_top.obj','Models/turret_gwd5_railgun_top.obj'}

def main():
 baseline=json.loads((HERE/'v2_baseline.json').read_text())
 old=json.loads((HERE/'manifest_batch7.json').read_text())
 reset()
 builder.family_top('turret_gwd5_giant_top_inferno','inferno')
 builder.family_top('turret_gwd5_mech_inferno_top','inferno',.48,True)
 builder.rail_top('turret_gwd5_railgun_top')
 for stem in ['turret_gwd5_giant_top_inferno','turret_gwd5_mech_inferno_top']:
  STATS[stem].update(thermal_pod_yaw=132,thermal_pod_pitch=10)
 STATS['turret_gwd5_railgun_top'].update(main_rail_gap=.46/3,v2_main_rail_gap=.46)
 old.update(STATS);(HERE/'manifest_batch7.json').write_text(json.dumps(old,indent=2)+'\n')
 result={name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==sha for name,sha in baseline.items()}
 assert all(ok for name,ok in result.items() if name not in CHANGED),[name for name,ok in result.items() if not ok and name not in CHANGED]
 assert all(not result[name] for name in CHANGED),'All three requested edits must be present'
 (HERE/'v3_preservation.json').write_text(json.dumps(dict(changed=sorted(CHANGED),preserved=result,protected_files=len(result)-3,unchanged_batch7_objs=21,all_mtls_unchanged=True,pass_=True),indent=2)+'\n')
 for stem,s in STATS.items():print(stem,s['triangles'],s['bounds_blender'])
 print('V3_SURGICAL_PASS: exactly 3 OBJ changes; other 21 OBJ and all MTL/protected files byte-identical.')
if __name__=='__main__':main()
