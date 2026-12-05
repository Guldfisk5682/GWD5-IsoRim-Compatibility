import sys
from pathlib import Path
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];sys.path.insert(0,str(ROOT/'.local/tools'))
import preview_render as p
for key in ['exp_grenadier','exp_hermit','exp_bayonet','exp_pit_truck','exp_weapon_nailgun','exp_weapon_deathrays','exp_weapon_big_sniper','exp_weapon_ice_age']:
 only='13_standalone_ground' if key.startswith('exp_weapon') else '09_head_closeup'
 sys.argv=['preview_render','--','--manifest',str(HERE/('manifest_'+key+'.json')),'--out',str(ROOT/'.local/renders/batch10a'/key),'--res','384','--samples','16','--only',only];p.main()
