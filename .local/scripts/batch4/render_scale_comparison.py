"""One shared world, orthographic camera and one-cell floor grid; no image scaling."""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
import json,math,xml.etree.ElementTree as ET
import bpy
from mathutils import Matrix,Vector
from bpy_extras.object_utils import world_to_camera_view
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];OUT=ROOT/'.local/renders/batch4'
sys.path.insert(0,str(ROOT/'.local/tools'))
import preview_render as P
from iso_export import write_mtl

def points(files):
 out=[]
 for file in files:
  for line in (ROOT/file).read_text().splitlines():
   q=line.split()
   if q and q[0]=='v':x,z,ny=map(float,q[1:4]);out.append(Vector((x,-ny,z)))
 return out
def bounds(v):return [[min(p[i] for p in v),max(p[i] for p in v)] for i in range(3)]
def unarmed(m):return [m['body']]+[p['model'] for p in m['parts'] if p['motion'] not in ('weapon','turret')]
def line(name,coords,mat,width=.010):
 c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.resolution_u=1;c.bevel_depth=width;c.bevel_resolution=0
 s=c.splines.new('POLY');s.points.add(len(coords)-1)
 for p,q in zip(s.points,coords):p.co=(*q,1)
 ob=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(ob);ob.data.materials.append(mat)
 return ob

def main():
 vanilla=json.loads((ROOT/'.local/scripts/batch1/manifest_centipede_sword.json').read_text())
 boss=json.loads((HERE/'manifest_cataphract_centipede.json').read_text())
 vf,bf=unarmed(vanilla),unarmed(boss)
 vb,bb=bounds(points(vf)),bounds(points(bf))
 native_scale=float(ET.parse(HERE/'defs_batch4.xml').getroot()[0].findtext('scale'))
 stage=HERE/'scale_proof';stage.mkdir(exist_ok=True)
 pal=P.parse_mtl(str(ROOT/'Models'/vanilla['mtl']));pal.update(P.parse_mtl(str(ROOT/'Models'/boss['mtl'])))
 write_mtl(str(stage/'palette.mtl'),pal,comment='Read-only model palettes combined for scale proof; no mod MTL writes.')
 manifest=dict(model_dir=str(ROOT/'Models'),mtl=str(stage/'palette.mtl'),body=vf[0],
  parts=[dict(model=f,motion='fixed') for f in vf[1:]+bf],factionMaterials=[],smoothShading=True,preview=dict(outline_mode='isorim'))
 sc,cam,camdata,_,_,_,_=P.build_scene(manifest,'young')
 sc.render.threads_mode='FIXED';sc.render.threads=4;sc.cycles.use_denoising=True;sc.cycles.samples=32
 sc.render.resolution_x=1600;sc.render.resolution_y=1000;sc.render.resolution_percentage=100
 sc.render.film_transparent=False
 sc.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.045,.055,.070,1)
 models={
  'vanilla':dict(name='Vanilla Centipede',drawSize=3.0,bodySize=3.0,scale=1.0,authoring_bounds=vb,
   translation=[4.4,3.5-vb[1][1],0],files=vf,source='Better IsoRim / CentipedeSword body (vanilla Burner-parity); weapon omitted'),
  'cataphract':dict(name='Mech_CataphractCentipede',drawSize=8.0,bodySize=12.8,scale=native_scale,authoring_bounds=bb,
   translation=[-1.0,3.5-bb[1][1]*native_scale,0],files=bf,source='Accepted v2 body; unchanged OBJ bytes; weapon omitted; H includes bridge and beacon')}
 allpoints=[]
 for key,m in models.items():
  s=m['scale'];m['world_dimensions_WLH']=[(q[1]-q[0])*s for q in m['authoring_bounds']]
  m['world_bounds']=[[q[0]*s+m['translation'][i],q[1]*s+m['translation'][i]] for i,q in enumerate(m['authoring_bounds'])]
  prefix='centipede_sword_' if key=='vanilla' else 'cataphract_centipede_'
  transform=Matrix.Translation(Vector(m['translation']))@Matrix.Scale(s,4)
  for ob in list(sc.objects):
   if ob.type=='MESH' and ob.name.startswith(prefix):
    ob.matrix_world=transform@ob.matrix_world
    if not ob.name.endswith('_outline'):allpoints.extend(ob.matrix_world@Vector(c) for c in ob.bound_box)
 # World unit floor: each quad is exactly one RimWorld cell on each side.
 tile0=P.make_flat_bsdf('grid_tile_a',(.30,.335,.37));tile1=P.make_flat_bsdf('grid_tile_b',(.325,.36,.395));gridmat=P.make_flat_bsdf('grid_lines',(.20,.235,.27))
 vv=[];ff=[];colors=[]
 for x in range(-5,7):
  for y in range(-6,6):
   off=len(vv);vv.extend([(x,y,-.008),(x+1,y,-.008),(x+1,y+1,-.008),(x,y+1,-.008)]);ff.append(tuple(range(off,off+4)));colors.append((x+y)%2)
 mesh=bpy.data.meshes.new('one_cell_floor');mesh.from_pydata(vv,[],ff);mesh.materials.append(tile0);mesh.materials.append(tile1)
 floor=bpy.data.objects.new(mesh.name,mesh);sc.collection.objects.link(floor)
 for p,c in zip(mesh.polygons,colors):p.material_index=c
 for x in range(-5,8):line('grid_x_'+str(x),[(x,-6,-.006),(x,6,-.006)],gridmat,.006)
 for y in range(-6,7):line('grid_y_'+str(y),[(-5,y,-.006),(7,y,-.006)],gridmat,.006)
 teal=P.make_flat_bsdf('vanilla_measure',(.26,.86,.95));gold=P.make_flat_bsdf('boss_measure',(.98,.83,.22))
 for key,m in models.items():
  mat=teal if key=='vanilla' else gold;b=m['world_bounds'];xmin,xmax=b[0];ymin,ymax=b[1];h=m['world_dimensions_WLH'][2]
  line(key+'_footprint',[(xmin,ymin,.012),(xmax,ymin,.012),(xmax,ymax,.012),(xmin,ymax,.012),(xmin,ymin,.012)],mat,.012)
  xx=xmax+.22 if key=='vanilla' else xmin-.22
  line(key+'_height',[(xx,ymax+.22,0),(xx,ymax+.22,h)],mat,.014)
  for z in [0,*range(1,math.ceil(h)),h]:line(key+'_height_tick',[(xx-.09,ymax+.22,z),(xx+.09,ymax+.22,z)],mat,.012)
 # Fit both subjects together; geometry is scaled only by each actual ModelDef.
 lo=Vector(tuple(min(p[i] for p in allpoints) for i in range(3)));hi=Vector(tuple(max(p[i] for p in allpoints) for i in range(3)));target=(lo+hi)/2
 cam.location=target+Vector((-11,15,13));P.look_at(cam,target);bpy.context.view_layer.update()
 inverse=cam.matrix_world.inverted();projected=[inverse@p for p in allpoints]
 # Center projected subject bounds without rescaling either subject individually.
 center=Vector(((min(p.x for p in projected)+max(p.x for p in projected))/2,(min(p.y for p in projected)+max(p.y for p in projected))/2,0))
 cam.location+=cam.matrix_world.to_3x3()@center;bpy.context.view_layer.update()
 camdata.ortho_scale=1;frame=camdata.view_frame(scene=sc);fw=max(p.x for p in frame)-min(p.x for p in frame);fh=max(p.y for p in frame)-min(p.y for p in frame)
 spanx=max(p.x for p in projected)-min(p.x for p in projected);spany=max(p.y for p in projected)-min(p.y for p in projected)
 camdata.ortho_scale=max(spanx/fw,spany/fh)*1.23
 sc.render.filepath=str(OUT/'scale_comparison_scene.png');bpy.ops.render.render(write_still=True)
 metadata=dict(grid_cell_size=1,shared_orthographic_camera=True,independent_image_scaling=False,
  camera=dict(location=list(cam.location),rotation=list(cam.rotation_euler),ortho_scale=camdata.ortho_scale,resolution=[1600,1000],samples=32,threads=4),
  models=models,configured_scale_ratio=native_scale,
  note='Dimensions are measured from the approved exported meshes, without outline expansion or weapons. Current v2 mesh dimensions supersede early rough estimates; no approved mesh was resized.')
 (HERE/'scale_comparison.json').write_text(json.dumps(metadata,indent=2))
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(stage/'world_scale.blend'))
 print('SCALE_COMPARISON_PASS',json.dumps({k:v['world_dimensions_WLH'] for k,v in models.items()}),flush=True)

if __name__=='__main__':main()
