"""Original Batch 8 hard-surface architecture. No imported mesh geometry.
Blender +X east, +Y map North, +Z up. All model files use world cells.
"""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE));sys.path.insert(0,str(HERE.parents[2]/'.local/tools'))
from common import *
import bpy,bmesh
from mathutils import Vector,Matrix
from iso_export import make_materials,finalize_and_validate,export_obj_clean,write_mtl
MATS=None
class Mesh:
 def __init__(self,name): self.name=name;self.v=[];self.f=[];self.m=[];self.ranges=[]
 def add(self,v,f,mat,transform=None):
  k=len(self.v); self.v.extend([tuple(transform@Vector(p)) for p in v] if transform else v);self.f.extend([tuple(k+i for i in face) for face in f]);self.m.extend([mat]*len(f));return self
 def loft(self,rings,mat,transform=None):
  n=len(rings[0]);v=[p for ring in rings for p in ring];f=[tuple(reversed(range(n)))]
  for j in range(len(rings)-1):
   for i in range(n):a=j*n+i;b=j*n+(i+1)%n;f.append((a,b,b+n,a+n))
  f.append(tuple(range((len(rings)-1)*n,len(rings)*n)))
  return self.add(v,f,mat,transform)
 def slab(self,c,s,mat='armor',bevel=.06,rz=0):
  x,y,z=c;w,d,h=s;b=min(bevel,w*.21,d*.21,h*.30)
  def outline(ww,dd,zz,cut):return [(xx,yy,zz) for xx,yy in [(-ww/2+cut,-dd/2),(ww/2-cut,-dd/2),(ww/2,-dd/2+cut),(ww/2,dd/2-cut),(ww/2-cut,dd/2),(-ww/2+cut,dd/2),(-ww/2,dd/2-cut),(-ww/2,-dd/2+cut)]]
  rings=[outline(w-2*b,d-2*b,-h/2,b*.5),outline(w,d,-h/2+b,b)]
  # Coplanar support loops confine Api82's angle-weighted smooth70 normals
  # to the chamfer, preserving broad, mechanically flat armor faces.
  support=min(.045,w*.07,d*.07,h*.12)
  if h>.38 and min(w,d)>.40:
   rings.extend([outline(w,d,-h/2+b+support,b),outline(w,d,h/2-b-support,b)])
  rings.extend([outline(w,d,h/2-b,b),outline(w-2*b,d-2*b,h/2,b*.5)])
  if min(w,d)>.40 and h>=.10:
   rings.append(outline(w-2*b-2*support,d-2*b-2*support,h/2,b*.5))
  return self.loft(rings,mat,Matrix.Translation(Vector(c))@Matrix.Rotation(rz,4,'Z'))
 def inlay_top(self,regions):
  # Replace the last horizontal cap with a constrained, single-layer material
  # inlay. No coplanar solids or self-shadowing overlays on the seating plane.
  from mathutils.geometry import delaunay_2d_cdt
  boundary=self.f.pop();self.m.pop();z=self.v[boundary[0]][2]
  coords=[Vector(self.v[i][:2]) for i in boundary];edges=[]
  def loop_edges(start,n):
   edges.extend((start+i,start+(i+1)%n) for i in range(n))
  loop_edges(0,len(boundary))
  for polygon,mat in regions:
   start=len(coords);coords.extend(Vector(p) for p in polygon);loop_edges(start,len(polygon))
  vv,ee,ff,*_=delaunay_2d_cdt(coords,edges,[tuple(range(len(boundary)))],1,1e-7)
  indices=[]
  for q in vv:
   matches=[i for i in boundary if (Vector(self.v[i][:2])-q).length<1e-6]
   if matches:indices.append(matches[0])
   else:indices.append(len(self.v));self.v.append((q.x,q.y,z))
  def inside(p,poly):
   crosses=[(b[0]-a[0])*(p.y-a[1])-(b[1]-a[1])*(p.x-a[0]) for a,b in zip(poly,poly[1:]+poly[:1])]
   return min(crosses)>=-1e-6 or max(crosses)<=1e-6
  for face in ff:
   center=sum((vv[i] for i in face),Vector((0,0)))/len(face);mat='deck_silver'
   for polygon,color in regions:
    if inside(center,polygon):mat=color
   self.f.append(tuple(indices[i] for i in face));self.m.append(mat)
  return self
 def box(self,c,s,mat='dark',rot=None):
  x,y,z=(a/2 for a in s);v=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)];f=[(3,2,1,0),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)]
  return self.add(v,f,mat,Matrix.Translation(Vector(c))@(rot if rot is not None else Matrix.Identity(4)))
 def cylinder(self,c,r,h,mat='steel',n=12,r2=None,rot=None):
  r2=r if r2 is None else r2;R=Matrix.Translation(Vector(c))@(rot if rot is not None else Matrix.Identity(4));rings=[[(r0*math.cos(i*math.tau/n),r0*math.sin(i*math.tau/n),zz) for i in range(n)] for r0,zz in [(r,-h/2),(r2,h/2)]];return self.loft(rings,mat,R)
 def ring(self,c,ro,ri,h,mat='steel',n=16):
  v=[(c[0]+r*math.cos(i*math.tau/n),c[1]+r*math.sin(i*math.tau/n),c[2]+zz) for r,zz in [(ro,-h/2),(ro,h/2),(ri,-h/2),(ri,h/2)] for i in range(n)];f=[]
  for i in range(n):
   j=(i+1)%n;f.extend([(i,j,n+j,n+i),(2*n+j,2*n+i,3*n+i,3*n+j),(j,i,2*n+i,2*n+j),(n+i,n+j,3*n+j,3*n+i)])
  return self.add(v,f,mat)
 def beam(self,a,b,width,depth,mat='steel'):
  a,b=Vector(a),Vector(b);delta=b-a;return self.box((a+b)/2,(width,depth,delta.length),mat,delta.to_track_quat('Z','Y').to_matrix().to_4x4())
 def profile(self,points,depth,c,mat='armor',rot=None):
  # Closed extruded silhouette, along local Y, for blast petals and gantry hoods.
  v=[(x,y,z) for y in [-depth/2,depth/2] for x,z in points];n=len(points);f=[tuple(range(n)),tuple(reversed(range(n,n*2)))]
  for i in range(n):j=(i+1)%n;f.append((i,j,n+j,n+i))
  return self.add(v,f,mat,Matrix.Translation(Vector(c))@(rot if rot is not None else Matrix.Identity(4)))
 def export(self):
  mesh=bpy.data.meshes.new(self.name);mesh.from_pydata(self.v,[],self.f);mesh.update();obj=bpy.data.objects.new(self.name,mesh);bpy.context.collection.objects.link(obj)
  names=list(PALETTE)
  for k in names:mesh.materials.append(MATS[k])
  for p,m in zip(mesh.polygons,self.m):p.material_index=names.index(m)
  stats=finalize_and_validate(obj,clamp_ground=False)
  assert stats['non_manifold_edges']==0,stats
  assert stats['bounds_blender']['z_up'][0]>=-1e-6,stats
  export_obj_clean(obj,str(MODELS/(self.name+'.obj')),'bldg_gwd5_batch8.mtl')
  bpy.data.objects.remove(obj,do_unlink=True)
  return stats

def fins(m,x,y,z,n=5,span=.7,width=.5,mat='steel'):
 for i in range(n):m.box((x,y+(i-(n-1)/2)*span/n,z),(width,span/n*.43,.075),mat)
def pedestal(m,w,d,h=.25,mat='dark'):
 m.slab((0,0,h/2),(w,d,h),mat,min(.12,h*.25));m.slab((0,0,h+.045),(w*.95,d*.95,.09),'steel',.025)
def glyph(m,x,y,z,scale=1,mat='etch_yellow'):
 # Bold physical glyph bars sized well above loader tiny-face threshold.
 for i,(dx,dy,ww) in enumerate([(-.10,0,.48),(-.17,.13,.34),(-.22,.26,.24)]):m.box((x+dx*scale,y+dy*scale,z), (ww*scale,.035*scale,.014*scale),mat)
 m.box((x+.25*scale,y+.16*scale,z),(.055*scale,.22*scale,.014*scale),mat)

def band():
 m=Mesh(PREFIX+'band_node');pedestal(m,1.92,1.82,.22)
 m.slab((0,-.10,.66),(1.82,1.42,.82),'armor',.12);m.slab((0,.40,1.03),(1.60,.65,.68),'armor_shade',.08)
 # Two south-facing signal display bands matching the reference.
 for x in [-.47,.47]:
  m.box((x,-.822,.65),(.70,.045,.22),'dark')
  for i in range(4):m.box((x+(i-1.5)*.14,-.85,.67),(.09,.021,.09),'telemetry_blue')
 m.slab((-.39,.10,1.14),(.48,.35,.12),'steel',.025);m.box((-.39,-.07,1.17),(.26,.025,.05),'telemetry_blue')
 fins(m,.41,.09,1.135,5,.50,.47)
 for i in range(6):
  x=(i-2.5)*.30;hh=1.15 if i in [0,5] else 1.43
  m.slab((x,.57,1.27),(.15,.26,.24),'steel',.035)
  m.cylinder((x,.57,1.35+hh/2),.041,hh,'dark',8,r2=.025)
  m.cylinder((x,.57,1.53),.052,.105,'neutral_indicator',8)
 return m

def comm():
 m=Mesh(PREFIX+'comm_station');pedestal(m,.94,1.91,.12)
 for x in [-.32,.32]:m.slab((x,-.30,.45),(.20,1.05,.63),'armor_shade',.05)
 m.slab((0,-.38,.73),(.94,1.12,.16),'armor',.035)
 m.slab((0,.64,1.05),(.90,.50,1.72),'armor',.065)
 m.box((0,.90,1.03),(.65,.035,.98),'steel');fins(m,0,.66,1.94,5,.36,.62)
 # Monitor planes face the SOUTH interaction cell at North placement.
 for x,a in [(-.235,-.10),(.235,.10)]:
  rot=Matrix.Rotation(math.radians(18),4,'X')@Matrix.Rotation(a,4,'Z')
  m.box((x,-.15,1.08),(.40,.13,.43),'dark',rot)
  m.box((x,-.222,1.10),(.32,.025,.29),'screen',rot)
  m.box((x,-.242,1.14),(.24,.020,.028),'indicator_green',rot)
  m.box((x,-.248,1.06),(.15,.018,.021),'neutral_indicator',rot)
 m.box((0,-.65,.825),(.57,.18,.025),'steel')
 for x in [-.18,0,.18]:m.box((x,-.64,.842),(.10,.06,.012),'neutral_indicator')
 m.cylinder((.31,.70,2.19),.037,.73,'dark',8);m.cylinder((.31,.70,2.57),.055,.06,'indicator_red',8)
 m.box((-.30,.374,1.40),(.08,.02,.30),'armor_shade')
 return m

def recharger():
 m=Mesh(PREFIX+'central_recharger');m.slab((0,0,.11),(10.94,9.94,.22),'deck_shade',.045)
 # Original outer deck/support envelope and Y=.26 contact plane are retained.
 m.slab((0,0,.235),(10.55,9.54,.05),'deck_silver',.012)
 pads=[]
 for side in [-1,1]:
  for y in [-3.48,0,3.48]:
   for r,mat in [(.64,'hex_pad'),(.50,'hex_pad_face')]:pads.append(([(side*3.45+r*math.cos(i*math.tau/6),y+r*math.sin(i*math.tau/6)) for i in range(6)],mat))
 m.inlay_top(pads)
 # Native charge cell lies +.5 North of TrueCenter, exactly as in v1.
 m.slab((0,5.06,.24),(8.80,.73,.04),'deck_silver',.01)
 for side in [-1,1]:
  for y in [-3.55,0,3.55]:
   x=side*5.14;m.cylinder((x,y,.39),.30,.78,'steel',6)
   m.cylinder((x,y,.84),.265,.24,'armor_shade',6,r2=.22)
   m.cylinder((x,y,1.012),.22,.10,'armor',6,r2=.18)
   m.box((x-side*.278,y,.58),(.025,.25,.26),'deck_shade')
   for dy in [-.30,.30]:m.box((x,y+dy,.40),(.32,.045,.35),'steel')
 # The reference's two ribbed metal coil banks, without an invented neon ring.
 for x in [-.60,.60]:
  m.slab((x,0,.279),(1.00,3.94,.038),'coil_metal',.008)
  for i in range(9):
   yy=-1.65+i*.42;m.slab((x,yy,.33),(.78,.22,.10),'coil_highlight',.015)
 for y in [-4.79,4.79]:
  m.slab((0,y,.129),(10.20,.22,.25),'armor_shade',.035)
  for x in [-3.8,-1.9,0,1.9,3.8]:m.box((x,y,.252),(.94,.06,.016),'deck_shade')
 for x in [-5.36,5.36]:m.slab((x,0,.16),(.17,9.54,.28),'armor_shade',.035)
 # Small subdued red latch on the SOUTH control hatch, from the reference.
 m.slab((0,-3.88,.279),(1.05,.62,.06),'coil_metal',.015)
 m.box((0,-3.90,.316),(.40,.09,.025),'indicator_red')
 return m

def enhancer(plasma=False):
 key='plasma_enhancer' if plasma else 'charge_enhancer';m=Mesh(PREFIX+key);pedestal(m,2.91,2.91,.22)
 m.slab((0,0,.54),(2.62,2.65,.48),'olive',.10)
 # H-shaped cross footing, recessed corner pedestals and buttressed core.
 for x in [-.98,.98]:
  for y in [-.98,.98]:
   m.slab((x,y,.79),(.64,.67,.40),'olive_light',.07);m.slab((x,y,1.00),(.30,.31,.08),'olive_shade',.025)
   m.beam((x,y,.60),(x*.50,y*.45,1.30),.22,.32,'armor_shade')
 for y in [-1.17,1.17]:
  for i in range(7):m.box(((i-3)*.19,y,.73),(.08,.08,.23),'steel')
 if plasma:
  m.cylinder((0,0,1.06),.73,.87,'steel',12);m.cylinder((0,0,1.48),.70,.17,'olive_light',12,r2=.57)
  m.ring((0,0,1.54),.56,.40,.12,'rib_steel',16)
  orb=[[(r*math.cos(i*math.tau/12),r*math.sin(i*math.tau/12),z) for i in range(12)] for r,z in [(.12,1.42),(.29,1.48),(.31,1.56),(.25,1.64),(.12,1.69)]]
  start=len(m.f);m.loft(orb,'plasma_amber');m.m[-1]='plasma_highlight'
  for x in [-.67,.67]:
   for i in range(6):m.box((x,-.61+i*.24,1.17),(.17,.065,.61),'steel')
 else:
  m.slab((0,0,1.10),(1.04,2.52,.93),'olive_light',.10)
  for y in [-.80,-.40,0,.40,.80]:m.slab((0,y,1.55),(.74,.14,.12),'steel',.025)
  m.box((0,0,1.57),(.27,2.10,.035),'pale_ice')
  for x in [-.59,.59]:
   for y in [-.72,0,.72]:m.box((x,y,1.09),(.08,.33,.56),'olive_light')
 return m

def receiver():
 m=Mesh(PREFIX+'shortwave_receiver');pedestal(m,.95,.94,.16)
 m.slab((0,0,.37),(.88,.82,.34),'receiver_gray',.06)
 # The actual four-direction sprites share the same forked guard / twin whip form.
 for x in [-.34,.34]:
  m.profile([(-.095,0),(.095,0),(.095,.55),(.035,.62),(-.095,.62)],.20,(x,.25,.38),'armor_shade')
 m.box((0,.41,.72),(.53,.10,.12),'dark')
 for x,hh in [(-.13,.72),(.14,.60)]:
  m.cylinder((x,.04,.56),.075,.10,'dark',10)
  m.cylinder((x,.04,.65),.058,.13,'bronze',10)
  m.cylinder((x,.04,.68+hh/2),.018,hh,'bronze',8,r2=.008)
 m.slab((0,.31,.80),(.48,.16,.15),'receiver_gray',.025)
 m.slab((0,-.40,.43),(.48,.14,.27),'armor_shade',.025);m.box((0,-.48,.45),(.39,.025,.17),'recess')
 for i in range(3):m.box((-.05,-.489,.40+i*.051),(.23,.015,.017),'bronze')
 m.profile([(-.08,0),(.08,0),(0,.12)],.014,(0,-.421,.63),'bronze')
 return m

def capsule(empty=False):
 from capsule_recipe import make_capsule
 return make_capsule(Mesh,PREFIX,math,Matrix,Vector,empty)

def aircraft():
 m=Mesh(PREFIX+'aircraft_facility');pedestal(m,5.90,3.90,.25,'olive_shade')
 m.slab((0,-.70,.49),(5.50,2.13,.32),'olive',.09)
 for x in [-1.70,1.70]:
  m.box((x,-.72,.66),(.16,1.85,.035),'dark')
  for y in [-1.35,-.85,-.35]:m.box((x,y,.69),(.11,.27,.035),'rib_steel')
 # Rear raised fabrication housing plus thick chamfered blast hood, open front.
 m.slab((0,1.14,1.14),(5.43,1.29,1.55),'olive_light',.12)
 for x in [-2.43,2.43]:
  m.slab((x,.30,1.28),(.57,2.04,1.38),'armor_shade',.08)
  m.profile([(-1.1,0),(.65,0),(.65,.33),(.30,.63),(-1.1,.63)],.37,(x,-.15,1.85),'armor',Matrix.Rotation(math.pi/2,4,'Z'))
 m.slab((0,.60,2.03),(5.06,1.45,.25),'armor',.08)
 m.box((0,.46,1.40),(3.86,.05,.78),'recess')
 for x in [-1.52,1.52]:
  m.beam((x,.4,1.65),(x,-.62,1.54),.16,.18,'steel');m.beam((x,-.62,1.54),(x,-.95,1.13),.15,.18,'steel')
 for x in [-1.42,-.80]:
  for y in [.96,1.29,1.62]:m.cylinder((x,y,2.17),.15,.33,'steel',10)
 for x in [-2.18,2.18]:
  for y in [.34,1.67]:m.cylinder((x,y,2.19),.13,.12,'dark',10);m.cylinder((x,y,2.26),.09,.05,'indicator_red',10)
 # Distinct right-hand antenna / launch control stack visible in the sprite.
 m.slab((2.58,.80,1.67),(.36,.81,.91),'steel',.05)
 m.cylinder((2.58,.80,2.42),.095,1.01,'armor',10)
 m.box((2.58,.8,2.96),(.56,.08,.08),'dark');m.box((2.58,.8,3.02),(.08,.08,.34),'dark')
 m.slab((-.45,-1.23,.72),(1.02,.68,.13),'olive_light',.035);glyph(m,-.37,-1.27,.795,.7)
 for i in range(6):m.box((.56+i*.15,1.2,1.95),(.065,.61,.09),'olive_shade')
 return m

def container():
 m=Mesh(PREFIX+'mech_container');pedestal(m,4.88,4.88,.24)
 m.slab((0,0,1.13),(4.54,4.49,1.66),'olive_shade',.14)
 m.slab((0,.75,2.03),(4.27,2.77,.31),'olive_light',.10)
 m.slab((0,.76,2.20),(3.74,2.28,.08),'olive',.025)
 m.slab((-.93,.70,2.28),(.30,1.34,.10),'olive_shade',.025);m.cylinder((.13,1.05,2.27),.20,.06,'steel',12)
 # Broad dark horizontal seam, front lower terminal, heavy external ribs.
 m.box((0,-2.256,1.19),(4.22,.034,.22),'recess')
 for x in [-2.29,2.29]:
  for y in [-1.72,-.58,.58,1.72]:m.slab((x,y,1.26),(.34,.23,1.65),'armor_shade',.05)
 for x in [-2.295,2.295]:
  for y in [-1.17,0,1.17]:
   m.box((x,y,1.15),(.025,.75,.60),'dark')
   for z in [.94,1.12,1.30]:m.box((x,y,z),(.04,.62,.065),'steel')
 m.slab((1.06,-2.24,.73),(1.07,.15,.61),'armor_shade',.04);m.box((1.06,-2.33,.76),(.88,.024,.42),'recess')
 for z in [.65,.77,.89]:m.box((1.03,-2.35,z),(.62,.018,.033),'telemetry_blue')
 for x in [-1.40,-.66]:m.slab((x,-2.26,.60),(.58,.10,.46),'olive',.025)
 for x in [-1.40,0,1.40]:m.box((x,-2.277,1.34),(.60,.02,.045),'steel')
 return m

def psychic(kind='radio'):
 m=Mesh(PREFIX+'psychic_'+kind);pedestal(m,4.86,4.85,.33)
 m.slab((0,0,.62),(4.30,4.41,.42),'steel',.12)
 m.slab((0,.08,1.53),(2.91,3.78,1.50),'olive_shade',.11)
 # A broad monolith, rather than an unrelated thin fantasy tower: preserve sprite.
 for x in [-1.91,1.91]:
  m.slab((x,0,1.26),(.57,3.85,1.50),'armor_shade',.07)
  m.slab((x,0,2.06),(.67,3.91,.21),'steel',.055)
  for y in [-1.46,1.46]:m.beam((x,y,.66),(x*.72,y*.94,2.64),.24,.38,'armor_shade')
 m.slab((0,.44,2.39),(2.66,2.90,.30),'olive',.09)
 for x in [-2.206,2.206]:
  for z in [1.13,1.40,1.67]:m.box((x,0,z),(.025,2.95,.055),'steel')
 for z,r in [(1.02,1.60),(1.72,1.46),(2.29,1.29)]:m.ring((0,.44,z),r,r-.13,.11,'steel',16)
 m.slab((0,-1.82,1.84),(2.71,.46,1.75),'olive',.07)
 # Upright circuit panel and bright edge conduits remain readable at game zoom.
 m.box((0,-2.065,1.82),(1.70,.025,1.05),'olive_shade')
 for i,ww in enumerate([1.08,.79,.52]):m.box((-.17,-2.085,1.57+i*.18),(ww,.020,.038),'etch_yellow')
 m.box((.59,-2.086,1.90),(.055,.022,.48),'bronze')
 signal='olive_shade'
 for x in [-1.17,1.17]:m.box((x,-2.070,1.98),(.065,.026,.67),signal)

 glyph(m,.28,-2.03,2.727,1.65)
 if kind=='radio':
  # A closed shallow concave bowl, replacing the raised cyan dome.
  start=len(m.f)
  bowl=[[(r*math.cos(i*math.tau/16),.45+r*math.sin(i*math.tau/16),z) for i in range(16)] for r,z in [(.84,2.54),(.94,2.63),(.94,2.78),(.76,2.78),(.64,2.65),(.30,2.61)]]
  m.loft(bowl,'olive_light')
  for i in range(16):m.m[start+1+3*16+i]='olive_shade'
  m.m[-1]='olive_shade'
  for x in [-.95,.95]:m.box((x,-.15,2.57),(.13,.79,.16),'olive_shade')
 elif kind=='suppression':
  for i in range(4):
   x=(-.84,-.28,.28,.84)[i];m.slab((x,.45,2.73+(i%2)*.16),(.50,1.91,.49),'olive_light',.07)
   m.box((x,-.52,2.76+(i%2)*.16),(.22,.022,.15),'olive_shade')
 else:
  m.slab((-.40,.45,2.80),(1.32,2.16,.53),'olive_light',.08)
  m.slab((.64,.45,2.95),(.46,2.64,.84),'dark',.07)
  m.box((.64,-.89,2.98),(.18,.035,.51),'slit_red')
  for y in [-.52,.22,.96]:m.box((-.53,y,3.077),(.91,.045,.025),'etch_yellow')
  for x in [-1.10,1.10]:m.profile([(-.23,0),(.23,0),(.10,.71),(-.10,.49)],.64,(x,.70,2.39),'steel')
  m.box((0,-2.075,1.91),(.76,.028,.10),'olive_shade')
 # Tall marrow core rises above the broad armored 5x5 base.
 m.v=[(x,y,.62+(z-.62)*1.45 if z>.62 else z) for x,y,z in m.v]
 return m

def mine():
 m=Mesh(PREFIX+'archo_booby_mine')
 # A faceted bronze/olive lozenge matching the narrow diamond reference.
 m.loft([[(x*.38,y*.46,z) for x,y in [(0,-1),(1,0),(0,1),(-1,0)]] for z in [0,.12]],'bronze_dark')
 # Subdivided shell faces carry the recessed yellow inlay directly. There are
 # no floating glyph prisms or internal decal outlines on the sloped armor.
 specs=[(.28,.43,.09),(.35,.48,.20)]
 for t in [.17,.25,.42,.50,.67,.75,1.0]:specs.append((.35-.12*t,.48-.12*t,.20+.18*t))
 specs.append((.07,.14,.50));rings=[]
 for rx,ry,z in specs:
  corners=[(0,-ry),(rx,0),(0,ry),(-rx,0)];ring=[]
  for i in range(4):
   a,b=corners[i],corners[(i+1)%4]
   for t in [0,.45,.83]:ring.append((a[0]*(1-t)+b[0]*t,a[1]*(1-t)+b[1]*t,z))
  rings.append(ring)
 start=len(m.f);m.loft(rings,'archo_olive')
 for j in [2,4,6]:m.m[start+1+j*12+1]='etch_yellow'
 # Fan-cap the collinear material support points; n-gon ear clipping can
 # otherwise choose one zero-area triangle along the diamond's straight edge.
 top=start+1+(len(rings)-1)*12
 for fi in [top,start]:
  face=m.f.pop(fi);mat=m.m.pop(fi);center=tuple(sum(m.v[i][axis] for i in face)/len(face) for axis in range(3));ci=len(m.v);m.v.append(center)
  for a,b in zip(face,face[1:]+face[:1]):m.f.append((ci,a,b));m.m.append(mat)
 m.ring((0,0,.23),.18,.115,.055,'bronze',12)
 for x in [-.21,.21]:
  for y in [-.29,.29]:m.cylinder((x,y,.165),.058,.18,'bronze',8)
 m.slab((0,0,.11),(.49,.71,.12),'bronze',.025)
 for x in [-.315,.315]:m.slab((x,0,.14),(.13,.28,.12),'bronze',.022)
 return m

def server(state):
 m=Mesh(PREFIX+'mech_server_'+state);pedestal(m,.92,.91,.13)
 m.slab((0,.04,1.18),(.86,.72,2.00),'steel',.055)
 for x in [-.395,.395]:m.slab((x,-.036,1.25),(.09,.82,2.16),'armor',.025)
 m.slab((0,.03,2.28),(.86,.80,.18),'armor',.035)
 m.slab((0,-.33,2.07),(.67,.08,.23),'armor_shade',.02)
 color={'normal':'neutral_indicator','true':'indicator_green','false':'indicator_red'}[state]
 for i in range(7):
  z=.47+i*.207;m.box((0,-.345,z),(.64,.07,.16),'dark')
  m.box((-.06,-.385,z+.041),(.43,.014,.020),'steel')
  m.box((.196,-.389,z+.025),(.12,.019,.022),color)
  m.box((.220,-.389,z-.019),(.067,.019,.017),color)
 for x in [-.20,0,.20]:m.box((x,.413,1.24),(.065,.025,1.36),'dark')
 return m

def main():
 global MATS
 bpy.ops.wm.read_factory_settings(use_empty=True);MATS=make_materials(PALETTE)
 funcs={'band_node':band,'comm_station':comm,'central_recharger':recharger,'charge_enhancer':lambda:enhancer(False),'plasma_enhancer':lambda:enhancer(True),'shortwave_receiver':receiver,'large_capsule':lambda:capsule(False),'large_capsule_empty':lambda:capsule(True),'aircraft_facility':aircraft,'mech_container':container,'archo_booby_mine':mine,**{'psychic_'+s:lambda s=s:psychic(s) for s in ['radio','suppression','berserk']},**{'mech_server_'+s:lambda s=s:server(s) for s in ['normal','true','false']}}
 selected=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else list(funcs)
 manifest=json.loads((HERE/'manifest_batch8.json').read_text()) if (HERE/'manifest_batch8.json').exists() else {'assets':{},'original_geometry':True,'axes':'Blender X east Y north Z up; OBJ X east Y up Z south; native loader negates OBJ Z'}
 for key in selected:
  stats=funcs[key]().export();manifest['assets'][key]=stats;print('EXPORTED',key,json.dumps(stats),flush=True)
 write_mtl(str(MODELS/'bldg_gwd5_batch8.mtl'),PALETTE,comment='GWD5 Batch 8 v2: matte vanilla pale warm grey-white. Muted sprite-faithful accents; no emissive building materials.')
 manifest['version']=2;manifest['surface_heights']=SURFACES;manifest['bindings']=BINDINGS
 manifest['palette_direction']='Matte vanilla pale warm grey-white; muted sprite-faithful accents; no emissive building materials.'
 manifest['mesh_hashes']={PREFIX+k+'.obj':hashlib.sha256((MODELS/(PREFIX+k+'.obj')).read_bytes()).hexdigest() for k in manifest['assets']}
 (HERE/'manifest_batch8.json').write_text(json.dumps(manifest,indent=2))
if __name__=='__main__':main()
