"""Sprite-traced bespoke weapon slabs. The same mesh supplies the waist mount and drop."""
from kit import *

def gun(key,mats,kind,name):
 s=Skin(key)
 # Author +Y muzzle, Z up, broad side on +/-X; one-sided details use shared face inlays.
 if kind=='nailgun':
  poly=[(-.33,-.10),(-.19,-.29),(-.07,-.29),(.02,-.15),(.18,-.15),(.12,-.08),(.07,-.05),(.07,.05),(.12,.08),(.18,.15),(.02,.15),(-.07,.29),(-.19,.29),(-.33,.10)]
  marks=[(stroke([(-.24,-.12),(-.13,-.22),(-.06,-.22),(.02,-.09)],.019),'shade'),(stroke([(-.24,.12),(-.13,.22),(-.06,.22),(.02,.09)],.019),'shade'),(rect(-.27,.11,-.026,.026),'bronze_dark')]
  for sign in (-1,1):
   for j in range(3):marks.append(([(-.15+j*.06,sign*.035),(-.12+j*.06,sign*.035),(-.15+j*.06,sign*.065),(-.18+j*.06,sign*.065)],'bronze_dark'))
  s.slab(poly,-.055,.055,'taupe',.014,marks)
  s.slab([(.07,-.066),(.30,-.066),(.34,-.05),(.34,.05),(.30,.066),(.07,.066)],-.047,.047,'steel',.01,[(rect(.12,.29,-.036,.036),'core')])
  s.box((0,.375,0),(.12,.09,.16),'dark',.008)
 elif kind=='deathrays':
  poly=[(-.34,-.13),(-.28,-.18),(.06,-.18),(.08,-.09),(.34,-.09),(.37,-.04),(.37,.07),(.32,.12),(.03,.12),(-.04,.17),(-.34,.17)]
  marks=[([(-.31,.065),(-.05,.065),(-.09,.14),(-.32,.14)],'red'),(rect(.11,.29,-.025,.002),'red'),(rect(.11,.29,.04,.065),'red')]
  s.slab(poly,-.07,.07,'rim',.015,marks,side_mat='dark')
  # Two aft thermal coils, restrained crimson from PhoenixImpact.
  for y in [-.25,-.10]:
   s.sweep([(0,y,.115,.035,.026),(0,y-.015,.20,.055,.042),(0,y+.02,.24,.035,.025)],'red',n=8,ref=(1,0,0))
  s.slab(rect(.09,.32,-.09,.12),-.076,.076,'dark',.008,[(rect(.12,.29,-.04,-.013),'red'),(rect(.12,.29,.04,.066),'red')])
 elif kind=='big_sniper':
  poly=[(-.50,-.065),(-.46,-.11),(-.31,-.11),(-.17,-.06),(-.07,-.06),(.02,-.13),(.16,-.10),(.19,-.055),(.63,-.055),(.63,-.005),(.19,-.005),(.07,.075),(-.02,.075),(-.07,.11),(-.22,.11),(-.29,.075),(-.48,.075)]
  marks=[([(-.44,-.055),(-.30,-.055),(-.15,-.007),(-.07,-.007),(-.08,.034),(-.18,.034),(-.32,-.016),(-.44,-.016)],'core'),(circle(-.13,.025,.038,n=10),'core')]
  s.slab(poly,-.035,.035,'taupe',.009,marks)
  s.box((0,-.10,.155),(.065,.22,.042),'dark',.006)
  s.box((0,-.10,.18),(.068,.19,.019),'core',0)
  for j in range(3):
   y=.04+j*.05;s.slab([(y,-.10),(y+.025,-.09),(y+.065,-.03),(y+.04,-.03)],-.037,.037,'core',0)
  s.slab([(.32,-.065),(.51,-.065),(.54,-.11),(.34,-.10)],-.031,.031,'steel',.004,[(rect(.36,.50,-.094,-.079),'core')])
 elif kind=='ice_age':
  poly=[(-.38,-.04),(-.30,-.11),(-.09,-.15),(.36,-.15),(.38,-.10),(.38,.10),(.34,.14),(-.06,.14),(-.26,.21),(-.40,.20),(-.40,.12),(-.29,.04)]
  marks=[([(-.19,-.08),(.34,-.08),(.34,.08),(-.10,.08)],'red')]
  for j in range(6):
   y=-.12+j*.08;marks.append(([(y,-.07),(y+.014,-.07),(y+.065,.07),(y+.051,.07)],'steel'))
  s.slab(poly,-.057,.057,'rim',.009,marks,side_mat='dark')
  for y in [-.26,-.14,-.02]:
   for sign in [-1,1]:s.slab([(y-.03,sign*.12),(y+.04,sign*.14),(y+.01,sign*.23),(y-.055,sign*.20)],-.042,.042,'core',0)
  s.optic((.059,-.30,0),.045,.045,.018,'core',n=8,axis=(1,0,0))
 return s.object(name,mats)

def standalone(kind):
 key='exp_weapon_'+kind;mats=setup(key);o=gun(key,mats,kind,key)
 # Proper right-handed rotation: muzzle +Y -> +X, broad side -Y (OBJ +Z).
 transform(o,matrix=Matrix(((0,1,0),(-1,0,0),(0,0,1))))
 v=[p.co for p in o.data.vertices];c=Vector(tuple((min(p[i] for p in v)+max(p[i] for p in v))/2 for i in range(3)))
 for p in o.data.vertices:p.co-=c
 return save(key,[o],o,[],dict(nailgun='QCWFNailgun',deathrays='DeathRays',big_sniper='BigSniper',ice_age='QCWF_IceAge')[kind],1,(390 if kind=='nailgun' else 360),['Centered drop: +X muzzle; layFlat=true. Exact mounted source geometry.'],False,True)
