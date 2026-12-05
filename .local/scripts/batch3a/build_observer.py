"""V4 dark spheroidal body, open ivory helmet and exactly seven raised optics."""
import sys,math
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from anatomy import *

def wrap(poly,mat,*extra):
    return [([(u+shift,v) for u,v in poly],mat,*extra) for shift in [-2*PI,0,2*PI]]

def build():
    pal=palette('observer');pal['observer_lens_hi']=(.28,.30,.30);pal['observer_vent']=(.08,.09,.09)
    k=Kit('observer',pal);s='observer_shell';d='observer_dark';l='observer_lens';f='observer_faction';rim='observer_rim'
    profiles=[(.300*math.cos(a),.325*math.sin(a),.295*math.sin(a),.55,d) for a in [0,1.05,1.31,PI/2,1.83,2.09,2.35,2.61,2.88,PI]]
    profiles[0]=(.300,0,0,.55,d);profiles[-1]=(-.300,0,0,.55,d)
    loft(k,'observer_body',profiles,d,n=40)
    domes=[(0,-.05,.19,.31,.028)]
    patches=optic(0,-.05,.19,.31,28,s,rim,l)
    patches.append((projected_poly(circle(0,-.05,.19*.40,.31*.40,n=16)),l,0))
    for side in [-1,1]:
        for x,z,r in [(.34,.32,.075),(.39,.02,.080),(.36,-.29,.069)]:
            domes.append((side*x,z,r,r,.009))
            patches+=optic(side*x,z,r,r,16,s,rim,l)
        brow=[(side*x,z) for x,z in [(.08,.49),(.25,.62),(.59,.72),(.46,.61),(.26,.56)]]
        patches.append((projected_poly(brow),d))
        patches.append(([(side*p,z) for p,z in [(.48,.57),(.75,.61),(1.32,.47),(1.58,.45),(1.58,.30),(1.10,.33),(.72,.43)]],f))
    patches+=wrap([(1.48,.45),(2.0,.52),(2.65,.56),(PI,.56),(3.64,.56),(4.28,.52),(4.80,.45),(4.80,.31),(4.20,.37),(3.62,.40),(PI,.40),(2.66,.40),(2.05,.37),(1.48,.31)],f)
    for side in [-1,1]:
        vent=[(side*x,z) for x,z in [(.34,.32),(.37,.68),(.49,.66),(.59,.29)]]
        patches+=wrap(projected_poly(vent,rear=True),rim,.001)
        inner=[(side*x,z) for x,z in [(.39,.37),(.42,.60),(.46,.58),(.52,.34)]]
        patches+=wrap(projected_poly(inner,rear=True),'observer_vent',.003)
    # These are open cheek cutouts flowing into the open rear, not dark dots.
    right=[(.92,-.36),(1.10,-.48),(2.00,-.43),(2.35,-.55),(2.55,-.70),(2.55,-1.65),
           (PI+.15,-1.65),(PI+.15,.28),(2.30,.35),(1.70,.30),(1.05,.30),(.92,.12)]
    rounded=[]
    for i,p in enumerate(right):
        if i not in [0,1,10,11]:rounded.append(p);continue
        p=Vector(p);a=Vector(right[i-1]);b=Vector(right[(i+1)%len(right)])
        a=p.lerp(a,min(.25,.045/(a-p).length));b=p.lerp(b,min(.25,.045/(b-p).length))
        rounded.extend(tuple(a*(1-t)**2+2*p*t*(1-t)+b*t*t) for t in [0,.5,1])
    right=rounded
    voids=[right,[(-p,z) for p,z in right]]
    # The helmet chin follows a rounded U, leaving the spherical lower dome
    # visible from behind instead of drawing a straight white bar across it.
    voids.append([(-PI,-1.7),(PI,-1.7),(PI,-.80),(1.15,-.80),(.80,-.90),(.40,-1.03),
                  (0,-1.12),(-.40,-1.03),(-.80,-.90),(-1.15,-.80),(-PI,-.80)])
    def shape(phi,lam,x,y,z,p):
        t=max(0,-math.cos(phi));sweep=t*t*(3-2*t);cl=math.cos(lam)
        boom=.34*math.exp(-((z-.35)/.28)**2)+.40*math.exp(-((z+.60)/.24)**2)
        return p[0],p[1]-boom*cl*sweep,p[2]+.044*max(0,z)**6+.025*max(0,1-abs(x)/.24)*max(0,(z-.55)/.45)**2
    cowl=hollow_helmet(k,'observer_cowl',(0,0,.55),(.360,.345,.325),(.347,.332,.312),s,
        patches,voids,domes,shape,lon=40,lat=12)
    # Restrained native material highlights follow the raised lens curvature.
    for p in cowl.data.polygons:
        if p.material_index==list(k.mats).index(l) and p.center.y>.33 and p.center.z>.576 and -.045<p.center.x<-.008:
            p.material_index=list(k.mats).index('observer_lens_hi')
    return k.export('Observer','Mech_Observer',3200,f,[0,.34,.55],
        ['V4 real dark 40-segment spheroid inside a hollow porcelain helmet, with positive armor clearance.',
         'Open lateral cheek cutouts and split white dorsal/chin prongs expose the same spherical inner body.',
         'Exactly seven raised convex lens domes: one oval primary and three mirrored pairs; no cheek sensors.',
         'Pointed crown, two dorsal intake ports and continuous brow/flank/back faction band.'])
if __name__=='__main__':build()
