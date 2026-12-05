"""GWD5 Recon Scyther: vanilla calibrated prow, swept head and crescent blades.

The mask is a pointed front apron and a thin chest collar; the rear stays ivory.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from batch1_common import *
import vanilla_scyther as V
F='recon_scyther'

def absorb(s,ref,scale=1.2,face_filter=None,remap=None):
    remap=remap or {}; ids={}
    for fi,(face,mat) in enumerate(zip(ref.faces,ref.face_materials)):
        if face_filter and not face_filter(fi,face): continue
        for i in face:
            if i not in ids: ids[i]=s.vertex(Vector(ref.vertices[i])*scale)
        key=mat.removeprefix('mantis_'); s.face([ids[i] for i in face],remap.get(key,key))

def lower(mats):
    s=Surface(F); drive=V.Surface(); V.build_semicircle_drive(drive); absorb(s,drive)
    stations=list(reversed([( .640,.120,.125,.125,.000,.000,85),(.625,.172,.188,.175,.012,.020,86),
        (.560,.232,.265,.232,.036,.048,88),(.450,.296,.340,.292,.082,.082,78),
        (.325,.338,.375,.326,.140,.098,52),(.240,.332,.358,.314,.230,.082,32),(.215,.240,.260,.230,.085,.025,32)]))
    def profile(t,smooth=False):
        j=min(int(t),5); f=t-j
        if not smooth:
            return [a+(b-a)*f for a,b in zip(stations[j],stations[j+1])]
        # Shape-preserving cubic interpolation through the original stations:
        # the rear dome gains continuous curvature without moving its anchors
        # or overshooting its widest ring. The front apron is left unchanged.
        values=[]
        for column in zip(*stations):
            delta=[b-a for a,b in zip(column,column[1:])]
            slopes=[]
            for i in range(7):
                if i in (0,6):
                    d0,d1=(delta[:2] if i==0 else delta[-1:-3:-1])
                    slope=(3*d0-d1)/2
                    slope=0 if slope*d0<=0 else math.copysign(min(abs(slope),3*abs(d0)),slope)
                else:
                    a,b=delta[i-1:i+1]
                    slope=2*a*b/(a+b) if a*b>0 else 0
                slopes.append(slope)
            values.append((2*f**3-3*f*f+1)*column[j]+(f**3-2*f*f+f)*slopes[j]
                          +(-2*f**3+3*f*f)*column[j+1]+(f**3-f*f)*slopes[j+1])
        return values
    def point(u,t,smooth=False):
        st=profile(t,smooth)
        z,rx,ryf,ryb,drop,push,seam=st
        a=math.radians(u*seam); sy=math.sin(a); cy=math.cos(a); fw=max(0.,cy)**1.65
        # The lowest forward station is a deliberate razor keel, rather than
        # a round hem. Neighboring rings retain the vanilla aerodynamic dome.
        sharp=max(0.,1-abs(sy)/.60) if cy>0 else 0.
        blend=max(0.,1-abs(t-1))
        drop_weight=(1-blend)*fw**1.25+blend*sharp
        return Vector((rx*sy*(1-.16*fw*(drop/.17 if drop else 0)),(ryf if cy>=0 else ryb)*cy+push*fw,z-drop*drop_weight))*1.2
    # Refine only the unpainted rear surface. Half-height rings and 24 angular
    # spans reduce both normal faceting and per-triangle ancient colour steps.
    # Boundary fans keep the original front paint mesh watertight and intact.
    rear_spans=24
    def rear(u,t):
        seam=profile(t,True)[-1]
        return point((-seam-(360-2*seam)*u)/seam,t,True)
    for j in range(1,rear_spans-1):
        for k in range(12):
            u,v=j/rear_spans,(j+1)/rear_spans;t=k/2
            s.face(s.ring([rear(u,t),rear(v,t),rear(v,t+.5),rear(u,t+.5)]),'shell')
    for k in range(6):
        a,b=s.vertex(rear(0,k)),s.vertex(rear(0,k+1))
        c,d,e=[s.vertex(rear(1/rear_spans,t)) for t in (k,k+.5,k+1)]
        for face in ((a,b,d),(b,e,d),(a,d,c)):s.face(face,'shell')
        a,b=s.vertex(rear(1,k)),s.vertex(rear(1,k+1))
        c,d,e=[s.vertex(rear(1-1/rear_spans,t)) for t in (k,k+.5,k+1)]
        for face in ((a,d,b),(b,d,e),(a,c,d)):s.face(face,'shell')
    for t,pole,mat in ((0,(0,.024,.288),'shade'),(6,(0,0,.786),'shell')):
        cap=[point(u,t) for u in (0,-1/3,-2/3,-1)]
        cap += [rear(j/rear_spans,t) for j in range(1,rear_spans+1)]
        cap += [point(u,t) for u in (2/3,1/3)]
        s.cap(s.ring(cap),pole,mat)
    border=[(-1,t) for t in range(7)]+[(u,6) for u in (-2/3,-1/3,0,1/3,2/3,1)]+[(1,t) for t in reversed(range(6))]+[(u,0) for u in (2/3,1/3,0,-1/3,-2/3)]
    # Grid constraints retain the smooth source silhouette while inlay edges
    # follow the exact dark chevrons on the front faction apron.
    marks=[(rect(-1,1,t,t+1),'shade' if t==0 else 'faction') for t in range(6)]
    marks += [(rect(u,u+1/3,0,6),'faction') for u in (-1,-2/3,-1/3,0,1/3,2/3)]
    marks.append((rect(-1,1,0,1),'shade'))
    for t in (2.85,3.29,3.73):
        marks.append((stroke([(-.37,t),(0,t+.28),(.37,t)],.09),'dark'))
    s.panel_cap(border,marks,lambda p:point(p.x,p.y),'faction')
    s.tube((0,0,.77),(0,0,.901),.112,'dark',12)
    return s.object(F+'_body',mats)

def upper(mats):
    s=Surface(F)
    # Neck collar is a thin, integrated front ring at the chest's upper edge.
    rr=[]
    for z,rx,ry in [(.924,.10,.10),(.964,.185,.182),(1.06,.205,.20),(1.145,.165,.16),(1.175,.102,.103),(1.191,.072,.073)]:
        rr.append(s.ring((rx*math.cos(i*math.tau/16),.025+ry*math.sin(i*math.tau/16),z) for i in range(16)))
    s.cap(rr[0],(0,.025,.92),'shade')
    for k,(a,b) in enumerate(zip(rr,rr[1:])):
        for i in range(16):
            # Rear collar disappears beneath the untinted thruster pack.
            front=math.sin((i+.5)*math.tau/16)>-.05
            s.face((a[i],a[(i+1)%16],b[(i+1)%16],b[i]),'faction' if k==4 and front else 'shell')
    s.cap(rr[-1],(0,.025,1.199),'shell')
    s.tube((0,.018,1.194),(0,.018,1.255),.064,'dark',10)
    blade=V.Surface(); V.build_scythe_blades_and_back_fin(blade)
    absorb(s,blade,face_filter=lambda fi,f:max(f)<88)
    # Swept, full-length twin fairings. Their low front lips remain behind
    # the skirt's radial envelope, so the complete upper can yaw freely.
    # The annular lower lip folds into a genuinely recessed exhaust bell.
    pack=Surface(F)
    nozzle_axis=Vector((0,-.38,-math.sqrt(1-.38**2)))
    across=Vector((1,0,0))
    in_plane=Vector((0,nozzle_axis.z,-nozzle_axis.y))
    def squircle(v):return math.copysign(abs(v)**.56,v)
    for side in (-1,1):
        profiles=[(1.205,.132,-.377,.105,.030),(1.095,.150,-.381,.138,.133),
                  (1.000,.157,-.429,.144,.137),(.890,.163,-.482,.153,.139),
                  (.815,.170,-.535,.160,.142),(.748,.174,-.558,.158,.140)]
        rings=[]
        def ring_at(center,rx,ry,flat=False):
            vertical=Vector((0,-1,0)) if flat else in_plane
            return pack.ring(center+across*(rx*squircle(math.cos(i*math.tau/16)))
                          +vertical*(ry*squircle(math.sin(i*math.tau/16))) for i in range(16))
        for i,(z,x,y,rx,ry) in enumerate(profiles):
            rings.append(ring_at(Vector((side*x,y,z)),rx,ry,flat=i==0))
        # The narrow horizontal attachment cap is wholly inside the intake
        # block. It cannot leave an exposed angled cap over the three slots.
        pack.cap(rings[0],(side*.132,-.377,1.205),'steel')
        for a,b in zip(rings,rings[1:]):pack.bridge(a,b,'steel')
        mouth=Vector((side*.174,-.558,.748))
        rim=ring_at(mouth+nozzle_axis*.006,.124,.105)
        throat=ring_at(mouth-nozzle_axis*.052,.085,.068)
        recess=ring_at(mouth-nozzle_axis*.078,.062,.047)
        pack.bridge(rings[-1],rim,'steel')
        pack.bridge(rim,throat,'pack_dark')
        pack.bridge(throat,recess,'under')
        pack.cap(recess,mouth-nozzle_axis*.080,'under')
    intake=[(-.267,1.155),(.267,1.155),(.245,1.275),(.18,1.31),(-.18,1.31),(-.245,1.275)]
    marks=[(rect(x-.013,x+.013,1.20,1.275),'dark') for x in (-.10,0,.10)]
    pack.slab(intake,-.465,-.29,'pack',.028,marks,axis='y')
    # Fuse only the requested backpack components. Its hidden cap skins must
    # not expand through the intake block; chest and scythes remain untouched.
    jetpack=fuse_components(pack.object(F+'_jetpack_build',mats))
    for face in jetpack.data.polygons:
        material=jetpack.data.materials[face.material_index].name.removeprefix(F+'_')
        s.face([s.vertex(jetpack.data.vertices[i].co) for i in face.vertices],material)
    bpy.data.objects.remove(jetpack,do_unlink=True)
    # A recessed dorsal mounting bridge carries the swept housing back from
    # the chest, while leaving its exterior ivory shell and neck unchanged.
    s.slab(rect(-.09,.09,1.07,1.17),-.32,-.11,'dark',.014,axis='y')
    # The slender rear stabilizer attaches deep inside the intake block and
    # sits in the central seam, avoiding tiny pin-root scars on either fairing.
    s.tube((0,-.39,1.21),(0,-.70,1.08),.012,'dark',8,r_end=.003)
    return s.object(F+'_upper',mats)

def head(mats):
    s=Surface(F); source=V.Surface(); V.build_scyther_head(source)
    # Inlay red eyes into the four side facets of the original stealth wedge.
    eyes={8+si*8+i for si in (2,3) for i in (2,5)}
    absorb(s,source,face_filter=lambda fi,f:fi not in eyes,remap={'faction':'shell','shell_shade':'shade'})
    for fi in eyes:
        f=source.faces[fi]; a,b,c,d=[Vector(source.vertices[i])*1.2 for i in f]
        # Facet coords use the actual closed source surface; no floating optics.
        def point(p): return a.lerp(b,p.x).lerp(d.lerp(c,p.x),p.y)
        s.panel_cap(rect(0,1,0,1),[([(.65,.10),(.86,.15),(.90,.92),(.76,.84)],'red')],point,'dark')
    # Right tactical ear sensor: two yellow LEDs, short upright antenna.
    sensor=[(-.19,1.435),(-.055,1.415),(-.025,1.52),(-.145,1.57),(-.195,1.525)]
    leds=[(rect(-.15,-.132,1.475,1.515),'lime'),(rect(-.107,-.089,1.46,1.50),'lime')]
    s.slab(sensor,.173,.235,'pack',.016,leds)
    s.tube((.205,-.148,1.54),(.205,-.18,1.66),.018,'dark',8,r_end=.014)
    return s.object(F+'_head',mats)

def main():
    clear_scene(); pal=palette(F); mats=make_materials(pal)
    body=lower(mats); torso=upper(mats); helmet=head(mats)
    manifest=finish([body,torso,helmet],pal,F+'.mtl',F,body,
        [entry(torso,'upper',(0,0,.915)),entry(helmet,'fixed',(0,0,1.27),parent=torso.name)],
        [F+'_faction'],preview={'front_ortho_scale':1.94,'head_target':(0,.12,1.45),'head_ortho_scale':.76},
        extra={'defName':'R3D_GWD5_ReconScyther','thingDef':'Mech_ReconScyther','reference_scale':1.2,
               'refinement':{'jetpack_cowling_bottom_z':round(.748-.140*.38,4),
                             'jetpack_exhaust':'Closed recessed bell, swept downward/backward',
                             'rear_skirt':'24 angular spans, half-height rings, shape-preserving cubic profile'}})
    assert manifest['total_triangles']<=3800,manifest['total_triangles']

if __name__=='__main__': main()
