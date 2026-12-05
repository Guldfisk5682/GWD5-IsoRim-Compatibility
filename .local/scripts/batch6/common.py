"""Batch 6 only. Authoring frame (x right, y front, z up); OBJ (x,z,-y)."""
import sys
sys.dont_write_bytecode=True
import math,json,hashlib
from pathlib import Path
from collections import defaultdict
import bpy,bmesh
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[3]
HERE=Path(__file__).resolve().parent
OUT=ROOT/'.local/renders/batch6'
ISO=Path('/mnt/h/Steam/steamapps/workshop/content/294100/3819577715')
GWD=Path('/mnt/h/Steam/steamapps/workshop/content/294100/3550544871')
sys.path.insert(0,str(ROOT/'.local/tools'))
from iso_export import make_materials,finalize_and_validate,export_obj_clean,write_mtl
BUILDS=['male','female','thin','fat','hulk']
BODY_SCALES=dict(male=(1,1,1),female=(1.10,1.15,1),thin=(.95,1.10,1),fat=(1.28,1.10,1),hulk=(1.12,1.12,1),child=(1,1,1))
def rgb(h):return tuple(int(h[i:i+2],16)/255 for i in (0,2,4))
PALETTE={k:rgb(h) for k,h in dict(gd_charcoal='222428',gd_cloth='2A2D32',gd_fold='30343A',gd_shadow='171A1E',gd_lining='3D4147',gd_brocade='555A62',gd_silver='C5C9CE',gd_metal='DCE0E6',gd_groove='747D89',gd_strap='414851',glow_gd_scroll='E1E6ED',glow_gd_gold='E8DC4A').items()}

def read_obj(path):
 v=[];f=[];m=[];cur='';mtls=[]
 for line in Path(path).read_text().splitlines():
  a=line.split()
  if not a:continue
  if a[0]=='v':x,y,z=map(float,a[1:4]);v.append(Vector((x,-z,y)))
  elif a[0]=='mtllib':mtls.extend(a[1:])
  elif a[0]=='usemtl':cur=a[1]
  elif a[0]=='f':
   ids=[int(t.split('/')[0])-1 for t in a[1:]]
   for i in range(1,len(ids)-1):f.append((ids[0],ids[i],ids[i+1]));m.append(cur)
 return v,f,m,mtls

def tree(v,f):return BVHTree.FromPolygons(v,f,all_triangles=True,epsilon=0)
def bbox(v):return [[min(p[i] for p in v),max(p[i] for p in v)] for i in range(3)]
def section(v,f,z):
 """Exact triangle-plane intersection contours, no height bin approximation."""
 lines=[]
 for ff in f:
  tri=[v[i] for i in ff];pts=[]
  for p,q in zip(tri,tri[1:]+tri[:1]):
   if abs(p.z-z)<1e-9:pts.append(p.copy())
   if (p.z-z)*(q.z-z)<-1e-15:pts.append(p+(q-p)*((z-p.z)/(q.z-p.z)))
  unique={tuple(round(c,8) for c in p):p for p in pts}
  if len(unique)>=2:lines.append(list(unique.values())[:2])
 return lines

def radial(lines,a):
 d=Vector((math.sin(a),math.cos(a)));best=0
 for p,q in lines:
  u=Vector((p.x,p.y));e=Vector((q.x-p.x,q.y-p.y));det=d.x*e.y-d.y*e.x
  if abs(det)<1e-10:continue
  t=(u.x*e.y-u.y*e.x)/det;s=(u.x*d.y-u.y*d.x)/det
  if t>=0 and -1e-7<=s<=1+1e-7:best=max(best,t)
 return best

def contour(v,f,z,n=32):return [radial(section(v,f,z),i*math.tau/n) for i in range(n)]
def components(v,f):
 lookup={};vv=[];ix=[]
 for p in v:
  key=tuple(round(c,7) for c in p)
  if key not in lookup:lookup[key]=len(vv);vv.append(p)
  ix.append(lookup[key])
 par=list(range(len(vv)))
 def find(i):
  while par[i]!=i:par[i]=par[par[i]];i=par[i]
  return i
 for ff in f:
  for i in ff[1:]:par[find(ix[i])]=find(ix[ff[0]])
 groups=defaultdict(list)
 for ff in f:groups[find(ix[ff[0]])].append(ff)
 return [([v[i] for i in sorted({i for ff in fs for i in ff})],fs) for fs in groups.values()]

class Mesh:
 def __init__(self,name):self.name=name;self.v=[];self.f=[];self.m=[];self.parts=[]
 def vert(self,p):self.v.append(tuple(p));return len(self.v)-1
 def ring(self,pts):return [self.vert(p) for p in pts]
 def face(self,ids,mat):self.f.append(tuple(ids));self.m.append(mat)
 def bridge(self,a,b,mat,closed=True):
  for i in range(len(a) if closed else len(a)-1):j=(i+1)%len(a);self.face((a[i],a[j],b[j],b[i]),mat)
 def cap(self,r,mat,reverse=False):self.face(tuple(reversed(r)) if reverse else r,mat)
 def patch(self,grid,thick=.008,mat='gd_cloth',edge='gd_shadow',inner='gd_lining',direction=None,innergrid=None):
  start=len(self.f);outer=[];inside=[]
  for jj,row in enumerate(grid):
   rr=[];ii=[]
   for kk,p in enumerate(row):
    p=Vector(p);d=Vector(direction(p) if direction else (-p.x,-p.y,0)).normalized()
    rr.append(self.vert(p));ii.append(self.vert(innergrid[jj][kk] if innergrid is not None else p+d*thick))
   outer.append(rr);inside.append(ii)
  nr,nc=len(grid),len(grid[0])
  for j in range(nr-1):
   for i in range(nc-1):
    self.face((outer[j][i],outer[j][i+1],outer[j+1][i+1],outer[j+1][i]),mat)
    self.face((inside[j+1][i],inside[j+1][i+1],inside[j][i+1],inside[j][i]),inner)
  per=[(0,i) for i in range(nc)]+[(j,nc-1) for j in range(1,nr)]+[(nr-1,i) for i in reversed(range(nc-1))]+[(j,0) for j in reversed(range(1,nr-1))]
  for (j,i),(k,l) in zip(per,per[1:]+per[:1]):self.face((outer[j][i],inside[j][i],inside[k][l],outer[k][l]),edge)
  self.parts.append((self.name+'_patch',start,len(self.f)))
 def ribbon(self,pts,width=.009,depth=.006,mat='gd_silver',axis=(0,1,0)):
  """Closed rectangular swept relief; minimum end area >= 1e-5."""
  pts=[Vector(p) for p in pts];rr=[];normal=Vector(axis).normalized()
  for i,p in enumerate(pts):
   tangent=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized();side=tangent.cross(normal).normalized()*width/2
   rr.append(self.ring([p-side,p+side,p+side-normal*depth,p-side-normal*depth]))
  self.cap(rr[0],mat,True)
  for a,b in zip(rr,rr[1:]):self.bridge(a,b,mat)
  self.cap(rr[-1],mat)
 def object(self):
  mesh=bpy.data.meshes.new(self.name);mesh.from_pydata(self.v,[],self.f);mesh.update()
  ob=bpy.data.objects.new(self.name,mesh);bpy.context.collection.objects.link(ob)
  mats=make_materials(PALETTE)
  for m in PALETTE:mesh.materials.append(mats[m])
  ids={m:i for i,m in enumerate(PALETTE)}
  for p,m in zip(mesh.polygons,self.m):p.material_index=ids[m]
  return ob

def save(mesh,extra=None):
 ob=mesh.object();st=finalize_and_validate(ob,clamp_ground=False)
 # Explicit triangulation makes the verifier inspect exactly what is shipped.
 bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.triangulate(bm,faces=list(bm.faces))
 if 'windbreaker' in mesh.name:
  bmesh.ops.dissolve_limit(bm,angle_limit=.0008,verts=[v for v in bm.verts if v.co.z>.39],edges=[e for e in bm.edges if min(v.co.z for v in e.verts)>.39],delimit={'MATERIAL'})
  bmesh.ops.triangulate(bm,faces=list(bm.faces))
  for _ in range(1500):
   bm.normal_update()
   tiny=[f for f in bm.faces if f.calc_area()<1.02e-5]
   if not tiny:break
   face=min(tiny,key=lambda f:f.calc_area());rotations=[]
   for candidate in face.edges:
    if len(candidate.link_faces)!=2:continue
    f0,f1=candidate.link_faces
    if len(f0.verts)!=3 or len(f1.verts)!=3 or f0.material_index!=f1.material_index:continue
    edge_loop=next(loop for loop in f0.loops if loop.edge==candidate)
    a=edge_loop.vert;b=edge_loop.link_loop_next.vert
    c=next(v for v in f0.verts if v not in candidate.verts);d=next(v for v in f1.verts if v not in candidate.verts)
    old=f0.normal+f1.normal
    n0=(a.co-c.co).cross(d.co-c.co);n1=(b.co-d.co).cross(c.co-d.co)
    score=min(n0.length,n1.length)*.5
    if score>1.03e-5 and n0.dot(old)>0 and n1.dot(old)>0:rotations.append((score,candidate))
   rotated=False
   for _,chosen in sorted(rotations,key=lambda p:p[0],reverse=True):
    try:
     result=bmesh.ops.rotate_edges(bm,edges=[chosen],use_ccw=False)
     if result.get('edges'):rotated=True;break
    except RuntimeError:pass
   if rotated:continue
   collapsed=False
   for edge in sorted(face.edges,key=lambda e:e.calc_length()):
    if edge.calc_length()>.025 or len(edge.link_faces)!=2:continue
    a,b=edge.verts
    for target in [(a.co+b.co)*.5,a.co.copy(),b.co.copy()]:
     legal=True
     for affected in set(a.link_faces)|set(b.link_faces):
      if a in affected.verts and b in affected.verts:continue
      if len(affected.verts)!=3:legal=False;break
      old=affected.normal;pp=[target if v==a or v==b else v.co for v in affected.verts]
      normal=(pp[1]-pp[0]).cross(pp[2]-pp[0])
      if normal.length<1e-9 or normal.dot(old)<=0:legal=False;break
     if legal:
      bmesh.ops.pointmerge(bm,verts=[a,b],merge_co=target);collapsed=True;break
    if collapsed:break
   if not collapsed:break
  bmesh.ops.triangulate(bm,faces=list(bm.faces))
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(ob.data);bm.free()
 ob.data.calc_loop_triangles();st['triangles']=len(ob.data.loop_triangles)
 st['min_triangle_area']=min(t.area for t in ob.data.loop_triangles)
 export_obj_clean(ob,str(ROOT/'Models'/(mesh.name+'.obj')),mesh.name+'.mtl')
 write_mtl(str(ROOT/'Models'/(mesh.name+'.mtl')),PALETTE,comment='Batch 6 fixed charcoal / silver. No stuff tint. glow_* is native unlit material.')
 data=dict(stats=st,**(extra or {}));(HERE/(mesh.name+'.json')).write_text(json.dumps(data,indent=2))
 print('EXPORTED',mesh.name,st)
 return ob

def waist(*meshes):
 v=[p for mesh in meshes for p in mesh[0] if .25<=p.z<=.35]
 wx=max([abs(p.x) for p in v] or [.19]);wy=max([abs(p.y) for p in v] or [.132])
 return wx,wy,max(.7,min(2.4,(wx+.006)/.19)),max(.7,min(2.4,(wy+.006)/.132))
