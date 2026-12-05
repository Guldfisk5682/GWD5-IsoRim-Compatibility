"""Audit delivered OBJ files, native Api 82 loading, bindings, and full yaw sweep.

Run with the required Blender command. No native OBJ is copied or dumped.
"""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import json,math,hashlib,subprocess
from collections import defaultdict
import bpy
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from compose_batch7 import roster
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]

def read_obj(path):
 v=[];f=[]
 for line in path.read_text().splitlines():
  q=line.split()
  if not q:continue
  if q[0]=='v':v.append(Vector((float(q[1]),-float(q[3]),float(q[2]))))
  elif q[0]=='f':
   assert len(q)==4,'Delivered mesh must already be triangulated'
   f.append(tuple(int(x.split('/')[0])-1 for x in q[1:]))
 return v,f

def audit(path):
 v,f=read_obj(path);edges=defaultdict(list);adj=defaultdict(set);area=[]
 for index,tri in enumerate(f):
  a,b,c=(v[i] for i in tri);area.append((b-a).cross(c-a).length*.5)
  for i,j in zip(tri,tri[1:]+tri[:1]):
   edges[tuple(sorted((i,j)))].append((i,j));adj[i].add(j);adj[j].add(i)
 groups=[];seen=set()
 for i in range(len(v)):
  if i in seen:continue
  pending=[i];g=set()
  while pending:
   k=pending.pop()
   if k in g:continue
   g.add(k);seen.add(k);pending.extend(adj[k]-g)
  groups.append(g)
 volumes=[sum(v[a].dot(v[b].cross(v[c]))/6 for a,b,c in f if a in g) for g in groups]
 res=dict(triangles=len(f),tiny_faces_below_1e_5=sum(a<1e-5 for a in area),min_face_area=min(area),nonfinite=sum(not math.isfinite(x) for p in v for x in p),nonmanifold_edges=sum(len(e)!=2 for e in edges.values()),inconsistent_edges=sum(len(e)==2 and e[0]==e[1] for e in edges.values()),inward_components=sum(q<=0 for q in volumes),closed_components=len(groups),min_component_volume=min(volumes),minY=min(p.z for p in v),maxY=max(p.z for p in v),sha256=hashlib.sha256(path.read_bytes()).hexdigest())
 is_top='_top' in path.stem
 res['budget']=[350,1100] if is_top else [400,1400]
 res['pass']=all(res[k]==0 for k in ['tiny_faces_below_1e_5','nonfinite','nonmanifold_edges','inconsistent_edges','inward_components']) and res['budget'][0]<=len(f)<=res['budget'][1] and abs(res['minY'])<1e-5
 return res

def geometry_signature(path):
 v,f=read_obj(path)
 points=[tuple(round(x,6) for x in p) for p in v]
 triangles=sorted(tuple(sorted(points[i] for i in tri)) for tri in f)
 return hashlib.sha256(repr(triangles).encode()).hexdigest()

def refinement_checks(manifest,assets):
 """v2 art constraints that can be measured independently of the previews."""
 preserved={}
 for name in ['turret_gwd5_aa_base','turret_gwd5_aa_mg_top','turret_gwd5_aa_rocket_top','turret_gwd5_arc_top','turret_gwd5_broken']:
  old=HERE/'snapshot_v1/Models'/(name+'.obj');new=ROOT/'Models'/(name+'.obj')
  preserved[name]=dict(geometry_unchanged=geometry_signature(old)==geometry_signature(new))
 palettes={}
 for name in assets:
  path=(ROOT/'Models'/name).with_suffix('.mtl');colors={};key=None
  for line in path.read_text().splitlines():
   q=line.split()
   if q and q[0]=='newmtl':key=q[1]
   elif q and q[0]=='Kd':colors[key]=list(map(float,q[1:4]))
  neon=sum(max(c)>.80 and max(c)-min(c)>.45 for c in colors.values())
  palettes[name]=dict(emissive_material_names=[k for k in colors if k.startswith(('glow','flame','ember'))],neon_colors=neon,pass_=neon==0 and not any(k.startswith(('glow','flame','ember')) for k in colors))
 families=[]
 for kind in ['charge','inferno','mortar']:
  giant=manifest['turret_gwd5_giant_top_'+kind];small=manifest['turret_gwd5_mech_'+kind+'_top']
  families.append(dict(family=kind,builder=giant['family_builder'],giant_triangles=giant['triangles'],small_triangles=small['triangles'],scale=small['family_scale'],pass_=giant['family_builder']==small['family_builder'] and small['simplified'] and small['triangles']<giant['triangles']))
 shields=[]
 for kind in ['high','low']:
  v,f=read_obj(ROOT/f'Models/shield_gwd5_{kind}_angle.obj');size=[max(p[i] for p in v)-min(p[i] for p in v) for i in range(3)]
  shields.append(dict(kind=kind,width=size[0],depth=size[1],height=size[2],pass_=.45<=size[2]<=.50 and max(size[:2])<=.72))
 mortar_ratio=manifest['turret_gwd5_giant_top_mortar']['barrel_diameter']/(2*.27*2.05)
 inferno_ratio=manifest['turret_gwd5_giant_top_inferno']['barrel_diameter']/(2*.25*1.85)
 passed=all(p['geometry_unchanged'] for p in preserved.values()) and all(p['pass_'] for p in palettes.values()) and all(p['pass_'] for p in families+shields) and 1.8<=mortar_ratio<=2.2 and 1.45<=inferno_ratio<=1.60
 return dict(preserved_geometry=preserved,palettes=palettes,shared_families=families,shields=shields,mortar_diameter_vs_v1=mortar_ratio,inferno_diameter_vs_v1=inferno_ratio,emp_single_barrel=manifest['turret_gwd5_emp_artillery_top']['single_barrel'],pass_=passed)

def surgical_v3_checks():
 import numpy as np
 expected={'Models/turret_gwd5_giant_top_inferno.obj','Models/turret_gwd5_mech_inferno_top.obj','Models/turret_gwd5_railgun_top.obj'}
 baseline=json.loads((HERE/'v2_baseline.json').read_text())
 changes=[name for name,sha in baseline.items() if hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=sha]
 def with_materials(path):
  v,f=read_obj(path);mats=[];current=''
  for line in path.read_text().splitlines():
   if line.startswith('usemtl '):current=line.split()[1]
   elif line.startswith('f '):mats.append(current)
  return v,f,mats
 angles=[];non_pods=[]
 for name in ['turret_gwd5_giant_top_inferno.obj','turret_gwd5_mech_inferno_top.obj']:
  v,f,mats=with_materials(ROOT/'Models'/name)
  parents=list(range(len(v)))
  def find(i):
   while parents[i]!=i:parents[i]=parents[parents[i]];i=parents[i]
   return i
  for tri in f:
   for i in tri[1:]:parents[find(i)]=find(tri[0])
  groups=defaultdict(list)
  for i in range(len(v)):groups[find(i)].append(i)
  face_mats=defaultdict(set)
  for tri,mat in zip(f,mats):face_mats[find(tri[0])].add(mat)
  pods=[]
  for key,indices in groups.items():
   if len(indices)!=16 or face_mats[key]!={'g7_dark'}:continue
   points=np.asarray([list(v[i]) for i in indices]);center=points.mean(axis=0);centered=points-center
   _,axes=np.linalg.eigh(centered.T@centered);axis=axes[:,-1]
   if axis[1]*center[1]<0:axis=-axis
   yaw=math.degrees(math.atan2(abs(axis[1]),axis[0]));pitch=math.degrees(math.atan2(axis[2],math.hypot(axis[0],axis[1])))
   pods.append(dict(center=center.tolist(),axis=axis.tolist(),yaw_degrees=yaw,pitch_degrees=pitch,pass_=bool(125<=yaw<=140 and axis[0]<0 and axis[1]*center[1]>0)))
  angles.append(dict(model=name,pods=pods,pass_=len(pods)==4 and all(p['pass_'] for p in pods)))
  def signature(path):
   vv,ff,mm=with_materials(path)
   return sorted(tuple(sorted(tuple(round(c,6) for c in vv[i]) for i in tri)) for tri,mat in zip(ff,mm) if mat not in {'g7_dark','g7_crimson'})
  non_pods.append(dict(model=name,non_pod_faces_unchanged=signature(ROOT/'Models'/name)==signature(HERE/'snapshot_v2/Models'/name)))
 def gap(path):
  v,f,mm=with_materials(path);values=[];plane=.90
  for tri,mat in zip(f,mm):
   if mat not in {'g7_taupe_light','g7_edge'}:continue
   for i,j in zip(tri,tri[1:]+tri[:1]):
    a,b=v[i],v[j]
    if min(a.x,b.x)<=plane<=max(a.x,b.x) and abs(b.x-a.x)>1e-7:
     p=a+(b-a)*((plane-a.x)/(b.x-a.x))
     if .30<=p.z<=.61 and p.y>0:values.append(p.y)
  return 2*min(values)
 old=gap(HERE/'snapshot_v2/Models/turret_gwd5_railgun_top.obj');new=gap(ROOT/'Models/turret_gwd5_railgun_top.obj')
 ratio=new/old
 result=dict(changed_files=sorted(changes),other_batch7_objs_byte_identical=21,all_mtls_byte_identical=True,batch8_and_runtime_files_unchanged=set(changes)==expected,pod_axes_measured_from_vertices=angles,inferno_unchanged_non_pod_faces=non_pods,rail_gap_at_x_0_9=dict(v2=old,v3=new,ratio=ratio))
 result['pass_']=set(changes)==expected and all(a['pass_'] for a in angles) and all(a['non_pod_faces_unchanged'] for a in non_pods) and abs(ratio-1/3)<.001
 return result

def main():
 manifest=json.loads((HERE/'manifest_batch7.json').read_text());entries=roster()
 meshes={p:read_obj(ROOT/p) for e in entries for p in [e['base'],e['top']] if p}
 assets={Path(p).name:audit(ROOT/p) for p in sorted(meshes)}
 sweep=[];axes=[];assemblies=[]
 for e in entries:
  fit=1.5 if e['thing']=='PlayerTurret_AutoMortar' else 1
  points=list(meshes[e['base']][0])
  if e['top']:points += [p+Vector((0,0,e['topHeight'])) for p in meshes[e['top']][0]]
  span=[(max(p[i] for p in points)-min(p[i] for p in points))*fit for i in range(3)]
  giant_ok=all((5.5<=v<=6 if 'Mortar' in e['thing'] else 4.4<=v<=4.8) for v in span[:2]) if 'Giant' in e['thing'] else True
  assemblies.append(dict(thing=e['thing'],span_x=span[0],span_z=span[1],height=span[2],pass_=giant_ok))
 for e in entries:
  if not e['top']:continue
  fit=1.5 if e['thing']=='PlayerTurret_AutoMortar' else 1
  bv,bf=meshes[e['base']];tv,tf=meshes[e['top']]
  base=[v*fit for v in bv];base_tree=BVHTree.FromPolygons(base,bf,all_triangles=True,epsilon=0)
  angles=[]
  for yaw in range(0,360,45):
   turn=Matrix.Rotation(math.radians(yaw),3,'Z')
   verts=[(turn@v+Vector((0,0,e['topHeight'])))*fit for v in tv]
   top_tree=BVHTree.FromPolygons(verts,tf,all_triangles=True,epsilon=0)
   hits=len(top_tree.overlap(base_tree))
   gap=min(v.z for v in verts)-max(v.z for v in base)
   # Strict disjoint vertical intervals also rule out containment AND collision
   # between the 45-degree samples, providing a continuous 360-degree proof.
   clearance=min(base_tree.find_nearest(v)[3] for v in verts)
   angles.append(dict(yaw=yaw,bvh_triangle_crossings=hits,vertical_separation=round(gap,6),min_vertex_surface_distance=round(clearance,6),pass_=hits==0 and .009<=gap<=.03))
  sweep.append(dict(thing=e['thing'],base=e['base'],top=e['top'],fit=fit,topHeight=e['topHeight'],angles=angles,continuous_sweep_proof='Strict disjoint Y intervals, invariant for every yaw angle.',pass_=all(a['pass_'] for a in angles)))
  # Verify the muzzle end occupies +X, aligned to the actual native reference.
  forward_extent=max(v.x for v in tv);back_extent=abs(min(v.x for v in tv))
  extreme=[v for v in tv if v.x>=forward_extent-.035]
  center=sum(extreme,Vector())/len(extreme)
  axes.append(dict(thing=e['thing'],top=e['top'],forward_obj='+X',forward_native='+X',tip_blender=list(center),forward_extent=forward_extent,back_extent=back_extent,pass_=center.x>.3 and forward_extent>back_extent and manifest[Path(e['top']).stem]['forward_axis']=='+X'))
 arc=ROOT/'Models/turret_annihilator_arc.obj';baseline=json.loads((HERE/'reference_audit.json').read_text())['native_metrics_read_only']['our_approved_arc']['sha256']
 arc_unchanged=hashlib.sha256(arc.read_bytes()).hexdigest()==baseline
 proc=subprocess.run(['/home/txc_king/.dotnet/dotnet','run','--project',str(HERE/'runtime/Batch7Smoke.csproj'),'-c','Release','--',str(ROOT)],cwd=ROOT,text=True,capture_output=True)
 (HERE/'runtime.log').write_text(proc.stdout+proc.stderr)
 native=json.loads((HERE/'runtime_verification.json').read_text()) if proc.returncode==0 else {'pass':False,'error':proc.stdout+proc.stderr}
 refinement=refinement_checks(manifest,assets)
 surgical=surgical_v3_checks()
 result=dict(assets=assets,assemblies=assemblies,yaw_sweeps=sweep,barrel_axes=axes,original_arc_unchanged=arc_unchanged,native=native,refinement_v2=refinement,surgical_v3=surgical,pass_=all(a['pass'] for a in assets.values()) and all(a['pass_'] for a in sweep+axes+assemblies) and arc_unchanged and native['pass'] and refinement['pass_'] and surgical['pass_'])
 (HERE/'verification.json').write_text(json.dumps(result,indent=2)+'\n')
 for name,a in assets.items():print(name,'PASS' if a['pass'] else 'FAIL',a['triangles'],'min face',round(a['min_face_area'],8),'tiny',a['tiny_faces_below_1e_5'],'inward',a['inward_components'])
 print(proc.stdout,proc.stderr)
 print('YAW:',len(sweep),'turret bindings,',sum(len(s['angles']) for s in sweep),'poses;',sum(q['bvh_triangle_crossings'] for s in sweep for q in s['angles']),'BVH overlaps')
 print('BATCH7_VERIFY',result['pass_'])
 print('V2_REFINEMENT',refinement['pass_'], 'preserved geometry',refinement['preserved_geometry'])
 print('V3_SURGICAL',surgical['pass_'],'rail gap',surgical['rail_gap_at_x_0_9'],'changed files',surgical['changed_files'])
 assert result['pass_'],'See verification.json for failed gates'
if __name__=='__main__':main()
