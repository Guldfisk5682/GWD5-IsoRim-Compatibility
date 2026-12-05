"""Batch 10A closed procedural surfaces. All outputs confined to allowed prefixes.
Blender: X right, Y forward, Z up; shared repository OBJ exporter only.
"""
import sys, math, json, importlib.util
from pathlib import Path
sys.dont_write_bytecode=True
import bpy,bmesh
from mathutils import Vector,Matrix
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'.local/tools'));sys.path.insert(0,str(ROOT/'.local/scripts/batch1'))
from iso_export import *
from batch1_common import Surface as Base,rect,circle,stroke
PI=math.pi
BASE=dict(shell=(.925,.922,.894),shade=(.855,.847,.808),faction=(.925,.922,.894),dark=(.169,.180,.200),under=(.105,.118,.133),visor=(.046,.055,.067),rim=(.32,.34,.35),steel=(.47,.49,.50),cyan=(.12,.77,.91),red=(.79,.14,.08),lens_hi=(.36,.40,.42),taupe=(.59,.545,.485),gun_dark=(.235,.225,.215),core=(.56,.81,.89),bronze=(.48,.40,.29),bronze_dark=(.34,.28,.19),rubber=(.12,.13,.12))
class Skin(Base):
 def face(self,ids,mat):
  self.faces.append(tuple(ids));self.face_materials.append(mat if mat.startswith(self.family+'_') else self.family+'_'+mat)
 def bridge(self,a,b,mat):
  if len(a)==1:
   for j in range(len(b)):self.face((a[0],b[j],b[(j+1)%len(b)]),mat(j) if callable(mat) else mat)
  elif len(b)==1:
   for j in range(len(a)):self.face((a[j],b[0],a[(j+1)%len(a)]),mat(j) if callable(mat) else mat)
  else:
   for j in range(len(a)):self.face((a[j],a[(j+1)%len(a)],b[(j+1)%len(b)],b[j]),mat(j) if callable(mat) else mat)
 def orb(self,c,r,mat='shell',n=20,lat=9,warp=None):
  rr=[]
  for i in range(lat+1):
   t=-PI/2+PI*i/lat
   pts=[(c[0],c[1],c[2]+r[2]*math.sin(t))] if i in (0,lat) else [(c[0]+r[0]*math.cos(t)*math.sin(2*PI*j/n),c[1]+r[1]*math.cos(t)*math.cos(2*PI*j/n),c[2]+r[2]*math.sin(t)) for j in range(n)]
   if warp:pts=[warp(*p) for p in pts]
   rr.append(self.ring(pts))
  for i,(a,b) in enumerate(zip(rr,rr[1:])):self.bridge(a,b,(lambda j:mat(i,j)) if callable(mat) else mat)
 def sweep(self,points,mat='shell',n=10,ref=(1,0,0),sign=1):
  # points=(x,y,z,width,depth), smooth centerline sampled explicitly.
  rr=[]
  for i,(x,y,z,w,d) in enumerate(points):
   tangent=(Vector(points[min(i+1,len(points)-1)][:3])-Vector(points[max(i-1,0)][:3])).normalized();u=Vector(ref);u=(u-tangent*u.dot(tangent)).normalized();v=tangent.cross(u).normalized()
   q=Vector((x,y,z))
   pts=[q] if w==0 and d==0 else [q+u*w*math.cos(2*PI*j/n)+v*d*math.sin(2*PI*j/n) for j in range(n)]
   rr.append(self.ring((sign*p.x,p.y,p.z) for p in pts))
  if len(rr[0])>1:self.face(rr[0],mat(0,0) if callable(mat) else mat)
  for i,(a,b) in enumerate(zip(rr,rr[1:])):self.bridge(a,b,(lambda j:mat(i,j)) if callable(mat) else mat)
  if len(rr[-1])>1:self.face(rr[-1],mat(len(points)-2,0) if callable(mat) else mat)
 def box(self,c,d,mat='dark',bevel=.02):
  x,y,z=c;dx,dy,dz=d
  self.slab(rect(y-dy/2,y+dy/2,z-dz/2,z+dz/2),x-dx/2,x+dx/2,mat,bevel)
 def optic(self,c,rx,rz,depth=.05,mat='visor',n=16,axis=(0,1,0)):
  c=Vector(c);a=Vector(axis).normalized();u=Vector((1,0,0))
  if abs(a.x)>.9:u=Vector((0,1,0))
  u=(u-a*u.dot(a)).normalized();v=u.cross(a).normalized()
  if v.z<0:v=-v
  rr=[]
  for r,offset in [(1,0),(1,.014),(.83,.024),(.55,depth*.90),(0,depth)]:
   rr.append(self.ring([c+a*offset] if r==0 else [c+a*offset+u*rx*r*math.sin(2*PI*j/n)+v*rz*r*math.cos(2*PI*j/n) for j in range(n)]))
  self.face(rr[0],'dark')
  for i,(a,b) in enumerate(zip(rr,rr[1:])):self.bridge(a,b,lambda j:'rim' if i<2 else 'lens_hi' if i==2 and j in (n-2,n-1) else mat)

def palette(key):return {key+'_'+k:v for k,v in BASE.items()}
def load_library(family):
 p=Path('/home/txc_king/dev/MechModel/.local/scripts')/family/f'build_{family}.py';sys.path.insert(0,str(p.parent));sp=importlib.util.spec_from_file_location('vanilla10a_'+family,p);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m

def transform(obj,scale=1,offset=(0,0,0),matrix=None):
 for v in obj.data.vertices:v.co=(matrix@v.co if matrix else v.co)*scale+Vector(offset)
 return obj

def joint(obj,motion,pivot=(0,0,0),parent=None,**kwargs):
 d=dict(model='Models/'+obj.name+'.obj',motion=motion,pivot=blender_to_isorim_pivot(pivot))
 if parent:d['parent']=parent.name if hasattr(parent,'name') else parent
 return dict(d,**kwargs)

def clean(obj):
 # Collapse one topologically legal sliver edge at a time, preserving manifoldness.
 bm=bmesh.new();bm.from_mesh(obj.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-5)
 boundary=[e for e in bm.edges if e.is_boundary]
 if boundary:bmesh.ops.holes_fill(bm,edges=boundary,sides=0)
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bmesh.ops.triangulate(bm,faces=list(bm.faces))
 bm.normal_update()
 for _ in range(12000):
  tiny=sorted((f for f in bm.faces if f.calc_area()<1.05e-5),key=lambda f:f.calc_area())
  if not tiny:break
  chosen=None
  for f in tiny:
   for e in sorted(f.edges,key=lambda e:e.calc_length()):
    a,b=e.verts
    if not e.is_manifold:continue
    na={q.other_vert(a) for q in a.link_edges};nb={q.other_vert(b) for q in b.link_edges}
    opposite={v for lf in e.link_faces for v in lf.verts if v not in (a,b)}
    if len(opposite)!=2 or na&nb!=opposite or len(na|nb)<=4:continue
    for p in [(a.co+b.co)/2,a.co.copy(),b.co.copy()]:
     good=True
     for lf in set(a.link_faces)|set(b.link_faces):
      if a in lf.verts and b in lf.verts:continue
      q=[p if v in (a,b) else v.co for v in lf.verts]
      if len(q)!=3 or (q[1]-q[0]).cross(q[2]-q[0]).dot(lf.normal)<1e-12:good=False;break
     if good:chosen=(a,b,p);break
    if chosen:break
   if chosen:break
  if chosen is None:break
  a,b,p=chosen;ground=abs(a.co.z)<1e-5 or abs(b.co.z)<1e-5
  bmesh.ops.pointmerge(bm,verts=[a,b],merge_co=p);bm.normal_update()
  if ground:
   for v in bm.verts:
    if abs(v.co.z)<.0001:v.co.z=0
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 bm.to_mesh(obj.data);bm.free();obj.data.update()
 return obj

def save(key,objects,body,parts,thing,draw,limit,notes=(),faction=True,centered=False):
 assert all(o.name.startswith(('exp_knight_','exp_phoenix_','exp_grenadier_','exp_hermit_','exp_bayonet_','exp_pit_truck','exp_weapon_','exp_notircopa')) for o in objects)
 pal=palette(key);stats=[]
 # Fuse same-part solids, eliminating buried inverted outlines at overlaps.
 for o in objects:
  if not (key.startswith('exp_weapon_') or o.name.endswith('_weapon')):fuse(o)
 by={o.name.removeprefix(key+'_'):o for o in objects}
 pairs={'exp_knight':[('torso','head'),('torso','weapon')],
        'exp_phoenix':[('torso','head'),('torso','weapon')],
        'exp_grenadier':[('carapace','face')],
        'exp_hermit':[('shell','body'),('shell','claw_l'),('shell','claw_r')],
        'exp_bayonet':[('shell','body'),('shell','claw_l'),('shell','claw_r')],
        'exp_notircopa':[('body','head')],
        'exp_pit_truck':[('cab','scoop'),('cab','hopper'),('tracks','cab'),('tracks','scoop'),('tracks','hopper'),('tracks','hydraulics')]}
 for a,b in pairs.get(key,[]):socket(by[a],by[b],.040 if b.startswith('claw') else .010)
 # Material-preserving collapse decimation spends the budget on visible silhouette.
 # Fused sockets otherwise retain unnecessary boolean triangulation on flat skin.
 for attempt in range(4):
  for o in objects:clean(o);o.data.calc_loop_triangles()
  total=sum(len(o.data.loop_triangles) for o in objects)
  if total<=limit:break
  ratio=(limit-max(12,int(limit*.02)))/total
  for o in objects:
   if len(o.data.loop_triangles)<120 or key.startswith('exp_weapon_') or o.name.endswith('_weapon'):continue
   bpy.context.view_layer.objects.active=o
   modifier=o.modifiers.new('Budget','DECIMATE');modifier.ratio=ratio;modifier.use_collapse_triangulate=True
   bpy.ops.object.modifier_apply(modifier=modifier.name)
 for o in objects:clean(o)
 if not centered:
  bottom=min(v.co.z for o in objects for v in o.data.vertices)
  if abs(bottom)>1e-7:
   for o in objects:transform(o,offset=(0,0,-bottom))
   for p in parts:p['pivot'][1]-=bottom
 for o in objects:
  clean(o);st=finalize_and_validate(o,False);o.data.calc_loop_triangles();st['minimum_area']=min(t.area for t in o.data.loop_triangles)
  if st['non_manifold_edges']:
   bm=bmesh.new();bm.from_mesh(o.data);print('BAD_EDGES',o.name,[(len(e.link_faces),[tuple(v.co) for v in e.verts]) for e in bm.edges if not e.is_manifold],flush=True);bm.free()
  assert st['non_manifold_edges']==0 and st['volume']>0 and st['minimum_area']>=1e-5,(o.name,st)
  stats.append(st);export_obj_clean(o,str(ROOT/'Models'/f'{o.name}.obj'),key+'_palette.mtl')
 write_mtl(str(ROOT/'Models'/(key+'_palette.mtl')),pal,comment='Batch 10A | rounded vanilla ceramic / integral material seams / sRGB Kd')
 b={axis:[min(s['bounds_blender'][axis][0] for s in stats),max(s['bounds_blender'][axis][1] for s in stats)] for axis in ['x','y_north','z_up']}
 mf=dict(key=key,model_dir=str(ROOT/'Models'),mtl=key+'_palette.mtl',body='Models/'+body.name+'.obj',parts=parts,stats=stats,total_triangles=sum(s['triangles'] for s in stats),bounds_blender=b,thingDef=thing,defName='R3D_GWD5_Exp10A_'+thing,drawSize=draw,scale=1,smoothShading=True,factionMaterials=[key+'_faction'] if faction else [],outlineMinSize=.025,notes=list(notes),triangle_budget=limit,centered_weapon=centered,preview=dict(outline_mode='isorim',material_properties={key+'_visor':{'Roughness':.24},key+'_cyan':{'Roughness':.2}},head_target=(0,.2,b['z_up'][1]*.7),head_ortho_scale=max(.55,b['z_up'][1]*.5)))
 detail={'exp_grenadier':((0,.48,.45),.65),'exp_hermit':((0,.44,.23),.55),'exp_bayonet':((0,.44,.25),.6),'exp_pit_truck':((0,.28,.45),.65)}
 if key in detail:mf['preview']['head_target'],mf['preview']['head_ortho_scale']=detail[key]
 assert mf['total_triangles']<=limit,(key,mf['total_triangles'],limit)
 save_manifest(str(HERE/f'manifest_{key}.json'),mf)
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(HERE/f'{key}.blend'))
 print('BUILT',key,mf['total_triangles'],flush=True);return mf

def setup(key):
 clear_scene();return make_materials(palette(key))

def guard(key,mats,c):
 s=Skin(key);s.box(c,(.022,.022,.022),'under',0);return s.object(key+'_equipment_guard',mats)

def anchor(key,mats,c):
 s=Skin(key);s.box(c,(.024,.024,.024),'under',0);return s.object(key+'_anchor',mats)

# Closed mechanical unions and true clearance sockets preserve visible materials.
def as_solid(obj):
 sys.path.insert(0,str(ROOT/'.local/tools/_deps'))
 import numpy as np,manifold3d as md
 clean(obj);finalize_and_validate(obj,False);obj.data.calc_loop_triangles();group={}
 for t in obj.data.loop_triangles:group.setdefault(obj.data.polygons[t.polygon_index].material_index,[]).append(tuple(t.vertices))
 first=md.Manifold.reserve_ids(len(group));ids=[];runs=[0];ff=[];materials={}
 for i,(mat,tris) in enumerate(group.items()):
  ids.append(first+i);materials[first+i]=obj.data.materials[mat];ff.extend(tris);runs.append(len(ff)*3)
 solid=md.Manifold(md.Mesh(np.array([tuple(v.co) for v in obj.data.vertices],dtype=np.float32),np.array(ff,dtype=np.uint32),run_index=np.array(runs,dtype=np.uint32),run_original_id=np.array(ids,dtype=np.uint32)))
 assert solid.status()==md.Error.NoError,(obj.name,solid.status())
 chunks=solid.decompose();solid=chunks[0]
 for c in chunks[1:]:solid=solid+c
 return solid,materials

def from_solid(obj,solid,materials):
 mesh=solid.simplify(.002).to_mesh();data=bpy.data.meshes.new(obj.name+'_closed');data.from_pydata(mesh.vert_properties[:,:3].tolist(),[],mesh.tri_verts.tolist());slots={}
 for i,mid in enumerate(mesh.run_original_id):
  material=materials[mid]
  if material.name not in slots:slots[material.name]=len(data.materials);data.materials.append(material)
  for j in range(mesh.run_index[i]//3,mesh.run_index[i+1]//3):data.polygons[j].material_index=slots[material.name]
 obj.data=data;return obj

def fuse(obj):
 a,mm=as_solid(obj);return from_solid(obj,a,mm)

def socket(target,cutter,gap=.008):
 import manifold3d as md
 a,mm=as_solid(target);b,nn=as_solid(cutter);mm.update(nn)
 b=b.minkowski_sum(md.Manifold.sphere(gap,8))
 # Cut faces receive the target's dark recess palette rather than cutter colors.
 dark=next((m for m in target.data.materials if m.name.endswith(('_dark','_under'))),target.data.materials[0])
 for mid in nn:mm[mid]=dark
 # The Minkowski mesh has fresh ids; use a flat-color hull for the cut boundary.
 mesh=b.to_mesh();fresh=md.Manifold.reserve_ids(1)
 import numpy as np
 b=md.Manifold(md.Mesh(np.array(mesh.vert_properties,dtype=np.float32,order='C'),np.array(mesh.tri_verts,dtype=np.uint32),run_index=np.array([0,len(mesh.tri_verts)*3],dtype=np.uint32),run_original_id=np.array([fresh],dtype=np.uint32)))
 mm[fresh]=dark
 return from_solid(target,a-b,mm)
