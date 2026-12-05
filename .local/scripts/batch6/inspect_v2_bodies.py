import sys
sys.dont_write_bytecode=True
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from render_batch6 import *
for b in ['female','fat','hulk']:
 for angle in ['back','iso_back']:
  scene,cam=setup();body(b,True,False,False);view(scene,cam,(0,-.07,.54),.68,angle,OUT/f'v2_{b}_crest_{angle}.png',520)
