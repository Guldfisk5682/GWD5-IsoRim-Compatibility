"""Original Batch 7 hard-surface primitives. Turret forward = Blender +X.

Exports exclusively through the shared iso_export tool. No proprietary meshes
are imported here. Separate closed solids form manufactured assemblies.
"""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
import math, json
import bpy, bmesh
from mathutils import Vector, Matrix
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
MODELS=ROOT/'Models'
OUT=ROOT/'.local/renders/batch7'
sys.path.insert(0,str(ROOT/'.local/tools'))
from iso_export import clear_scene,make_materials,finalize_and_validate,export_obj_clean,write_mtl
PALETTE={
 'g7_ivory':(216/255,214/255,204/255),'g7_edge':(196/255,194/255,182/255),
 'g7_olive':(170/255,167/255,154/255),
 'g7_steel':(82/255,86/255,92/255),'g7_dark':(54/255,57/255,62/255),
 'g7_recess':(.09,.10,.12),'g7_taupe':(142/255,127/255,112/255),
 'g7_taupe_dark':(115/255,102/255,90/255),'g7_taupe_light':(183/255,174/255,160/255),
 'g7_blue':(.19,.26,.33),'g7_blue_hi':(.31,.38,.45),'g7_navy':(.13,.18,.25),
 'g7_brass':(.58,.45,.26),'g7_scorch':(.21,.19,.16),'g7_rust':(.38,.29,.22),
 'g7_ice':(168/255,184/255,192/255),'g7_ice_channel':(157/255,182/255,196/255),
 'g7_amber':(.64,.52,.34),'g7_red':(.50,.23,.22),'g7_crimson':(.37,.19,.18),
 'g7_lens':(.15,.19,.22),
}
MATS={};STATS={};AXES={}
def reset():
 clear_scene();MATS.update(make_materials(PALETTE));OUT.mkdir(parents=True,exist_ok=True)

def mesh(name,v,f,mat,face_mats=None):
 d=bpy.data.meshes.new(name);d.from_pydata(v,[],f);d.update()
 o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o)
 keys=list(dict.fromkeys([mat]+(face_mats or [])))
 for k in keys:d.materials.append(MATS[k])
 if face_mats:
  for p,k in zip(d.polygons,face_mats):p.material_index=keys.index(k)
 bm=bmesh.new();bm.from_mesh(d);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(d);bm.free()
 return o

def outline(l,w,c):
 return [(-l/2+c,-w/2),(l/2-c,-w/2),(l/2,-w/2+c),(l/2,w/2-c),(l/2-c,w/2),(-l/2+c,w/2),(-l/2,w/2-c),(-l/2,-w/2+c)]

def slab(name,poly,z0,z1,mat='g7_ivory',bevel=0,edge='g7_edge'):
 # Scale the upper perimeter toward its centroid for an explicit silhouette bevel.
 n=len(poly);cx=sum(x for x,y in poly)/n;cy=sum(y for x,y in poly)/n
 r=max(max(abs(x-cx),abs(y-cy)) for x,y in poly)
 rings=[[(x,y,z0) for x,y in poly],[(x,y,z1-bevel) for x,y in poly]]
 if bevel:rings.append([(cx+(x-cx)*(1-bevel/r),cy+(y-cy)*(1-bevel/r),z1) for x,y in poly])
 v=sum(rings,[]);f=[tuple(reversed(range(n)))];fm=[edge]
 for j in range(len(rings)-1):
  for i in range(n):f.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i));fm.append(edge if j==0 else mat)
 f.append(tuple(range((len(rings)-1)*n,len(rings)*n)));fm.append(mat)
 return mesh(name,v,f,mat,fm)

def box(name,c,d,mat='g7_ivory',bevel=.035):
 x,y,z=c;l,w,h=d
 cut=min(l,w)*.16
 return slab(name,[(x+a,y+b) for a,b in outline(l,w,cut)],z-h/2,z+h/2,mat,min(bevel,h*.35),mat if mat.startswith('glow_') else 'g7_edge' if mat=='g7_ivory' else mat)

def radial(name,c,stations,mat='g7_dark',n=12,axis=(0,0,1),ring_mats=None):
 # Stations are axial distance and radius. Closed caps with explicit ring bevels.
 c=Vector(c);ax=Vector(axis).normalized();u=ax.cross(Vector((0,1,0)))
 if u.length<.1:u=ax.cross(Vector((1,0,0)))
 u.normalize();w=ax.cross(u).normalized()
 v=[tuple(c+ax*t+radius*(u*math.cos(math.tau*i/n)+w*math.sin(math.tau*i/n))) for t,radius in stations for i in range(n)]
 f=[tuple(reversed(range(n)))];fm=[mat]
 for j in range(len(stations)-1):
  for i in range(n):f.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i));fm.append(ring_mats[j] if ring_mats else mat)
 f.append(tuple(range((len(stations)-1)*n,len(stations)*n)));fm.append(mat)
 return mesh(name,v,f,mat,fm)

def cyl(name,c,r,h,mat='g7_dark',n=10,axis=(0,0,1),bevel=0):
 b=min(bevel,h*.2,r*.3)
 stations=[(-h/2,r),(h/2,r)] if not b else [(-h/2,r-b),(-h/2+b,r),(h/2-b,r),(h/2,r-b)]
 return radial(name,c,stations,mat,n,axis)

def tube(name,start,end,r,inner,mat='g7_steel',n=10):
 # Blind bored tube: recessed dark cap, inward bore normals, closed back.
 a=Vector(start);b=Vector(end);d=(b-a).length;ax=(b-a).normalized()
 u=ax.cross(Vector((0,1,0)))
 if u.length<.1:u=ax.cross(Vector((1,0,0)))
 u.normalize();w=ax.cross(u).normalized()
 stations=[(0,r*.90),(d-.06*min(1,d),r),(d,r*.94),(d,inner),(d-min(d*.32,r*.85),inner)]
 v=[tuple(a+ax*t+rad*(u*math.cos(math.tau*i/n)+w*math.sin(math.tau*i/n))) for t,rad in stations for i in range(n)]
 f=[tuple(reversed(range(n)))];fm=[mat]
 for j in range(4):
  for i in range(n):f.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i));fm.append(mat if j<3 else 'g7_recess')
 f.append(tuple(range(4*n,5*n)));fm.append('g7_recess')
 return mesh(name,v,f,mat,fm)

def beam(name,a,b,width,mat='g7_steel'):
 a=Vector(a);b=Vector(b);o=box(name,(0,0,0),((b-a).length,width,width),mat,width*.12)
 rot=Vector((1,0,0)).rotation_difference((b-a).normalized()).to_matrix().to_4x4()
 o.data.transform(Matrix.Translation((a+b)/2)@rot)
 return o

def rect(name,c,d,mat='g7_dark'):
 """12-triangle machined rectangle for small recessed panels and louvers."""
 x,y,z=c;l,w,h=d
 return slab(name,[(x-l/2,y-w/2),(x+l/2,y-w/2),(x+l/2,y+w/2),(x-l/2,y+w/2)],z-h/2,z+h/2,mat,0,mat)

def panel_rivets(obj,face_indices):
 """Flush steel rivet centers integrated into existing planar armor faces.

 No overlapping bolt solids: coplanar face subdivision keeps the native
 inverted hull continuous, avoiding spurious black cracks in the armor.
 """
 old=obj.data;v=[p.co.copy() for p in old.vertices];faces=[];indices=[]
 mats=list(old.materials);index=len(mats);mats.append(MATS['g7_steel'])
 for poly in old.polygons:
  q=tuple(poly.vertices)
  if poly.index not in face_indices or len(q)!=4:
   faces.append(q);indices.append(poly.material_index);continue
  a,b,c,d=(v[k] for k in q);start=len(v)
  for u,w in [(.45,.45),(.55,.45),(.55,.55),(.45,.55)]:v.append(a*(1-u)*(1-w)+b*u*(1-w)+c*u*w+d*(1-u)*w)
  for j in range(4):faces.append((q[j],q[(j+1)%4],start+(j+1)%4,start+j));indices.append(poly.material_index)
  faces.append(tuple(start+j for j in range(4)));indices.append(index)
 data=bpy.data.meshes.new(old.name+'_flush_rivets');data.from_pydata(v,[],faces)
 for mat in mats:data.materials.append(mat)
 for poly,mi in zip(data.polygons,indices):poly.material_index=mi
 data.update();obj.data=data
 return obj

def slotted_tube(name,start,end,r,inner,mat='g7_steel',slots=3):
 """Closed octagonal barrel with actual recessed top pockets and a deep bore.

 The top octagon face is split at the slot shoulders. Its center is replaced
 by pocket walls and an inset bottom, rather than a decal or a proud black box.
 """
 a=Vector(start);b=Vector(end);length=(b-a).length;ax=(b-a).normalized()
 u=Vector((0,1,0));w=ax.cross(u).normalized()
 cross=[]
 for i in range(8):
  t=math.pi/8+i*math.tau/8;cross.append((math.cos(t),math.sin(t)))
  if i==1:cross.extend([(.24,math.sin(t)),(-.24,math.sin(t))])
 n=len(cross)
 pockets=[(.35+j*.18,.43+j*.18) for j in range(slots)]
 stations=sorted(set([0,.055,.94,1]+[v for pair in pockets for v in pair]))
 radii=[r*(.92 if t==0 else .94 if t==1 else 1) for t in stations]
 v=[tuple(a+ax*(t*length)+u*(y*rr)+w*(z*rr)) for t,rr in zip(stations,radii) for y,z in cross]
 f=[];fm=[]
 for j,(t0,t1) in enumerate(zip(stations,stations[1:])):
  pocket=any(abs(t0-p0)<1e-6 and abs(t1-p1)<1e-6 for p0,p1 in pockets)
  for i in range(n):
   q=(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i)
   if i==2 and pocket:
    k=len(v);v.extend(tuple(Vector(v[k0])-w*(r*.13)) for k0 in q)
    for t in range(4):f.append((q[t],q[(t+1)%4],k+(t+1)%4,k+t));fm.append(mat)
    f.append(tuple(k+t for t in range(4)));fm.append('g7_recess')
   else:f.append(q);fm.append(mat)
 # Rear cap, then the muzzle lip and inset bore ring.
 k=len(v);v.append(tuple(a))
 for i in range(n):f.append((k,(i+1)%n,i));fm.append(mat)
 outside=(len(stations)-1)*n;lip=len(v)
 for t in [length,length-min(r*.8,length*.35)]:
  v.extend(tuple(a+ax*t+u*(y*inner)+w*(z*inner)) for y,z in cross)
 for i in range(n):
  q=(i+1)%n
  f.extend([(outside+i,outside+q,lip+q,lip+i),(lip+i,lip+q,lip+n+q,lip+n+i)])
  fm.extend([mat,'g7_recess'])
 k=len(v);v.append(tuple(a+ax*(length-min(r*.8,length*.35))))
 for i in range(n):f.append((lip+n+i,lip+n+(i+1)%n,k));fm.append('g7_recess')
 return mesh(name,v,f,mat,fm)

def join(name,parts):
 bpy.ops.object.select_all(action='DESELECT')
 for p in parts:p.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join()
 o=parts[0];o.name=name;o.data.transform(o.matrix_world);o.matrix_world=Matrix.Identity(4)
 return o

def finish(stem,parts,kind,axis=None,extra_palette=None):
 assert stem.startswith(('turret_gwd5_','shield_gwd5_')),'Batch 7 export scope'
 o=join(stem,parts) if isinstance(parts,list) else parts
 stat=finalize_and_validate(o,clamp_ground=False)
 assert stat['non_manifold_edges']==0,(stem,stat)
 assert stat['bounds_blender']['z_up'][0]>=-.00001,(stem,stat)
 o.name=stem
 export_obj_clean(o,str(MODELS/(stem+'.obj')),stem+'.mtl')
 pal=dict(PALETTE);pal.update(extra_palette or {})
 write_mtl(str(MODELS/(stem+'.mtl')),pal,comment='Batch 7 original GWD5 turret kit; +X turret forward, +Y OBJ up.')
 stat.update(kind=kind,forward_axis=axis,model='Models/'+stem+'.obj')
 STATS[stem]=stat
 return o
