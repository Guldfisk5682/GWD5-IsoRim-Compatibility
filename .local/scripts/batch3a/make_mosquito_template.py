"""Capture the approved v3 exports for surgical, topology-preserving transforms."""
import sys,json,hashlib
from pathlib import Path
sys.dont_write_bytecode=True
import bpy
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'.local/scripts/batch1'));from audit_batch1 import read_obj
base=ROOT/json.loads((HERE/'v4_context.json').read_text())['baseline']
mf=json.loads((base/'manifest_mosquito.json').read_text());result={'source':str(base.relative_to(ROOT)),'parts':[],'wing_pivots':{}}
for p in mf['parts']:
 path=base/p['model'];v,f=read_obj(path);materials=[];mat=None
 for l in path.read_text().splitlines():
  if l.startswith('usemtl '):mat=l.split()[1]
  elif l.startswith('f '):materials.append(mat)
 result['parts'].append({'name':Path(p['model']).stem,'vertices':[list(p) for p in v],'faces':f,'materials':materials,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
bpy.ops.wm.open_mainfile(filepath=str(base/'mosquito.blend'))
from mathutils import Vector
for side in [-1,1]:
 roots=[]
 for j in [0,1]:
  ob=bpy.data.objects[f'mosquito_wing_{side}_{j}']
  roots.extend(v.co.copy() for v in ob.data.vertices if abs(ob.data.attributes['param_u'].data[v.index].value)<1e-6)
 result['wing_pivots'][str(side)]=list(sum(roots,Vector())/len(roots))
(HERE/'mosquito_v3_meshes.json').write_text(json.dumps(result,separators=(',',':'))+'\n')
print('MOSQUITO_V3_TEMPLATE',len(result['parts']),'parts',result['wing_pivots'])
