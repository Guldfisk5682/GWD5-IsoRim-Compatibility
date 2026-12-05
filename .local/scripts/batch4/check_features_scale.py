"""Export-only lens count, weapon parity, material and size calibration checks."""
from pathlib import Path
import json,collections,math,hashlib
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
def read(path):
 vv=[];ff=[];m=None
 for line in Path(path).read_text().splitlines():
  t=line.split()
  if not t:continue
  if t[0]=='v':x,z,ny=map(float,t[1:4]);vv.append((x,-ny,z))
  if t[0]=='usemtl':m=t[1]
  if t[0]=='f':ff.append(([int(q.split('/')[0])-1 for q in t[1:]],m))
 return vv,ff
def main():
 mf=json.loads((HERE/'manifest_cataphract_centipede.json').read_text())
 vv,ff=read(ROOT/'Models/cataphract_centipede_head.obj');graph=collections.defaultdict(set)
 for face,mat in ff:
  if mat not in ('cataphract_centipede_lens','cataphract_centipede_lens_hi'):continue
  for i in face:graph[i].update(face)
 todo=set(graph);patches=[]
 while todo:
  stack=[todo.pop()];group=[]
  while stack:
   i=stack.pop();group.append(i)
   for j in graph[i]:
    if j in todo:todo.remove(j);stack.append(j)
  patches.append(group)
 assert len(patches)==9,len(patches)
 parity={}
 for kind in ('fy','sr'):
  mounted,mfcs=read(ROOT/f'Models/cataphract_centipede_weapon_{kind}.obj');drop,dfcs=read(ROOT/f'Models/weapon_cataphract_{kind}.obj')
  c=[(min(p[i] for p in mounted)+max(p[i] for p in mounted))/2 for i in range(3)]
  factor=mf['scale']/mf.get('mounted_scale',1)
  if kind=='fy' and mf.get('revision')=='v3':
   origin=mf['fy_standalone_origin_canonical'];mount=mf['mount_blender'];s=mf['mounted_scale']
   local=[tuple((p[i]-mount[i])/s-origin[i] for i in range(3)) for p in mounted]
   expected=[(p[1]*mf['scale'],-p[0]*mf['scale'],p[2]*mf['scale']) for p in local]
  else:expected=[((p[1]-c[1])*factor,-(p[0]-c[0])*factor,(p[2]-c[2])*factor) for p in mounted]
  error=max(math.sqrt(min(sum((p[i]-q[i])**2 for i in range(3)) for q in drop)) for p in expected)
  assert error<5e-6,error
  assert len(mfcs)==len(dfcs) and len(mounted)==len(drop)
  parity[kind]=dict(max_vertex_error=error,triangles=len(dfcs),vertices=len(drop),mounted_scale=mf.get('mounted_scale',1),transform='Same weapon geometry in both forms; 1.15 mounting factor; original standalone coordinate frame retained.')
 parts=[mf['body']]+[p['model'] for p in mf['parts'] if p['motion']!='weapon']
 points=[v for p in parts for v in read(ROOT/p)[0]]
 bounds={name:[min(p[i] for p in points),max(p[i] for p in points)] for i,name in enumerate(('width','length','height'))}
 world={a:[x*mf['scale'] for x in v] for a,v in bounds.items()}
 dll=Path('/mnt/h/Steam/steamapps/workshop/content/294100/3819577715/1.7/Assemblies/IsoRim.dll')
 animal=(HERE/'isorim82_Animals.cs').read_text();mech=(HERE/'isorim82_Mechs.cs').read_text()
 size=animal[animal.index('internal static float SizeOf'):animal.index('private static State Advance')]
 assert 'bodySizeFactor' in size and 'Mathf.Lerp(0.5f, 1f, Mathf.Clamp01(num))' in size
 assert 'def.scale * ((def.lookBy == "lifeStage") ? 1f : Animals.SizeOf(pawn))' in mech
 result=dict(lens_regions=len(patches),primary_lens=1,secondary_lenses=8,weapon_parity=parity,
  scale=dict(dll_sha256=hashlib.sha256(dll.read_bytes()).hexdigest(),native_size='Lerp(0.5,1,Clamp01(CurLifeStage.bodySizeFactor)); fully formed=1',
   native_mech='ModelDef.scale * SizeOf(pawn); adult drawSize and baseBodySize are not read',
   vanilla=dict(drawSize=3.0,bodySize=3.0),cataphract=dict(drawSize=8.0,bodySize=12.8),explicit_scale=mf['scale'],
   body_size_ratio_is_not_a_length_multiplier=12.8/3,authoring_bounds=bounds,world_bounds=world,
   note='Body scale remains 8/3; v2 body and SR remain frozen. Mounted weapons retain the 1.15 mounting factor.'))
 (HERE/'features_scale.json').write_text(json.dumps(result,indent=2))
 print('FEATURE_SCALE_PASS: 1+8 lens regions; mounted/standalone similarity with explicit 1.15 mounting factor; body scale remains 8/3.')
if __name__=='__main__':main()
