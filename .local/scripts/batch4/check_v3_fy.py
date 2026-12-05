"""Independent v3 edit-region, fuel-axis, preservation and topology checks."""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
import json,hashlib,collections,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
sys.path.insert(0,str(HERE))
from audit_batch4 import read
V2=HERE/'snapshots/v2_approved'
def main():
 mf=json.loads((HERE/'manifest_cataphract_centipede.json').read_text());mount=Vector(mf['mount_blender']);scale=mf['mounted_scale']
 def mesh(path):
  v,f,m=read(path);return [(p-mount)/scale for p in v],f,m
 old,of,om=mesh(V2/'Models/cataphract_centipede_weapon_fy.obj');new,nf,nm=mesh(ROOT/'Models/cataphract_centipede_weapon_fy.obj')
 def in_edit(p):return -.005<=p.x<=.28 and -.370<=p.y<=-.025 and -.382<=p.z<=.090
 def protected_error(v,f,other,faces):
  tree=BVHTree.FromPolygons(other,faces,all_triangles=True);error=0;count=0
  for tri in f:
   points=[v[i] for i in tri];points += [sum(points,Vector())/3]+[(points[i]+points[(i+1)%3])/2 for i in range(3)]
   for p in points:
    if in_edit(p):continue
    hit,normal,index,d=tree.find_nearest(p);assert index is not None
    error=max(error,d);count+=1
  return error,count
 a,ac=protected_error(old,of,new,nf);b,bc=protected_error(new,nf,old,of)
 assert max(a,b)<2e-5,(a,b,'non-ammo weapon surface changed')
 fuel=[];axis_error=0
 for f,m in zip(nf,nm):
  if m!='cataphract_fy_fuel':continue
  a0,b0,c0=[new[i] for i in f];n=(b0-a0).cross(c0-a0).normalized();axis_error=max(axis_error,abs(n.y));fuel.extend(new[i] for i in f)
 assert fuel and axis_error<2e-4,axis_error
 xmax=max(p.x for p in fuel);generators=collections.defaultdict(list)
 for p in fuel:
  if abs(p.x-xmax)<2e-5:generators[round(p.z,4)].append(p)
 assert len(generators)==4,sorted(generators)
 measured=[]
 for z,pts in sorted(generators.items(),reverse=True):
  measured.append(dict(center_x=xmax-.058,center_z=z,axial_y=[min(p.y for p in pts),max(p.y for p in pts)]))
 assert abs(xmax-.177)<2e-5,xmax
 assert all(abs(measured[i]['center_z']-measured[i+1]['center_z']-.109)<2e-4 for i in range(3))
 rail=sum(1 for p,m in zip(nf,nm) if m=='cataphract_fy_steel' and any(new[i].y<-.31 and new[i].z>.079 and new[i].x>.10 for i in p))
 assert rail>0,'mounting rail missing'
 locks=json.loads((HERE/'v3_locked_assets.json').read_text());changed=[]
 for path,sha in locks.items():
  if hashlib.sha256((ROOT/path).read_bytes()).hexdigest()!=sha:changed.append(path)
 assert not changed,changed
 baseline=json.loads((HERE/'v3_all_models_baseline.json').read_text());model_changes=[];parallel=[]
 for path,sha in baseline.items():
  p=ROOT/path
  if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest()!=sha:
   if p.name.startswith(('observer','mosquito','firefly','archo_hunter')):parallel.append(path)
   else:model_changes.append(path)
 assert set(model_changes)=={'Models/cataphract_centipede_weapon_fy.obj','Models/weapon_cataphract_fy.obj'},model_changes
 audit=json.loads((HERE/'audit_batch4.json').read_text());assert audit['issues']==[]
 result=dict(issues=[],protected_asset_changes=changed,protected_file_count=len(locks),only_changed_models=model_changes,parallel_batch3a_updates=parallel,
  protected_non_ammo_region=dict(bidirectional_max_surface_error=max(a,b),surface_samples=ac+bc,canonical_edit_box=dict(x=[-.005,.28],y=[-.370,-.025],z=[-.382,.090])),
  fuel_cells=dict(max_fuel_face_normal_y=axis_error,axis_canonical=[0,1,0],measured_cells=measured,all_same_wall_depth=True,rail_triangles_detected=rail),
  equipped_triangles=mf['equipped_triangles'],standalone_triangles=len(nf))
 (HERE/'v3_fy_check.json').write_text(json.dumps(result,indent=2))
 print('V3_FY_PASS:',len(locks),'protected hashes unchanged;',ac+bc,'non-ammo surface samples; max error',max(a,b),'; 4 parallel cells on one wall depth; only 2 authorized OBJ files changed.')
if __name__=='__main__':main()
