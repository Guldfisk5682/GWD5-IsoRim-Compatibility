"""Native OBJ frame and BodyScales preview. All images stay in Batch 6."""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import *
from preview_render import make_flat_bsdf,make_outline_material,isorim_outline
import argparse

def imported(path,scale=(1,1,1),kind='apparel'):
 # Positions, crease-70 normals and outline offsets come from the installed DLL.
 dump=HERE/'native_meshes'/(Path(path).stem+'.json')
 native=json.loads(dump.read_text());palette={m['name']:tuple(m['rgb']) for m in native['materials']}
 if kind=='skin':palette={k:(.63,.48,.36) for k in palette}
 mats={k:make_flat_bsdf(k,c) for k,c in palette.items()}
 # Native coordinates are x-right / y-up / z-front. This swap is a reflection:
 # reverse each face to obtain the same exterior in Blender's x/y-front/z-up.
 def xyz(p):return (p[0]*scale[0],p[2]*scale[1],p[1]*scale[2])
 v=[xyz(p) for p in native['positions']];ff=[(i,i+2,i+1) for i in range(0,len(v),3)]
 mesh=bpy.data.meshes.new(Path(path).stem);mesh.from_pydata(v,[],ff);mesh.update()
 ob=bpy.data.objects.new(mesh.name,mesh);bpy.context.collection.objects.link(ob)
 for mat in mats.values():mesh.materials.append(mat)
 for j,p in enumerate(mesh.polygons):p.material_index=native['material'][j*3];p.use_smooth=True
 normals=[]
 for n in native['normals']:
  q=Vector((n[0]/scale[0],n[2]/scale[1],n[1]/scale[2])).normalized();normals.append(tuple(q))
 mesh.normals_split_custom_set_from_vertices(normals)
 hv=[xyz([p[i]+h[i] for i in range(3)]) for p,h in zip(native['positions'],native['hull'])]
 hm=bpy.data.meshes.new(ob.name+'_outline');hm.from_pydata(hv,[],[tuple(reversed(f)) for f in ff]);hm.update();hull=bpy.data.objects.new(hm.name,hm);bpy.context.collection.objects.link(hull)
 linear=lambda c:(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4)
 for key in mats:hm.materials.append(make_outline_material(tuple(linear(c*.25) for c in palette[key])))
 for j,p in enumerate(hm.polygons):p.material_index=native['material'][j*3]
 return ob

def setup():
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=24;scene.cycles.use_denoising=True;scene.cycles.max_bounces=2;scene.cycles.diffuse_bounces=1;scene.cycles.glossy_bounces=0;scene.cycles.transparent_max_bounces=32;scene.view_settings.view_transform='Standard';scene.render.image_settings.file_format='PNG'
 world=bpy.data.worlds.new('Neutral slate');scene.world=world;world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.32,.36,.41,1);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.85
 for name,rot,power in [('Key',(40,-20,-32),2.4),('Fill',(72,10,140),1.65),('Low',(140,0,20),.6)]:
  data=bpy.data.lights.new(name,'SUN');data.energy=power;ob=bpy.data.objects.new(name,data);scene.collection.objects.link(ob);ob.rotation_euler=[math.radians(x) for x in rot]
 camdata=bpy.data.cameras.new('Camera');camdata.type='ORTHO';cam=bpy.data.objects.new('Camera',camdata);scene.collection.objects.link(cam);scene.camera=cam
 return scene,cam

def view(scene,cam,target,span,angle,path,res=520):
 target=Vector(target);offset={'front':(0,5,0),'back':(0,-5,0),'side':(5,0,0),'iso':(3.6,4.7,2.8),'iso_back':(3.6,-4.7,2.8)}[angle]
 cam.location=target+Vector(offset);cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=span;scene.render.resolution_x=res;scene.render.resolution_y=res;scene.render.resolution_percentage=100;scene.render.filepath=str(path);bpy.ops.render.render(write_still=True)

def body(build,dressed=True,hat=True,belt=True):
 scale=BODY_SCALES[build]
 imported(ISO/'Models'/f'person_{build}_upper.obj',scale,'skin');imported(ISO/'Models'/f'person_{build}_lower.obj',scale,'skin');imported(ISO/'Models/person_head.obj',kind='skin')
 # Native face is separate; included so hat eyeline can be visually judged.
 face=ISO/'Models/person_face.obj'
 if face.exists():imported(face)
 if dressed:imported(ROOT/'Models'/f'apparel_gd_black_windbreaker_{build}.obj',scale)
 if hat:imported(ROOT/'Models/apparel_gd_black_hat.obj')
 if belt:
  parts=[read_obj(ISO/'Models'/f'person_{build}_{k}.obj') for k in ['upper','lower']]
  if dressed:parts.append(read_obj(ROOT/'Models'/f'apparel_gd_black_windbreaker_{build}.obj'))
  _,_,sx,sy=waist(*parts);imported(ROOT/'Models/apparel_gd_polarized_light.obj',(sx*scale[0],sy*scale[1],1))

def main():
 args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [];ap=argparse.ArgumentParser();ap.add_argument('--quick',action='store_true');ap.add_argument('--windbreaker-only',action='store_true');a=ap.parse_args(args)
 jobs=[]
 for b in (['male'] if a.quick else BUILDS):
  for v in ['front','back','side','iso']:jobs.append(('ensemble_'+b+'_'+v,lambda b=b:body(b),v,(0,0,.72),1.64))
 if not a.quick:
  for v in ['front','side','back','iso']:jobs.append(('coat_male_'+v,lambda:body('male',True,False,False),v,(0,0,.43),.94))
  if not a.windbreaker_only:
   for v in ['front','side','back','iso']:
    jobs.append(('hat_alone_'+v,lambda:imported(ROOT/'Models/apparel_gd_black_hat.obj'),v,(0,0,1.25),.88))
    jobs.append(('hat_worn_'+v,lambda:(imported(ISO/'Models/person_head.obj',kind='skin'),imported(ISO/'Models/person_face.obj'),imported(ROOT/'Models/apparel_gd_black_hat.obj')),v,(0,0,1.08),.94))
    jobs.append(('belt_alone_'+v,lambda:imported(ROOT/'Models/apparel_gd_polarized_light.obj'),v,(0,.015,.295),.56))
   for b in ['male','fat','hulk']:
    for v in ['front','iso']:jobs.append(('bare_belt_'+b+'_'+v,lambda b=b:body(b,False,False,True),v,(0,0,.66),1.43))
 for name,fn,angle,target,span in jobs:
  scene,cam=setup();fn();view(scene,cam,target,span,angle,OUT/(name+'.png'),420 if a.quick else 600)
 (HERE/'render_manifest.json').write_text(json.dumps({'native_api':82,'native_outline_width':.03,'source':'Installed ObjLoader.Load hull plus SmoothFigures.NormalsOf','model_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'Models').glob('apparel_gd_*.obj')},'tiles':[name+'.png' for name,fn,angle,target,span in jobs]},indent=2))
 print('RENDERS_COMPLETE',len(jobs))
if __name__=='__main__':main()
