"""Original Batch 11 geometry; only local Batch 8 primitive code is reused.
No proprietary mesh is opened, imported, traced or redistributed.
Blender authoring X east, Y North, Z up; shared IsoRim export converts the axes.
"""
import sys, importlib.util
sys.dont_write_bytecode=True
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE));sys.path.insert(0,str(HERE.parent/'batch8'))
sys.path.insert(0,str(HERE.parents[2]/'.local/tools'))
from common11 import *
import bpy,bmesh
from mathutils import Vector,Matrix
from iso_export import make_materials,finalize_and_validate,export_obj_clean,write_mtl
import build_batch8 as b8

class Mesh(b8.Mesh):
 def __init__(self,key):super().__init__(PREFIX+key);self.key=key
 def dome(self,c,r,h,mat,n=16,steps=5):
  rings=[]
  # A finite top cap avoids duplicate pole vertices and tiny sliver faces.
  for j in range(steps+1):
   a=j/steps*math.radians(68 if r<.14 else 82)
   rings.append([(c[0]+r*math.cos(a)*math.cos(i*math.tau/n),c[1]+r*math.cos(a)*math.sin(i*math.tau/n),c[2]+h*math.sin(a)) for i in range(n)])
  return self.loft(rings,mat)
 def annulus(self,c,ro,ri,h,mat,n=24,ys=1):
  start=len(self.v);self.ring(c,ro,ri,h,mat,n)
  for i in range(start,len(self.v)):
   x,y,z=self.v[i];self.v[i]=(x,c[1]+(y-c[1])*ys,z)
  return self
 def wedge(self,ang,ri,ro,z,h,mat,span=math.tau/6-.05,n=4,tilt=0):
  # Closed annular hatch petal, optionally hinged upright around its outer edge.
  aa=[ang-span/2+i*span/n for i in range(n+1)]
  points=[(r*math.cos(a),r*math.sin(a)) for r,seq in [(ro,aa),(ri,list(reversed(aa)))] for a in seq]
  vv=[(x,y,zz) for zz in [z-h/2,z+h/2] for x,y in points];k=len(points)
  ff=[tuple(reversed(range(k))),tuple(range(k,2*k))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)]
  pivot=Vector((ro*math.cos(ang),ro*math.sin(ang),z))
  axis=Vector((-math.sin(ang),math.cos(ang),0))
  rot=Matrix.Translation(pivot)@Matrix.Rotation(tilt,4,axis)@Matrix.Translation(-pivot)
  self.add(vv,ff,mat,rot)
 def export(self,mats):
  mesh=bpy.data.meshes.new(self.name);mesh.from_pydata(self.v,[],self.f);mesh.update()
  ob=bpy.data.objects.new(self.name,mesh);bpy.context.collection.objects.link(ob)
  for k in PALETTE:mesh.materials.append(mats[k])
  for p,m in zip(mesh.polygons,self.m):p.material_index=list(PALETTE).index(m)
  stats=finalize_and_validate(ob,clamp_ground=False)
  assert stats['non_manifold_edges']==0,stats
  assert abs(stats['bounds_blender']['z_up'][0])<1e-5,stats
  export_obj_clean(ob,str(MODELS/(self.name+'.obj')),self.name+'.mtl')
  write_mtl(str(MODELS/(self.name+'.mtl')),PALETTE,comment='Original Batch 11 architecture. Matte sRGB Kd only.')
  bpy.data.objects.remove(ob,do_unlink=True)
  return stats

def pedestal(m,w,d,h=.16,mat='charcoal'):
 m.slab((0,0,h/2),(w,d,h),mat,.035)
def slits(m,c,n=4,width=.3,mat='cyan',front=-1):
 x,y,z=c
 for i in range(n):m.box((x+(i-(n-1)/2)*width/n,y,z),(width/n*.56,.024,.045),mat)
def band():
 m=Mesh('band_node');pedestal(m,1.96,1.94,.14)
 m.slab((0,-.02,.40),(1.86,1.70,.53),'shade',.075)
 m.slab((0,.55,.73),(1.81,.58,.55),'ivory',.06)
 m.slab((0,-.64,.66),(1.76,.42,.21),'ivory',.04)
 for x in [-.60,0,.60]:
  m.box((x,-.86,.68),(.46,.022,.13),'screen');slits(m,(x,-.88,.70),4,.35)
 m.cylinder((0,.08,.76),.44,.16,'sage',16)
 m.dome((0,.08,.80),.42,.40,'shade',16,5)
 for a in [25,90,155]:
  t=math.radians(a);m.dome((.31*math.cos(t),.08-.24*math.sin(t),1.035),.048,.025,'eye',8,2)
 for x in [-.23,.23]:
  m.beam((x,-.18,.96),(x*1.35,-.43,.76),.095,.10,'charcoal')
  m.cylinder((x*1.35,-.49,.76),.10,.16,'slate',10,rot=Matrix.Rotation(math.pi/2,4,'X'))
 for i in range(6):
  x=(i-2.5)*.29;h=[.74,1.04,1.23,1.23,1.04,.74][i]
  m.cylinder((x,.63,1.01),.062,.23,'sage',8,r2=.045)
  m.cylinder((x,.63,1.08+h/2),.025,h,'slate',8,r2=.018)
 return m
def wireless():
 m=Mesh('wireless_charge');m.cylinder((0,0,.11),.48,.22,'slate',8)
 m.cylinder((0,0,.29),.44,.24,'shade',8,r2=.40)
 m.cylinder((0,0,.54),.37,.30,'sage',12)
 for i in range(8):
  a=i*math.tau/8;x,y=.379*math.cos(a),.379*math.sin(a)
  m.box((x,y,.51),(.10,.035,.19),'cyan',Matrix.Rotation(a-math.pi/2,4,'Z'))
 m.cylinder((0,0,1.15),.22,1.13,'slate',12)
 for i in range(8):
  a=i*math.tau/8;m.cylinder((.275*math.cos(a),.275*math.sin(a),1.16),.073,1.04,'ivory',6)
 m.ring((0,0,1.14),.39,.31,.09,'steel',16)
 m.cylinder((0,0,1.72),.39,.15,'shade',12)
 m.cylinder((0,0,1.84),.43,.13,'sage',12,r2=.39)
 for i in range(6):
  a=i*math.tau/6
  m.wedge(a,.07,.40,1.94,.11,'ivory',span=.91,n=1)
  m.box((.408*math.cos(a),.408*math.sin(a),1.82),(.15,.026,.045),'cyan',Matrix.Rotation(a-math.pi/2,4,'Z'))
 m.cylinder((0,0,2.025),.085,.065,'steel',12)
 return m
def battery():
 m=Mesh('precision_battery');pedestal(m,.97,1.97,.12)
 m.slab((0,0,.37),(.94,1.91,.50),'sage',.055)
 # Recessed top charge window bounded by ivory casing. Long axis is North/South.
 m.slab((0,0,.64),(.88,1.76,.10),'ivory',.025)
 m.slab((0,0,.696),(.67,1.43,.035),'sage',.008)
 for x in [-.45,.45]:
  for j in range(5):m.box((x,(j-2)*.32,.40),(.035,.16,.26),'shade')
 for y in [-.87,.87]:
  m.slab((0,y,.55),(.90,.18,.20),'shade',.025)
  for x in [-.33,.33]:m.cylinder((x,y,.668),.036,.025,'eye',8)
 # Front terminals at +Y: visible in the SOUTH sprite (model rotated 180 degrees).
 for x in [-.23,.23]:
  m.slab((x,.943,.38),(.17,.07,.23),'steel',.018)
  m.box((x,.982,.40),(.10,.02,.08),'ivory')
 m.cylinder((0,-.952,.39),.11,.045,'charcoal',12,rot=Matrix.Rotation(math.pi/2,4,'X'))
 return m
def reactor():
 m=Mesh('pulse_reactor');pedestal(m,1.97,1.97,.12)
 m.slab((0,0,.22),(1.88,1.88,.20),'shade',.05)
 m.slab((0,0,.34),(1.71,1.71,.08),'ivory',.025)
 for x in [-.81,.81]:
  for y in [-.81,.81]:
   m.slab((x,y,.35),(.25,.25,.20),'sage',.035)
   m.cylinder((x,y,.465),.056,.045,'steel',8)
 for a in range(4):
  R=Matrix.Rotation(a*math.pi/2,4,'Z')
  for p,q in [((-.67,.68,.40),(-.45,.68,.40)),((-.45,.68,.40),(-.45,.83,.40))]:
   m.beam(R@Vector(p),R@Vector(q),.034,.034,'edge')
 m.cylinder((0,0,.40),.68,.12,'sage',20)
 m.dome((0,0,.45),.66,.48,'shade',20,6)
 for i in range(6):
  a=i*math.tau/6
  m.dome((.56*math.cos(a),.56*math.sin(a),.695),.075,.055,'ivory',10,3)
 return m
def sealer():
 m=Mesh('sealer_box');pedestal(m,2.98,2.98,.13,'steel')
 m.slab((0,0,.22),(2.78,2.78,.18),'shade',.055)
 m.slab((0,0,1.15),(1.98,1.98,1.70),'sage',.06)
 # Broad interlocking ceramic puzzle faces with deep sage channels.
 poly=[(-.91,-.91),(.04,-.91),(.04,-.48),(.42,-.48),(.42,-.13),(-.05,-.13),(-.05,.25),(-.47,.25),(-.47,.91),(-.91,.91)]
 other=[(-x,-y) for x,y in poly]
 for p in [poly,other]:
  # top profiles are extruded from local XZ to XY
  m.profile(p,.06,(0,0,2.035),'ivory',Matrix.Rotation(math.pi/2,4,'X'))
 for a in range(4):
  R=Matrix.Rotation(a*math.pi/2,4,'Z')
  for p in [poly,other]:
   pp=[(x*.94,z*.86) for x,z in p]
   start=len(m.v);m.profile(pp,.07,(0,0,0),'ivory')
   for i in range(start,len(m.v)):
    v=Vector(m.v[i]);v.y+=1.015;v.z+=1.16;m.v[i]=tuple(R@v)
 m.cylinder((0,0,2.088),.20,.055,'sage',16)
 m.cylinder((0,0,2.12),.12,.04,'shade',12)
 return m
def receiver():
 m=Mesh('shortwave_receiver');pedestal(m,.98,.98,.16,'slate')
 m.slab((0,0,.39),(.93,.91,.46),'steel',.065)
 m.slab((0,0,.66),(.82,.78,.12),'shade',.025)
 m.box((0,.47,.45),(.54,.025,.27),'recess')
 for x in [-.15,.13]:
  for z in [.39,.46,.53]:m.box((x,.49,z),(.12,.018,.032),'bronze')
 for x in [-.20,0,.20]:m.box((x,-.468,.44),(.085,.026,.26),'slate')
 m.cylinder((0,0,.85),.10,.38,'steel',10)
 # Four tangent reflector vanes, separated at every corner. Two broad gold
 # faces remain visible in every cardinal view, as in all four source sprites.
 for i in range(4):
  a=math.pi/4+i*math.pi/2;R=Matrix.Rotation(a,4,'Z')
  p=R@Vector((0,.27,1.15))
  m.beam((0,0,.88),p,.055,.055,'steel')
  m.box(p,(.31,.055,.67),'charcoal',R)
  m.box(p+R@Vector((0,.047,0)),(.265,.065,.60),'bronze',R)
 for x in [-.30,.30]:m.box((x,0,.63),(.11,.35,.07),'ivory')
 return m
def rooleeah():
 m=Mesh('rooleeah');m.cylinder((0,0,.06),.27,.12,'slate',12)
 for i in range(4):
  a=i*math.pi/2
  m.slab((.26*math.cos(a),.26*math.sin(a),.10),(.28,.16,.16),'shade',.025,rz=a)
 m.cylinder((0,0,.40),.20,.62,'shade',12)
 m.ring((0,0,.46),.21,.17,.045,'sage',12)
 m.cylinder((0,0,.83),.095,.28,'slate',10)
 m.cylinder((0,0,1.01),.21,.15,'ivory',12,r2=.15)
 # All four source sprites are byte-identical: the four cyan vanes are radial.
 for i in range(4):
  a=i*math.pi/2+math.pi/4;R=Matrix.Rotation(a,4,'Z')
  c=R@Vector((.215,0,.96))
  m.box(c,(.04,.32,.40),'charcoal',R)
  m.box(c+R@Vector((.025,0,0)),(.018,.27,.35),'cyan',R)
 m.cylinder((0,0,1.10),.08,.045,'edge',12)
 return m
def shield():
 m=Mesh('broadshield');m.cylinder((0,0,.045),.49,.09,'charcoal',24)
 m.dome((0,0,.08),.47,.34,'taupe',24,5)
 # Three great-circle armored dividing ribs, matching the pale yellow eye.
 for i in range(3):
  a=i*math.tau/3
  rings=[];tangent=Vector((-math.sin(a),math.cos(a),0))
  for t in [0,.25,.50,.75,1.0,1.30]:
   c=Vector((.472*math.cos(t)*math.cos(a),.472*math.cos(t)*math.sin(a),.085+.345*math.sin(t)))
   normal=Vector((math.cos(t)*math.cos(a),math.cos(t)*math.sin(a),math.sin(t)))
   rings.append([tuple(c+tangent*u*.018+normal*v*.020) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]])
  m.loft(rings,'slate')
 m.cylinder((0,0,.43),.12,.045,'charcoal',16)
 m.dome((0,0,.455),.095,.025,'eye',16,3)
 return m

def core(m,z=.48):
 m.cylinder((0,0,z),.55,.18,'steel',12)
 m.cylinder((0,0,z+.12),.36,.10,'red',12)
 m.cylinder((0,0,z+.19),.23,.10,'orange',10)
 for i in range(6):
  a=i*math.tau/6
  m.beam((.30*math.cos(a),.30*math.sin(a),z+.16),(.65*math.cos(a),.65*math.sin(a),z+.06),.10,.07,'slate')
def crest(m,tyrant=False):
 # Thick closed strokes on the inward-facing upper rear bulkhead.
 y=1.38;z=1.02;s=.55
 if tyrant:
  pts=[(0,.72),(-.18,.40),(-.47,.12),(-.42,-.23),(-.20,-.40),(.20,-.40),(.42,-.23),(.47,.12),(.18,.40),(0,.72)]
 else:
  pts=[(-.65,.24),(0,.64),(.65,.24),(-.65,.24),(-.43,-.31),(0,-.54),(.43,-.31),(.65,.24)]
 for p,q in zip(pts,pts[1:]):m.beam((p[0]*s,y,z+p[1]*s),(q[0]*s,y,z+q[1]*s),.032,.026,'gold')
 for x,zz in [(-.12,-.06),(.12,-.06),(0,-.22)]:m.cylinder((x*s,y-.025,z+zz*s),.042,.028,'gold',10,rot=Matrix.Rotation(math.pi/2,4,'X'))
def march(empty=False):
 m=Mesh('march_capsule_empty' if empty else 'march_capsule')
 # Six-sided body expands across a 4.96 x 4.96 world-cell envelope.
 rr=[[(r*math.cos(i*math.tau/6),r*math.sin(i*math.tau/6)/.8660254,z) for i in range(6)] for r,z in [(2.35,0),(2.48,.18),(2.48,.38),(2.03,1.32)]]
 # A closed hollow hexagonal ring. Use separate outer/inner skin, shared top bridge.
 n=6;vv=rr+[[(1.56*math.cos(i*math.tau/n),1.56*math.sin(i*math.tau/n)/.8660254,z) for i in range(n)] for z in [1.32,.30]]
 ff=[]
 for j in range(5):
  for i in range(n):a=j*n+i;b=j*n+(i+1)%n;ff.append((a,b,b+n,a+n))
 for i in range(n):j=(i+1)%n;ff.append((i,5*n+i,5*n+j,j))
 m.add([v for r in vv for v in r],ff,'slate')
 m.cylinder((0,0,.24),1.65,.12,'recess',6)
 m.annulus((0,0,1.34),1.99,1.56,.13,'taupe',6,ys=1/.8660254)
 # Five separated armor ribs and gold lock strips around the hexagon.
 for i in range(6):
  a=(i+.5)*math.tau/6
  p=(1.86*math.cos(a),1.86*math.sin(a)/.8660254,.88)
  m.beam((p[0]*1.10,p[1]*1.10,.48),(p[0]*.96,p[1]*.96,1.25),.19,.14,'taupe')
  m.beam((p[0]*1.105,p[1]*1.105,.62),(p[0]*1.02,p[1]*1.02,1.12),.07,.045,'gold')
 if empty:
  core(m)
  m.slab((0,1.48,.99),(1.45,.22,1.17),'charcoal',.06);crest(m)
  # Retracted hatch petals hinge upward within the occupied five-cell footprint.
  for i in range(6):m.wedge(i*math.tau/6,.82,1.50,1.41,.13,'charcoal',n=1,tilt=2.6)
 else:
  for i in range(6):
   a=i*math.tau/6;m.wedge(a,.13,1.54,1.38,.13,'charcoal',n=1)
   p=(1.26*math.cos(a),1.26*math.sin(a),1.46)
   m.box(p,(.08,.56,.035),'gold',Matrix.Rotation(a,4,'Z'))
  m.cylinder((0,0,1.48),.23,.12,'gold',4)
 return m
def tyrant(empty=False):
 m=Mesh('tyrant_capsule_empty' if empty else 'tyrant_capsule')
 m.cylinder((0,0,.15),2.13,.30,'charcoal',32)
 m.annulus((0,0,.58),2.12,1.67,.70,'slate',32)
 m.annulus((0,0,.98),2.16,1.69,.20,'shade',32)
 m.annulus((0,0,1.10),2.10,1.74,.08,'taupe',32)
 for i in range(4):
  a=math.pi/4+i*math.pi/2;x,y=2.40*math.cos(a),2.40*math.sin(a)
  m.slab((x,y,.29),(1.34,.80,.58),'charcoal',.10,rz=a)
  m.slab((x,y,.62),(1.20,.73,.18),'taupe',.045,rz=a)
  for d in [-.12,.12]:
   p=Vector((x,y,.721))+Matrix.Rotation(a,4,'Z')@Vector((.35,d,0))
   m.box(p,(.16,.075,.028),'gold',Matrix.Rotation(a+math.pi/4,4,'Z'))
 for i in range(12):
  a=i*math.tau/12
  # Inner wall rib pylons and recesses are visible once the lid is removed.
  m.beam((1.65*math.cos(a),1.65*math.sin(a),.35),(1.65*math.cos(a),1.65*math.sin(a),.90),.12,.11,'steel')
 if empty:
  m.cylinder((0,0,.32),1.65,.12,'recess',32)
  for r in [1.40,1.04]:m.ring((0,0,.39),r,r-.055,.035,'gold',32)
  core(m,.42)
  m.slab((0,1.49,1.06),(1.26,.18,1.28),'charcoal',.05);crest(m,True)
 else:
  for i in range(4):m.wedge(i*math.pi/2,.13,1.68,1.01,.15,'slate',span=math.pi/2-.025,n=6)
  m.cylinder((0,0,1.12),.30,.12,'charcoal',4)
  m.dome((0,0,1.19),.16,.07,'eye',16,3)
 return m
def assembler():
 m=Mesh('mech_assembler');pedestal(m,2.96,2.96,.18)
 m.slab((0,0,.29),(2.80,2.80,.22),'steel',.055)
 # Original production stage, raised rear engine bank and paired articulated cranes.
 m.cylinder((0,-.22,.46),.93,.16,'slate',16)
 m.ring((0,-.22,.56),.86,.74,.08,'shade',16)
 m.cylinder((0,-.22,.54),.50,.10,'charcoal',12)
 for x in [-1.12,1.12]:
  m.slab((x,.05,.71),(.43,2.37,.74),'shade',.07)
  m.slab((x,.64,1.35),(.42,.55,.71),'slate',.06)
  m.cylinder((x,.39,1.54),.22,.48,'steel',12,rot=Matrix.Rotation(math.pi/2,4,'Y'))
  m.beam((x,.38,1.58),(x*.66,-.32,1.91),.23,.27,'ivory')
  m.beam((x*.66,-.32,1.91),(x*.37,-.56,1.56),.16,.18,'steel')
  m.box((x*.37,-.56,1.40),(.21,.19,.22),'charcoal')
  m.box((x*.98,-.35,1.095),(.13,1.02,.035),'cyan')
 m.slab((0,1.09,1.05),(2.38,.58,1.30),'slate',.09)
 m.slab((0,1.09,1.76),(2.37,.59,.16),'shade',.04)
 for i in range(5):m.box(((i-2)*.35,.784,1.16),(.19,.025,.69),'charcoal')
 m.slab((0,-1.19,.68),(1.05,.40,.35),'shade',.05)
 m.box((0,-1.397,.73),(.72,.024,.18),'screen');slits(m,(0,-1.416,.76),6,.59)
 return m
def small(empty=False):
 m=Mesh('small_capsule_open' if empty else 'small_capsule_closed');pedestal(m,1.98,2.98,.16)
 m.slab((0,0,.29),(1.85,2.82,.20),'steel',.055)
 m.slab((0,0,.43),(1.30,2.42,.10),'recess',.02)
 for x in [-.79,.79]:
  m.slab((x,0,.54),(.26,2.68,.46),'shade',.045)
  for y in [-.98,0,.98]:m.cylinder((x,y,.62),.12,.30,'slate',10)
 # Identical original curved door leaves in both states, hinged along long side.
 for side in [-1,1]:
  p=Vector((side*.76,0,.59));R=Matrix.Translation(p)@Matrix.Rotation(side*(.55 if empty else 0),4,'Y')
  pts=[(side*(.78*math.sin(a)-.75),.93*math.cos(a)) for a in [0,.32,.64,.96,1.28,math.pi/2]]
  pts+= [(side*(.65*math.sin(a)-.75),.79*math.cos(a)) for a in [math.pi/2,1.28,.96,.64,.32,0]]
  for y,depth,mat in [(0,2.44,'slate'),(-1.20,.10,'shade'),(1.20,.10,'shade')]:
   # The end collars follow a larger concentric section, avoiding coplanar
   # skin/collar faces and their intermittent outline flecks in the native hull.
   pp=pts if mat=='slate' else [((x+side*.75)*1.045-side*.75,z*1.045) for x,z in pts]
   m.profile(pp,depth,(0,0,0),mat,R@Matrix.Translation(Vector((0,y,0))))
 for y in [-1.34,1.34]:m.slab((0,y,.61),(1.48,.18,.39),'shade',.04)
 if empty:
  for y in [-.8,-.4,0,.4,.8]:m.box((0,y,.51),(1.23,.08,.045),'steel')
 else:
  # Sealed end bulkheads close the arch below each end collar; the opened
  # state removes them with the hatch, leaving the deployment corridor clear.
  cap=[(.745*math.sin(t),.59+.84*math.cos(t)) for t in [-math.pi/2+i*math.pi/12 for i in range(13)]]
  for y in [-1.20,1.20]:m.profile(cap,.08,(0,y,0),'slate')
  m.slab((0,0,1.55),(.24,2.42,.12),'shade',.025)
  m.box((0,-.57,1.62),(.14,.42,.035),'cyan')
 m.cylinder((0,-1.445,.70),.14,.04,'sage',12,rot=Matrix.Rotation(math.pi/2,4,'X'))
 return m

def main():
 import argparse
 ap=argparse.ArgumentParser();ap.add_argument('--only',default='')
 args=ap.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
 bpy.ops.wm.read_factory_settings(use_empty=True);mats=make_materials(PALETTE)
 recipes=[band,wireless,battery,reactor,sealer,receiver,rooleeah,shield,lambda:march(False),lambda:march(True),lambda:tyrant(False),lambda:tyrant(True),assembler,lambda:small(False),lambda:small(True)]
 stats=json.loads((HERE/'manifest_batch11.json').read_text())['assets'] if args.only else {}
 for recipe in recipes:
  m=recipe()
  if args.only and m.key not in args.only.split(','):continue
  stats[m.key]=m.export(mats);print('BATCH11_BUILD',m.key,stats[m.key],flush=True)
 (HERE/'manifest_batch11.json').write_text(json.dumps({'assets':stats,'authoring':'X east Y North Z up; canonical North +Y'},indent=2))
if __name__=='__main__':main()
