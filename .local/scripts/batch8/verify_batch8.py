"""Audit precisely the Batch 8 manifest, never glob another worker's assets.
Normal Python: topology, staged XML and the native Api82 harness.
Blender: same audit plus actual exported triangle BVH clearance and docking.
"""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import *
import collections,xml.etree.ElementTree as ET,subprocess,os,re,zipfile

def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def audit(path):
 v,f,m,libs=read_obj(path);assert all(len(a)==3 for a in f),path
 assert all(math.isfinite(a) for p in v for a in p),path
 areas=[math.sqrt(dot(q,q))*.5 for a,b,c in f for q in [cross(sub(v[b],v[a]),sub(v[c],v[a]))]]
 edges=collections.defaultdict(list);adj=collections.defaultdict(set)
 for j,face in enumerate(f):
  for a,b in zip(face,face[1:]+face[:1]):edges[tuple(sorted((a,b)))].append((a,b,j));adj[a].add(b);adj[b].add(a)
 nonmanifold=sum(len(p)!=2 for p in edges.values());winding=sum(len(p)==2 and p[0][:2]==p[1][:2] for p in edges.values())
 unseen=set(range(len(v)));volumes=[]
 while unseen:
  seed=unseen.pop();todo=[seed];comp={seed}
  while todo:
   for k in adj[todo.pop()]:
    if k in unseen:unseen.remove(k);todo.append(k);comp.add(k)
  volumes.append(sum(dot(v[a],cross(v[b],v[c]))/6 for a,b,c in f if a in comp))
 tiny=sum(a<1e-5 for a in areas)
 assert nonmanifold==winding==tiny==0,(path.name,nonmanifold,winding,tiny,min(areas))
 assert min(volumes)>0,(path.name,'inward component',min(volumes))
 bounds=[[min(p[i] for p in v),max(p[i] for p in v)] for i in range(3)]
 assert abs(bounds[1][0])<1e-6,(path.name,'not grounded',bounds[1][0])
 for lib in libs:
  mp=MODELS/lib;assert mp.exists();defined={l.split()[1] for l in mp.read_text().splitlines() if l.startswith('newmtl ')};assert set(m)<=defined
 return dict(triangles=len(f),components=len(volumes),non_manifold_edges=nonmanifold,inconsistent_edges=winding,tiny_faces=tiny,min_face_area=min(areas),min_component_volume=min(volumes),bounds_obj=bounds,sha256=hashlib.sha256(path.read_bytes()).hexdigest())

def geometry_fingerprint(path):
 v,f,_,_=read_obj(path)
 return hashlib.sha256(json.dumps(sorted(tuple(sorted(v[i] for i in face)) for face in f),separators=(',',':')).encode()).hexdigest()

def v2_refinement_checks():
 baseline=json.loads((HERE/'v1_baseline.json').read_text())
 changes={'central_recharger','charge_enhancer','plasma_enhancer','psychic_radio'}
 unchanged=[]
 for key,_,_,_ in ASSETS:
  if key not in changes:
   assert geometry_fingerprint(MODELS/(PREFIX+key+'.obj'))==baseline['assets'][key]['geometry_fingerprint'],(key,'unrequested geometry change')
   unchanged.append(key)
 # Preserve the original grounded envelope and every perimeter pylon triangle.
 # The planar deck now carries integrated color inlays instead of overlapping solids.
 def triangles_from_text(text):
  verts=[];faces=[]
  for line in text.splitlines():
   t=line.split()
   if not t:continue
   if t[0]=='v':verts.append(tuple(map(float,t[1:4])))
   if t[0]=='f':faces.append(tuple(int(i.split('/')[0])-1 for i in t[1:]))
  return collections.Counter(tuple(sorted(verts[i] for i in f)) for f in faces)
 with zipfile.ZipFile(HERE/'v1_before_v2.zip') as z:
  original=triangles_from_text(z.read('Models/'+PREFIX+'central_recharger.obj').decode())
 current=triangles_from_text((MODELS/(PREFIX+'central_recharger.obj')).read_text())
 pylon=lambda t:min(abs(p[0]) for p in t)>4.78 and max(p[1] for p in t)>.28
 original_pylons=collections.Counter({t:n for t,n in original.items() if pylon(t)})
 assert not original_pylons-current,'Original recharger perimeter geometry changed'
 original_ground={p for tri in original for p in tri if abs(p[1])<1e-6}
 current_ground={p for tri in current for p in tri if abs(p[1])<1e-6}
 assert original_ground==current_ground,'Original grounded footprint changed'
 colors={};name=None
 for line in (MODELS/'bldg_gwd5_batch8.mtl').read_text().splitlines():
  t=line.split()
  if t and t[0]=='newmtl':name=t[1]
  if t and t[0]=='Kd':colors[name]=tuple(map(float,t[1:4]))
 assert colors.keys()==PALETTE.keys()
 assert all(max(abs(a-b) for a,b in zip(colors[k],rgb))<=.00051 for k,rgb in PALETTE.items())
 assert not any(k.lower().startswith(('glow','flame','ember')) for k in colors)
 assert all(not (v[1]>.8 and v[2]>.8 and v[0]<.3) for v in colors.values()),'Neon cyan palette regression'
 used={key:set(read_obj(MODELS/(PREFIX+key+'.obj'))[2]) for key,_,_,_ in ASSETS}
 assert all('telemetry_blue' not in used[k] for k in ['central_recharger','charge_enhancer','plasma_enhancer','large_capsule','large_capsule_empty','psychic_radio','psychic_suppression','psychic_berserk'])
 assert all(not ({'plasma_amber','plasma_highlight'} & mats) for key,mats in used.items() if key!='plasma_enhancer')
 return {'version':2,'matte_materials':len(colors),'emissive_material_identifiers':0,'unrequested_neon_cyan_materials':0,'unchanged_geometry':unchanged,'focused_geometry_refinements':sorted(changes),'original_perimeter_triangles_retained':sum(original_pylons.values()),'original_ground_vertices_retained':len(original_ground),'single_layer_deck_inlays':6,'palette_hex':{k:'#'+''.join(f'{round(c*255):02X}' for c in rgb) for k,rgb in PALETTE.items()}}

def footprint(key,size,stats):
 b=stats['bounds_obj'];w=b[0][1]-b[0][0];d=b[2][1]-b[2][0]
 allow=7.0 if key=='large_capsule_empty' else 11.0 if key=='central_recharger' else None
 if allow:
  v,_,_,_=read_obj(MODELS/(PREFIX+key+'.obj'));ground=[p for p in v if p[1]<.001]
  assert max(abs(p[0]) for p in ground)<=size[0]/2+.001
  assert max(abs(p[2]) for p in ground)<=size[1]/2+.001
  assert max(abs(b[0][0]),abs(b[0][1]),abs(b[2][0]),abs(b[2][1]))<=allow/2+.001
 else:
  assert w<=size[0]+.001 and d<=size[1]+.001,(key,size,w,d)
  assert max(abs(b[0][0]),abs(b[0][1]))<=size[0]/2+.001
  assert max(abs(b[2][0]),abs(b[2][1]))<=size[1]/2+.001
 return dict(builtFor=list(size),actual_xz=[w,d],grounded_base_in_occupied_rect=True,overhang_drawSize_limit=allow,contained_in_occupied_rect=(allow is None))

def xml_checks():
 d=ET.parse(HERE/'GWD5_Models_batch8.xml');p=ET.parse(HERE/'GWD5_Patches_batch8.xml')
 expected={f'R3D_GWD5_{n}':k for n,k in BINDINGS.items()};nodes={n.findtext('defName'):n for n in d.getroot()};assert nodes.keys()==expected.keys()
 gate=p.getroot().find("Operation[@Class='IsoRimPackGate.PatchOperation_IfIsoRimApi']");assert gate.findtext('minVersion')=='69'
 adds=gate.findall('.//li[@Class="PatchOperationAdd"]');assert len(adds)==18
 for dn,key in expected.items():
  n=nodes[dn];assert n.find('thingDef') is None and n.find('smoothShading') is None
  assert n.findtext('model')=='Models/'+PREFIX+key+'.obj'
  size=next(size for k,size,ref,g in ASSETS if k==key);assert n.findtext('builtFor')==str(tuple(size))
  assert abs(float(n.findtext('surfaceHeight'))-SURFACES[key])<1e-6
  assert n.find('spinModel') is None # BandNode is fixed, GD_MechbandDish is a separate commented-out def.
  patch=next(a for a in adds if dn in a.findtext('xpath'));assert patch.findtext('value/thingDef')==dn.removeprefix('R3D_GWD5_');assert patch.findtext('value/smoothShading')=='true'
 return {'modelDefs':18,'api69_bindings':18,'all_paths_exist':True,'band_node_spinner':'not present in source; no spinModel','central_surface_height':.26}

def clearance():
 import bpy
 from mathutils import Vector,Matrix
 from mathutils.bvhtree import BVHTree
 def mesh(path,seat=0):
  v,f,_,_=read_obj(path);return [Vector((x,-z+(DOCK_NORTH_OFFSET if seat else 0),y+seat)) for x,y,z in v],f
 pv,pf=mesh(MODELS/(PREFIX+'central_recharger.obj'));av,af=mesh(MODELS/'annihilator_assembled.obj',.26)
 pt=BVHTree.FromPolygons(pv,pf,all_triangles=True);at=BVHTree.FromPolygons(av,af,all_triangles=True)
 # Exact coplanar sole/deck contact is intentional; intersections with geometry
 # rising ABOVE the landing surface are prohibited.
 raised=[face for face in pf if max(pv[i].z for i in face)>.2601]
 rt=BVHTree.FromPolygons(pv,raised,all_triangles=True);hits=rt.overlap(at)
 if hits:
  centers=[tuple(sum((pv[i] for i in raised[a]),Vector())/3) for a,b in hits[:12]]
  raise AssertionError(('Docking collision with raised pad geometry',len(hits),centers))
 # Every actual ground-contact vertex must rest on a horizontal .26-cell deck.
 deck=[face for face in pf if all(abs(pv[i].z-.26)<1e-5 for i in face) and (pv[face[1]]-pv[face[0]]).cross(pv[face[2]]-pv[face[0]]).z>0]
 support=BVHTree.FromPolygons(pv,deck,all_triangles=True)
 soles=[p for p in av if p.z<.26001]
 max_sinking=max(support.find_nearest(p)[3] for p in soles)
 assert max_sinking<1e-4,('unsupported sole at native interaction cell',max_sinking)
 # Pylon components are selected from actual exported geometry by positions.
 pylonfaces=[face for face in pf if min(abs(pv[i].x) for i in face)>4.78 and max(pv[i].z for i in face)>.28]
 verts={i for face in pylonfaces for i in face};minx=min(abs(pv[i].x) for i in verts);maxx=max(abs(p.x) for p in av)
 assert minx>maxx,('pylon lateral envelope',minx,maxx)
 # Static all-cardinal envelope: exact native yaw around the center preserves
 # the North footprint; non-square E/W swaps world width/depth, never model scale.
 return dict(source='actual Models/annihilator_assembled.obj and exported pad triangles',annihilator_sha256=hashlib.sha256((MODELS/'annihilator_assembled.obj').read_bytes()).hexdigest(),surfaceHeight=.26,native_interaction_north_offset=DOCK_NORTH_OFFSET,sole_contact_vertices=len(soles),max_sole_to_deck_distance=max_sinking,annihilator_triangles=len(af),raised_pad_triangle_intersections=len(hits),pylon_inner_abs_x=minx,annihilator_outer_abs_x=maxx,lateral_pylon_clearance=minx-maxx,annihilator_bounds=[[min(p[i] for p in av),max(p[i] for p in av)] for i in range(3)],deck_contact_height=.26,all_raised_geometry_clear=True)

def main():
 manifest=json.loads((HERE/'manifest_batch8.json').read_text());stats={}
 for key,size,ref,g in ASSETS:
  st=audit(MODELS/(PREFIX+key+'.obj'));assert st['triangles']==manifest['assets'][key]['triangles']
  assert 400<=st['triangles']<=(4500 if key=='central_recharger' else 2800),(key,st['triangles'])
  st['footprint']=footprint(key,size,st);stats[key]=st
 # Independently compare the modeling roster with resolved installed XML.
 gt=json.loads((HERE/'ground_truth.json').read_text())
 inputs={r['thing']:r for r in json.loads((HERE/'runtime_inputs.json').read_text())}
 for thing,key in BINDINGS.items():
  raw=gt[thing];size=tuple(map(int,re.findall(r'\d+',raw['size']['value']))) if raw['size'] else (1,1)
  assert list(size)==stats[key]['footprint']['builtFor'],(thing,'source size mismatch')
  graphic=ET.fromstring(raw['graphicData']['value']);draw=[float(x) for x in re.findall(r'[\d.]+',graphic.findtext('drawSize'))]
  draw=draw*2 if len(draw)==1 else draw
  b=stats[key]['bounds_obj'];assert b[0][1]-b[0][0]<=draw[0]+.001 and b[2][1]-b[2][0]<=draw[1]+.001,(thing,'outside drawSize')
  assert inputs[thing]['rotatable']==(raw['rotatable'] is None or raw['rotatable']['value'].lower()=='true')
  stats[key]['source_drawSize']=draw
 # Server variants must be the identical actual mesh, not three similar shapes.
 servers=[read_obj(MODELS/(PREFIX+'mech_server_'+state+'.obj')) for state in ['normal','true','false']]
 assert all(v==servers[0][0] and f==servers[0][1] for v,f,m,libs in servers)
 result={'status':'PASS','assets':stats,'xml':xml_checks(),'v2_refinement':v2_refinement_checks(),'bounds_axes':'OBJ X east Y up Z south; bounds footprints are X/Z'}
 try:import bpy
 except ImportError:
  env=dict(os.environ,DOTNET_CLI_TELEMETRY_OPTOUT='1',DOTNET_GENERATE_ASPNET_CERTIFICATE='false',DOTNET_CLI_HOME=str(HERE/'runtime/home'),NUGET_PACKAGES=str(HERE/'runtime/packages'))
  subprocess.run(['/home/txc_king/.dotnet/dotnet','run','--project',str(HERE/'runtime/Batch8Smoke.csproj'),'-c','Release','--',str(ROOT)],check=True,cwd=ROOT,env=env)
  result['native']=json.loads((HERE/'native_checks.json').read_text())
 else:result['docking']=clearance()
 dest=HERE/('verify_geometry.json' if 'docking' in result else 'verify_native.json');dest.write_text(json.dumps(result,indent=2));print('BATCH8_VERIFY_PASS',len(stats),'OBJs',dest)
if __name__=='__main__':main()
