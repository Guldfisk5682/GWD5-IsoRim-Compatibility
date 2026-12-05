"""Compare true shell clearance with the conservative convex mating cutter."""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import build_cataphract_centipede as B
import json,shutil
def main():
 B.clear_scene();mats=B.make_materials(B.PALETTE)
 shells=[B.arch(i,mats) for i in range(1,6)]+[B.tail(mats)]
 for i,o in enumerate(shells):
  for prior in shells[:i]:B.trim(o,prior)
 face=B.head(mats)
 for p in shells:
  cutter=B.solid(p).minkowski_sum(B.md.Manifold.cube((.012,.012,.012),True))
  B.assign(face,B.solid(face)-cutter)
 s=B.finalize_and_validate(face,clamp_ground=False);print('TRUE_SHELL_HEAD',s,flush=True)
 out=HERE/'face_trial';out.mkdir(exist_ok=True)
 B.export_obj_clean(face,str(out/'head.obj'),B.MTL)
 shutil.copyfile(B.ROOT/'Models'/B.MTL,out/B.MTL)
 mf=json.loads((HERE/'preview_unarmed.json').read_text())
 for p in mf['parts']:
  if p['model'].endswith('_head.obj'):p['model']=str(out/'head.obj')
 sys.path.insert(0,str(B.ROOT/'.local/tools'));import preview_render as R
 from mathutils import Vector
 sc,cam,data,c,mi,ma,w=R.build_scene(mf,'young');sc.render.threads_mode='FIXED';sc.render.threads=4;sc.cycles.use_denoising=True;sc.render.film_transparent=True
 target=Vector((0,-.06,1.0));R.render_view(sc,cam,data,target+Vector((0,5,2.25)),target,3.1,str(B.ROOT/'.local/renders/batch4/face_trial.png'),512,32)
 (out/'stats.json').write_text(json.dumps(s,indent=2))
if __name__=='__main__':main()
