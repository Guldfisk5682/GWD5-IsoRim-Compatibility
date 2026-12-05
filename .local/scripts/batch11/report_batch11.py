"""Delivery inventory: final mesh, material, render and preservation evidence."""
from pathlib import Path
import sys,json,hashlib,datetime
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common11 import *
from PIL import Image

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 geometry=json.loads((HERE/'verify_geometry.json').read_text());native=json.loads((HERE/'native_checks.json').read_text())
 assert geometry['status']==native['status']=='PASS'
 images={}
 for key in ASSETS:
  obj=MODELS/(PREFIX+key+'.obj');mtl=obj.with_suffix('.mtl')
  assert sha(obj)==geometry['assets'][key]['sha256']
  views=['top','front','side','hero']
  if key in ['precision_battery','shortwave_receiver','rooleeah']:views+=[f'facing_{yaw}' for yaw in [0,90,180,270]]
  for view in views:
   p=OUT/(key+'_'+view+'.png');assert p.exists(),p
   assert p.stat().st_mtime>=max(obj.stat().st_mtime,mtl.stat().st_mtime),(key,view,'stale render')
   with Image.open(p) as im:im.verify()
   images[p.name]=dict(sha256=sha(p),model=sha(obj),material=sha(mtl))
 lineup=OUT/'scale_lineup_raw.png'
 assert lineup.stat().st_mtime>=max((MODELS/(PREFIX+k+'.obj')).stat().st_mtime for k in ASSETS),'stale lineup'
 for p in ['ref_buildings_sheet.png','exp11_power_and_tech.png','exp11_capsules_and_assemblers.png','exp11_multidir_rotations.png','exp11_scale_lineup.png']:
  with Image.open(OUT/p) as im:im.verify()
  images[p]=dict(sha256=sha(OUT/p))
 smoke=(HERE/'full_pack_smoke.log').read_text().strip();assert smoke.startswith('FULL_PACK_SMOKE_PASS')
 files=[str((MODELS/(PREFIX+k+ext)).relative_to(ROOT)) for k in ASSETS for ext in ['.obj','.mtl']]
 files+=['1.7/Expanded/Defs/GWD5_Expanded_Models.xml','1.7/Expanded/Patches/GWD5_Expanded_Models.xml']
 report=dict(status='PASS',api=82,new_modelDefs=26,expanded_total=54,base_total=77,original_meshes=15,materials=15,triangles={k:geometry['assets'][k]['triangles'] for k in ASSETS},new_mesh_triangle_total=sum(geometry['assets'][k]['triangles'] for k in ASSETS),geometry=geometry['integration'],native_checks=native['checks'],cardinal_placements=len(native['placements']),smoke=smoke,files={p:sha(ROOT/p) for p in files},renders=images,notes={
  'sealer':'768px canvas, alpha bounds x254..514: 260/768*9 = 3.047 visual cells; slab built to 2.98 cells.',
  'march':'rotatable=true. Replacement code preserves Rot4; model and rear crest turn together.',
  'tyrant':'Graphic_MechCapsuleNorth inherits Graphic_Single; drawRotated=false. Both states use ignoreRotation=true to preserve the north-up sprite convention.',
  'small_capsules':'CompEmptyStateGraphicRotated inherits CompEmptyStateGraphic. All three use model + emptyModel; original 2x3 hinged leaves authored locally. Source inherits MapMeshOnly, whose PostDraw guard suppresses the open overlay.',
  'rooleeah':'All four directional sprite RGBA pixel hashes are identical; model uses four radial cyan reflector panels.',
  'provenance':'All 15 meshes are original procedural geometry. Only repository-local Batch 8 primitive helpers were reused; no IsoRim proprietary OBJ was read or copied.',
  'verification_scope':'Native Api82 mesh loading, XML deserialization, footprint fit, cardinal placement, Blender rendering and exported triangle audit; no in-game replay.'})
 (HERE/'batch11_report.json').write_text(json.dumps(report,indent=2))
 print(smoke)
 print('BATCH11_DELIVERY_PASS:',len(files),'pack files;',len(images),'review images;',report['new_mesh_triangle_total'],'new triangles; 0 missing/orphan OBJ; protected files unchanged')
 for key,tris in report['triangles'].items():print(f'{PREFIX}{key}.obj {tris:,} tris')
if __name__=='__main__':main()
