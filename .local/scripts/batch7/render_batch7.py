"""Api 69 smooth/outline multi-view renders, assembled at actual XML fits."""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];OUT=ROOT/'.local/renders/batch7'
sys.path[:0]=[str(HERE),str(ROOT/'.local/tools')]
import math,json,argparse
import bpy
from mathutils import Vector,Matrix
import preview_render as pr
from compose_batch7 import roster

def scene_for(e):
 manifest=dict(model_dir=str(ROOT/'Models'),mtl=Path(e['base']).with_suffix('.mtl').name,body=e['base'],parts=[dict(model=e['top'])] if e['top'] else [],smoothShading=True,preview={'outline_mode':'isorim'})
 scene,cam,cd,*_=pr.build_scene(manifest,'young')
 scale=1.5 if e['thing']=='PlayerTurret_AutoMortar' else 1
 mats={}
 for path in [e['base'],e['top']]:
  if path:
   for k,rgb in pr.parse_mtl(str((ROOT/path).with_suffix('.mtl'))).items():mats[k]=pr.make_flat_bsdf(k,rgb)
 for o in list(scene.objects):
  if o.type!='MESH':continue
  if e['top'] and o.name.startswith(Path(e['top']).stem):o.location.z=e['topHeight']
  o.scale=(scale,)*3;o.location*=scale
  if not o.name.endswith('_outline'):
   for slot in o.material_slots:
    if slot.material and slot.material.name.split('.')[0] in mats:slot.material=mats[slot.material.name.split('.')[0]]
 scene.render.film_transparent=True
 scene.cycles.use_denoising=True
 scene.cycles.transparent_max_bounces=32
 bpy.context.view_layer.update()
 points=[o.matrix_world@Vector(c) for o in scene.objects if o.type=='MESH' for c in o.bound_box]
 mins=Vector(tuple(min(p[i] for p in points) for i in range(3)));maxs=Vector(tuple(max(p[i] for p in points) for i in range(3)))
 return scene,cam,cd,mins,maxs

def representatives():
 names=['Turret_GiantChargeBlaster','Turret_GiantChargeInferno','Turret_GiantAutoMortar','PlayerTurret_EMPArtillery','PlayerTurret_AntiAirMachineGun','PlayerTurret_AntiAirRocketPod','PlayerTurret_ChargeSleetTurret','PlayerTurret_RailgunTurret','PlayerTurret_ArcTurret','PlayerTurret_LandingAutoMortar','PlayerTurret_Broken','PlayerTurret_AutoMiniTurret','PlayerTurret_AutoChargeBlaster','PlayerTurret_AutoInferno','PlayerTurret_AutoMortar','GD_FullAngelShieldProjector','GD_LowAngelShieldProjector']
 lookup={e['thing']:e for e in roster()};return [lookup[n] for n in names]

def lineup():
 # All objects share ONE world coordinate system and ONE orthographic camera.
 lookup={e['thing']:e for e in roster()}
 names=['PlayerTurret_AutoMiniTurret','GD_FullAngelShieldProjector','PlayerTurret_AntiAirMachineGun','PlayerTurret_RailgunTurret','PlayerTurret_ArcTurret','PlayerTurret_EMPArtillery','Turret_GiantChargeBlaster','Turret_GiantChargeInferno','Turret_GiantAutoMortar']
 # Import each original model directly into one shared scene.
 e=lookup[names[0]];scene,cam,cd,_,_=scene_for(e)
 for o in list(scene.objects):
  if o.type=='MESH':bpy.data.objects.remove(o,do_unlink=True)
 widths=[1,1,2,2,2,3,4.6,4.6,5.8];positions=[];cursor=0
 for w in widths:positions.append(cursor+w/2);cursor+=w+1.0
 centerx=(positions[0]-.5+positions[-1]+2.9)/2
 outline=pr.make_outline_material()
 for name,x in zip(names,positions):
  e=lookup[name];x-=centerx
  for path,up in [(e['base'],0),(e['top'],e['topHeight'])]:
   if not path:continue
   bpy.ops.object.select_all(action='DESELECT');bpy.ops.wm.obj_import(filepath=str(ROOT/path))
   palette=pr.parse_mtl(str((ROOT/path).with_suffix('.mtl')));mats={k:pr.make_flat_bsdf(k,v) for k,v in palette.items()}
   for o in list(bpy.context.selected_objects):
    o.data.transform(o.matrix_world);o.matrix_world=Matrix.Identity(4);o.location=Vector((x,0,up))
    for slot in o.material_slots:
     if slot.material:slot.material=mats[slot.material.name.split('.')[0]]
    for poly in o.data.polygons:poly.use_smooth=True
    bpy.context.view_layer.update()
    pr.isorim_outline(o,outline)
    mod=o.modifiers.new('Crease70','EDGE_SPLIT');mod.split_angle=math.radians(70)
  # Each grid has exact cell spacing and matches its physical footprint.
  size=5 if 'GiantAutoMortar' in name else 4 if 'Giant' in name else 3 if 'EMP' in name else 1 if name in names[:2] else 2
  mat=pr.make_flat_bsdf('grid',(.63,.69,.73))
  verts=[];faces=[]
  for k in range(size+1):
   a=k-size/2
   for rect in [[(x+a-.008,-size/2,-.018),(x+a+.008,-size/2,-.018),(x+a+.008,size/2,-.018),(x+a-.008,size/2,-.018)],[(x-size/2,a-.008,-.018),(x+size/2,a-.008,-.018),(x+size/2,a+.008,-.018),(x-size/2,a+.008,-.018)]]:
    off=len(verts);verts.extend(rect);faces.append(tuple(range(off,off+4)))
  me=bpy.data.meshes.new('cell_grid');me.from_pydata(verts,[],faces);me.materials.append(mat);ob=bpy.data.objects.new('cell_grid',me);scene.collection.objects.link(ob)
 scene.render.film_transparent=True
 scene.render.resolution_x=3000;scene.render.resolution_y=700;scene.render.resolution_percentage=100
 scene.cycles.samples=32;cam.location=Vector((0,-16,15));target=Vector((0,0,.6));pr.look_at(cam,target);cd.ortho_scale=cursor*.99
 scene.render.filepath=str(OUT/'lineup_raw.png');bpy.ops.render.render(write_still=True)
 (HERE/'lineup_labels.json').write_text(json.dumps([dict(thing=name,world_x=x-centerx,width=w) for name,x,w in zip(names,positions,widths)],indent=2))

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--only',default='');args=ap.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
 OUT.mkdir(parents=True,exist_ok=True)
 for e in representatives():
  if args.only and e['thing'] not in args.only.split(','):continue
  scene,cam,cd,mn,mx=scene_for(e);center=(mn+mx)/2;span=max(mx-mn)
  views=[('top',(0,0,12)),('side',(0,-12,0)),('hero',(7,-8,6))]
  for view,delta in views:
   if view=='top':delta=(0,-.001,12)
   pr.render_view(scene,cam,cd,center+Vector(delta),center,span*1.16,str(OUT/(e['thing']+'_'+view+'.png')),400,32,fit=True)
 if not args.only or 'lineup' in args.only.split(','):lineup()
if __name__=='__main__':main()
