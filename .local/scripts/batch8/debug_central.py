import sys
sys.dont_write_bytecode=True
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from render_batch8 import *
s,cam=setup();imported(PREFIX+'central_recharger',hull=False);aim(cam,(0,0,.42),(12,-18,13));cam.data.ortho_scale=14
box((0,0,-.07),(40,40,.10),(.18,.22,.26));d=OUT/'debug';d.mkdir(exist_ok=True);s.render.filepath=str(d/'central_no_outline.png');bpy.ops.render.render(write_still=True)
