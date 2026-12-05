"""Batch 6 v2: continuously tailored Victorian cloak; frozen hat/belt never rebuilt.
Fixed support planes are offset from each official body's exact horizontal section.
Their intersections loft into a rounded, conservative clothing envelope.
"""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import *
PALETTE['glow_gd_scroll']=rgb('ECEFF5')

N=16

def mix(a,b,t):return a*(1-t)+b*t

def bezier(p0,p1,p2,p3,n):
 return [(1-t)**3*Vector(p0)+3*(1-t)**2*t*Vector(p1)+3*(1-t)*t*t*Vector(p2)+t**3*Vector(p3) for t in [i/n for i in range(n+1)]]

class Tailor:
 def __init__(self,build):
  self.build=build
  self.u=read_obj(ISO/'Models'/f'person_{build}_upper.obj')
  self.l=read_obj(ISO/'Models'/f'person_{build}_lower.obj')
  self.d=read_obj(ISO/'Models'/f'person_{build}_duster.obj')
  self.ub=bbox(self.u[0]);self.db=bbox(self.d[0])
  self.df=min(components(*self.d[:2]),key=lambda c:min(p.z for p in c[0]))[1]
  self.cache={};self.normals=[Vector((math.sin(i*math.tau/N),math.cos(i*math.tau/N))) for i in range(N)]
  self.waist_ease=dict(male=.012,female=.010,thin=.009,fat=.022,hulk=.040)[build]
  self.heights=sorted(set([.052,.085,.26,.28,.35,.50,.62,.66,.68,.70,.74,.755]+[round(p.z,5) for p in self.u[0] if p.z>.2801]))
  self.hem=[p for seg in section(self.d[0],self.df,.052) for p in seg]
 def polygon(self,z):
  key=round(z,6)
  if key in self.cache:return self.cache[key]
  us=section(*self.u[:2],max(.27001,min(.73999,z)))
  points=[p for seg in us for p in seg]
  if z<.28:
   points += [p for seg in section(*self.l[:2],max(.001,min(.27999,z))) for p in seg]
  ease=self.waist_ease*max(0,min(1,(.60-z)/.25))
  h=[]
  for normal in self.normals:
   body=max(p.x*normal.x+p.y*normal.y for p in points)
   gap=.042 if self.build=='hulk' and z>.55 else .029
   value=body+gap+ease*((.55+.45*abs(normal.x)) if self.build in ['fat','hulk'] else 1)
   if z<.26:
    q=max(0,min(1,(.26-z)/(.26-.052)));q=q*q*(3-2*q)
    hem=max(p.x*normal.x+p.y*normal.y for p in self.hem)+.014
    value=max(body+.029,mix(value,hem,q))
   h.append(value)
  poly=[]
  for i,n in enumerate(self.normals):
   j=(i+1)%N;m=self.normals[j];det=n.x*m.y-n.y*m.x
   poly.append(Vector(((h[i]*m.y-n.y*h[j])/det,(n.x*h[j]-h[i]*m.x)/det,z)))
  self.cache[key]=poly;return poly
 def p(self,z,a,extra=0):
  poly=self.polygon(z);segments=list(zip(poly,poly[1:]+poly[:1]));r=radial(segments,a)+extra
  return Vector((r*math.sin(a),r*math.cos(a),z))
 def front(self,x,z):
  poly=self.polygon(z);hits=[]
  for p,q in zip(poly,poly[1:]+poly[:1]):
   if min(p.x,q.x)-1e-7<=x<=max(p.x,q.x)+1e-7 and abs(q.x-p.x)>1e-8:
    hits.append(p.y+(q.y-p.y)*(x-p.x)/(q.x-p.x))
  return max(hits) if hits else .0
 def row(self,z):
  pp=[p.copy() for p in self.polygon(z)]
  # Front flaps part smoothly below the belt; the remaining edges stay on
  # the same conservative support planes as the body envelope.
  q=max(0,min(1,(.26-z)/(.26-.052)))
  pp[0]=pp[0].lerp(pp[1],.78*q);pp[-1]=pp[-1].lerp(pp[-2],.78*q)
  return pp

def relief(s,pts,project,width=.013,depth=.0058):
 """Conforming bevel ribbon. Three-point section: two embedded feet and a ridge.
 Every corner (not just curve centres) is projected onto the real cloth mesh.
 Six triangles per curve span preserve the extra budget for smooth curves.
 """
 pts=[Vector((p[0],p[1])) for p in pts];rings=[]
 for i,p in enumerate(pts):
  tangent=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized();side=Vector((-tangent.y,tangent.x))*width/2
  rings.append(s.ring([project(*(p-side),.0006),project(*(p+side),.0006),project(*p,depth)]))
 s.cap(rings[0],'gd_silver',True)
 for a,b in zip(rings,rings[1:]):
  s.face((a[0],b[0],b[1],a[1]),'gd_silver')
  s.face((a[1],b[1],b[2],a[2]),'glow_gd_scroll')
  s.face((a[2],b[2],b[0],a[0]),'glow_gd_scroll')
 s.cap(rings[-1],'gd_silver')

def trim(s,pts,width=.010,axis=(0,1,0)):
 # Same bevel cross-section for clean light piping with fewer hidden faces.
 pts=[Vector(p) for p in pts];normal=Vector(axis).normalized();rings=[]
 for i,p in enumerate(pts):
  tangent=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized();side=tangent.cross(normal).normalized()*width/2
  rings.append(s.ring([p-side,p+side,p+normal*.006]))
 s.cap(rings[0],'gd_silver',True)
 for a,b in zip(rings,rings[1:]):s.bridge(a,b,'gd_silver')
 s.cap(rings[-1],'gd_silver')

def build(build):
 t=Tailor(build);s=Mesh('apparel_gd_black_windbreaker_'+build)
 # One continuous drape replaces all protruding sleeve blocks.
 main=[t.row(z) for z in t.heights]
 first=len(s.f);s.patch(main,.008,mat='gd_charcoal',inner='gd_lining')
 # Dark horizontal hem facing is part of the shell, without a floating trim ring.
 for i in range((N-1)*2):
  if s.m[first+i]=='gd_charcoal':s.m[first+i]='gd_shadow'
 # Long dark inner vest, fitted to this body's real stations.
 vest=[]
 vz=sorted(set([.075,.28,.748]+[round(p.z,5) for p in t.u[0] if p.z>.2801]))
 for z in vz:
  vest.append([t.p(z,math.radians(a),-.003) for a in [-28,0,28]])
 s.patch(vest,.007,mat='gd_shadow',inner='gd_charcoal')
 for z in [.39,.49]:
  for sign in [-1,1]:trim(s,[(sign*-.024,t.front(.024,z-.025)-.001,z-.025),(sign*.024,t.front(.024,z+.025)-.001,z+.025)],.008)
 # The upper continuous cloak is the shoulder mantle; no rigid shelf or sleeve block.
 # Fine pointed front folds lie along the chest; their skins are only 7 mm apart.
 shoulder=t.ub[0][1]+.029;neck=t.ub[0][1]*.49
 flap_edges=[]
 for sign in [-1,1]:
  grid=[]
  for z,innerx,outerx in [(.546,.035,.061),(.615,.052,shoulder*.78),(.700,neck*.53,shoulder*.80),(.758,neck*.65,neck*1.10)]:
   outerx=min(outerx,.85*max(p.x for p in t.polygon(z)))
   row=[]
   for q in [0,.5,1]:
    x=sign*mix(innerx,outerx,q);row.append((x,t.front(x,z)+.014+.002*math.sin(math.pi*q),z))
   grid.append(row)
  s.patch(grid,.007,mat='gd_fold',inner='gd_charcoal',direction=lambda p:(0,-1,0))
  # The outside piping continues down into the diagonal pointed edge.
  flap_edges.append([Vector(row[-1])+Vector((0,.002,0)) for row in grid])
 # Raised rolled collar: continuous curved front-side tips and a low rear neck.
 collar=[];collar_n=12
 for k in range(2):
  row=[]
  for i in range(collar_n+1):
   a=math.radians(65+230*i/collar_n)
   if k==0:
    z=.728;p=t.p(z,a,.009)
   else:
    rx=max(.216,neck*1.82);ry=.119;z=.753+.035*max(0,min(1,math.cos(a)+.5));p=Vector((rx*math.sin(a),ry*math.cos(a),z))
   row.append(p)
  collar.append(row)
 s.patch(collar,.008,mat='gd_fold',inner='gd_charcoal')
 trim(s,[p+Vector((0,0,.002)) for p in collar[-1]],.010,axis=(0,0,1))
 for pp in flap_edges:trim(s,pp,.009)
 # Silver front edges trace the actual shell down into the parted skirt.
 for index in [0,-1]:
  trim(s,[Vector(row[index])+Vector((0,.002,0)) for z,row in zip(t.heights,main) if z not in [.085,.28]],.009)
 # Retain turned charcoal lining and sculpted brocade on the lower flaps.
 for sign in [-1,1]:
  grid=[]
  for z,a0,a1 in [(.074,31,62),(.247,12,32)]:
   grid.append([Vector((sign*p.x,t.front(sign*p.x,z)+.005,z)) for p in [t.p(z,math.radians(a0)),t.p(z,math.radians(a1))]])
  s.patch(grid,.007,mat='gd_lining',inner='gd_shadow',direction=lambda p:(0,-1,0))
  pts=[]
  for x,z in [(.17,.18),(.195,.153),(.176,.119),(.159,.144)]:pts.append((sign*x,t.front(sign*x,z)+.009,z))
  trim(s,pts,.008)
  # The lining stitches retain their dark charcoal contrast.
  for j in range(len(s.m)-20,len(s.m)):
   if s.m[j]=='gd_silver':s.m[j]='gd_brocade'
 # Build the real cloth BVH once for all front/back relief projection.
 temp=s.object();temp.data.calc_loop_triangles();bv=tree([v.co.copy() for v in temp.data.vertices],[tuple(f.vertices) for f in temp.data.loop_triangles]);bpy.data.objects.remove(temp,do_unlink=True)
 def project(front):
  def fn(x,z,lift):
   start=Vector((x,1 if front else -1,z));direction=Vector((0,-1 if front else 1,0));hit,_,_,_=bv.ray_cast(start,direction)
   assert hit is not None,(build,'projection',front,x,z)
   return (x,hit.y+(lift if front else -lift),z)
  return fn
 front=project(True);back=project(False)
 # Diagonal scroll-feather sweep, following each pointed capelet's outer edge.
 for sign in [-1,1]:
  outer=min(shoulder*.73,.79*max(p.x for p in t.polygon(.681)))
  path=bezier((outer,.681),(outer*.96,.626),(.072,.641),(.067,.568),10)
  relief(s,[(sign*p.x,p.y) for p in path],front,.013)
  feather=bezier((outer*.90,.648),(outer*.67,.660),(outer*.63,.628),(outer*.49,.625),3)
  relief(s,[(sign*p.x,p.y) for p in feather],front,.012)
 # Backlight is embossed into the continuous cloth skin, not separate wire.
 from emboss import emboss_back
 emboss_back(s,t,main,back)
 return save(s,{'version':2,'body':build,'upper_source':str(ISO/'Models'/f'person_{build}_upper.obj'),'duster_source':str(ISO/'Models'/f'person_{build}_duster.obj'),'support_plane_clearance':.029,'shoulder_design':'Continuous cloak, no separate sleeves or shoulder spikes','backlight_relief':.0058,'back_wing_segments':12,'back_curl_segments':18,'tailoring_heights':t.heights,'waist_ease':t.waist_ease})

if __name__=='__main__':
 bpy.ops.wm.read_factory_settings(use_empty=True)
 for name in (['male'] if '--male-only' in sys.argv else BUILDS):build(name)
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'windbreakers.blend'))
