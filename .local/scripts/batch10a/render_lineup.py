"""Shared orthographic cell-scale view; all meshes loaded read-only."""
import sys,json,math
from pathlib import Path
sys.dont_write_bytecode=True
import bpy
from mathutils import Vector
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];OUT=ROOT/'.local/renders/batch10a'
sys.path.insert(0,str(ROOT/'.local/tools'))
import preview_render as pr
from iso_export import clear_scene
clear_scene()
items=[('Colonist',None)]+[(k,json.loads((HERE/f'manifest_exp_{k}.json').read_text())) for k in ['knight','phoenix','grenadier','hermit','bayonet','pit_truck']]
for k in ['lancer','scyther']:
 items.append(('vanilla_'+k,json.loads((Path('/home/txc_king/dev/MechModel/.local/scripts/mantis')/f'manifest_{k}.json').read_text())))
outline=pr.make_outline_material();labels=[]
positions=[6.5,4.85,3.2,1.35,-.55,-2.15,-3.8,-5.4,-7.0]
for (label,mf),x in zip(items,positions):
 labels.append({'key':label,'x':x,'scale':1})
 if mf:
  modeldir=Path(mf['model_dir']);palette=pr.parse_mtl(str(modeldir/mf['mtl']));mats={k:pr.make_flat_bsdf(k,v) for k,v in palette.items()}
  files=[mf['body']]+[p['model'] for p in mf.get('parts',[])]
  for f in files:
   bpy.ops.wm.obj_import(filepath=str(modeldir/Path(f).name))
   for o in bpy.context.selected_objects:
    for slot in o.material_slots:
     n=slot.material.name.split('.')[0]
     if n in mats:slot.material=mats[n]
    o.location.x+=x
    bpy.context.view_layer.update()
    for p in o.data.polygons:p.use_smooth=True
    pr.isorim_outline(o,outline,width=.021)
    mod=o.modifiers.new('Crease70','EDGE_SPLIT');mod.split_angle=math.radians(70);mod.use_edge_angle=True
 else:
  # Neutral colonist scale marker, exactly one-cell footprint, 1.50 cells tall.
  mats={k:pr.make_flat_bsdf('colonist_'+k,c) for k,c in {'skin':(.64,.49,.37),'shirt':(.34,.43,.48),'pants':(.21,.23,.25)}.items()}
  for c,r,mat in [((x,0,1.32),(.14,.14,.18),'skin'),((x,0,.89),(.24,.13,.32),'shirt'),((x-.10,0,.33),(.085,.10,.33),'pants'),((x+.10,0,.33),(.085,.10,.33),'pants')]:
   bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,location=c);o=bpy.context.object;o.scale=r;o.data.materials.append(mats[mat]);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);bpy.context.view_layer.update();pr.isorim_outline(o,outline,.018)
# One-cell reference grid; shared projection, no per-model fitting.
gridmat=pr.make_flat_bsdf('grid',(.42,.46,.48))
for x in range(-9,10):
 bpy.ops.mesh.primitive_cube_add(size=1,location=(x,0,-.012));o=bpy.context.object;o.scale=(.004,2,.004);o.data.materials.append(gridmat)
for y in range(-2,3):
 bpy.ops.mesh.primitive_cube_add(size=1,location=(0,y,-.012));o=bpy.context.object;o.scale=(18,.004,.004);o.data.materials.append(gridmat)
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=16;scene.cycles.max_bounces=2;scene.cycles.use_denoising=False;scene.view_settings.view_transform='Standard';scene.render.image_settings.file_format='PNG'
world=bpy.data.worlds.new('World');scene.world=world;world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.20,.23,.24,1);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.9
for name,rot,energy in [('Key',(42,18,-38),2.7),('Fill',(65,-20,145),1.35)]:
 data=bpy.data.lights.new(name,'SUN');data.energy=energy;o=bpy.data.objects.new(name,data);scene.collection.objects.link(o);o.rotation_euler=tuple(math.radians(v) for v in rot)
camd=bpy.data.cameras.new('Camera');camd.type='ORTHO';camd.ortho_scale=16.6;cam=bpy.data.objects.new('Camera',camd);scene.collection.objects.link(cam);scene.camera=cam;cam.location=(-.2,12,4.1);pr.look_at(cam,Vector((-.2,0,.90)))
scene.render.resolution_x=2600;scene.render.resolution_y=650;scene.render.resolution_percentage=100;scene.render.filepath=str(OUT/'scale_lineup_raw.png');bpy.ops.render.render(write_still=True)
from bpy_extras.object_utils import world_to_camera_view
for item in labels:item['projected_x']=world_to_camera_view(scene,cam,Vector((item['x'],0,0))).x
(HERE/'lineup_layout.json').write_text(json.dumps({'items':labels,'cell_grid':1,'ortho_scale':16.6,'colonist_height':1.5,'shared_scale':True},indent=2))
