"""Render Api82-loaded positions, smooth70 normals and actual outline hulls."""
import sys,argparse,hashlib
sys.dont_write_bytecode=True
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE));sys.path.insert(0,str(HERE.parent/'batch8'));sys.path.insert(0,str(HERE.parents[2]/'.local/tools'))
from common11 import *
import bpy
from mathutils import Vector,Matrix
from preview_render import make_flat_bsdf,make_outline_material,srgb_to_lin
import render_batch8 as r8

def imported(key,pos=(0,0,0),yaw=0):
 data=json.loads((HERE/'native_meshes'/(PREFIX+key+'.json')).read_text());R=Matrix.Translation(Vector(pos))@Matrix.Rotation(-math.radians(yaw),4,'Z')
 def xyz(p):return R@Vector((p[0],p[2],p[1]))
 v=[tuple(xyz(p)) for p in data['positions']];ff=[(i,i+2,i+1) for i in range(0,len(v),3)]
 me=bpy.data.meshes.new(key);me.from_pydata(v,[],ff);me.update();ob=bpy.data.objects.new(key,me);bpy.context.collection.objects.link(ob)
 for mat in data['materials']:me.materials.append(make_flat_bsdf(mat['name'],mat['rgb']))
 for i,p in enumerate(me.polygons):p.material_index=data['material'][i*3];p.use_smooth=True
 nr=R.to_3x3();me.normals_split_custom_set_from_vertices([nr@Vector((n[0],n[2],n[1])) for n in data['normals']])
 hv=[tuple(xyz([p[i]+h[i] for i in range(3)])) for p,h in zip(data['positions'],data['hull'])]
 hm=bpy.data.meshes.new(key+'_outline');hm.from_pydata(hv,[],[tuple(reversed(f)) for f in ff]);hm.update();ho=bpy.data.objects.new(hm.name,hm);bpy.context.collection.objects.link(ho)
 for mat in data['materials']:hm.materials.append(make_outline_material(tuple(srgb_to_lin(c*.25) for c in mat['rgb'])))
 for i,p in enumerate(hm.polygons):p.material_index=data['material'][i*3]
 return ob

def ground(size,pos=(0,0,0),swap=False):
 w,d=size
 if swap:w,d=d,w
 x,y,z=pos
 for xx in [-w/2,w/2]:r8.box((x+xx,y,-.013),(.012,d,.012),(.43,.49,.51))
 for yy in [-d/2,d/2]:r8.box((x,y+yy,-.013),(w,.012,.012),(.43,.49,.51))

def tile(key,view,yaw=0):
 s,cam=r8.setup(480,480);s.cycles.samples=12
 ob=imported(key,yaw=yaw);pp=[v.co.copy() for v in ob.data.vertices]
 h=max(p.z for p in pp)
 offsets={'top':(0,0,20),'front':(0,-20,0),'side':(20,0,0),'hero':(10,-15,13),'facing':(0,-12,16)}
 r8.aim(cam,(0,0,h*.5),offsets[view])
 inv=cam.matrix_world.inverted();p2=[inv@p for p in pp]
 w=max(p.x for p in p2)-min(p.x for p in p2);d=max(p.y for p in p2)-min(p.y for p in p2)
 shift=cam.matrix_world.to_3x3()@Vector(((max(p.x for p in p2)+min(p.x for p in p2))/2,(max(p.y for p in p2)+min(p.y for p in p2))/2,0));cam.location+=shift
 cam.data.ortho_scale=max(w,d)*1.22
 r8.box((0,0,-.065),(40,40,.08),(.18,.22,.26));ground(ASSETS[key][0],swap=yaw in [90,270])
 stem=key+'_'+(f'facing_{yaw}' if view=='facing' else view)
 s.render.filepath=str(OUT/(stem+'.png'));bpy.ops.render.render(write_still=True)
 print('BATCH11_RENDER',stem,flush=True)

def colonist(pos):
 x,y,z=pos
 # Preview-only 1.70 cell human, consistent absolute world scale.
 for dx in [-.11,.11]:r8.box((x+dx,y,.36),(.16,.20,.72),(.21,.24,.28))
 r8.box((x,y,.95),(.45,.25,.58),(.53,.59,.59))
 for dx in [-.31,.31]:r8.box((x+dx,y,.98),(.15,.19,.58),(.53,.59,.59))
 bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,radius=1,location=(x,y,1.48));o=bpy.context.object;o.scale=(.19,.17,.22);o.data.materials.append(make_flat_bsdf('preview_colonist_skin',(.74,.63,.49)))

def lineup():
 s,cam=r8.setup(2400,1400);s.cycles.samples=20
 layout=[('march_capsule',(-10,7,0)),('march_capsule_empty',(-3.5,7,0)),('tyrant_capsule',(3.5,7,0)),('tyrant_capsule_empty',(10,7,0)),
 ('mech_assembler',(-10,0,0)),('small_capsule_closed',(-4.5,0,0)),('small_capsule_open',(0,0,0)),('sealer_box',(5,0,0)),('band_node',(10,0,0)),
 ('wireless_charge',(-10,-5,0)),('precision_battery',(-6,-5,0)),('pulse_reactor',(-2,-5,0)),('shortwave_receiver',(2,-5,0)),('rooleeah',(6,-5,0)),('broadshield',(9,-5,0))]
 for key,pos in layout:imported(key,pos);ground(ASSETS[key][0],pos)
 colonist((12,-5,0));ground((1,1),(12,-5,0))
 r8.box((0,2,-.09),(34,26,.12),(.17,.21,.25))
 for x in range(-17,18):r8.box((x,2,-.024),(.012,26,.008),(.31,.36,.40))
 for y in range(-11,16):r8.box((0,y,-.023),(34,.012,.008),(.31,.36,.40))
 r8.aim(cam,(0,2,.6),(8,-28,30));cam.data.ortho_scale=35
 s.render.filepath=str(OUT/'scale_lineup_raw.png');bpy.ops.render.render(write_still=True)
 from bpy_extras.object_utils import world_to_camera_view
 labels=[]
 for key,pos in layout+[('colonist',(12,-5,0))]:
  size=ASSETS[key][0] if key in ASSETS else (1,1)
  p=world_to_camera_view(s,cam,Vector((pos[0],pos[1]-size[1]/2-.34,.05)))
  labels.append(dict(key=key,size=size,xy=[p.x*2400,(1-p.y)*1400]))
 (HERE/'lineup_labels.json').write_text(json.dumps(labels,indent=2))

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--only',default='');ap.add_argument('--lineup',action='store_true');ap.add_argument('--rotations',action='store_true')
 a=ap.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
 if a.lineup:lineup();return
 if a.rotations:
  for key in (a.only.split(',') if a.only else ['precision_battery','shortwave_receiver','rooleeah']):
   for yaw in [0,90,180,270]:tile(key,'facing',yaw)
  return
 keys=a.only.split(',') if a.only else ASSETS
 for key in keys:
  for view in ['top','front','side','hero']:tile(key,view)
 (HERE/'render_hashes.json').write_text(json.dumps({k:hashlib.sha256((MODELS/(PREFIX+k+'.obj')).read_bytes()).hexdigest() for k in ASSETS},indent=2))
if __name__=='__main__':main()
