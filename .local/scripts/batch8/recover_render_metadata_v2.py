"""Recover completed frame provenance if a long Blender process is terminated.
Requires a full completed model-frame log plus source -> native dump -> PNG
mtime ordering and already-passed native geometry hashes; never renders a frame
or marks missing/stale frames complete.
"""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import *
log=(HERE/'render_v2.log').read_text();native=json.loads((HERE/'verify_native.json').read_text())
hashes=json.loads((HERE/'render_hashes.json').read_text())
mtl=MODELS/'bldg_gwd5_batch8.mtl'
for key,_,_,_ in ASSETS:
 obj=MODELS/(PREFIX+key+'.obj');cache=HERE/'native_meshes'/(PREFIX+key+'.json')
 assert hashlib.sha256(obj.read_bytes()).hexdigest()==native['assets'][key]['sha256'],key
 assert max(obj.stat().st_mtime_ns,mtl.stat().st_mtime_ns)<=cache.stat().st_mtime_ns,key
 data=json.loads(cache.read_text());assert all(not m['glow'] for m in data['materials']),key
 for angle in ['top','side','hero']:
  name=key+'_'+angle+'.png';image=OUT/name
  assert 'BATCH8_RENDER '+name in log,(key,'incomplete log')
  assert image.stat().st_mtime_ns>=cache.stat().st_mtime_ns,(name,'stale PNG')
 hashes[key]=hashlib.sha256(obj.read_bytes()).hexdigest()
hashes['_material']=hashlib.sha256(mtl.read_bytes()).hexdigest()
hashes['_annihilator']=hashlib.sha256((MODELS/'annihilator_assembled.obj').read_bytes()).hexdigest()
(HERE/'render_hashes.json').write_text(json.dumps(hashes,indent=2))
print('RECOVERED_51_COMPLETED_V2_MODEL_FRAMES_WITH_NATIVE_SOURCE_ORDERING')
