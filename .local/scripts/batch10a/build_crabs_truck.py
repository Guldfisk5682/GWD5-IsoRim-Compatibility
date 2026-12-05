from kit import *

def crab(bayonet=False):
 key='exp_bayonet' if bayonet else 'exp_hermit';m=setup(key);a=anchor(key,m,(0,-.12,.36))
 # Compact dark undercarriage tucked low under the dominant 3/4 white carapace.
 s=Skin(key)
 s.orb((0,-.14,.17),(.21,.28,.115),'dark',18,7)
 s.orb((0,.23,.22),(.16,.14,.13),'shell',16,7)
 s.sweep([(0,.18,.19,.12,.095),(0,.34,.18,.115,.095),(0,.44,.17,.09,.08)],'dark',n=12)
 # White eyebrow ridge cupping the dark concave face: 1 BIG top optic + 2 SMALL bottom optics!
 s.orb((0,.36,.285),(.125,.09,.06),'shell',14,6)
 s.optic((0,.495,.238),.042,.042,.024,'visor',12)
 for sign in [-1,1]:
  s.optic((sign*.052,.475,.152),.023,.023,.016,'visor',10)
 body=s.object(key+'_body',m)
 s=Skin(key)
 if not bayonet:
  # Massive low-slung spiral whelk shell (~3/4 of body volume, dropping low to z ~ 0.08).
  prof=[(-.74,0,0,.56),(-.68,.12,.14,.53),(-.58,.23,.24,.49),(-.54,.255,.265,.48),(-.515,.242,.252,.48),
        (-.475,.30,.295,.46),(-.37,.355,.325,.45),(-.305,.375,.34,.44),(-.28,.358,.325,.44),(-.24,.40,.345,.43),
        (-.11,.425,.355,.42),(-.04,.42,.355,.41),(-.015,.405,.342,.41),(.035,.415,.35,.40),(.14,.38,.31,.38),(.23,.33,.26,.36),(.30,.28,.22,.33)]
  rr=[]
  for i,(y,rx,rz,z) in enumerate(prof):
   if not rx:rr.append(s.ring([(0,y,z)]));continue
   rr.append(s.ring((rx*(1+.022*math.cos(2*PI*j/28+i*2.7))*math.sin(2*PI*j/28),y+.016*math.sin(2*PI*j/28+i*2.7),z+rz*math.cos(2*PI*j/28)) for j in range(28)))
  for i,(aa,b) in enumerate(zip(rr,rr[1:])):s.bridge(aa,b,lambda j:'faction' if i in (2,4) and j in (0,1,2,3,24,25,26,27) else 'shade' if i in (3,7,11) else 'shell')
  s.face(rr[-1],'shade')
 else:
  # Simplified crisp 2-tier faceted lotus carapace (~3/4 of body volume, low clutter).
  s.orb((0,-.18,.37),(.36,.44,.25),'shell',18,7)
  tiers=[(.04,.37,.29,.37,[-1.25,-.45,.45,1.25],.13),(-.26,.27,.25,.45,[-.88,0,.88],.18)]
  for row,(y,rx,rz,z,phs,tip_z) in enumerate(tiers):
   for ph in phs:
    center=Vector((rx*math.sin(ph),y,z+rz*math.cos(ph)))
    tang=Vector((math.cos(ph),0,-math.sin(ph)))
    sc=1.12 if ph==0 else .98
    pts=[]
    for yy,w,d,lift in [(y+.14,.11*sc,.036,0),(y+.04,.16*sc,.052,.012),(y-.10,.12*sc,.044,.045),(y-.25,.018,.018,tip_z)]:
     c=center+Vector((0,yy-y,0))+Vector((math.sin(ph),0,math.cos(ph)))*lift
     pts.append((c.x,c.y,c.z,w,d))
    s.sweep(pts,'shell',n=6,ref=tuple(tang))
    for q in range(len(s.face_materials)-19,len(s.face_materials)-7):
     if q>=0 and row==0:s.face_materials[q]=key+'_faction'
  s.sweep([(0,-.42,.50,.115,.115),(0,-.56,.66,.075,.075),(0,-.70,.85,.020,.020)],'dark',n=8)
 shell=s.object(key+'_shell',m)
 claws=[];legs=[]
 # Simplified ONE pair of bold faceted double-bladed front pincers (clean silhouette, low clutter).
 for sign,side in [(-1,'l'),(1,'r')]:
  s=Skin(key)
  s.sweep([(.24,.12,.33,.08,.075),(.28,.24,.26,.12,.09),(.27,.31,.23,.09,.08)],'shell',n=8,ref=(1,0,0),sign=sign)
  for outer in [False,True]:
   x=.20 if not outer else .345;y=.46 if not outer else .29;z=.26
   pts=[(x-.02,y-.14,z+.28,.016,.014),(x+.02,y-.045,z+.18,.080,.048),(x+.05,y+.045,z+.07,.105,.062),(x+.04,y+.15,z-.09,.072,.042),(x+.025,y+.21,.010,.015,.010)]
   s.sweep(pts,lambda i,j:'faction' if i==2 and j in (0,1,2,3) else 'shell',n=8,ref=(1,0,0),sign=sign)
   s.box((sign*(x+.025),y+.21,.010),(.024,.028,.020),'shade',0)
   s.optic((sign*(x+.045),y+.16,z-.03),.022,.034,.008,'visor',8)
  claws.append(s.object(key+'_claw_'+side,m))
 # 2 pairs of short, WHITE/IVORY swept-back little legs matching the carapace color.
 for sign,side in [(-1,'l'),(1,'r')]:
  for y,x_hip,x_tip,y_tip,tag in [(-.10,.37,.43,-.26,'front'),(-.36,.33,.39,-.53,'rear')]:
   s=Skin(key)
   s.sweep([(x_hip,y,.145,.036,.030),(x_hip+.04,y-.06,.09,.032,.024),(x_tip,y_tip+.03,.025,.020,.018),(x_tip,y_tip,.010,.015,.012)],'shell',n=8,ref=(1,0,0),sign=sign)
   s.box((sign*x_tip,y_tip,.010),(.030,.042,.020),'shade',0)
   legs.append(s.object(key+'_leg_'+side+tag,m))
 g=guard(key,m,(0,.30,.19))
 parts=[joint(body,'upper'),joint(shell,'fixed',parent=body)]+[joint(o,'leg',(0,-.10 if 'front' in o.name else -.36,.02),body,beat=(i%2)*.5,swing=4) for i,o in enumerate(legs)]+[joint(o,'arm',(0,.32,.24),body,swing=3,beat=0) for o in claws]+[joint(g,'weapon',parent=body)]
 return save(key,[a,body,shell,*legs,*claws,g],a,parts,'Mech_BayonetHermitCrab' if bayonet else 'Mech_LegionHermitCrab',1.1,2800 if bayonet else 2600,['Simplified low-slung 3/4 carapace, 1 big + 2 small eyes, ONE pair of bold clean double-bladed pincers, and 2 pairs of short white swept-back legs.'])

def truck():
 key='exp_pit_truck';m=setup(key)
 s=Skin(key);s.box((0,-.04,.20),(.53,.88,.20),'dark',.04)
 # Crawler tracks: rounded closed capsule cross-sections, tread material seam.
 for sign in [-1,1]:
  rr=[]
  for x,sh in [(sign*.265,.86),(sign*.30,1),(sign*.41,1),(sign*.435,.86)]:
   pts=[]
   for j in range(24):
    t=2*PI*j/24;y=.35*math.sin(t)+(.14 if math.sin(t)>0 else -.14);z=.145+.145*math.cos(t)
    pts.append((x,y*sh-.06,z))
   rr.append(s.ring(pts))
  s.face(rr[0],'rubber')
  for aa,b in zip(rr,rr[1:]):s.bridge(aa,b,lambda j:'under' if j%2 else 'rubber')
  s.face(rr[-1],'rubber')
  for y in [-.32,-.10,.12,.34]:s.optic((sign*.436,y-.06,.145),.055,.07,.012,'dark',10,axis=(sign,0,0))
 body=s.object(key+'_tracks',m)
 s=Skin(key)
 s.slab([(.10,.24),(.28,.24),(.40,.29),(.26,.51),(.10,.58)],-.26,.26,'shell',.04,[(rect(.11,.25,.36,.415),'dark')])
 s.orb((0,.275,.49),(.255,.165,.15),lambda i,j:'faction' if i>=4 else 'shell',24,8)
 cab=s.object(key+'_cab',m)
 s=Skin(key)
 rr=[]
 for y,z,w in [(.34,.39,.25),(.40,.26,.28),(.52,.12,.32),(.68,.03,.35),(.70,.012,.35),(.66,.008,.34),(.49,.065,.31),(.36,.19,.27),(.29,.33,.25)]:
  rr.append(s.ring((x*w,y+.055*(1-x*x),z+.025*x*x) for x in [-1,-.66,-.33,0,.33,.66,1]))
 for aa,b in zip(rr,rr[1:]):
  for j in range(6):s.face((aa[j],aa[j+1],b[j+1],b[j]),'shell' if j in (0,5) else 'shade')
 s.face([r[0] for r in rr],'shell');s.face([r[-1] for r in rr],'shell')
 for j in range(6):s.face((rr[0][j],rr[-1][j],rr[-1][j+1],rr[0][j+1]),'shell')
 scoop=s.object(key+'_scoop',m)
 s=Skin(key)
 rr=[]
 for rx,ry,z in [(.32,.33,.30),(.36,.365,.34),(.36,.365,.76),(.335,.34,.79),(.30,.30,.755),(.27,.27,.43)]:
  rr.append(s.ring([(x*rx,-.28+y*ry,z) for x,y in [(-1,-.8),(-.8,-1),(.8,-1),(1,-.8),(1,.8),(.8,1),(-.8,1),(-1,.8)]]))
 s.face(rr[0],'bronze_dark')
 for i,(aa,b) in enumerate(zip(rr,rr[1:])):s.bridge(aa,b,'bronze_dark' if i>=4 else 'bronze')
 s.face(rr[-1],'bronze_dark');bed=s.object(key+'_hopper',m)
 s=Skin(key)
 for sign in [-1,1]:
  s.tube((sign*.415,-.32,.25),(sign*.415,-.32,.76),.036,'dark',10)
  s.tube((sign*.415,-.32,.72),(sign*.415,-.32,.94),.021,'steel',8)
  for z in [.36,.43,.50,.57,.64]:s.disc((sign*.415,-.32,z),(0,0,1),.040,.034,'dark','rim',10)
 struts=s.object(key+'_hydraulics',m)
 # Compact LightMechanoid sizing (~0.62 x 0.63 x 0.94 cells, matching Agrihand/Lifter).
 sc=.67
 for o in [body,cab,scoop,bed,struts]:transform(o,sc)
 parts=[joint(cab,'fixed'),joint(scoop,'arm',(0,.50*sc,.02*sc),swing=1),joint(bed,'fixed'),joint(struts,'fixed')]
 return save(key,[body,cab,scoop,bed,struts],body,parts,'Mech_PitTruck',1.4,2400,['LightMechanoid compact utility scale (~0.62x0.63x0.94); dual crawlers, scoop, khaki bed, hydraulic struts.'])
