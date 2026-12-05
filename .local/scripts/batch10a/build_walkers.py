from kit import *
from weapons import gun

def knight():
 key='exp_knight';m=setup(key)
 # Heavy ground-tangent hover drive with thick squat black waist column.
 s=Skin(key);s.orb((0,0,.25),(.31,.31,.25),'under',20,8)
 rr=[]
 for z,rx,ry in [(.12,.30,.31),(.17,.36,.35),(.27,.375,.375),(.40,.34,.35),(.51,.26,.27),(.57,.17,.17)]:
  rr.append(s.ring((rx*math.sin(2*PI*j/24),ry*math.cos(2*PI*j/24),z) for j in range(24)))
 s.face(rr[0],'shade')
 for i,(a,b) in enumerate(zip(rr,rr[1:])):s.bridge(a,b,lambda j:'faction' if i==2 and j in (0,1,22,23,10,11,12,13) else 'shell')
 s.face(rr[-1],'shell')
 # Thick squat charcoal waist column (r=0.145, clearing upper at z=0.605).
 s.tube((0,0,.46),(0,0,.585),.150,'dark',14,r_end=.142)
 for sign in [-1,1]:s.optic((sign*.34,.005,.28),.084,.084,.025,'dark',14,axis=(sign,0,0))
 body=s.object(key+'_base',m)
 # Deep, chunky torso + thick rear armored pack + broad layered pauldrons.
 s=Skin(key)
 s.tube((0,0,.605),(0,0,.73),.142,'dark',14)
 s.orb((0,-.02,.785),(.26,.28,.160),'shell',24,8)
 s.orb((0,-.14,.88),(.21,.19,.18),'shell',20,8)
 s.box((0,-.19,.88),(.30,.15,.26),'dark',.03)
 s.box((0,.04,.84),(.36,.24,.15),'dark',.03)
 for sign in [-1,1]:
  s.sweep([(.19,-.03,.79,.065,.06),(.30,-.03,.89,.115,.115),(.37,-.035,1.01,.125,.14),(.39,-.045,1.085,.085,.095),(.38,-.05,1.13,0,0)],'shell',n=12,ref=(0,1,0),sign=sign)
  s.sweep([(.20,.02,.76,.055,.045),(.32,.03,.81,.11,.085),(.40,.01,.89,.105,.085),(.44,-.02,.96,0,0)],'shade',n=10,ref=(0,1,0),sign=sign)
  # Thick vented side cheek/shoulder armor shields wrapping front-to-back.
  poly=[(.29,.88),(.43,.86),(.45,1.06),(.37,1.12),(.30,1.03)]
  if sign<0:poly=[(-x,z) for x,z in reversed(poly)]
  s.slab(poly,-.09,.175,'shell',.015,[(rect(sign*.37-.028,sign*.37+.028,.945,.99),'rim'),(rect(sign*.37-.028,sign*.37+.028,1.01,1.045),'rim')],axis='y')
 s.tube((.16,0,.71),(.315,0,.71),.036,'dark',10)
 upper=s.object(key+'_torso',m)
 # Stout dark armored neck plug + lowered helm seated directly into chest collar.
 s=Skin(key)
 s.tube((0,-.01,.80),(0,.01,1.08),.148,'dark',14,r_end=.142)
 s.orb((0,.005,1.125),(.245,.25,.275),lambda i,j:'dark' if i>=3 else 'shell',28,10)
 for sign in [-1,1]:
  s.sweep([(.23,-.01,1.01,.072,.07),(.278,-.02,1.19,.075,.07),(.278,-.03,1.34,.045,.048),(.298,-.045,1.49,.024,.026),(.318,-.06,1.61,.015,.016)],'shell',n=10,ref=(1,0,0),sign=sign)
 s.sweep([(-.235,.155,1.015,.026,.038),(-.145,.24,.965,.036,.032),(0,.275,.935,.042,.038),(.145,.24,.965,.036,.032),(.235,.155,1.015,.026,.038)],'shell',n=10,ref=(0,1,0))
 s.optic((0,.245,1.09),.10,.10,.065,'cyan',n=20)
 for x in [-.15,-.06,.06,.15]:
  z=1.125+.275*math.sqrt(1-(x/.245)**2)
  s.sweep([(x,.17,1.25,.012,.012),(x,.08,z-.01,.013,.012),(x,-.08,z-.01,.013,.012),(x,-.19,1.26,.012,.012)],'rim',n=6,ref=(1,0,0))
 head=s.object(key+'_head',m)
 g=gun(key,m,'nailgun',key+'_weapon');transform(g,.80,(.40,.19,.70))
 return save(key,[body,upper,head,g],body,[joint(upper,'upper',(0,0,.62)),joint(head,'fixed',parent=upper),joint(g,'weapon',(.40,.19,.70),upper,weapon='QCWFNailgun')],'Mech_KnightLegionary',1.8,3700,['Thick squat waist, deepened front-to-back armored torso and seated helm; zero spindly waist or neck gap.'])

def phoenix():
 key='exp_phoenix';m=setup(key)
 # Wheel + sculpted wheel-well (custom thick dark waist instead of thin vanilla stalk).
 lib=load_library('tesseron');vm=make_materials(lib.PALETTE)
 wheel=lib.build_wheel(vm)
 wheel.name=key+'_wheel';transform(wheel,1.16)
 for slot in wheel.material_slots:slot.material=m[key+'_under']
 s=Skin(key)
 aa=[math.tau*i/18 for i in range(18)];rr=[]
 for inner,frac in ((False,.16),(False,.40),(False,.68),(False,.87),(False,1),('rim',1),(True,1),(True,.65),(True,.30)):
  pts=[]
  for a in aa:
   co,si=math.cos(a),math.sin(a)
   mouth=math.radians(94+51*co);th=mouth*frac
   rx,ry=(.288,.300) if inner else (.325,.366)
   rz=(.317 if co>=0 else .285) if inner else (.402 if co>=0 else .315)
   if inner=='rim':rx,ry,rz=.320,.359,(.386 if co>=0 else .308);th+=math.radians(2)
   pts.append((rx*math.sin(th)*si,.035-ry*math.cos(th),.255+rz*math.sin(th)*co))
  rr.append(s.ring(pts))
 s.cap(rr[0],(0,-.33,.255),'shell')
 for i,(a,b) in enumerate(zip(rr,rr[1:])):s.bridge(a,b,'under' if i>=5 else 'shell')
 s.cap(rr[-1],(0,-.265,.255),'under')
 # Stout squat dark waist pillar connecting wheel hood to torso.
 s.tube((0,-.01,.54),(0,-.01,.640),.135,'dark',14,r_end=.128)
 base=s.object(key+'_base',m)
 # Substantial deepened torso + flared shoulder mantles + rear spine housing.
 s=Skin(key)
 s.tube((0,-.01,.660),(0,-.01,.78),.132,'dark',14)
 s.orb((0,-.01,.845),(.235,.26,.165),'shell',24,8)
 s.orb((0,-.11,.89),(.19,.18,.18),'dark',18,7)
 s.box((0,.04,.84),(.26,.22,.14),'dark',.028)
 for sign in [-1,1]:
  s.sweep([(.18,-.02,.81,.06,.07),(.27,-.015,.90,.115,.12),(.34,-.035,1.01,.125,.125),(.34,-.055,1.10,.08,.085),(.30,-.07,1.14,.035,.045)],'shell',n=12,ref=(0,1,0),sign=sign)
  s.sweep([(.26,.025,1.08,.065,.065),(.33,.025,.99,.09,.07),(.40,.025,.935,.065,.04),(.46,.025,.925,.018,.018)],lambda i,j:'faction' if i>=1 and j in (0,1,2,9,10,11) else 'shell',n=10,ref=(0,1,0),sign=sign)
  # Twin rear vertical thermal spires anchored cleanly to deepened backpack block.
  s.tube((sign*.21,-.24,.84),(sign*.21,-.24,1.62),.024,'dark',8,r_end=.018)
  s.orb((sign*.21,-.24,.94),(.075,.08,.185),'shell',12,7)
 s.tube((.16,.01,.77),(.345,.01,.77),.030,'dark',8)
 upper=s.object(key+'_torso',m)
 # Stout forward-canted dark neck + lowered, crisp-proportioned phoenix helmet (zero detached gap!).
 s=Skin(key)
 s.tube((0,-.02,.84),(0,.04,1.15),.125,'dark',14,r_end=.118)
 profiles=[(-.24,.022,.05,1.33),(-.18,.088,.18,1.35),(-.07,.162,.275,1.33),(.05,.166,.245,1.26),(.19,.122,.165,1.17),(.32,.066,.080,1.08),(.44,.014,.014,1.025)]
 rr=[]
 for y,rx,rz,z in profiles:rr.append(s.ring((rx*math.sin(2*PI*j/20),y,z+rz*math.cos(2*PI*j/20)) for j in range(20)))
 s.face(rr[0],'dark')
 for i,(a,b) in enumerate(zip(rr,rr[1:])):s.bridge(a,b,lambda j:'dark' if 6<=j<=13 else 'faction' if j in (2,3,16,17) else 'shell')
 s.face(rr[-1],'dark')
 for sign in [-1,1]:
  s.optic((sign*.102,.232,1.115),.058,.015,.018,'red',n=12,axis=(sign*.8,.6,0))
  s.optic((sign*.164,-.065,1.24),.055,.055,.015,'dark',n=12,axis=(sign,0,0))
 head=s.object(key+'_head',m)
 g=gun(key,m,'deathrays',key+'_weapon');transform(g,.78,(.43,.15,.77))
 return save(key,[base,wheel,upper,head,g],base,[joint(wheel,'wheel',(0,.035,.2552),radius=.2552),joint(upper,'upper',(0,0,.69)),joint(head,'fixed',parent=upper),joint(g,'weapon',(.43,.15,.77),upper,weapon='DeathRays')],'Mech_PhoenixTesseron',2,3900,['Thick squat waist column, deepened chest/shoulders, forward-canted dark neck bridging directly into lowered phoenix head.'])

def grenadier():
 key='exp_grenadier';m=setup(key);a=anchor(key,m,(0,0,.42))
 s=Skin(key);s.orb((0,-.02,.44),(.46,.50,.32),'shell',28,10);s.orb((0,-.02,.32),(.40,.43,.21),'under',16,6)
 rr=[]
 for z,rx,ry in [(.23,.36,.39),(.26,.38,.41),(.29,.40,.43)]:rr.append(s.ring((rx*math.sin(2*PI*j/24),-.02+ry*math.cos(2*PI*j/24),z) for j in range(24)))
 s.face(rr[0],'shade');s.bridge(rr[0],rr[1],'faction');s.bridge(rr[1],rr[2],'faction');s.face(rr[-1],'shell')
 body=s.object(key+'_carapace',m)
 s=Skin(key);s.orb((0,.46,.44),(.195,.075,.225),'dark',16,8)
 s.optic((0,.53,.455),.075,.11,.045,'visor',18)
 for sign in [-1,1]:
  for z in [.38,.54]:s.optic((sign*.122,.514,z),.031,.04,.018,'visor',10)
 head=s.object(key+'_face',m)
 legs=[]
 for sign in [-1,1]:
  for y,dy_tip,tag in [(.27,.11,'f'),(-.29,-.11,'r')]:
   s=Skin(key)
   # Chunky crescent blade-legs hugging the carapace flanks directly (no spindly high knee arch!).
   pts=[(.42,y-.03*dy_tip,.66,.075,.07),(.54,y+.25*dy_tip,.56,.115,.115),(.63,y+.55*dy_tip,.36,.125,.12),(.67,y+.82*dy_tip,.15,.082,.078),(.66,y+1.0*dy_tip,.018,.024,.024)]
   s.sweep(pts,lambda i,j:'faction' if i>=2 and j in (1,2,3,4,5) else 'shell',n=12,ref=(0,1,0),sign=sign)
   # Prominent dark hip socket disc seated on the lower-outer flank of each blade leg.
   s.optic((sign*.59,y+.35*dy_tip,.36),.092,.092,.032,'dark',14,axis=(sign,.18*dy_tip,0))
   s.box((sign*.66,y+1.0*dy_tip,.014),(.048,.062,.028),'dark',0)
   legs.append(s.object(key+'_leg_'+('l' if sign<0 else 'r')+tag,m))
 s=Skin(key);s.box((0,-.08,.835),(.25,.27,.11),'dark',.012);s.box((0,-.08,.905),(.29,.29,.10),'shell',.02)
 start=Vector((0,-.24,.96));end=Vector((0,.30,1.19));axis=(end-start).normalized();u=Vector((1,0,0));v=axis.cross(u)
 rr=[]
 for p,rx,rz in [(start,.12,.105),(start+axis*.05,.135,.12),(end-axis*.045,.135,.12),(end,.12,.105),(end-axis*.003,.076,.069),(end-axis*.12,.076,.069)]:
  rr.append(s.ring(p+u*rx*math.cos(2*PI*j/12)+v*rz*math.sin(2*PI*j/12) for j in range(12)))
 s.face(rr[0],'shade')
 for i,(aa,b) in enumerate(zip(rr,rr[1:])):s.bridge(aa,b,'dark' if i>=3 else 'shell')
 s.face(rr[-1],'visor');mortar=s.object(key+'_mortar',m)
 g=guard(key,m,(0,.255,1.17))
 parts=[joint(body,'upper'),joint(head,'fixed',parent=body),joint(mortar,'fixed',parent=body)]
 parts += [joint(o,'leg',(0,float(.27 if o.name.endswith('f') else -.29),.03),body,beat=(0 if i in (0,3) else .5),swing=5) for i,o in enumerate(legs)]
 parts += [joint(g,'weapon',(0,0,0),body)]
 return save(key,[a,body,head,mortar,*legs,g],a,parts,'Mech_GrenadierPikeman',2.4,3500,['Thick crescent blade-legs hugging the carapace flanks cleanly without spindly bent knees.'])
