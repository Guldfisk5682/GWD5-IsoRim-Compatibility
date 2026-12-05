"""Independent audit of exported OBJ text, not the generator's meshes/stats."""
import sys
sys.dont_write_bytecode=True
import json,math,itertools,collections,functools
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]

@functools.lru_cache(maxsize=32)
def read(path):
 vv=[];ff=[];mm=[];mat=None
 for line in Path(path).read_text().splitlines():
  t=line.split()
  if not t:continue
  if t[0]=='v':
   x,z,ny=map(float,t[1:4]);vv.append(Vector((x,-ny,z)))
  elif t[0]=='usemtl':mat=t[1]
  elif t[0]=='f':
   assert len(t)==4,(path,'not triangular')
   ff.append(tuple(int(q.split('/')[0])-1 for q in t[1:]));mm.append(mat)
 return vv,ff,mm

def topology(path):
 vv,ff,mm=read(path);ee=collections.Counter();direct=collections.Counter();graph=collections.defaultdict(set);zero=0
 for a,b,c in ff:
  zero+=int((vv[b]-vv[a]).cross(vv[c]-vv[a]).length<2e-10)
  for i,j in ((a,b),(b,c),(c,a)):
   ee[tuple(sorted((i,j)))]+=1;direct[i,j]+=1;graph[i].add(j);graph[j].add(i)
 groups={};todo=set(graph);n=0
 while todo:
  stack=[todo.pop()]
  while stack:
   i=stack.pop();groups[i]=n
   for j in graph[i]:
    if j in todo:todo.remove(j);stack.append(j)
  n+=1
 volumes=[0.]*n
 for a,b,c in ff:volumes[groups[a]]+=vv[a].dot(vv[b].cross(vv[c]))/6
 bvh=BVHTree.FromPolygons(vv,ff,all_triangles=True,epsilon=0)
 candidates=set(tuple(sorted((a,b))) for a,b in bvh.overlap(bvh) if a!=b and not set(ff[a])&set(ff[b]))
 # BVH's triangle test already rejects separated coplanar triangles. Exclude
 # only adjacent shared-vertex faces, whose contact is manifold topology.
 result=dict(file=str(path.relative_to(ROOT)),triangles=len(ff),non_manifold_edges=sum(v!=2 for v in ee.values()),
  zero_area_faces=zero,inconsistent_edges=sum(direct[a,b]!=direct[b,a] for a,b in ee),
  components=n,negative_components=sum(v<=0 for v in volumes),signed_volume=sum(volumes),
  self_intersections=len(candidates),self_intersection_examples=list(candidates)[:8],
  bounds={k:[min(v[i] for v in vv),max(v[i] for v in vv)] for i,k in enumerate(('right','forward','up'))})
 return result

def active(mf,equip):
 return [dict(model=mf['body'],motion='root')]+[p for p in mf['parts'] if not p.get('weapon') or p['weapon']==equip]

def posed(parts,yaw,recoil,slide):
 transforms={};meshes=[]
 for p in parts:
  vv,ff,_=read(ROOT/p['model']);stem=Path(p['model']).stem
  own=Matrix.Identity(4)
  if p['motion']=='upper':own=Matrix.Rotation(math.radians(yaw),4,'Z')
  if p['motion']=='weapon':own=Matrix.Translation(Vector((slide,-recoil,0)))
  mat=transforms.get(p.get('parent'),Matrix.Identity(4))@own;transforms[stem]=mat
  meshes.append((stem,BVHTree.FromPolygons([mat@v for v in vv],ff,all_triangles=True,epsilon=0)))
 hits=[]
 for (a,aa),(b,bb) in itertools.combinations(meshes,2):
  pairs=aa.overlap(bb)
  if pairs:hits.append(dict(a=a,b=b,triangle_pairs=len(pairs)))
 return hits,len(meshes)*(len(meshes)-1)//2

def paint_check(mf):
 parts=[p for p in active(mf,None) if p['motion']!='weapon'];vv=[];ff=[];mm=[]
 for p in parts:
  a,b,c=read(ROOT/p['model']);off=len(vv);vv.extend(a);ff.extend(tuple(i+off for i in f) for f in b);mm.extend(c)
 bvh=BVHTree.FromPolygons(vv,ff,all_triangles=True)
 center=Vector((0,-.04,.95));result={}
 for view,dir in [('south',Vector((0,5,2.25))),('east',Vector((5,0,2.25))),('north',Vector((0,-5,2.25)))]:
  forward=(-dir).normalized();right=forward.cross(Vector((0,0,1))).normalized();up=right.cross(forward).normalized()
  counts=collections.Counter();pts=[]
  for y in range(256):
   for x in range(256):
    origin=center+dir+right*((x+.5)/256-.5)*3.2+up*((y+.5)/256-.5)*3.2
    hit,normal,index,d=bvh.ray_cast(origin,forward,20)
    if index is not None:
     counts[mm[index]]+=1
     if mm[index] in mf['factionMaterials']:pts.append(tuple(hit))
  paint=sum(counts[n] for n in mf['factionMaterials']);lime=counts['glow_cataphract_centipede_lime']
  result[view]=dict(rays=65536,paint_pixels=paint,lime_pixels=lime,bridge_pixels=counts['cataphract_centipede_bridge'],materials=dict(counts))
  assert paint>80,(view,'paint not readable',result[view])
  assert lime>15,(view,'bridge circuits hidden',result[view])
 assert all('faction' not in m for p in mf['parts'] if p['model'].endswith('_bridge.obj') for m in read(ROOT/p['model'])[2])
 return result

def main():
 mf=json.loads((HERE/'manifest_cataphract_centipede.json').read_text())
 files=sorted(set([mf['body']]+[p['model'] for p in mf['parts']]+['Models/weapon_cataphract_fy.obj','Models/weapon_cataphract_sr.obj']))
 report=dict(method='Exported-OBJ edge incidence, component winding and nonadjacent-triangle BVH self intersections; all active OBJ pairs, including anchor.',parts=[],variants=[])
 issues=[]
 for f in files:
  s=topology(ROOT/f);report['parts'].append(s);print('OBJ',json.dumps(s),flush=True)
  if any(s[k] for k in ('non_manifold_edges','zero_area_faces','inconsistent_edges','negative_components','self_intersections')):issues.append(s['file'])
  if not Path(f).stem.startswith('weapon_') and s['bounds']['up'][0]<-1e-6:issues.append('ground:'+f)
 lookup={s['file']:s for s in report['parts']}
 for eq in mf['equipment_variants']:
  pp=active(mf,eq);checks=[];pairs=0
  for yaw,recoil,slide in itertools.product(range(0,360,15),(0,.10,.25,.40,.50),(-.04,0,.04)):
   hits,n=posed(pp,yaw,recoil,slide);pairs+=n
   if hits:checks.append(dict(yaw=yaw,recoil=recoil,slide=slide,overlaps=hits))
  triangles=sum(lookup[p['model']]['triangles'] for p in pp)
  assert triangles<=5500,(eq,triangles)
  weapon=next(p for p in pp if p['motion']=='weapon')
  body_max=max(max(v.x for v in read(ROOT/p['model'])[0]) for p in pp if p['motion'] not in ('weapon','root'))
  gun_min=min(v.x for v in read(ROOT/weapon['model'])[0])
  clearance=gun_min-body_max-.04
  assert clearance>.02,(eq,clearance)
  report['variants'].append(dict(equipment=eq,triangles=triangles,poses=360,pair_checks=pairs,overlap_poses=len(checks),failures=checks,
   continuous_certificate=dict(weapon_body_separating_x_gap=clearance,world_gap=clearance*mf['scale'],recoil_range=[0,.5],lateral_range=[-.04,.04],
    reasoning='All visible hull parts and selected weapon share one upper rigid yaw; relative hull distances are yaw invariant. Recoil only translates forward axis, preserving positive X separation. Hidden root anchor remains contained below z=.087.')))
  if checks:issues.append(eq)
 for f in ('Models/weapon_cataphract_fy.obj','Models/weapon_cataphract_sr.obj'):assert lookup[f]['triangles']<=1200
 report['paint_visibility']=paint_check(mf)
 if mf.get('revision')=='v2':
  old=json.loads((HERE/'snapshots/v1_approved/.local/scripts/batch4/audit_batch4.json').read_text())
  ratio=report['paint_visibility']['south']['paint_pixels']/old['paint_visibility']['south']['paint_pixels']
  report['front_paint_gain']=ratio
  assert ratio>=2,(ratio,'v2 front cheek bands must be substantially broader')
 report['anchor_note']='Root anchor is deliberately contained in the belly, without a surface crossing; not excluded from any pair checks.'
 report['issues']=issues
 (HERE/'audit_batch4.json').write_text(json.dumps(report,indent=2))
 print('AUDIT_ISSUES',issues,flush=True)
 if issues:sys.exit(1)

if __name__=='__main__':main()
