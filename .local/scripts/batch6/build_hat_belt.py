import sys
sys.dont_write_bytecode=True
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import *

def hat():
 s=Mesh('apparel_gd_black_hat');n=24;rx=.266;ry=.250;roll=math.radians(-11)
 rot=Matrix.Rotation(roll,3,'Y');origin=Vector((0,0,1.177))
 def point(x,y,z):return rot@Vector((x,y,z))+origin
 # Brim -> ribbon -> gently pinched crown. Variable brim height, never a flat disk.
 rr=[]
 stations=[(.004,.349,.300),(.025,.353,.305),(.018,rx,ry),(.029,rx*.99,ry*.99),(.068,rx*.96,ry*.96),(.160,rx*.87,ry*.87),(.227,rx*.72,ry*.73),(.241,rx*.41,ry*.46)]
 for k,(z,wx,wy) in enumerate(stations):
  pts=[]
  for i in range(n):
   a=i*math.tau/n;sn,cs=math.sin(a),math.cos(a);pinch=1-.045*max(0,cs)**3 if k>=5 else 1
   zz=z
   if k<2:zz+=.020*abs(sn)**3-.016*max(0,cs)
   if k>=6:zz+=.009*sn*sn-.011*max(0,cs)
   pts.append(point(wx*sn*pinch,wy*cs,zz))
  rr.append(s.ring(pts))
 for k,(a,b) in enumerate(zip(rr,rr[1:])):s.bridge(a,b,'gd_silver' if k==3 else 'gd_charcoal')
 s.cap(rr[-1],'gd_cloth')
 # A real open head cavity. Inner dome comfortably clears the measured scalp after roll.
 ir=[]
 for z,wx,wy in [(-.009,.253,.237),(.104,.242,.226),(.207,.177,.174)]:
  ir.append(s.ring(point(wx*math.sin(i*math.tau/n),wy*math.cos(i*math.tau/n),z) for i in range(n)))
 s.bridge(rr[0],ir[0],'gd_shadow')
 for a,b in zip(ir,ir[1:]):s.bridge(a,b,'gd_shadow')
 s.cap(ir[-1],'gd_shadow',True)
 # Raised round side medallion, near front-right temple so it reads in south and east.
 a=math.radians(-52);normal=Vector((math.sin(a),math.cos(a),0));u=Vector((math.cos(a),-math.sin(a),0));up=Vector((0,0,1));center=Vector((rx*.98*math.sin(a),ry*.98*math.cos(a),.049))
 rings=[]
 for dep,r in [(.001,.027),(.009,.027),(.015,.020),(.018,.012)]:
  rings.append(s.ring(point(*(center+normal*dep+r*(u*math.cos(i*math.tau/12)+up*math.sin(i*math.tau/12)))) for i in range(12)))
 s.cap(rings[0],'gd_groove',True)
 for k,(a,b) in enumerate(zip(rings,rings[1:])):s.bridge(a,b,'gd_metal' if k!=1 else 'gd_silver')
 centeridx=s.vert(sum((Vector(s.v[i]) for i in rings[-1]),Vector())/len(rings[-1]))
 for i,j in zip(rings[-1],rings[-1][1:]+rings[-1][:1]):s.face((centeridx,i,j),'gd_metal')
 return save(s,{'roll_degrees':-11,'reference_brim_elevation':1.12,'head_source':str(ISO/'Models/person_head.obj'),'fixed_palette':True})

def belt():
 s=Mesh('apparel_gd_polarized_light');n=32
 # Native nominal 0.19 x 0.132 half-bounds; subtly squared ellipse clears the
 # stock chamfered torso. A strict p=2 ellipse fails even on the stock Male.
 rings=[]
 for rx,ry,z in [(.19,.132,.276),(.197,.136,.314),(.212,.151,.314),(.205,.147,.276)]:
  pts=[]
  for i in range(n):
   a=math.tau*i/n;sn,cs=math.sin(a),math.cos(a)
   pts.append((rx*math.copysign(abs(sn)**.5,sn),ry*math.copysign(abs(cs)**.5,cs),z))
  rings.append(s.ring(pts))
 for a,b in zip(rings,rings[1:]+rings[:1]):s.bridge(a,b,'gd_strap')
 # Three chamfered octagonal emitters, each radial to the forward waist arc.
 for angle in [-43,0,43]:
  a=math.radians(angle);normal=Vector((math.sin(a),math.cos(a),0));u=Vector((math.cos(a),-math.sin(a),0));center=Vector((.196*math.sin(a),.160*math.cos(a),.295));rr=[]
  poly=[(-.025,-.052),(.025,-.052),(.037,-.034),(.037,.034),(.025,.052),(-.025,.052),(-.037,.034),(-.037,-.034)]
  # Main bevel transitions, and a recessed midbody line around each emitter.
  for dep,scale in [(-.006,.85),(.012,1),(.032,1),(.043,.72)]:
   rr.append(s.ring(center+normal*dep+u*(x*scale)+Vector((0,0,z*scale)) for x,z in poly))
  s.cap(rr[0],'gd_groove',True)
  for k,(r,q) in enumerate(zip(rr,rr[1:])):s.bridge(r,q,'gd_silver' if k==0 else 'gd_metal' if k==2 else 'gd_groove')
  s.cap(rr[-1],'gd_metal')
 # Three uninterrupted pale-gold conduits over and between the emitters.
 for z in [.281,.295,.309]:
  pts=[]
  for angle in [-55,-43,0,43,55]:
   a=math.radians(angle);pts.append((.221*math.sin(a),.208*math.cos(a),z))
  s.ribbon(pts,.0065,.0065,'glow_gd_gold',axis=(0,1,0))
 return save(s,{'native_inner_half_width':.19,'native_inner_half_depth':.132,'strap_height':[.276,.314],'strap_superellipse_exponent':4,'profile_note':'Subtly squared native ring, not a strict ellipse: width/depth-only WornGear fit cannot clear the official octagonal upper with a strict ellipse.','front_axis_obj':'-Z','mount':'belt'})

if __name__=='__main__':
 bpy.ops.wm.read_factory_settings(use_empty=True);hat();belt()
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'hat_belt.blend'))
