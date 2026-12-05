"""512 px / 32 sample comparison views using the shared IsoRim preview shader."""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
import json,math
import bpy
from mathutils import Vector
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];OUT=ROOT/'.local/renders/batch4'
sys.path.insert(0,str(ROOT/'.local/tools'))
import preview_render as P

def load(name):return json.loads((HERE/name).read_text())
def scene(m,mode):
 if mode=='old':
  # Matches CataphractAncientPaint in the staged runtime proposal: wild 100+
  # armor and ivory paint weather together, while native glow stays bright.
  m=dict(m,factionMaterials=[])
 sc,cam,data,center,mins,maxs,weapons=P.build_scene(m,'young' if mode=='mask' else mode,faction_rgb=(.08,.80,.98))
 sc.render.threads_mode='FIXED';sc.render.threads=4
 sc.render.film_transparent=True
 sc.cycles.use_denoising=True
 if mode=='mask':
  cache={}
  for ob in sc.objects:
   if ob.type!='MESH':continue
   if ob.name.endswith('_outline'):
    # The outline normally has transparent camera-facing backs. Replacing it
    # with opaque mask black would cover every real painted surface.
    ob.hide_render=True;continue
   for slot in ob.material_slots:
    key=bool(slot.material and slot.material.name.split('.')[0] in m['factionMaterials'])
    if key not in cache:
     mat=bpy.data.materials.new('mask_white' if key else 'mask_black');mat.use_nodes=True
     nodes=mat.node_tree.nodes;nodes.clear();out=nodes.new('ShaderNodeOutputMaterial');em=nodes.new('ShaderNodeEmission')
     em.inputs['Color'].default_value=(1,1,1,1) if key else (0,0,0,1);mat.node_tree.links.new(em.outputs[0],out.inputs[0]);cache[key]=mat
    slot.material=cache[key]
 return sc,cam,data,center,mins,maxs

def view(sc,cam,data,loc,target,scale,path,fit=True):
 path.parent.mkdir(parents=True,exist_ok=True)
 P.render_view(sc,cam,data,Vector(loc),Vector(target),scale,str(path),512,32,fit=fit)
 print('RENDERED',path,flush=True)

def closeup(mf):
 sc,cam,data,_,_,_=scene(mf,'young')
 target=Vector((0,.65,1.10))
 view(sc,cam,data,target+Vector((1.4,4.2,1.5)),target,2.42,OUT/'cataphract_centipede'/'face_bridge_closeup.png',fit=False)

def render_fy_only():
 sc,cam,data,center,_,_=scene(load('preview_fy.json'),'young')
 view(sc,cam,data,center+Vector((3.8,4.1,2.9)),center,3.30,OUT/'cataphract_centipede'/'fy_mounted_iso.png')
 sc,cam,data,center,_,_=scene(load('manifest_weapon_cataphract_fy.json'),'young')
 view(sc,cam,data,center+Vector((0,-5,0)),center,2.80,OUT/'weapon_fy_side.png')
 view(sc,cam,data,center+Vector((2.4,-4.5,2.6)),center,3.05,OUT/'weapon_fy_iso.png')
 for ob in sc.objects:
  if ob.type=='MESH':ob.rotation_euler.x=math.pi/2;ob.rotation_euler.z=math.radians(-18)
 bpy.context.view_layer.update();objs=[o for o in sc.objects if o.type=='MESH']
 pts=[o.matrix_world@Vector(c) for o in objs for c in o.bound_box];ground=min(p.z for p in pts)
 for ob in objs:ob.location.z-=ground
 bpy.context.view_layer.update();pts=[o.matrix_world@Vector(c) for o in objs for c in o.bound_box]
 lo=Vector(tuple(min(p[i] for p in pts) for i in range(3)));hi=Vector(tuple(max(p[i] for p in pts) for i in range(3)));center=(lo+hi)/2
 view(sc,cam,data,center+Vector((2.8,-3.1,3.9)),center,3.05,OUT/'weapon_fy_ground.png')

def main():
 if '--fy-only' in sys.argv:
  render_fy_only();return
 mf=load('preview_unarmed.json');target=Vector((0,-.06,1.00))
 if '--close-only' in sys.argv:
  closeup(mf);return
 old_only='--old-only' in sys.argv
 mask_only='--mask-only' in sys.argv
 north_only='--north-only' in sys.argv
 for mode in (('young','faction') if north_only else ('mask',) if mask_only else ('old',) if old_only else ('young','faction','mask','old')):
  sc,cam,data,_,mins,maxs=scene(mf,mode)
  for name,offset in [('south',(0,5,2.25)),('east',(5,0,2.25)),('north',(0,-5,2.25))]:
   if north_only and name!='north':continue
   view(sc,cam,data,target+Vector(offset),target,3.1,OUT/'cataphract_centipede'/f'{mode}_{name}.png')
 if old_only or mask_only or north_only:return
 for kind in ('fy','sr'):
  sc,cam,data,center,mins,maxs=scene(load('preview_'+kind+'.json'),'young')
  view(sc,cam,data,center+Vector((3.8,4.1,2.9)),center,3.30,OUT/'cataphract_centipede'/f'{kind}_mounted_iso.png')
 sc,cam,data,center,mins,maxs=scene(mf,'young')
 view(sc,cam,data,center+Vector((3,3,-3.2)),center,3.15,OUT/'cataphract_centipede'/'underside.png')
 closeup(mf)
 if '--body-only' in sys.argv:return
 for kind in ('fy','sr'):
  m=load('manifest_weapon_cataphract_'+kind+'.json')
  sc,cam,data,center,mins,maxs=scene(m,'young')
  view(sc,cam,data,center+Vector((0,-5,0)),center,2.80,OUT/f'weapon_{kind}_side.png')
  view(sc,cam,data,center+Vector((2.4,-4.5,2.6)),center,3.05,OUT/f'weapon_{kind}_iso.png')
  for ob in sc.objects:
   if ob.type=='MESH':ob.rotation_euler.x=math.pi/2;ob.rotation_euler.z=math.radians(-18)
  bpy.context.view_layer.update()
  objs=[o for o in sc.objects if o.type=='MESH']
  points=[o.matrix_world@Vector(c) for o in objs for c in o.bound_box];ground=min(p.z for p in points)
  for ob in objs:ob.location.z-=ground
  bpy.context.view_layer.update();points=[o.matrix_world@Vector(c) for o in objs for c in o.bound_box]
  lo=Vector(tuple(min(p[i] for p in points) for i in range(3)));hi=Vector(tuple(max(p[i] for p in points) for i in range(3)));center=(lo+hi)/2
  view(sc,cam,data,center+Vector((2.8,-3.1,3.9)),center,3.05,OUT/f'weapon_{kind}_ground.png')

if __name__=='__main__':main()
