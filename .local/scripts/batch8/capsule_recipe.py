"""Shared original clamshell recipe; imported only by the Batch8 builder."""
def make_capsule(Mesh,PREFIX,math,Matrix,Vector,empty=False):
 m=Mesh(PREFIX+('large_capsule_empty' if empty else 'large_capsule'))
 m.slab((0,0,.14),(4.85,4.80,.28),'dark',.07)
 m.slab((0,0,.32),(4.46,4.48,.16),'steel',.04)
 m.slab((0,0,.44),(3.53,3.97,.12),'recess',.025)
 # Elliptic armor shells made from thick, closed original quarter-arch sections.
 # Both leaves share the exact hinge, shell profile, locks and ribs in both states.
 for side in [-1,1]:
  hinge=Vector((side*1.85,0,.65));angle=math.radians(side*(65 if empty else 0));R=Matrix.Translation(hinge)@Matrix.Rotation(angle,4,'Y')
  def shell(y,depth,outer,inner,mat,lined=False):
   samples=[math.radians(a) for a in [0,18,36,54,72,90]]
   points=[(side*(rx*math.sin(a)-1.85+.018),rz*math.cos(a)) for rx,rz,aa in [(outer[0],outer[1],samples),(inner[0],inner[1],list(reversed(samples)))] for a in aa]
   start=len(m.f);m.profile(points,depth,(0,0,0),mat,R@Matrix.Translation(Vector((0,y,0))))
   if lined:
    for i in range(6,11):m.m[start+2+i]='lining'
  shell(0,3.88,(1.91,1.89),(1.71,1.69),'armor_shade',True)
  for y in [-1.84,1.84]:shell(y,.19,(2.02,1.99),(1.70,1.67),'armor')
  for y in [-1.20,0,1.20]:shell(y,.12,(1.96,1.94),(1.88,1.86),'steel')
  # Each outer hinge sits in a segmented cylindrical armored track.
  for y in [-1.64,-.82,0,.82,1.64]:
   m.cylinder((side*1.98,y,.64),.40,.73,'olive_shade',8,rot=Matrix.Rotation(math.pi/2,4,'X'))
   m.cylinder((side*2.02,y,.66),.43,.12,'steel',8,rot=Matrix.Rotation(math.pi/2,4,'X'))
  for y in [-1.64,0,1.64]:
   # Heavy curved track blocks read as individual blast-petal actuators.
   m.slab((side*2.17,y,.47),(.42,.48,.43),'armor_shade',.055)
 if not empty:
  section=[(1.72*math.sin(math.radians(a)),.65+1.67*math.cos(math.radians(a))) for a in range(-90,91,18)]
  for y in [-1.85,1.85]:
   start=len(m.f);m.profile(section,.14,(0,y,0),'armor_shade');m.m[start+(1 if y<0 else 0)]='lining'
  # The centered interlock closes the roof seam and remains visibly sealed.
  m.slab((0,-.03,2.51),(.66,3.46,.16),'steel',.035)
  m.slab((0,-.07,2.64),(1.18,.60,.30),'olive_shade',.065)
  m.box((0,-.38,2.67),(.98,.025,.065),'emblem_gold')
  m.cylinder((0,-.405,2.65),.10,.04,'dark',10,rot=Matrix.Rotation(math.pi/2,4,'X'))
 else:
  for y in [-1.36,-.70,-.04,.62,1.28]:m.box((0,y,.51),(2.98,.12,.045),'steel')
  for x in [-1.24,1.24]:m.box((x,0,.525),(.07,3.43,.035),'steel')
  m.slab((0,1.78,.69),(2.95,.30,.38),'dark',.05)
 for y in [-2.05,2.05]:
  m.slab((0,y,.65),(3.65,.29,.39),'armor_shade',.065)
 # Concentric front lock glyph, oriented on the upright SOUTH face.
 for r,mat,yy in [(.31,'emblem_gold',-2.213),(.23,'dark',-2.235),(.12,'emblem_gold',-2.255)]:m.cylinder((0,yy,.77),r,.025,mat,12,rot=Matrix.Rotation(math.pi/2,4,'X'))
 for x in [-1.29,1.29]:
  m.cylinder((x,-2.10,.69),.17,.91,'dark',10)
  m.cylinder((x,-2.10,1.17),.19,.13,'steel',10,r2=.16)
  m.box((x,-2.283,.78),(.16,.025,.06),'emblem_gold')
 for side in [-1,1]:
  m.beam((side*.43,-2.23,.75),(side*.81,-2.23,.92),.045,.025,'emblem_gold')
  m.beam((side*.81,-2.23,.92),(side*1.14,-2.23,.92),.045,.025,'emblem_gold')
 return m
