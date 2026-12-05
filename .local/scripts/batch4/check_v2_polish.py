"""Independent v1 preservation and v2 transform / silhouette measurements."""
from pathlib import Path
import json,hashlib,math,collections
from check_features_scale import read
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];V1=HERE/'snapshots/v1_approved'
def digest(p):
 try:return hashlib.sha256(p.read_bytes()).hexdigest()
 except FileNotFoundError:return None
def bounds(points):return [[min(p[i] for p in points),max(p[i] for p in points)] for i in range(3)]
def extent(b,i):return b[i][1]-b[i][0]
def gray_roof(path):
 v,f=read(path);return max(v[i][2] for face,mat in f if mat in ('cataphract_centipede_bridge','cataphract_centipede_bridge_edge') for i in face)
def front_lean(path):
 v,f=read(path);normal=[0.,0.,0.]
 for face,mat in f:
  if mat not in ('cataphract_centipede_bridge','glow_cataphract_centipede_lime'):continue
  a,b,c=[v[i] for i in face];center=[(a[i]+b[i]+c[i])/3 for i in range(3)]
  if abs(center[0])>.15 or center[1]<.05 or not 1.35<center[2]<1.51:continue
  u=[b[i]-a[i] for i in range(3)];w=[c[i]-a[i] for i in range(3)]
  n=(u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]);size=math.sqrt(sum(x*x for x in n))
  if size and n[1]>.5*size:
   for i in range(3):normal[i]+=n[i]
 assert normal[1]>0,normal
 return math.degrees(math.atan2(abs(normal[2]),normal[1]))
def main():
 mf=json.loads((HERE/'manifest_cataphract_centipede.json').read_text())
 locked=json.loads((HERE/'v2_locked_assets.json').read_text())
 for name,sha in locked.items():assert digest(ROOT/name)==sha,('Approved geometry/source changed',name)
 old=json.loads((V1/'.local/scripts/batch4/manifest_cataphract_centipede.json').read_text())
 baseline=json.loads((V1/'.local/scripts/batch4/audit_batch4.json').read_text())
 audit=json.loads((HERE/'audit_batch4.json').read_text());assert not audit['issues']
 transforms={}
 for kind in ('fy','sr'):
  name=f'Models/cataphract_centipede_weapon_{kind}.obj';vv,ff=read(V1/name);nv,nf=read(ROOT/name)
  part=next(p for p in old['parts'] if p['model']==name);x,z,y=part['pivot'];pivot=(x,y,z)
  scale=mf['mounted_scale'];new=mf['mount_blender']
  expected=[tuple(new[i]+(p[i]-pivot[i])*scale for i in range(3)) for p in vv]
  error=max(math.sqrt(min(sum((p[i]-q[i])**2 for i in range(3)) for q in nv)) for p in expected)
  assert error<5e-6,(kind,error)
  assert len(vv)==len(nv) and len(ff)==len(nf)
  assert collections.Counter(m for _,m in ff)==collections.Counter(m for _,m in nf)
  transforms[kind]=dict(scale=scale,v1_mount=pivot,v2_mount=new,translation=[new[i]-pivot[i] for i in range(3)],max_vertex_error=error,triangles=len(nf))
 hood='Models/cataphract_centipede_body.obj';b0=bounds(read(V1/hood)[0]);b1=bounds(read(ROOT/hood)[0])
 crowns={}
 for revision,root in [('v1',V1),('v2',ROOT)]:
  crowns[revision]=[max(p[2] for p in read(root/('Models/cataphract_centipede_'+suffix+'.obj'))[0]) for suffix in ('body','seg2','seg3','seg4','seg5','seg6')]
 roof0=gray_roof(V1/'Models/cataphract_centipede_bridge.obj');roof1=gray_roof(ROOT/'Models/cataphract_centipede_bridge.obj')
 gap0=crowns['v1'][0]-crowns['v1'][1];gap1=crowns['v2'][0]-crowns['v2'][1]
 assert gap1<gap0*.4,(gap0,gap1)
 paint0=baseline['paint_visibility']['south']['paint_pixels'];paint1=audit['paint_visibility']['south']['paint_pixels'];assert paint1>=2*paint0
 shared=json.loads((HERE/'v2_shared_baseline.json').read_text());changed=[name for name,sha in shared.items() if digest(ROOT/name)!=sha]
 concurrent=[name for name in changed if Path(name).name.startswith(('observer','mosquito','firefly','archo_hunter'))]
 protected=[name for name in changed if name not in concurrent]
 assert not protected,('Protected shared files changed during v2',protected)
 result=dict(revision='v2',locked_files=locked,locked_asset_changes=[],shared_baseline_changes=protected,concurrent_batch3a_changes=concurrent,
  mounted_weapons=transforms,front_arch=dict(v1_bounds=b0,v2_bounds=b1,width_change_percent=100*(extent(b1,0)/extent(b0,0)-1),crown_height_change_percent=100*(b1[2][1]/b0[2][1]-1)),
  dorsal_curve=dict(v1_crowns=crowns['v1'],v2_crowns=crowns['v2'],v1_leading_crown_step=gap0,v2_leading_crown_step=gap1,leading_step_reduction_percent=100*(1-gap1/gap0)),
  bridge=dict(v1_gray_roof=roof0,v2_gray_roof=roof1,v1_height_above_hood=roof0-crowns['v1'][0],v2_height_above_hood=roof1-crowns['v2'][0],front_lean_degrees_from_vertical=front_lean(ROOT/'Models/cataphract_centipede_bridge.obj')),
  paint=dict(v1_south_rays=paint0,v2_south_rays=paint1,gain=paint1/paint0),
  note='Independent exported coordinates and cryptographic identities; mounted weapons retain all v1 triangles and material assignments at uniform 1.15 scale. The approved face, tail, standalone weapons and runtime proposal are byte-identical.')
 (HERE/'v2_polish_check.json').write_text(json.dumps(result,indent=2))
 print('V2_POLISH_PASS:',len(locked),'locked files unchanged; front paint',f'{paint1/paint0:.2f}x;','crown step',f'{gap0:.3f}->{gap1:.3f};','mounted weapon similarity exact; protected shared changes:',protected,'; concurrent Batch 3A updates:',len(concurrent))
if __name__=='__main__':main()
