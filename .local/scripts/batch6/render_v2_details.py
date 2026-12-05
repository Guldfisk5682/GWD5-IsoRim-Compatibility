import sys
sys.dont_write_bytecode=True
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from render_batch6 import *
for name,angle,target,span in [('v2_front_filigree','front',(0,.05,.66),.58),('v2_back_crest','back',(0,-.07,.545),.46),('v2_back_crest_iso','iso_back',(0,-.07,.545),.50),('v2_shoulder_side','side',(0,0,.64),.68)]:
 scene,cam=setup();body('male',True,False,False);view(scene,cam,target,span,angle,OUT/(name+'.png'),700)
