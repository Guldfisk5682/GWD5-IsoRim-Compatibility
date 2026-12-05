"""Render the exact Api82 positions, SmoothFigures normals and native outline.
All preview-only floor, cell lines and annotations stay in Batch 8 renders.
"""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE));sys.path.insert(0,str(HERE.parents[2]/'.local/tools'))
from common import *
import bpy
from mathutils import Vector
from preview_render import make_flat_bsdf,make_outline_material,srgb_to_lin
import argparse

def imported(stem,offset=(0,0,0),hull=True):
 data=json.loads((HERE/'native_meshes'/(stem+'.json')).read_text());off=Vector(offset)
 # Native Y-up to Blender Z-up swaps Y and Z: reverse triangle winding.
 def xyz(p):return Vector((p[0],p[2],p[1]))+off
 v=[tuple(xyz(p)) for p in data['positions']];ff=[(i,i+2,i+1) for i in range(0,len(v),3)]
 mesh=bpy.data.meshes.new(stem);mesh.from_pydata(v,[],ff);mesh.update();ob=bpy.data.objects.new(stem,mesh);bpy.context.collection.objects.link(ob)
 for mat in data['materials']:mesh.materials.append(make_flat_bsdf(mat['name'],mat['rgb']))
 for i,p in enumerate(mesh.polygons):p.material_index=data['material'][i*3];p.use_smooth=True
 mesh.normals_split_custom_set_from_vertices([(n[0],n[2],n[1]) for n in data['normals']])
 if hull:
  hv=[tuple(xyz([p[i]+h[i] for i in range(3)])) for p,h in zip(data['positions'],data['hull'])]
  hm=bpy.data.meshes.new(stem+'_outline');hm.from_pydata(hv,[],[tuple(reversed(f)) for f in ff]);hm.update();ho=bpy.data.objects.new(hm.name,hm);bpy.context.collection.objects.link(ho)
  for mat in data['materials']:hm.materials.append(make_outline_material(tuple(srgb_to_lin(c*.25) for c in mat['rgb'])))
  for i,p in enumerate(hm.polygons):p.material_index=data['material'][i*3]
 return ob

def box(c,s,rgb):
 bpy.ops.mesh.primitive_cube_add(size=1,location=c);o=bpy.context.object;o.dimensions=s;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(make_flat_bsdf('preview_grid',rgb));return o

def setup(resx=480,resy=480):
 bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=16;s.cycles.use_denoising=True;s.cycles.max_bounces=2;s.cycles.diffuse_bounces=1;s.cycles.glossy_bounces=0;s.cycles.transparent_max_bounces=32;s.view_settings.view_transform='Standard';s.render.image_settings.file_format='PNG';s.render.resolution_x=resx;s.render.resolution_y=resy;s.render.resolution_percentage=100
 w=bpy.data.worlds.new('slate');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs['Color'].default_value=(.22,.27,.32,1);w.node_tree.nodes['Background'].inputs['Strength'].default_value=.85
 camera_bg=w.node_tree.nodes.new('ShaderNodeBackground');camera_bg.inputs['Color'].default_value=(*(srgb_to_lin(c) for c in (.18,.22,.26)),1);camera_bg.inputs['Strength'].default_value=1
 mix=w.node_tree.nodes.new('ShaderNodeMixShader');ray=w.node_tree.nodes.new('ShaderNodeLightPath');w.node_tree.links.new(ray.outputs['Is Camera Ray'],mix.inputs[0]);w.node_tree.links.new(w.node_tree.nodes['Background'].outputs[0],mix.inputs[1]);w.node_tree.links.new(camera_bg.outputs[0],mix.inputs[2]);w.node_tree.links.new(mix.outputs[0],w.node_tree.nodes['World Output'].inputs['Surface'])
 for name,angles,energy in [('Key',(35,-25,-35),2.25),('Fill',(65,20,135),1.25)]:
  d=bpy.data.lights.new(name,'SUN');d.energy=energy;d.angle=math.radians(8);o=bpy.data.objects.new(name,d);s.collection.objects.link(o);o.rotation_euler=tuple(math.radians(a) for a in angles)
 d=bpy.data.cameras.new('Camera');d.type='ORTHO';cam=bpy.data.objects.new('Camera',d);s.collection.objects.link(cam);s.camera=cam
 return s,cam

def aim(cam,target,offset):
 t=Vector(target);cam.location=t+Vector(offset);cam.rotation_euler=(t-cam.location).to_track_quat('-Z','Y').to_euler();bpy.context.view_layer.update()

def render_tile(key,angle,docked=False):
 s,cam=setup(640 if docked else 480,640 if docked else 480)
 ob=imported(PREFIX+key);points=[v.co.copy() for v in ob.data.vertices]
 if docked:
  an=imported('annihilator_assembled',(0,DOCK_NORTH_OFFSET,.26));points.extend(v.co.copy() for v in an.data.vertices)
 zmax=max(p.z for p in points);target=(0,0,zmax*.40)
 offsets={'top':(0,0,20),'side':(20,0,0),'hero':(12,-18,13)};aim(cam,target,offsets[angle])
 inv=cam.matrix_world.inverted();proj=[inv@p for p in points];width=max(p.x for p in proj)-min(p.x for p in proj);height=max(p.y for p in proj)-min(p.y for p in proj)
 # Center the actual silhouette in each orthographic view.
 shift=cam.matrix_world.to_3x3()@Vector(((max(p.x for p in proj)+min(p.x for p in proj))/2,(max(p.y for p in proj)+min(p.y for p in proj))/2,0));cam.location+=shift;cam.data.ortho_scale=max(width,height)*1.22
 box((0,0,-.07),(max(40,width*3),max(40,width*3),.10),(.18,.22,.26))
 size=next(size for k,size,ref,g in ASSETS if k==key)
 # Quiet footprint border, visible as a world-space scale cue around each model.
 for x in [-size[0]/2,size[0]/2]:box((x,0,-.014),(.015,size[1],.01),(.43,.49,.51))
 for y in [-size[1]/2,size[1]/2]:box((0,y,-.014),(size[0],.015,.01),(.43,.49,.51))
 name=('annihilator_docked_'+angle if docked else key+'_'+angle)+'.png';s.render.filepath=str(OUT/name);bpy.ops.render.render(write_still=True);print('BATCH8_RENDER',name,flush=True)

def lineup():
 s,cam=setup(2400,1100);s.cycles.samples=24
 # Same world-cell units and one orthographic camera for every asset.
 layout=[('shortwave_receiver',(-21,-1,0)),('archo_booby_mine',(-19,-1,0)),('band_node',(-16.5,-1,0)),('charge_enhancer',(-13,-1,0)),('large_capsule',(-8,-1,0)),('psychic_radio',(-1.5,-1,0)),('aircraft_facility',(5.5,-1,0)),('central_recharger',(15.5,0,0))]
 for key,pos in layout:
  imported(PREFIX+key,pos);size=next(size for k,size,r,g in ASSETS if k==key)
  for x in [-size[0]/2,size[0]/2]:box((x+pos[0],pos[1],-.012),(.035,size[1],.02),(.72,.63,.35))
  for y in [-size[1]/2,size[1]/2]:box((pos[0],y+pos[1],-.012),(size[0],.035,.02),(.72,.63,.35))
 box((0,0,-.09),(48,17,.12),(.17,.21,.25))
 for x in range(-24,25):box((x,0,-.023),(.014,17,.008),(.31,.36,.40))
 for y in range(-8,9):box((0,y,-.022),(48,.014,.008),(.31,.36,.40))
 aim(cam,(0,0,.6),(17,-40,31));cam.data.ortho_scale=52
 s.render.filepath=str(OUT/'facilities_scale_lineup_raw.png');bpy.ops.render.render(write_still=True)
 from bpy_extras.object_utils import world_to_camera_view
 labels=[]
 for key,pos in layout:
  size=next(size for k,size,r,g in ASSETS if k==key);p=world_to_camera_view(s,cam,Vector((pos[0],pos[1]-size[1]/2-.30,.05)))
  labels.append({'key':key,'size':list(size),'xy':[p.x*2400,(1-p.y)*1100]})
 (HERE/'lineup_labels.json').write_text(json.dumps(labels,indent=2));print('BATCH8_RENDER lineup',flush=True)

def record_hashes(keys):
 hashes=json.loads((HERE/'render_hashes.json').read_text()) if (HERE/'render_hashes.json').exists() else {}
 hashes.update({k:hashlib.sha256((MODELS/(PREFIX+k+'.obj')).read_bytes()).hexdigest() for k in keys})
 hashes['_material']=hashlib.sha256((MODELS/'bldg_gwd5_batch8.mtl').read_bytes()).hexdigest()
 hashes['_annihilator']=hashlib.sha256((MODELS/'annihilator_assembled.obj').read_bytes()).hexdigest()
 (HERE/'render_hashes.json').write_text(json.dumps(hashes,indent=2))

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--only',default='');ap.add_argument('--lineup',action='store_true');a=ap.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
 if a.lineup:lineup();return
 selected=set(a.only.split(',')) if a.only else {k for k,_,_,_ in ASSETS}
 for key,size,ref,g in ASSETS:
  if key not in selected:continue
  for angle in ['top','side','hero']:render_tile(key,angle)
  record_hashes([key])
 if 'central_recharger' in selected:
  for angle in ['hero','top','side']:render_tile('central_recharger',angle,True)
 record_hashes(selected)
if __name__=='__main__':main()
