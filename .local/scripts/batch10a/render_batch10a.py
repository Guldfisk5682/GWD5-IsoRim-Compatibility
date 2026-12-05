"""Render only isolated Batch 10A manifests with the approved native-style preview."""
import sys,json
from pathlib import Path
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'.local/tools'))
import preview_render as pr
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
quick='quick' in args;keys=[x for x in args if x!='quick']
for p in sorted(HERE.glob('manifest_exp_*.json')):
 key=p.stem.removeprefix('manifest_')
 if keys and key not in keys:continue
 out=ROOT/'.local/renders/batch10a'/key;out.mkdir(exist_ok=True)
 only='01_iso_front_right,03_front,04_side_right,06_back' if quick or key.startswith('exp_weapon_') else ''
 sys.argv=['preview_render','--','--manifest',str(p),'--out',str(out),'--res','384','--samples','8']+(['--only',only] if only else [])
 pr.main()
 print('RENDERED',key,flush=True)
