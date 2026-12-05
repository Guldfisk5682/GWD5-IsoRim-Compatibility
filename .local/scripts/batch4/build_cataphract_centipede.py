"""Isolated Batch 4 generator. Blender 4.5, +X right/+Y forward/+Z up.

The six shell silhouettes follow the proven Burner loft, with extended swept
cataphract skirts. Markings are cap/loft faces, never floating paint decals.
Manifold booleans remove hidden skins and preserve per-face MTL identities.
"""
import sys
sys.dont_write_bytecode = True
from pathlib import Path
import json, math, hashlib, copy, shutil
import xml.etree.ElementTree as ET
import bpy, bmesh
from mathutils import Vector, Matrix

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(HERE))
from geometry import Surface, circle, rect, stroke, material_name
sys.path.insert(0,str(ROOT/'.local/tools'))
from iso_export import *
sys.path.insert(0,str(ROOT/'.local/tools/_deps'))
import numpy as np
import manifold3d as md

F='cataphract_centipede'
MTL=F+'.mtl'
SCALE=8/3
V1_MOUNT=(1.055,.05,.77)
MOUNT=(1.025,.20,.87)
MOUNTED_SCALE=1.15
APPROVED=HERE/'snapshots/v1_approved/Models'
PALETTE={
 F+'_shell':(.890,.880,.850), F+'_faction':(.890,.880,.850),
 F+'_shade':(.735,.735,.705), F+'_dark':(.205,.215,.210),
 F+'_under':(.145,.155,.150), F+'_visor':(.110,.120,.115),
 F+'_lens':(.155,.170,.160), F+'_lens_rim':(.230,.245,.230),
 F+'_lens_hi':(.330,.350,.325), F+'_fang':(.255,.280,.255),
 F+'_bridge':(.340,.350,.360), F+'_bridge_edge':(.430,.445,.430),
 F+'_mast':(.420,.450,.430), 'glow_'+F+'_lime':(.900,.920,.180),
}
for fam in ('cataphract_fy','cataphract_sr'):
 PALETTE.update({fam+'_taupe':(.560,.500,.450),fam+'_trim':(.425,.375,.335),
  fam+'_dark':(.185,.180,.170),fam+'_steel':(.640,.650,.635),
  fam+'_steel_hi':(.815,.825,.805),fam+'_white':(.920,.925,.905),
  fam+'_teal':(.260,.470,.530),fam+'_fuel':(.790,.340,.085),fam+'_orange':(.790,.340,.085),
  'glow_'+fam+'_orange':(1.000,.390,.030),'glow_'+fam+'_red':(.950,.025,.020),
  'glow_'+fam+'_cyan':(.660,.780,.840)})

# Geometry's material helper knows the standard glow suffixes. Explicit names
# in the local material table keep lime, tube and exhaust native-glow capable.
MATERIALS={}

def set_materials(suffix,slots):
 return [MATERIALS[material_name(suffix,s)] for s in slots]

def normalize(obj):
 stats=finalize_and_validate(obj,clamp_ground=False)
 assert stats['non_manifold_edges']==0,stats
 obj.data.calc_loop_triangles()
 return obj

def solid(obj):
 normalize(obj)
 obj.data.calc_loop_triangles()
 grouped={}
 for t in obj.data.loop_triangles:
  grouped.setdefault(obj.data.polygons[t.polygon_index].material_index,[]).append(tuple(t.vertices))
 first=md.Manifold.reserve_ids(len(grouped)); runs=[0]; ids=[]; ff=[]
 for i,(mi,faces) in enumerate(grouped.items()):
  ids.append(first+i); MATERIALS[first+i]=obj.data.materials[mi]
  ff.extend(faces); runs.append(len(ff)*3)
 out=md.Manifold(md.Mesh(np.array([tuple(v.co) for v in obj.data.vertices],dtype=np.float32),
  np.array(ff,dtype=np.uint32),run_index=np.array(runs,dtype=np.uint32),run_original_id=np.array(ids,dtype=np.uint32)))
 assert out.status()==md.Error.NoError,(obj.name,out.status())
 chunks=out.decompose()
 return md.Manifold.batch_boolean(chunks,md.OpType.Add) if len(chunks)>1 else out

def assign(obj,shape):
 assert shape.status()==md.Error.NoError,(obj.name,shape.status())
 mm=shape.simplify(.00008).to_mesh()
 mesh=bpy.data.meshes.new(obj.name+'_closed')
 mesh.from_pydata(mm.vert_properties[:,:3].tolist(),[],mm.tri_verts.tolist())
 slots={}
 for k,mi in enumerate(mm.run_original_id):
  mat=MATERIALS.get(mi,obj.data.materials[0])
  if mat.name not in slots:
   slots[mat.name]=len(mesh.materials); mesh.materials.append(mat)
  for j in range(mm.run_index[k]//3,mm.run_index[k+1]//3): mesh.polygons[j].material_index=slots[mat.name]
 obj.data=mesh
 return normalize(obj)

def fuse(obj): return assign(obj,solid(obj))

def hull_offset(obj,gap):
 """Offset a convex hull by intersecting its incident support planes."""
 from itertools import combinations
 h=solid(obj).hull().to_mesh(); vv=[Vector(p) for p in h.vert_properties[:,:3]]
 normals=[[] for _ in vv]
 for a,b,c in h.tri_verts:
  n=(vv[b]-vv[a]).cross(vv[c]-vv[a]).normalized()
  for i in (a,b,c):
   if not any(n.dot(old)>.99999 for old in normals[i]): normals[i].append(n)
 expanded=[]
 for p,nn in zip(vv,normals):
  candidates=list(nn)
  for a,b in combinations(nn,2):
   if a.dot(b)>-.9999:candidates.append((a+b)/(1+a.dot(b)))
  for a,b,c in combinations(nn,3):
   mat=Matrix((a,b,c))
   if abs(mat.determinant())>1e-6:candidates.append(mat.inverted()@Vector((1,1,1)))
  valid=[d for d in candidates if all(d.dot(n)>.9998 for n in nn)]
  assert valid,(obj.name,p)
  expanded.append(tuple(p+min(valid,key=lambda d:d.length_squared)*gap))
 return md.Manifold(md.Mesh(np.array(expanded,dtype=np.float32),np.array(h.tri_verts,dtype=np.uint32))).hull()

def trim(obj,prior,gap=.018):
 return assign(obj,solid(obj)-hull_offset(prior,gap))

def locked_object(name,mats):
 """Read approved v1 triangles; do not re-run their boolean construction."""
 bpy.ops.object.select_all(action='DESELECT')
 bpy.ops.wm.obj_import(filepath=str(APPROVED/(name+'.obj')))
 obj=bpy.context.selected_objects[0];obj.name=name
 # OBJ import stores the axis conversion on the object. Bake it before
 # applying authoring-space mount transforms or constructing CSG cutters.
 obj.data.transform(obj.matrix_world);obj.matrix_world=Matrix.Identity(4)
 for slot in obj.material_slots:
  if slot.material:slot.material=mats[slot.material.name.split('.')[0]]
 return obj

def arch(index,mats):
 """Six stations through a thick convex arch; hem leans rearward into fangs."""
 params=[(.752,.650,.735,.545,.185),(.720,.640,.720,.115,.180),
         (.675,.580,.700,-.205,.167),(.620,.520,.630,-.495,.155),
         (.550,.460,.550,-.755,.140)]
 width,spring,rise,center,lean=params[index-1]
 if index==1:lean=-.015
 # Keep the rear crown high enough to meet the next plate's visible crest;
 # the original deep rear curl made a dip behind the leading hood.
 section=[(.455,.780),(.380,.980),(.080,1.),(-.060,1.),(-.230,.985),(-.310,.945)] if index==1 else [(.260,.855),(.198,.965),(.078,1.),(-.052,1.),(-.188,.985),(-.285,.945)]
 if index==5:
  # The final skirt curls down to the accepted round tail's crown instead
  # of retaining the high mating shoulder used between the first plates.
  section[-2:]=[(-.188,.910),(-.285,.780)]
 stripe=[(70,130,66,88),(83,97,73,87),(76,90,65,79),(68,82,56,70),(58,72,45,59)][index-1]
 af,bf,ar,br=stripe
 extent=144 if index==1 else 139
 specs=[(0,0),(13,13),(25,25),((25+af-16)/2,(25+ar-16)/2),(af-16,ar-16),(af,ar),(bf,br),(139 if index==1 else 120,125 if index==1 else 117),(extent,extent)]
 if index==1:specs.insert(6,((af+bf)/2,(ar+br)/2))
 full=[(-a,-b) for a,b in reversed(specs[1:])]+specs
 s=Surface(F); rings=[]
 def shell_face(indices,mat):
  indices=list(dict.fromkeys(indices))
  if len(indices)>=3:s.face(indices,mat)
 for front,rear in full:
  row=[]
  for j,(yy,rad) in enumerate(section):
   t=max(0,min(1,(j-1)/3)); deg=front+(rear-front)*t
   if index==1:
    t=(0,.25,1,1,1,1)[j];deg=front+(rear-front)*t
   a=math.radians(deg); c=math.cos(a)
   hem=max(0,(abs(deg)-98)/(extent-98))**2
   rad*=1-(.045 if index==1 else .12)*hem
   x=width*rad*math.sin(a)
   z=spring+rise*rad*c
   # Cataphract's lower hem projects rearward beyond the rounded upper plate.
   y=center+yy*(1-.32*hem)-lean*(1-c)-.11*hem
   if index==1:
    # Sweep the white tips forward around the fixed, approved black face.
    y+=.38*max(0,(abs(deg)-98)/(extent-98))**1.25
    x+=math.copysign(.065*hem,x)
    front_wrap=max(0,min(1,(abs(deg)-60)/30))*(1-hem)
    y+=.24*front_wrap*max(0,1-j/2)
    if abs(deg-extent)<1e-6 or abs(deg+extent)<1e-6:
     # Collapse the last closed cross-section to a single armor-fang apex.
     x=math.copysign(.455,deg);y=1.12;z=.045
   # Fit the untouched tail with a regular ellipsoidal mating envelope.
   # Clipping against its old hidden triangles creates thin cut slivers,
   # whose inverted-hull outline can protrude through the visible skirt.
   lat=(y+.955)/.410
   if abs(lat)<1:
    radius=math.hypot(x/.470,(z-.455)/.445)
    required=math.sqrt(1-lat*lat)+.045
    if radius<required:
     ratio=required/max(radius,1e-6)
     x*=ratio;z=.455+(z-.455)*ratio
   row.append((x,y,z))
  rings.append(s.ring(row))
 mid=len(specs)-1
 for i,(a,b) in enumerate(zip(rings,rings[1:])):
  h=i-mid if i>=mid else mid-1-i
  for j in range(6):
   mat='shade' if j==5 else 'faction' if h in ({5,6} if index==1 else {5}) else 'shell'
   if index==1 and j==0 and h in (2,3,4):
    p0,p1,p2,p3=[Vector(s.vertices[t]) for t in (a[j],a[(j+1)%6],b[(j+1)%6],b[j])]
    def patch(p):
     u,v=p
     return p0*(1-u)*(1-v)+p1*(1-u)*v+p2*u*v+p3*u*(1-v)
    diamond=[(.32,.54),(.50,.27),(.68,.54),(.50,.81)]
    s.panel_cap([(0,0),(0,1),(1,1),(1,0)],[(diamond,'faction')],patch,'shell')
   else:shell_face((a[j],a[(j+1)%6],b[(j+1)%6],b[j]),mat)
 for r in (rings[0],rings[-1]):
  shell_face((r[0],r[1],r[4],r[5]),'shade');shell_face((r[1],r[2],r[3],r[4]),'shade')
 return s.object(F+('_body' if index==1 else '_seg'+str(index)),mats)

def tail(mats):
 s=Surface(F); rings=[]; n=16
 for lat in (-72,-48,-24,0,24,48,72):
  a=math.radians(lat)
  rings.append(s.ring((.470*math.cos(a)*math.sin(t*math.tau/n),-.955+.410*math.sin(a),.455+.445*math.cos(a)*math.cos(t*math.tau/n)) for t in range(n)))
 s.cap(rings[0],(0,-1.365,.455),'faction')
 for k,(a,b) in enumerate(zip(rings,rings[1:])):s.bridge(a,b,'faction' if k==0 else 'shell')
 s.cap(rings[-1],(0,-.545,.455),'shell')
 return s.object(F+'_seg6',mats)

def belly(mats):
 s=Surface(F)
 # Flat contact at z=0, rounded shoulders; deliberately low enough to keep
 # the ivory armor skirts and the massive face clearly exposed.
 s.egg((0,-.13,.265),(.608,1.13,.265),'under',n=16,latitudes=(-65,-40,-15,15,40,65))
 return s.object(F+'_belly_build',mats)

HEAD=(0,.700,.615); RAD=(.555,.440,.530)
def head_y(x,z):return HEAD[1]+RAD[1]*math.sqrt(max(.00001,1-(x/RAD[0])**2-((z-HEAD[2])/RAD[2])**2))

def optic(s,x,z,rx,rz,n=10,primary=False):
 rings=[]
 for scale,depth in (((1,-.035),(1,.008),(.83,.042),(.49,.066)) if primary else ((1,-.035),(1,.010),(.70,.054))):
  rings.append(s.ring((x+rx*scale*math.cos(a*math.tau/n),head_y(x+rx*scale*math.cos(a*math.tau/n),z+rz*scale*math.sin(a*math.tau/n))+depth,z+rz*scale*math.sin(a*math.tau/n)) for a in range(n)))
 s.cap(rings[0],(x,head_y(x,z)-.060,z),'lens_rim')
 for k,(a,b) in enumerate(zip(rings,rings[1:])):
  for j in range(n):
   color='lens_rim' if k==0 else 'lens'
   if k==2 and j in (2,3):color='lens_hi'
   s.face((a[j],a[(j+1)%n],b[(j+1)%n],b[j]),color)
 s.cap(rings[-1],(x,head_y(x,z)+.077,z),'lens')

def head(mats):
 s=Surface(F)
 s.egg(HEAD,RAD,'dark',n=16,latitudes=(-65,-40,-15,15,40,65))
 optic(s,0,.755,.148,.150,12,True)
 for sign in (-1,1):
  for x,z in ((.220,.935),(.318,.805),(.337,.641),(.265,.479)):
   optic(s,sign*x,z,.048,.063,8)
  # Two heavy downward/inward hooks; variable oval sections keep the hook
  # broad at its root and end in a visibly hooked, tapered point.
  centers=[(sign*.355,.974,.410),(sign*.365,1.044,.320),(sign*.330,1.100,.215),(sign*.250,1.130,.175)]
  rings=[]
  for k,p in enumerate(centers[:-1]):
   r=[.087,.080,.051][k]
   rings.append([(p[0]+r*math.cos(j*math.tau/8),p[1]+r*.56*math.sin(j*math.tau/8),p[2]) for j in range(8)])
  s.loft(rings,(sign*.35,.95,.46),centers[-1],['fang']*4)
 return fuse(s.object(F+'_head',mats))

def bridge(mats):
 s=Surface(F)
 poly=[(-.360,1.20),(.360,1.20),(.325,1.37),(.235,1.540),(-.235,1.540),(-.325,1.37)]
 marks=[(circle(0,1.440,.116,.080,n=16),'lime'),(circle(0,1.440,.089,.060,n=16),'bridge'),
        (stroke([(0,1.360),(0,1.265)],.019),'lime'),(stroke([(-.255,1.280),(.255,1.280)],.017),'lime')]
 for side in (-1,1):
  marks.extend([(stroke([(side*.174,1.504),(side*.214,1.504),(side*.278,1.335),(side*.253,1.335)],.018),'lime'),
   (stroke([(side*.115,1.532),(side*.128,1.500)],.017),'lime')])
 # Explicit roof shares the inlaid top cap's perimeter with both end faces.
 # Both ends lean into the back: broad base, short roof, no vertical front wall.
 def edge_y(end,z):
  t=(z-1.20)/.34
  return (-.78+.38*t) if end=='rear' else (.48-.46*t)
 rear,front=edge_y('rear',1.54),edge_y('front',1.54)
 def bp(x,y,z):return (x,y,z+.08*(y-front))
 rings=[]
 for end in ('rear','front'):
  s.panel_cap(poly,marks,lambda p:bp(p[0],edge_y(end,p[1]),p[1]),'bridge')
  rings.append(s.ring(bp(x,edge_y(end,z),z) for x,z in poly))
 for j in range(len(poly)):
  if j==3:continue
  q=(j+1)%len(poly);s.face((rings[0][j],rings[0][q],rings[1][q],rings[1][j]),'bridge_edge')
 roof=[(-.235,rear),(.235,rear),(.235,front),(-.235,front)]
 rm=[(stroke([(0,-.25),(0,-.355)],.016),'lime')]
 for side in (-1,1):rm.append((stroke([(side*.145,-.01),(side*.19,-.01),(side*.19,-.34),(side*.13,-.34)],.016),'lime'))
 s.panel_cap(roof,rm,lambda p:bp(p[0],p[1],1.54),'bridge')
 # Side conduits are flush on the stepped cheek modules.
 cheek=[(-.72,1.19),(.34,1.19),(.27,1.37),(-.05,1.455),(-.49,1.38),(-.72,1.29)]
 cm=[(stroke([(-.65,1.285),(-.32,1.385),(-.08,1.410),(.18,1.355)],.021),'lime')]
 for yy,zz in ((-.57,1.255),(-.35,1.320)):
  cm.append((circle(yy,zz,.019,n=6),'lime'))
 for sign in (-1,1):
  a,b=sorted((sign*.265,sign*.401))
  s.slab(cheek,a,b,'bridge',.018,cm,axis='x',side_mat='bridge_edge')
 # Antenna is on the mech's RIGHT (+X): viewer-left SOUTH, viewer-right NORTH.
 s.tube((.205,-.360,1.43),(.205,-.360,1.860),.018,'mast',n=8)
 s.egg((.205,-.360,1.865),(.055,.055,.055),'lime',n=10,latitudes=(-45,0,45))
 return fuse(s.object(F+'_bridge',mats))

def cylinder(s,center,axis,length,radius,bands,n=10):
 """Closed barrel with lengthwise material bands; no hidden coplanar discs."""
 c=Vector(center); axis=Vector(axis).normalized();u=axis.cross(Vector((0,0,1)) if abs(axis.z)<.9 else Vector((1,0,0))).normalized();v=axis.cross(u)
 rings=[]
 for t,r,mat in bands:
  rings.append(s.ring(c+axis*(t*length)+radius*r*(math.cos(j*math.tau/n)*u+math.sin(j*math.tau/n)*v) for j in range(n)))
 s.cap(rings[0],c+axis*(bands[0][0]*length),bands[0][2])
 for k,(a,b) in enumerate(zip(rings,rings[1:])):s.bridge(a,b,bands[k+1][2])
 s.cap(rings[-1],c+axis*(bands[-1][0]*length),bands[-1][2])

def fy(mats,flush_canisters=False):
 fam='cataphract_fy';s=Surface(fam); k=.00265
 def p(uv):return ((uv[0]-210)*k,(240-uv[1])*k)
 def path(poly):return [p(q) for q in poly]
 body=[(42,146),(242,146),(276,160),(311,199),(339,199),(339,285),(311,285),(276,320),(242,335),(42,335),(42,309),(65,291),(65,189),(42,169)]
 marks=[]
 for x in (117,):marks.append((stroke(path([(x,195),(177,195)]),.021),'orange'))
 marks.extend([(stroke(path([(221,193),(242,195),(265,211),(281,232),(281,260),(263,281),(240,293),(222,293)]),.023),'orange'),
 (stroke(path([(191,226),(229,226),(229,264),(191,264)]),.025),'orange'),
 (stroke(path([(228,241),(293,241)]),.021),'orange')])
 for v in (200,218,236,254,278):marks.append((path([(73,v),(88,v),(88,v+5),(73,v+5)]),'dark'))
 for v in (220,264):marks.append((path([(73,v),(88,v),(88,v+4),(73,v+4)]),'orange'))
 s.slab(path(body),-.108,.108,'taupe',.019,marks,side_mat='trim')
 # Three tilted exhaust stacks; diagonal hazard band boundary is a sloped
 # radial ring, rather than a flat painted rectangle on the chassis.
 for u in (78,143,208):
  c=Vector((0,(u-210)*k,(240-153)*k));axis=Vector((0,-.30,1)).normalized()
  side=Vector((1,0,0));other=axis.cross(side);rr=[];n=6
  for height,r,slant in ((-.025,.048,0),(.035,.048,.019),(.085,.048,.019),(.140,.050,0),(.145,.033,0)):
   rr.append(s.ring(c+axis*(height+slant*math.cos(j*math.tau/n))+r*(side*math.cos(j*math.tau/n)+other*math.sin(j*math.tau/n)) for j in range(n)))
  s.cap(rr[0],c-axis*.025,'dark')
  for i,(a,b) in enumerate(zip(rr,rr[1:])):s.bridge(a,b,['dark','red','dark','steel'][i])
  s.cap(rr[-1],c+axis*.143,'red')
 # Four silver-ended orange canisters. Roots deliberately enter the receiver
 # so exact union produces one closed launcher rather than crossing shells.
 if flush_canisters:
  # A straight back rail ties the four horizontal cells to the side wall.
  # Use an existing steel material; v3 never rewrites approved MTL files.
  s.slab(rect(-.344,-.309,-.357,.082),.099,.137,'steel',.004,side_mat='trim')
 for i in range(4):
  cylinder(s,(.119 if flush_canisters else .119+i*.008,-.183-i*.012,.017-i*.109),(0,1,0) if flush_canisters else (.50,.866,0),.236,.058,
    [(-.5,.83,'steel'),(-.43,1,'steel'),(-.32,1,'steel'),(.28,1,'fuel'),(.40,1,'steel_hi'),(.5,.69,'steel')],n=7)
 cylinder(s,(0,.377,-.005),(0,1,0),.180,.113,
  [(-.5,.94,'dark'),(-.40,1,'steel'),(.38,1,'steel'),(.5,.89,'steel')],n=12)
 # Ribbed protective cowls above and below the mortar barrel.
 for sign in (-1,1):
  pp=[(.145,sign*.147),(.340,sign*.147),(.370,sign*.110),(.324,sign*.101),(.175,sign*.111)]
  mm=[(rect(.225,.242,min(sign*.108,sign*.145),max(sign*.108,sign*.145)),'steel_hi')]
  s.slab(pp,-.076,.076,'steel',.008,mm,side_mat='dark')
 return fuse(s.object(F+'_weapon_fy_build',mats))

def sr(mats):
 fam='cataphract_sr';s=Surface(fam);k=.00250
 def p(q):return ((q[0]-206)*k,(236-q[1])*k)
 def path(pp):return [p(q) for q in pp]
 body=[(30,182),(76,105),(137,105),(152,129),(247,129),(263,152),(168,152),(178,177),(281,177),(281,206),(238,221),(238,252),(281,266),(281,295),(177,295),(164,320),(262,320),(250,347),(153,347),(138,367),(76,367),(30,291)]
 marks=[(stroke(path([(60,235),(110,152),(164,235),(110,321),(60,235)]),.019),'trim')]
 for i in range(9):marks.append((path([(39,191+i*12),(55,191+i*12),(55,196+i*12),(39,196+i*12)]),'dark'))
 for v in (188,276):
  for j in range(8):
   u=184+j*12;marks.append((path([(u,v),(u+5,v),(u+5,v+19),(u,v+20)]),'dark'))
 for u,v in ((130,130),(135,142),(140,154),(134,313),(139,325),(144,337)):
  marks.append((path([(u,v),(u+5,v-6),(u+13,v+7),(u+8,v+14)]),'dark'))
 s.slab(path(body),-.103,.103,'taupe',.016,marks,side_mat='trim')
 for pp in [[(157,143),(306,143),(357,187),(170,187)],[(169,286),(387,286),(348,330),(160,330)]]:
  channel=[]
  if pp[0][1]>200:channel=[(stroke(path([(188,309),(268,309)]),.016),'teal')]
  # Broad white inset and a grey rail spine mirror the two sprite blades.
  inside=[(u+5 if i in (0,3) else u-5,v+6 if i<2 else v-6) for i,(u,v) in enumerate(pp)]
  channel=[(path(inside),'white')]+channel
  s.slab(path(pp),-.067,.067,'steel',.009,channel,side_mat='dark')
 cylinder(s,(.106,-.190,.0),(0,1,0),.405,.037,[(-.5,.86,'cyan'),(-.45,1,'cyan'),(.48,1,'cyan'),(.5,.90,'cyan')],n=10)
 s.egg((.106,.031,0),(.054,.062,.054),'cyan',n=12,latitudes=(-60,-30,0,30,60))
 return fuse(s.object(F+'_weapon_sr_build',mats))

def export(obj,mtl=MTL):
 stat=finalize_and_validate(obj,clamp_ground=False)
 obj.data.calc_loop_triangles();stat['zero_area_faces']=sum(t.area<1e-10 for t in obj.data.loop_triangles)
 assert stat['non_manifold_edges']==0 and stat['zero_area_faces']==0 and stat['volume']>0,stat
 export_obj_clean(obj,str(ROOT/'Models'/(obj.name+'.obj')),mtl)
 print('PART',json.dumps(stat),flush=True)
 return stat

def entry(obj,motion,pivot=(0,0,0),**kw):
 return dict(model='Models/'+obj.name+'.obj',motion=motion,pivot=blender_to_isorim_pivot(pivot),**kw)

def standalone(gun,kind):
 ob=gun.copy();ob.data=gun.data.copy();ob.name='weapon_cataphract_'+kind
 bpy.context.collection.objects.link(ob)
 vv=[v.co.copy() for v in ob.data.vertices];center=Vector(tuple((min(v[i] for v in vv)+max(v[i] for v in vv))/2 for i in range(3)))
 for v in ob.data.vertices:
  p=(v.co-center)*SCALE;v.co=(p.y,-p.x,p.z)
 stat=export(ob,'weapon_cataphract_'+kind+'.mtl')
 assert stat['triangles']<=1200,stat
 m=dict(model_dir=str(ROOT/'Models'),mtl='weapon_cataphract_'+kind+'.mtl',body='Models/'+ob.name+'.obj',parts=[],
  factionMaterials=[],smoothShading=True,centered_weapon=True,total_triangles=stat['triangles'],stats=[stat],
  defName='R3D_GWD5_CataphractCentipede_'+kind.upper(),thingDef='CataphractCentipede_'+kind.upper(),
  preview=dict(outline_mode='isorim'))
 save_manifest(str(HERE/('manifest_weapon_cataphract_'+kind+'.json')),m)
 return ob

def xml(manifest):
 root=ET.Element('Defs');d=ET.SubElement(root,'IsoRim.ModelDef')
 def add(parent,key,val):ET.SubElement(parent,key).text=str(val)
 add(d,'defName',manifest['defName']);add(d,'model',manifest['body']);add(d,'mech','true');add(d,'scale',f'{SCALE:.8f}');add(d,'stride','0.8')
 fm=ET.SubElement(d,'factionMaterials');add(fm,'li',F+'_faction')
 ps=ET.SubElement(d,'mechParts')
 for p in manifest['parts']:
  li=ET.SubElement(ps,'li')
  for k,v in p.items():add(li,k,'('+', '.join(f'{a:g}' for a in v)+')' if isinstance(v,list) else v)
 for k in ('FY','SR'):
  d=ET.SubElement(root,'IsoRim.ModelDef');add(d,'defName','R3D_GWD5_CataphractCentipede_'+k);add(d,'model','Models/weapon_cataphract_'+k.lower()+'.obj');add(d,'rotation','-18');add(d,'layFlat','true')
 ET.indent(root,space='  ');ET.ElementTree(root).write(HERE/'defs_batch4.xml',encoding='utf-8',xml_declaration=True)
 patch=ET.Element('Patch');gate=ET.SubElement(patch,'Operation',Class='IsoRimPackGate.PatchOperation_IfIsoRimApi');add(gate,'minVersion',69)
 apply=ET.SubElement(gate,'apply',Class='PatchOperationSequence');ops=ET.SubElement(apply,'operations')
 for suffix,thing in (('','Mech_CataphractCentipede'),('_FY','CataphractCentipede_FY'),('_SR','CataphractCentipede_SR')):
  op=ET.SubElement(ops,'li',Class='PatchOperationAdd');add(op,'xpath','/Defs/IsoRim.ModelDef[defName="R3D_GWD5_CataphractCentipede'+suffix+'"]')
  value=ET.SubElement(op,'value');add(value,'thingDef',thing);add(value,'smoothShading','true')
 ET.indent(patch,space='  ');ET.ElementTree(patch).write(HERE/'patches_batch4.xml',encoding='utf-8',xml_declaration=True)

def main():
 for rel,expected in json.loads((HERE/'v2_locked_assets.json').read_text()).items():
  path=ROOT/rel
  if not path.exists():
   path.parent.mkdir(parents=True,exist_ok=True)
   shutil.copyfile(HERE/'snapshots/v1_approved'/rel,path)
  assert hashlib.sha256(path.read_bytes()).hexdigest()==expected,('Approved asset differs',rel)
 clear_scene();mats=make_materials(PALETTE)
 # geometry.material_name handles standard glow channels; bridge lime is the
 # only family-specific additional luminous surface.
 face=locked_object(F+'_head',mats)
 face_clearance=hull_offset(face,.010)
 approved_tail=locked_object(F+'_seg6',mats)
 objects=[arch(i,mats) for i in range(1,6)]+[approved_tail]
 for i,obj in enumerate(objects):
  if obj==approved_tail:continue
  normalize(obj)
  for prior in objects[:i]:
   # Nest actual solid plates; a filled convex arch discards the hidden
   # mating shoulder and can leave a broad, exposed dark gap at the crown.
   cutter=solid(prior).minkowski_sum(md.Manifold.cube((.012,.012,.012),True))
   assign(obj,solid(obj)-cutter)
  assign(obj,solid(obj)-face_clearance)
 objects.append(face)
 command=bridge(mats)
 for prior in objects[:6]:trim(command,prior,.012)
 objects.append(command)
 base=belly(mats);fuse(base)
 for prior in objects:trim(base,prior)
 body=objects[0]
 bpy.ops.object.select_all(action='DESELECT');base.select_set(True);body.select_set(True);bpy.context.view_layer.objects.active=body;bpy.ops.object.join()
 # Anchor is contained in the belly, with no crossing triangles.
 a=Surface(F);a.slab(rect(-.012,.012,.063,.087),-.012,.012,'under',0)
 anchor=a.object(F+'_anchor',mats)
 parts=[entry(body,'upper')]
 for ob in objects[1:]:parts.append(entry(ob,'fixed',parent=body.name))
 guns=[];drops=[]
 for kind in ('fy','sr'):
  gun=locked_object(F+'_weapon_'+kind,mats)
  for v in gun.data.vertices:v.co=Vector(MOUNT)+(v.co-Vector(V1_MOUNT))*MOUNTED_SCALE
  guns.append(gun);parts.append(entry(gun,'weapon',MOUNT,parent=body.name,weapon='CataphractCentipede_'+kind.upper()))
 # Approved standalone files, face and tail stay byte-identical.
 stats=[]
 for obj in [anchor]+objects+guns:
  if obj in (face,approved_tail):
   st=finalize_and_validate(obj,clamp_ground=False);obj.data.calc_loop_triangles()
   st['zero_area_faces']=sum(t.area<1e-10 for t in obj.data.loop_triangles);stats.append(st)
  else:stats.append(export(obj))
 write_mtl(str(ROOT/'Models'/MTL),PALETTE,comment='GWD5 Batch 4. Flush faction inlays; sRGB Kd; native glow_ materials.')
 base_tri=sum(s['triangles'] for s in stats[:-2]);totals={k:base_tri+st['triangles'] for k,st in zip(('FY','SR'),stats[-2:])}
 assert max(totals.values())<=5500,totals
 mf=dict(model_dir=str(ROOT/'Models'),mtl=MTL,body='Models/'+anchor.name+'.obj',parts=parts,
  factionMaterials=[F+'_faction'],smoothShading=True,scale=SCALE,stats=stats,revision='v2',mounted_scale=MOUNTED_SCALE,mount_blender=MOUNT,
  total_triangles=max(totals.values()),equipped_triangles=totals,equipment_variants=['CataphractCentipede_FY','CataphractCentipede_SR'],
  defName='R3D_GWD5_CataphractCentipede',thingDef='Mech_CataphractCentipede',
  preview=dict(outline_mode='isorim',head_target=(0,.85,.99),head_ortho_scale=1.72),
  notes=['Authoring size follows vanilla Burner; explicit scale 8/3 because native SizeOf does not use drawSize/bodySize.',
   'Approved standalone weapons, face, tail and runtime proposal are byte-identical to v1; mounted weapons use the same triangles at 1.15 times their v1 scale.'])
 save_manifest(str(HERE/'manifest_cataphract_centipede.json'),mf)
 for kind in ('fy','sr','unarmed'):
  mm=copy.deepcopy(mf);mm['parts']=[p for p in parts if p['motion']!='weapon' or p['weapon']=='CataphractCentipede_'+kind.upper()]
  save_manifest(str(HERE/('preview_'+kind+'.json')),mm)
 xml(mf)
 for ob in bpy.context.scene.objects:
  visible=ob in [anchor]+objects+[guns[0]];ob.hide_render=not visible;ob.hide_set(not visible)
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'cataphract_centipede.blend'))
 print('EQUIPPED_TRIANGLES',totals,flush=True)

if __name__=='__main__':main()
