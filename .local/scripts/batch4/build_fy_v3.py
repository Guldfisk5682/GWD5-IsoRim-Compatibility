"""V3: change only the FY canister stack; export only the two authorized OBJs."""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
import json,hashlib,shutil,copy
import bpy
from mathutils import Vector
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];V2=HERE/'snapshots/v2_approved'
sys.path.insert(0,str(HERE))
import build_cataphract_centipede as B

def load_points(path):
 result=[]
 for line in path.read_text().splitlines():
  q=line.split()
  if q and q[0]=='v':
   x,z,ny=map(float,q[1:4]);result.append(Vector((x,-ny,z)))
 return result

def save_obj(obj,mtl):
 stat=B.finalize_and_validate(obj,clamp_ground=False);obj.data.calc_loop_triangles()
 stat['zero_area_faces']=sum(t.area<1e-10 for t in obj.data.loop_triangles)
 assert stat['non_manifold_edges']==0 and stat['zero_area_faces']==0 and stat['volume']>0,stat
 stage=HERE/'exports/v3';stage.mkdir(parents=True,exist_ok=True)
 output=stage/(obj.name+'.obj')
 # The standard exporter writes its temporary MTL only in this allowed stage.
 B.export_obj_clean(obj,str(output),mtl)
 shutil.copyfile(output,ROOT/'Models'/output.name)
 print('V3_PART',json.dumps(stat),flush=True)
 return stat

def main():
 locks=json.loads((HERE/'v3_locked_assets.json').read_text())
 def check_locks():
  for path,sha in locks.items():assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==sha,path
 check_locks();B.clear_scene();mats=B.make_materials(B.PALETTE)
 gun=B.fy(mats,flush_canisters=True)
 # Preserve the approved export coordinate frame, even though seating the
 # drums changes the bounding box. Non-ammo weapon surfaces must not move.
 old=load_points(V2/'Models/cataphract_centipede_weapon_fy.obj')
 old_local=[(p-Vector(B.MOUNT))/B.MOUNTED_SCALE for p in old]
 origin=Vector(tuple((min(p[i] for p in old_local)+max(p[i] for p in old_local))/2 for i in range(3)))
 drop=gun.copy();drop.data=gun.data.copy();drop.name='weapon_cataphract_fy';bpy.context.collection.objects.link(drop)
 for v in drop.data.vertices:
  p=(v.co-origin)*B.SCALE;v.co=(p.y,-p.x,p.z)
 ds=save_obj(drop,'weapon_cataphract_fy.mtl');assert ds['triangles']<=1200,ds
 gun.name='cataphract_centipede_weapon_fy'
 for v in gun.data.vertices:v.co=Vector(B.MOUNT)+v.co*B.MOUNTED_SCALE
 gs=save_obj(gun,B.MTL)
 mf=json.loads((V2/'.local/scripts/batch4/manifest_cataphract_centipede.json').read_text())
 old_count=next(s['triangles'] for s in mf['stats'] if s['name']==gun.name)
 mf['stats']=[gs if s['name']==gun.name else s for s in mf['stats']]
 mf['equipped_triangles']['FY']+=gs['triangles']-old_count
 mf['total_triangles']=max(mf['equipped_triangles'].values());assert mf['total_triangles']<=5500,mf['equipped_triangles']
 mf['revision']='v3';mf['fy_standalone_origin_canonical']=list(origin)
 mf['notes']=['Accepted v2 centipede body, SR and all MTL files are byte-identical.',
  'V3 changes only FY fuel cells and their mounting rail; original non-ammo export frame retained.']
 B.save_manifest(str(HERE/'manifest_cataphract_centipede.json'),mf)
 for kind in ('fy','sr','unarmed'):
  preview=copy.deepcopy(mf);preview['parts']=[p for p in mf['parts'] if p['motion']!='weapon' or p['weapon']=='CataphractCentipede_'+kind.upper()]
  B.save_manifest(str(HERE/('preview_'+kind+'.json')),preview)
 wm=json.loads((V2/'.local/scripts/batch4/manifest_weapon_cataphract_fy.json').read_text())
 wm.update(total_triangles=ds['triangles'],stats=[ds],revision='v3')
 B.save_manifest(str(HERE/'manifest_weapon_cataphract_fy.json'),wm)
 B.save_manifest(str(HERE/'fy_v3_build.json'),dict(canister_axes_canonical=[[0,1,0]]*4,canister_centers_canonical=[[.119,-.183-i*.012,.017-i*.109] for i in range(4)],
  rail_bounds_canonical=dict(x=[.099,.137],y=[-.344,-.309],z=[-.357,.082]),standalone_origin_canonical=list(origin),equipped_triangles=mf['equipped_triangles'],standalone_triangles=ds['triangles'],
  only_model_writes=['Models/cataphract_centipede_weapon_fy.obj','Models/weapon_cataphract_fy.obj']))
 check_locks();bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'fy_v3.blend'))
 print('FY_V3_BUILD_PASS',mf['equipped_triangles'],flush=True)

if __name__=='__main__':main()
