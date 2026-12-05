"""Read-only cross-batch showcase: native cell units, one scene, one camera.

21 Batch 7 bindings + 18 Batch 8 bindings (all 17 facility meshes/states).
No Batch 8 script is imported and no model/export function is called.
"""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];OUT=ROOT/'.local/renders/batch7'
sys.path[:0]=[str(HERE),str(ROOT/'.local/tools')]
import math,json,hashlib,re,argparse
import xml.etree.ElementTree as ET
import bpy
from mathutils import Vector,Matrix
from bpy_extras.object_utils import world_to_camera_view
import preview_render as pr
from compose_batch7 import roster
from render_batch7 import scene_for

LABELS={
 'PlayerTurret_AutoMiniTurret':'Mech mini', 'GD_FullAngelShieldProjector':'High shield',
 'GD_LowAngelShieldProjector':'Low shield','GD_AbilityShieldProjector':'Ability shield',
 'PlayerTurret_AntiAirMachineGun':'AA autocannon','PlayerTurret_AntiAirRocketPod':'AA rocket pod',
 'PlayerTurret_ChargeSleetTurret':'Charge sleet','PlayerTurret_RailgunTurret':'Railgun',
 'PlayerTurret_ArcTurret':'Arc turret','Turret_LandingAutoMortar':'Landing mortar / cluster',
 'PlayerTurret_LandingAutoMortar':'Landing mortar / player','PlayerTurret_Broken':'Broken turret',
 'PlayerTurret_AutoChargeBlaster':'Mech charge','PlayerTurret_AutoInferno':'Mech inferno',
 'PlayerTurret_AutoMortar':'Mech mortar','PlayerTurret_EMPArtillery':'EMP artillery',
 'Turret_GiantChargeBlaster':'Giant charge / cluster','PlayerTurret_GiantChargeBlaster':'Giant charge / player',
 'Turret_GiantChargeInferno':'Giant inferno','Turret_GiantAutoMortar':'Giant mortar',
 'Turret_GiantAutoMortar_Script':'Giant mortar / scripted',
 'GD_BandNode':'Band node','GD_CommunicationStation':'Comm station','CentralRecharger':'Central recharger',
 'GiantChargeEnhancer':'Charge enhancer','GiantPlasmaEnhancer':'Plasma enhancer',
 'GD_ShortWaveReceiver':'Shortwave receiver','LargeMechCapsule':'Large capsule / sealed',
 'LargeMechCapsule_Empty':'Large capsule / open','ArchoTrap_BoobyMine':'Archo booby mine',
 'MechServer_Normal':'Mech server / normal','MechServer_True':'Mech server / true',
 'MechServer_False':'Mech server / false','MechAircraftFacility':'Aircraft facility',
 'GD_MechanicalContainer':'Mech container','PsychicRadio':'Psychic radio',
 'PsychicSuppressionMarrow':'Suppression marrow','PsychicBerserkMarrow':'Berserk marrow',
 'PsychicShieldMarrow':'Shield marrow',
}

def xml_vec(text):return [float(x) for x in re.findall(r'-?\d+(?:\.\d+)?',text)]

def entries():
 turrets=[]
 for e in roster():
  actual=[3,3] if e['thing']=='PlayerTurret_AutoMortar' else e['builtFor']
  turrets.append(dict(thing=e['thing'],label=LABELS[e['thing']],base=e['base'],top=e['top'],topHeight=e['topHeight'],size=actual,builtFor=e['builtFor'],fit=[actual[0]/e['builtFor'][0],actual[0]/e['builtFor'][0],actual[1]/e['builtFor'][1]],rotation=0,row=0))
 buildings=[]
 for d in ET.parse(ROOT/'.local/scripts/batch8/GWD5_Models_batch8.xml').getroot():
  name=d.findtext('defName').removeprefix('R3D_GWD5_');size=xml_vec(d.findtext('builtFor'))
  buildings.append(dict(thing=name,label=LABELS[name],base=d.findtext('model'),top=None,topHeight=0,size=size,builtFor=size,fit=[1,1,1],rotation=float(d.findtext('rotation','0')),row=1))
 turrets.sort(key=lambda e:(e['size'][0]*e['size'][1],max(e['size']),e['label']))
 buildings.sort(key=lambda e:(max(e['size']),e['size'][0]*e['size'][1],e['label']))
 assert len(turrets)==21 and len(buildings)==18
 assert {e['base'] for e in buildings}=={str(p.relative_to(ROOT)) for p in (ROOT/'Models').glob('bldg_gwd5_*.obj')}
 return [turrets,buildings]

def import_model(rel,at,fit,rotation,token):
 path=ROOT/rel;palette={}
 for line in path.read_text().splitlines():
  if line.startswith('mtllib '):palette.update(pr.parse_mtl(str(path.parent/line[7:].strip())))
 mats={k:pr.make_flat_bsdf(k,v) for k,v in palette.items()}
 bpy.ops.object.select_all(action='DESELECT');bpy.ops.wm.obj_import(filepath=str(path))
 loaded=list(bpy.context.selected_objects);outline=pr.make_outline_material()
 points=[]
 for obj in loaded:
  obj.data.transform(obj.matrix_world);obj.matrix_world=Matrix.Identity(4);obj.name=token+'_'+path.stem
  for slot in obj.material_slots:
   if slot.material:slot.material=mats[slot.material.name.split('.')[0]]
  for poly in obj.data.polygons:poly.use_smooth=True
  obj.matrix_world=Matrix.Translation(Vector(at))@Matrix.Rotation(math.radians(rotation),4,'Z')@Matrix.Diagonal(Vector((*fit,1)))
  bpy.context.view_layer.update()
  points.extend(obj.matrix_world@p.co for p in obj.data.vertices)
  pr.isorim_outline(obj,outline)
  mod=obj.modifiers.new('Crease70','EDGE_SPLIT');mod.split_angle=math.radians(70)
 return points

def bounds(e):
 points=[]
 for path,height in [(e['base'],0),(e['top'],e['topHeight'])]:
  if not path:continue
  for line in (ROOT/path).read_text().splitlines():
   if line.startswith('v '):
    _,x,y,z,*_=line.split();p=Vector((float(x),-float(z),float(y)+height))
    p=Matrix.Rotation(math.radians(e['rotation']),3,'Z')@p
    points.append(Vector((p.x*e['fit'][0],p.y*e['fit'][2],p.z*e['fit'][1])))
 return [min(p.x for p in points),max(p.x for p in points),min(p.y for p in points),max(p.y for p in points),max(p.z for p in points)]

def rect_mesh(name,rects,material):
 v=[];f=[]
 for rectangle in rects:
  k=len(v);v.extend(rectangle);f.append(tuple(range(k,k+4)))
 me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.materials.append(material)
 obj=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(obj)

def grid(xmin,xmax,ymin,ymax):
 rect_mesh('matte_ground',[[(xmin,ymin,-.030),(xmax,ymin,-.030),(xmax,ymax,-.030),(xmin,ymax,-.030)]],pr.make_flat_bsdf('showcase_ground',(.91,.93,.92)))
 minor=[];major=[]
 for x in range(xmin,xmax+1):
  t=.012 if x%5 else .021;target=minor if x%5 else major
  target.append([(x-t/2,ymin,-.020),(x+t/2,ymin,-.020),(x+t/2,ymax,-.020),(x-t/2,ymax,-.020)])
 for y in range(ymin,ymax+1):
  t=.012 if y%5 else .021;target=minor if y%5 else major
  target.append([(xmin,y-t/2,-.020),(xmax,y-t/2,-.020),(xmax,y+t/2,-.020),(xmin,y+t/2,-.020)])
 rect_mesh('one_cell_grid',minor,pr.make_flat_bsdf('minor_grid',(.74,.79,.79)))
 rect_mesh('five_cell_grid',major,pr.make_flat_bsdf('major_grid',(.64,.70,.71)))

def footprint(e):
 x,y=e['world_at'][:2];w,d=e['size'];t=.028;z=-.009
 rects=[]
 for xx in [x-w/2,x+w/2]:rects.append([(xx-t/2,y-d/2,z),(xx+t/2,y-d/2,z),(xx+t/2,y+d/2,z),(xx-t/2,y+d/2,z)])
 for yy in [y-d/2,y+d/2]:rects.append([(x-w/2,yy-t/2,z),(x+w/2,yy-t/2,z),(x+w/2,yy+t/2,z),(x-w/2,yy+t/2,z)])
 rect_mesh(e['id']+'_native_footprint',rects,pr.make_flat_bsdf('footprint_frame',(.39,.48,.53)))

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--draft',action='store_true');args=ap.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
 rows=entries();all_entries=[];width=0
 hashes={}
 for row_index,row in enumerate(rows):
  cursor=0
  for i,e in enumerate(row):
   e['id']=('T' if row_index==0 else 'B')+f'{i+1:02}';bb=bounds(e);e['local_bounds']=bb
   parity=.5 if int(e['size'][0])%2 else 0
   x=math.ceil(cursor-bb[0]-parity)+parity
   y=(9 if row_index==0 else -10)+(.5 if int(e['size'][1])%2 else 0)
   e['world_at']=[x,y,0];cursor=x+bb[1]+2.0
   for rel in [e['base'],e['top']]:
    if rel:hashes[rel]=hashlib.sha256((ROOT/rel).read_bytes()).hexdigest()
   all_entries.append(e)
  width=max(width,cursor)
 xshift=-math.ceil(width/2)
 for e in all_entries:e['world_at'][0]+=xshift
 scene,cam,cd,_,_=scene_for(roster()[0])
 for obj in list(scene.objects):
  if obj.type=='MESH':bpy.data.objects.remove(obj,do_unlink=True)
 for e in all_entries:
  for rel,up in [(e['base'],0),(e['top'],e['topHeight'])]:
   if rel:
    at=list(e['world_at']);at[2]=up*e['fit'][1]
    import_model(rel,at,[e['fit'][0],e['fit'][2],e['fit'][1]],e['rotation'],e['id'])
  footprint(e)
 xmin=xshift-2;xmax=math.ceil(width)+xshift+1;ymin=-18;ymax=15
 grid(xmin,xmax,ymin,ymax)
 scene.render.film_transparent=True;scene.cycles.samples=6 if args.draft else 20
 scene.render.resolution_x=3840 if args.draft else 9600;scene.render.resolution_y=960 if args.draft else 2400;scene.render.resolution_percentage=100
 target=Vector((0,0,.5));cam.location=target+Vector((0,-80,80));pr.look_at(cam,target);bpy.context.view_layer.update()
 inv=cam.matrix_world.inverted();points=[inv@(obj.matrix_world@Vector(c)) for obj in scene.objects if obj.type=='MESH' for c in obj.bound_box]
 low=Vector((min(p.x for p in points),min(p.y for p in points),0));high=Vector((max(p.x for p in points),max(p.y for p in points),0))
 cam.location+=cam.matrix_world.to_3x3()@((low+high)/2)
 cd.ortho_scale=max((high.x-low.x)*1.035,(high.y-low.y)*scene.render.resolution_x/scene.render.resolution_y*1.08)
 bpy.context.view_layer.update()
 def pixel(p):
  q=world_to_camera_view(scene,cam,Vector(p));return [round(q.x*scene.render.resolution_x,2),round((1-q.y)*scene.render.resolution_y,2)]
 for e in all_entries:
  x,y,z=e['world_at'];bb=e['local_bounds'];baseline_y=4.4 if e['row']==0 else -16.5
  e['label_pixel']=pixel((x,baseline_y,0));e['leader_pixel']=pixel((x,y+min(bb[2],-e['size'][1]/2)-.12,0))
  # Cell boundaries remain integer-aligned on the single global grid.
  assert abs((x-e['size'][0]/2)-round(x-e['size'][0]/2))<1e-6
  assert abs((y-e['size'][1]/2)-round(y-e['size'][1]/2))<1e-6
 coverage=dict(batch7_bindings=21,batch8_bindings=18,batch8_distinct_meshes=17,all_batch8_meshes_included=True)
 metadata=dict(entries=all_entries,coverage=coverage,source_hashes=hashes,camera=dict(type='ORTHO',orthographic_scale=cd.ortho_scale,elevation_degrees=45,azimuth_degrees=0,one_scene=True),resolution=[scene.render.resolution_x,scene.render.resolution_y],grid_cell_world_units=1,viewport_bounds=[xmin,xmax,ymin,ymax],row_banner_pixels=[pixel((xmin+.3,13.4,0)),pixel((xmin+.3,-3.0,0))],draft=args.draft)
 suffix='_draft' if args.draft else ''
 (HERE/('combined_lineup'+suffix+'.json')).write_text(json.dumps(metadata,indent=2)+'\n')
 scene.render.filepath=str(OUT/('all_turrets_and_buildings_scale_lineup_raw'+suffix+'.png'));bpy.ops.render.render(write_still=True)
 assert all(hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==sha for p,sha in hashes.items()),'Source models changed during render'
 print('COMBINED_LINEUP_PASS: 21 turret bindings + 18 facility bindings; 17/17 Batch 8 meshes. One world-cell camera.',flush=True)
if __name__=='__main__':main()
