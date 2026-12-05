import sys
from pathlib import Path
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from build_walkers import knight,phoenix,grenadier
from build_crabs_truck import crab,truck
from build_notircopa import build as notircopa
from weapons import standalone
if __name__=='__main__':
 keys=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
 jobs=dict(knight=knight,phoenix=phoenix,grenadier=grenadier,hermit=crab,bayonet=lambda:crab(True),pit_truck=truck,notircopa=notircopa)
 for key,fn in jobs.items():
  if not keys or key in keys:fn()
 for kind in ['nailgun','deathrays','big_sniper','ice_age']:
  if not keys or kind in keys:standalone(kind)
