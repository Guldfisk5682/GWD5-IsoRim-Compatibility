"""Batch 10B v3 precision sculpts for Ergate, March, and Tyrant.

Author +X east, +Y forward, +Z up.
Addresses user visual critique points 5 (Ergate), 6 (March), and 7 (Tyrant):
- Ergate: low-slung grounded abdomen, thickened neck, prominent twin red thermal rods
  on neck flanks, sloped carapace head-shield with 3 pairs (6) of sub-eyes, 3 pairs of
  short swept-back legs grounded alongside the belly.
- March: kept widened spiral shell, 1 pair of massive double-bladed bastion pincers,
  2 pairs of short white swept-back legs, 1+2 optic triad (no mouth cannon), and
  right-flank mounted QCWF_MarchingDestroyerCannon.
- Tyrant: substantially wider & taller central armored body (5 dorsal crests, upturned
  tail, hidden belly crawlers), front-flank mounted massive gauntlets with true curved
  orange opposing pincer jaws.
"""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
import json,math,itertools
import bpy,bmesh
from mathutils import Vector,Matrix
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
sys.path.insert(0,str(HERE))
import build_batch10b as B

def assign_v3(obj,shape):
    """Topology-preserving CSG simplification instead of unsafe sliver merges."""
    assert shape.status()==B.md.Error.NoError,(obj.name,shape.status())
    mesh=shape.simplify(.004).to_mesh()
    data=bpy.data.meshes.new(obj.name+'_v3_closed')
    data.from_pydata(mesh.vert_properties[:,:3].tolist(),[],mesh.tri_verts.tolist());slots={}
    for k,mi in enumerate(mesh.run_original_id):
        mat=B.MATERIALS.get(mi,B.MATERIALS[B.material_name(B.FAMILY,'dark')])
        if mat.name not in slots:slots[mat.name]=len(data.materials);data.materials.append(mat)
        for j in range(mesh.run_index[k]//3,mesh.run_index[k+1]//3):data.polygons[j].material_index=slots[mat.name]
    obj.data=data
    bm=bmesh.new();bm.from_mesh(data);bm.normal_update()
    for _ in range(800):
        small=sorted((f for f in bm.faces if f.calc_area()<1.15e-5),key=lambda f:f.calc_area())
        if not small:break
        chosen=None
        for face in small:
            for edge in sorted(face.edges,key=lambda e:e.calc_length()):
                a,b=edge.verts
                na={e.other_vert(a) for e in a.link_edges};nb={e.other_vert(b) for e in b.link_edges}
                opposite={v for f in edge.link_faces for v in f.verts if v not in (a,b)}
                if not edge.is_manifold or na&nb!=opposite or len(na|nb)<=4:continue
                for p in [(a.co+b.co)/2,a.co.copy(),b.co.copy()]:
                    good=True
                    for f in set(a.link_faces)|set(b.link_faces):
                        if a in f.verts and b in f.verts:continue
                        q=[p if v in (a,b) else v.co for v in f.verts]
                        if len(q)!=3 or (q[1]-q[0]).cross(q[2]-q[0]).dot(f.normal)<1e-12:good=False;break
                    if good:chosen=(a,b,p);break
                if chosen:break
            if chosen:break
        if not chosen:break
        a,b,p=chosen;bmesh.ops.pointmerge(bm,verts=[a,b],merge_co=p);bm.normal_update()
        assert all(e.is_manifold for e in bm.edges),obj.name
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(data);bm.free()
    stats=B.finalize_and_validate(obj,clamp_ground=False)
    assert stats['non_manifold_edges']==0,stats
    return obj

def annulus(s,c,axis,profile,n=24,mats=None):
    c=Vector(c);a=Vector(axis).normalized()
    u=a.cross(Vector((0,0,1)) if abs(a.z)<.95 else Vector((0,1,0))).normalized();v=a.cross(u)
    rings=[]
    for radius,depth in profile:
        rings.append(s.ring(c+a*depth+radius*(u*math.cos(k*math.tau/n)+v*math.sin(k*math.tau/n)) for k in range(n)))
    for j,(aa,bb) in enumerate(zip(rings,rings[1:]+rings[:1])):s.bridge(aa,bb,(mats or ['steel']*len(profile))[j])

def triad_head(s,c,r,main_r=.145,sub_r=.072):
    """Hermit-crab/March shared head: white dorsal brow + dark concave face with 1 large top optic + 2 smaller lower optics."""
    B.egg(s,c,r,'shell',n=18)
    # Dark lower face faceplate sitting proudly on front of head orb.
    B.egg(s,(c[0],c[1]+r[1]*.34,c[2]-r[2]*.10),(r[0]*.72,r[1]*.66,r[2]*.62),'dark',n=16)
    fc=(c[0],c[1]+r[1]*.18,c[2]-r[2]*.04);fr=(r[0]*.84,r[1]*.88,r[2]*.84)
    B.optic(s,0,c[2]+r[2]*.24,fc,fr,main_r,main_r,n=12,primary=True)
    for sign in (-1,1):
        B.optic(s,sign*r[0]*.36,c[2]-r[2]*.20,fc,fr,sub_r,sub_r*1.08,n=10)

# ==============================================================================
# 1. Mech_Ergate v5 (Teardrop kite-shield visor head + upward tilt + bold mandibles)
# ==============================================================================
def ergate_abdomen(s,stations,seams,dark_seam,n=22):
    """Fully white-armored plump segmented insect abdomen (no black lower belly screen on tail)."""
    rows=[]
    for j,(y,z,rx,rz) in enumerate(stations):
        row=[]
        rake_w=min(1.0,j/2.5)
        for k in range(n):
            a=k*math.tau/n;co=math.cos(a)
            rake=rake_w*.28*rz*co
            row.append(s.vertex((rx*math.sin(a),y+rake,z+rz*co)))
        rows.append(row)
    s.cap(rows[0],(0,stations[0][0]+.035,stations[0][1]),'shade')
    for j,(a,b) in enumerate(zip(rows,rows[1:])):
        for k in range(n):
            # Segmented white ceramic all around 360°; dark_seam matches the forward-tilted mid-abdomen groove in Ergate_east.
            mat='dark' if j==dark_seam else 'shade' if j in seams else 'faction' if (k in (0,n-1) and j%4 in (1,2)) or (k in (4,n-5) and j%4==2) else 'shell'
            s.face((a[k],a[(k+1)%n],b[(k+1)%n],b[k]),mat)
    s.cap(rows[-1],(0,stations[-1][0]-.06,stations[-1][1]+.07),'shell')

def ergate_visor_head(s):
    """Upside-down teardrop white visor shield at a slightly lowered 33-deg tilt over the neck, with wide 1+6 optics & antlion mandibles."""
    # Tilt angle lowered from 46 deg -> 33 deg for natural front 3D readability while sloping back over the neck.
    tilt=math.radians(33)
    origin=Vector((0,1.06,.70))
    U_ax=Vector((1,0,0))
    V_ax=Vector((0,-math.sin(tilt),math.cos(tilt)))
    W_ax=Vector((0,math.cos(tilt),math.sin(tilt)))

    # Teardrop contour from sharp bottom V-chin (t=0) through wide lower cheeks (t=0.35) to narrow top apex (t=1).
    # (t, v_pos, u_half, crown_lift)
    rows_spec=[
        (0.00,-0.50,0.055,0.02),
        (0.12,-0.38,0.340,0.08),
        (0.24,-0.22,0.550,0.14),
        (0.38,-0.04,0.610,0.19),
        (0.54,+0.16,0.500,0.17),
        (0.70,+0.38,0.340,0.12),
        (0.86,+0.58,0.165,0.06),
        (1.00,+0.76,0.032,0.01),
    ]
    n_arc=12  # angular cross-section: gently arched front visor + beveled edge + recessed dark inner backing
    rr=[]
    for t,vp,uh,lift in rows_spec:
        ring=[]
        for k in range(n_arc):
            ang=k*math.tau/n_arc
            si=math.sin(ang);co=math.cos(ang)
            uu=uh*si
            # Front half (co >= 0): crisp domed white shield; back half (co < 0): dark skull/jaw backing.
            if co>=0:
                ww=lift*(1-.45*si*si)+.05*co
            else:
                ww=lift*.35*(1-si*si)+(.26+.08*math.sin(math.pi*t))*co
            p=origin+U_ax*uu+V_ax*vp+W_ax*ww
            ring.append(s.vertex(tuple(p)))
        rr.append(ring)
    s.cap(rr[0],tuple(origin+V_ax*-.54+W_ax*-.04),'dark')
    for j,(a,b) in enumerate(zip(rr,rr[1:])):
        for k in range(n_arc):
            # Front faces (k in 0,1,2,9,10,11) are ivory 'shell'; beveled rim sides (3,8) 'shade'; back skull (4..7) 'dark'.
            mat='shell' if k in (0,1,2,9,10,11) else 'shade' if k in (3,8) else 'dark'
            s.face((a[k],a[(k+1)%n_arc],b[(k+1)%n_arc],b[k]),mat)
    s.cap(rr[-1],tuple(origin+V_ax*+.80+W_ax*-.03),'shell')

    # Helper to interpolate u_half(v) and crown_lift(v) so optics embed cleanly flush with the sloped teardrop surface.
    def interp_spec(vq):
        for (t0,v0,u0,l0),(t1,v1,u1,l1) in zip(rows_spec,rows_spec[1:]):
            if v0<=vq<=v1:
                f=(vq-v0)/max(1e-6,v1-v0)
                return u0+(u1-u0)*f,l0+(l1-l0)*f
        return .30,.10

    def shield_surf(uq,vq):
        uh,lift=interp_spec(vq)
        si=max(-1.0,min(1.0,uq/max(.05,uh)))
        ww=lift*(1-.45*si*si)+.05*math.sqrt(max(0.0,1-si*si))
        return origin+U_ax*uq+V_ax*vq+W_ax*ww

    def place_visor_optic(uq,vq,rx,rz,depth,n=12):
        c=shield_surf(uq,vq)
        eps=.02
        du=(shield_surf(uq+eps,vq)-shield_surf(uq-eps,vq))
        dv=(shield_surf(uq,vq+eps)-shield_surf(uq,vq-eps))
        normal=du.cross(dv).normalized()
        if normal.dot(W_ax)<0:normal=-normal
        u=du.normalized();v=normal.cross(u).normalized()
        rings=[]
        for sc,off in ((1,-.05),(1,.010),(.76,depth*.55),(.38,depth*.92)):
            rings.append(s.ring(c+normal*off+u*(rx*sc*math.cos(a))+v*(rz*sc*math.sin(a)) for a in (k*math.tau/n for k in range(n))))
        s.cap(rings[0],tuple(c-normal*.06),'rim')
        for j,(aa,bb) in enumerate(zip(rings,rings[1:])):
            for k in range(n):s.face((aa[k],aa[(k+1)%n],bb[(k+1)%n],bb[k]),'rim' if j==0 else 'lens_hi' if j==2 and k in (2,3) else 'lens')
        s.cap(rings[-1],tuple(c+normal*(depth+.005)),'lens')

    # HUGE central main dome optic + 3 WIDE symmetrical pairs of dark oval sub-eyes!
    place_visor_optic(0.0,+0.02,.205,.205,.115,n=14)
    for sign in (-1,1):
        place_visor_optic(sign*.27,+0.25,.064,.080,.048,n=10)   # upper brow pair
        place_visor_optic(sign*.39,-0.02,.068,.084,.048,n=10)   # wide cheek pair
        place_visor_optic(sign*.25,-0.25,.060,.076,.045,n=10)   # lower jaw pair

    # Dark inner throat block anchoring mandibles cleanly beneath the lifted V-chin.
    B.egg(s,(0,1.12,.36),(.28,.22,.16),'dark',14)
    # Prominent curved dark insect mandibles sweeping downward, forward, and inward beneath the chin (z >= 0.07).
    for sign in (-1,1):
        B.sweep(s,[(sign*.24,1.24,.32),(sign*.32,1.38,.20),(sign*.26,1.50,.11),(sign*.14,1.52,.10)],
                [.082,.084,.062,.026],'dark',10)

def make_ergate():
    B.FAMILY='exp_ergate'
    body=B.new()
    # Compact inner dark thorax core tucked strictly under the front/mid leg hips (tail underside stays 100% white ceramic!).
    B.egg(body,(0,-.10,.46),(.44,.68,.24),'dark',16)
    # Plump, high-domed, rounded-belly all-white segmented antlion gaster matching Ergate_east silhouette.
    ergate_abdomen(body,[
        (.48,.58,.48,.38),
        (.20,.76,.68,.50),
        (-.16,.96,.84,.62),
        (-.42,1.09,.90,.69),(-.48,1.11,.85,.64),(-.56,1.14,.92,.72),
        (-.92,1.19,.94,.76),(-.98,1.20,.88,.71),(-1.06,1.22,.92,.75),
        (-1.40,1.25,.86,.72),(-1.46,1.26,.80,.67),(-1.54,1.29,.78,.66),
        (-1.76,1.41,.60,.51),(-1.90,1.59,.34,.30),(-1.98,1.77,.10,.10)
    ],{3,10},7,22)
    # Thickened armored neck bridge smoothly receiving the tilted teardrop shield.
    B.egg(body,(0,.50,.56),(.52,.42,.36),'shell',16)
    B.egg(body,(0,.44,.38),(.44,.40,.30),'dark',14)
    # Twin prominent dark ribbed neck thermal rods with white shoulder cuff collars & vivid red caps.
    for sign in (-1,1):
        a=(sign*.66,.44,.46);b=(sign*.73,.30,1.10)
        body.tube(a,b,.140,'dark',n=12)
        for k in range(3):
            t=k/3;p=Vector(a).lerp(Vector(b),t+.06);q=Vector(a).lerp(Vector(b),t+.19)
            body.tube(p,q,.172,'steel',n=10)
        # White shoulder cuff cupping the base of each thermal rod (Ergate_south & Ergate_east).
        B.egg(body,(sign*.63,.44,.42),(.16,.18,.15),'shell',12)
        axis=Vector(b)-Vector(a)
        body.disc(b,axis,.160,.09,'shade','thermal',12)
        B.egg(body,Vector(b)+axis.normalized()*.07,(.118,.118,.098),'thermal',12)
    # Compact pylon for Gun_BuildingDestroyer shifted slightly outward to clear the plumper flank.
    body.tube((.80,-.36,.96),(1.18,-.36,1.10),.075,'steel',n=8)
    body.disc((1.15,-.36,1.09),(1,0,.3),.115,.065,'dark','steel',10)
    parent=B.FAMILY+'_body';B.finish(body,'body','upper')

    head=B.new();ergate_visor_head(head)
    B.finish(head,'head',parent=parent)

    # 3 pairs of SHORT, curved, swept-back dark digging legs grounded at z=0 along the upward-pitched flank.
    for i,(y,z_hip,x_hip,x_tip) in enumerate([(.20,.36,.62,.92),(-.36,.46,.72,.98),(-.94,.54,.70,.92)]):
        for sign,side in [(-1,'l'),(1,'r')]:
            leg=B.new();p=(sign*x_hip,y,z_hip)
            B.sweep(leg,[
                p,
                (sign*(x_hip+.16),y-.06,z_hip+.05),
                (sign*(x_tip-.04),y-.18,z_hip*.58),
                (sign*x_tip,y-.34,.08),
                (sign*(x_tip-.05),y-.44,.022)
            ],[.088,.102,.082,.052,.024],'dark',8)
            leg.disc((sign*(x_hip+.04),y,z_hip+.01),(sign,0,0),.10,.10,'steel','dark',8)
            B.finish(leg,f'leg_{side}{i+1}','leg',p,parent,(i+(sign>0))%2*.5,5)

    # Mount BuildingDestroyer on the right mid-rear flank behind the red neck thermal rod.
    gun=B.new()
    poly=[(-.62,.91),(-.36,.72),(.42,.76),(.49,.85),(.32,1.04),(.49,1.23),(-.36,1.27),(-.62,1.10)]
    markings=[(B.stroke([(-.52,.95),(-.35,.82),(.30,.85)],.027),'guntrim'),
        (B.stroke([(-.52,1.09),(-.35,1.20),(.30,1.18)],.027),'guntrim'),
        (B.circle(-.25,1.0,.112,n=12),'guntrim'),(B.circle(-.25,1.0,.078,n=12),'chargeglass')]
    for z in (.84,1.18):markings.append((B.rect(-.12,.30,z-.012,z+.012),'chargeglass'))
    for y in (-.51,-.43,-.35):markings.append((B.rect(y,y+.022,.96,1.08),'dark'))
    gun.slab(poly,1.10,1.35,'taupe',bevel=.045,axis='x',side_mat='guntrim',markings=markings)
    for z in (.84,1.18):
        gun.slab([(-.36,z-.035),(.60,z-.035),(.60,z+.035),(-.36,z+.035)],1.14,1.31,'gunsteel',bevel=.015,axis='x')
    for z in (.78,1.04,1.30):
        B.sweep(gun,[(1.18,-.42,z),(1.24,-.56,z+.04),(1.24,-.62,z+.10),(1.18,-.52,z+.15)],[.028]*4,'dark',6)
    gunobj=B.finish(gun,'weapon_mount','weapon',(1.22,-.36,1.10),parent,weapon='Gun_BuildingDestroyer')
    for v in gunobj.data.vertices:
        v.co.y-=.31;v.co.z+=.12
    B.register('Ergate','Mech_Ergate',4.2,6.0,(2.5,3.8),[3800,5600])
    B.MANIFESTS['exp_ergate']['target_world_footprint']=[2.5,3.8]
    B.MANIFESTS['exp_ergate']['revision']='v7'

# ==============================================================================
# 2. Mech_march v3 (Point 6)
# ==============================================================================
def shell_chamber(s,sector,total=12):
    nr=6;na=5;rad=[.43,.69,1.07,1.47,1.81,1.99];rows=[]
    relief=[-.025,.105,.065,.0,-.055]
    for sign in (-1,1):
        side=[]
        for j,r in enumerate(rad):
            ring=[]
            for k in range(na):
                f=k/(na-1);theta=(sector+f)*math.tau/total+.78*(1-r/2)**1.3
                theta+=.015 if k==0 else -.015 if k==na-1 else 0
                y=-.59+r*math.sin(theta);z=2.02+r*math.cos(theta)
                x=sign*(1.73*math.sqrt(max(.018,1-(r/2.07)**2))+relief[k]*math.sin(math.pi*r/2.15))
                ring.append(s.vertex((x,y,z)))
            side.append(ring)
        rows.append(side)
    for side in rows:
        for j in range(nr-1):
            for k in range(na-1):
                theta=(sector+(k+.5)/(na-1))*math.tau/total
                mat='faction' if abs(math.sin(theta))<.16 and j in (2,3,4) else 'shade' if k==3 else 'shell'
                s.face((side[j][k],side[j][k+1],side[j+1][k+1],side[j+1][k]),mat)
    for j in (0,nr-1):
        for k in range(na-1):s.face((rows[0][j][k],rows[0][j][k+1],rows[1][j][k+1],rows[1][j][k]),'shade')
    for k in (0,na-1):
        for j in range(nr-1):s.face((rows[0][j][k],rows[0][j+1][k],rows[1][j+1][k],rows[1][j][k]),'shade')

def add_bastion_blade(s,sign,outer):
    cx=1.74 if outer else .84;base=.26 if outer else .60
    if outer:
        poly=[(.035,2.86),(-.25,2.49),(-.30,2.15),(-.46,2.38),(-.39,1.56),
              (-.18,.70),(.15,0),(.34,.53),(.46,1.34),(.79,2.58),(.25,2.13)]
        top=2.86
    else:
        poly=[(.01,2.74),(-.23,2.42),(-.26,2.08),(-.38,2.28),(-.33,1.49),
              (-.14,.65),(.10,0),(.28,.53),(.35,1.40),(.40,2.34),(.17,2.12)]
        top=2.74
    q=B.new()
    markings=[(B.rect(-.20,-.135,1.10,1.68),'dark'),(B.circle(.21,.92,.055,n=8),'lens')]
    q.slab(poly,-.15,.15,'shell',bevel=.045,axis='y',side_mat='shade',markings=markings)
    keel=[(.02,top+.055),(-.135,top-.46),(-.13,1.52),(.10,.20),(.22,.74),(.16,1.66),(.13,top-.52)]
    q.slab(keel,.09,.34,'shell',bevel=.045,axis='y',side_mat='shade')
    if outer:
        wing=[(.17,2.08),(.79,2.58),(.43,1.50),(.13,.86)]
        q.slab(wing,-.055,.23,'faction',bevel=.035,axis='y',side_mat='shade')
    else:
        wing=[(.10,2.02),(.40,2.34),(.30,1.44),(.12,.89)]
        q.slab(wing,-.055,.22,'faction',bevel=.032,axis='y',side_mat='shade')
    for j,face in enumerate(q.faces):
        depths=[q.vertices[i][1] for i in face]
        if max(depths)-min(depths)<1e-6 and (abs(depths[0]+.15)<1e-6 or abs(depths[0]+.055)<1e-6):
            q.face_materials[j]=B.material_name(B.FAMILY,'slate')
    offset=len(s.vertices)
    for x,y,z in q.vertices:s.vertices.append((sign*(cx+x),base+y+.54*(2.92-z),z))
    for f,mat in zip(q.faces,q.face_materials):
        s.faces.append(tuple(offset+i for i in f));s.face_materials.append(mat)

def composite_pincer(s,sign):
    """Merge inner and outer bastion shields on one side into ONE massive composite pincer arm."""
    add_bastion_blade(s,sign,False)
    add_bastion_blade(s,sign,True)
    # Chunky shared armored shoulder cuff physically joining inner + outer prongs at the wrist.
    B.sweep(s,[(sign*.84,1.24,1.88),(sign*1.28,1.08,1.92),(sign*1.74,.90,1.96)],
            [(.28,.34),(.32,.38),(.28,.34)],'shell',n=10)
    B.sweep(s,[(sign*.76,1.12,1.60),(sign*1.30,.95,1.64),(sign*1.68,.78,1.66)],
            [(.24,.26),(.26,.28),(.24,.26)],'dark',n=10)
    return (sign*1.28,.95,1.65)

def march_back_leg(s,sign,front):
    """Short ivory-white swept-back foot emerging beneath the lower flank of the spiral shell."""
    y_hip=-.46 if front else -1.16
    x_hip=1.42 if front else 1.24
    x_tip=1.72 if front else 1.50
    y_tip=y_hip-.48 if front else y_hip-.52
    B.sweep(s,[
        (sign*x_hip,y_hip,.62),
        (sign*(x_hip+.20),y_hip-.14,.42),
        (sign*(x_tip-.02),y_tip+.12,.14),
        (sign*x_tip,y_tip,.025)
    ],[(.14,.16),(.13,.15),(.09,.10),(.055,.045)],'shell',n=10)
    s.slab([(sign*x_tip-.06,y_tip-.08),(sign*x_tip+.06,y_tip-.08),(sign*x_tip+.06,y_tip+.08),(sign*x_tip-.06,y_tip+.08)],0,.05,'shade',bevel=0,axis='z')
    return (sign*x_hip,y_hip,.56)

def make_march():
    B.FAMILY='exp_march';s=B.new()
    B.egg(s,(0,-.59,2.02),(1.60,1.93,1.93),'dark',24,(-70,-50,-30,-10,10,30,50,70))
    for i in range(12):shell_chamber(s,i)
    for sign in (-1,1):
        c=(sign*1.78,-.59,2.02);axis=(sign,0,0)
        annulus(s,c,axis,[(.58,-.055),(.61,.0),(.56,.09),(.38,.09),(.34,.035),(.34,-.06)],24,
                ['shade','shell','steel','steel','dark','dark'])
        s.disc((sign*1.80,-.59,2.02),axis,.335,.075,'steel','faction',24)
    B.egg(s,(0,.36,.55),(1.04,1.26,.40),'dark',20)
    # Armored right-flank sponson pylon supporting side-mounted siege cannon cleanly behind claw_r.
    s.slab([(-.35,1.22),(.30,1.22),(.34,1.48),(-.30,1.50)],1.55,2.30,'dark',bevel=.04,axis='x')
    B.finish(s,'body','upper');parent=B.FAMILY+'_body'
    # White brow-hooded face with 1 large top + 2 small bottom optics (matching HermitCrab minions, zero mouth cannon!).
    h=B.new();triad_head(h,(0,1.52,.78),(.42,.42,.34),.140,.068)
    B.finish(h,'head',parent=parent)
    # ONE pair of massive composite double-bladed pincers + TWO pairs of short white swept-back legs.
    for sign,side in [(-1,'l'),(1,'r')]:
        q=B.new();p=composite_pincer(q,sign)
        B.finish(q,'claw_'+side,'leg',p,parent,0 if sign>0 else .5,3)
        for front,tag in [(True,'front'),(False,'rear')]:
            q=B.new();p=march_back_leg(q,sign,front)
            B.finish(q,'leg_'+side+tag,'leg',p,parent,0 if (sign>0)==front else .5,3)
    # Side-mounted QCWF_MarchingDestroyerCannon on right flank (X=[2.26, 2.54], cleanly outboard of claw_r <= 2.13).
    q=B.new()
    q.slab([(-.15,1.18),(1.18,1.18),(1.24,1.52),(-.08,1.54)],2.26,2.54,'shell',bevel=.035,axis='x',side_mat='shade')
    q.slab([(-.10,1.24),(.92,1.24),(.95,1.46),(-.06,1.48)],2.24,2.56,'dark',bevel=.025,axis='x')
    q.tube((2.40,.95,1.35),(2.40,1.52,1.35),.14,'dark',n=16)
    q.tube((2.40,1.38,1.35),(2.40,1.60,1.35),.17,'steel',n=16)
    q.disc((2.40,1.61,1.35),(0,1,0),.13,.022,'steel','lens',16)
    B.finish(q,'cannon','weapon',(2.40,.55,1.35),parent,weapon='QCWF_MarchingDestroyerCannon')
    B.register('March','Mech_march',6,12.8,(4.9,5.2),[4500,6800])
    B.MANIFESTS['exp_march']['target_world_footprint']=[4.9,5.2]
    B.MANIFESTS['exp_march']['revision']='v3'

# ==============================================================================
# 3. Mech_tyrant v3 (Point 7)
# ==============================================================================
def tyrant_carapace(s):
    """Dramatically wider & taller central armored body (5 dorsal crest peaks + upturned tail)."""
    # rx scaled ~1.42x (up to 1.56 = 3.12 center body width!), dorsal crowns heightened to reach ~4.20 cells!
    stations=[
        (1.36,1.18,1.04,.88),(1.08,1.28,1.38,1.12),(.72,1.35,1.55,1.48),
        (.32,1.46,1.48,2.46),(-.02,1.42,1.50,2.14),(-.36,1.30,1.46,1.50),
        (-.42,1.32,1.38,1.46),(-.50,1.38,1.46,2.08),(-.76,1.30,1.44,1.95),(-1.14,1.16,1.36,1.22),
        (-1.18,1.18,1.28,1.20),(-1.26,1.22,1.34,1.62),(-1.52,1.10,1.22,1.46),(-1.84,.94,1.08,.85),
        (-1.88,.96,1.00,.82),(-1.96,1.02,1.04,1.20),(-2.18,.86,.88,1.08),(-2.48,.72,.74,.58),
        (-2.52,.74,.66,.56),(-2.60,.78,.68,.82),(-2.82,.74,.56,.60),(-3.00,.72,.40,.36),
        (-3.14,.72,.26,.22),(-3.26,.78,.14,.12)
    ]
    n=24;rr=[];seams={5,9,13,17};peaks={3,7,11,15,19}
    for j,(y,z,rx,rz) in enumerate(stations):
        ring=[]
        for k in range(n):
            a=k*math.tau/n;co=math.cos(a)
            top=max(0,co)
            tail_floor=.22+.46*max(0,min(1,(-y-2.75)/.60))**1.6
            ridge=.34*max(0,1-abs(math.sin(a))/.48)**1.3*min(1,rz/2.46)
            zz=z+rz*top**.70+ridge if co>=0 else z+co*min(.75,z-tail_floor)
            yy=y-.14*top**4
            ring.append(s.vertex((rx*math.sin(a),yy,zz)))
        rr.append(ring)
    s.cap(rr[0],(0,stations[0][0]+.04,stations[0][1]),'shade')
    for j,(a,b) in enumerate(zip(rr,rr[1:])):
        for k in range(n):
            co=math.cos((k+.5)*math.tau/n)
            mat='dark' if co<-.74 else 'shade' if j in seams else 'faction' if j in peaks and k in (0,n-1,4,n-5) else 'shell'
            s.face((a[k],a[(k+1)%n],b[(k+1)%n],b[k]),mat)
    s.cap(rr[-1],(0,-3.34,.84),'shell')

def tyrant_sensor_head(s,c,r,small=.072,main=.20):
    """Tyrant head optics matching MoleCricket_south: 1 central main optic + ONLY 2 pairs (4) sub-eyes."""
    B.egg(s,c,r,n=16)
    B.optic(s,0,c[2]+.03,c,r,main,main,n=12,primary=True)
    for sign in (-1,1):
        for xx,zz in ((.21,.20),(.20,-.19)):
            B.optic(s,sign*xx*r[0]/.52,c[2]+zz*r[2]/.55,c,r,small,small*1.12,n=8)

def energy_blade(s,cx,sign,outer):
    """Razor-sharp beveled amber energy-sword pincer blade tapering to an acute point at z=0."""
    # Stations: (x_rel, y_center, z, half_w_x, half_depth_y)
    # Closed hexagonal dagger cross-sections give sharp front cutting edge, sharp rear spine, and beveled side flanks!
    st=([(.34,1.24,.68,.18,.34),(.42,1.52,.44,.16,.36),(.40,1.76,.22,.12,.30),(.24,1.98,.07,.065,.18),(.09,2.10,0,.016,.042)]
        if outer else
        [(-.24,1.22,.64,.16,.30),(-.32,1.48,.42,.14,.32),(-.29,1.70,.20,.105,.26),(-.16,1.88,.06,.055,.15),(-.05,1.98,0,.015,.038)])
    rr=[]
    for xr,y,z,wx,dy in st:
        x0=sign*(cx+xr)
        # 6-point sharp faceted dagger cross-section: razor leading edge (+Y), beveled flanks, razor trailing edge (-Y).
        pts=[
            (x0,          y+dy,     z),
            (x0+sign*wx,  y+.15*dy, z),
            (x0+sign*wx,  y-.15*dy, z),
            (x0,          y-dy,     z),
            (x0-sign*wx,  y-.15*dy, z),
            (x0-sign*wx,  y+.15*dy, z),
        ]
        rr.append(s.ring(pts))
    s.cap(rr[0],(sign*(cx+st[0][0]),st[0][1],st[0][2]+.02),'amber_edge')
    for j,(a,b) in enumerate(zip(rr,rr[1:])):
        for k in range(6):
            mat='amber_edge' if k in (0,2,3,5) and not outer else 'amber_edge' if k in (1,2) else 'amber'
            s.face((a[k],a[(k+1)%6],b[(k+1)%6],b[k]),mat)
    s.cap(rr[-1],(sign*(cx+st[-1][0]),st[-1][1],0),'amber_edge')
    # Sleek beveled dark cuff anchoring blade base into forearm.
    x_b=sign*(cx+st[0][0])
    s.disc((x_b,st[0][1],st[0][2]),(0,0,1),.16 if outer else .14,.08,'slate','dark',8)

def gauntlet(s,sign):
    # Positioned clearly on the FRONT-SIDE flanks (cx=1.96, framing the broad chest instead of covering the center face).
    cx=1.96;n=20
    stations=[(3.32,.04,.05,.055),(3.02,.18,.31,.32),(2.48,.50,.64,.56),
        (1.82,.90,.92,.74),(1.16,1.30,.82,.72),(.62,1.62,.52,.52),(.48,1.68,.44,.44)]
    rr=[]
    for z,y,rx,ry in stations:
        rr.append(s.ring((sign*(cx+rx*math.cos(k*math.tau/n)),y+ry*math.sin(k*math.tau/n),z) for k in range(n)))
    s.cap(rr[0],(sign*cx,-.02,3.46),'shell')
    for j,(a,b) in enumerate(zip(rr,rr[1:])):
        for k in range(n):
            mat='slate' if k in (0,1,18,19) else 'slate_edge' if k in (2,17) else 'faction' if j in (1,2,3,4) and k in (3,4) else 'shade' if k in (9,10,11) else 'shell'
            s.face((a[k],a[(k+1)%n],b[(k+1)%n],b[k]),mat)
    s.cap(rr[-1],(sign*cx,1.68,.48),'dark')
    # Twin razor-sharp amber energy-blade pincers matching MoleCricket_south/east.
    energy_blade(s,cx,sign,True)
    energy_blade(s,cx,sign,False)
    return (sign*cx,.45,1.60)

def excavator_bearing(obj,sign):
    axis=Vector((sign*.78,.60,.09)).normalized();c=Vector((sign*2.64,1.32,1.64))
    cutter=B.new();cutter.tube(c-axis*.25,c+axis*.85,.35,'dark',n=32)
    cutobj=B.object_(cutter,'_bearing_cutter')
    shell=B.solid(obj)-B.solid(cutobj);bpy.data.objects.remove(cutobj,do_unlink=True)
    hub=B.new()
    annulus(hub,c,axis,[(.52,-.10),(.55,-.025),(.50,.11),(.36,.11),(.33,.025),(.33,-.10)],24,
            ['slate','slate','slate_edge','steel','dark','slate'])
    hub.disc(c-axis*.012,axis,.325,.09,'steel','jointcyan',24)
    hub.disc(c+axis*.044,axis,.22,.015,'dark','steel',20)
    # Rear dark armored hinge cavity visible from North view (MoleCricket_north).
    bc=Vector((sign*1.96,.62,1.64));ba=Vector((0,-1,.15)).normalized()
    hub.disc(bc,ba,.42,.08,'dark','under',18)
    hubobj=B.object_(hub,'_bearing_complete');shape=shell+B.solid(hubobj)
    bpy.data.objects.remove(hubobj,do_unlink=True);B.assign(obj,shape)

def crawler(s,sign,y):
    cx=sign*(.44 if y<-1.5 else .58);rx=.20 if y<-1.5 else .26;ry=.38 if y<-1.5 else .44
    poly=[(cx-rx+.08,y-ry),(cx+rx-.08,y-ry),(cx+rx,y-ry+.10),(cx+rx,y+ry-.10),
          (cx+rx-.08,y+ry),(cx-rx+.08,y+ry),(cx-rx,y+ry-.10),(cx-rx,y-ry+.10)]
    s.slab(poly,0,.40,'dark',bevel=.06,axis='z',side_mat='under')
    return (cx,y,.25)

def make_tyrant():
    B.FAMILY='exp_tyrant';s=B.new()
    B.egg(s,(0,-.82,.90),(1.20,1.72,.56),'dark',20)
    tyrant_carapace(s)
    B.finish(s,'body','upper');parent=B.FAMILY+'_body'
    h=B.new();tyrant_sensor_head(h,(0,1.32,1.14),(1.06,1.02,.76),.072,.20)
    B.egg(h,(0,.66,1.34),(1.16,.72,.82),'shell',18)
    head=B.finish(h,'head',parent=parent)
    for v in head.data.vertices:v.co.y-=.16*(v.co.z-1.14)
    for sign,side in [(-1,'l'),(1,'r')]:
        q=B.new();p=gauntlet(q,sign);claw=B.finish(q,'claw_'+side,'leg',p,parent,0 if sign>0 else .5,3)
        excavator_bearing(claw,sign)
        for i,y in enumerate([-.98,-1.96]):
            q=B.new();p=crawler(q,sign,y);B.finish(q,f'leg_{side}{i+1}','leg',p,parent,(i+(sign>0))%2*.5,2)
    body=B.PARTS[B.FAMILY+'_body']['object'];B.assign(body,B.solid(body)+B.solid(head))
    del B.PARTS[B.FAMILY+'_head'];bpy.data.objects.remove(head,do_unlink=True)
    B.register('Tyrant','Mech_tyrant',6,12.8,(5.4,5.6),[4500,6800])
    B.MANIFESTS['exp_tyrant']['target_world_footprint']=[5.4,5.6]
    B.MANIFESTS['exp_tyrant']['revision']='v4'

def main():
    B.clear_scene();B.assign=assign_v3
    palette=dict(B.BASE,slate=(.38,.41,.43),slate_edge=(.52,.55,.55),amber_edge=(.67,.35,.09))
    for fam in ['exp_ergate','exp_march','exp_tyrant']:
        B.MATERIALS.update(B.make_materials({B.material_name(fam,k):v for k,v in palette.items()}))
    reduce_original=B.reduce_body
    B.reduce_body=lambda obj,target:reduce_original(obj,{'exp_ergate':2300,'exp_march':3500,'exp_tyrant':3300}[B.FAMILY])
    make_ergate();make_march();make_tyrant()
    B.standalone('exp_ergate','weapon_mount','Gun_BuildingDestroyer','BuildingDestroyer')
    B.standalone('exp_march','cannon','QCWF_MarchingDestroyerCannon','MarchingDestroyerCannon')
    for name,p in B.PARTS.items():
        assert name.startswith(('exp_ergate','exp_march','exp_tyrant'))
        obj=p['object'];stats=B.finalize_and_validate(obj,clamp_ground=False)
        assert stats['non_manifold_edges']==0 and stats['volume']>0,stats
        B.STATS[name]=stats;fam='exp_ergate' if name.startswith('exp_ergate') else 'exp_march' if name.startswith('exp_march') else 'exp_tyrant'
        B.export_obj_clean(obj,str(ROOT/'Models'/(name+'.obj')),fam+'.mtl');print('PART',name,stats['triangles'],flush=True)
    for fam in ['exp_ergate','exp_march','exp_tyrant']:
        B.write_mtl(str(ROOT/'Models'/(fam+'.mtl')),{B.material_name(fam,k):v for k,v in palette.items()},comment='Batch10B v3: rounded ivory, charcoal, slate collars, crimson thermal caps; no emissive materials.')
        B.save_manifest(str(HERE/('manifest_'+fam+'.json')),B.MANIFESTS[fam])
    B.save_manifest(str(HERE/'manifest_exp_ergate_weapon.json'),B.MANIFESTS['exp_ergate_weapon'])
    B.save_manifest(str(HERE/'manifest_exp_march_weapon.json'),B.MANIFESTS['exp_march_weapon'])
    for obsolete in ['exp_march_cannon_mount.obj','exp_march_leg_l_inner.obj','exp_march_leg_l_outer.obj',
                     'exp_march_leg_r_inner.obj','exp_march_leg_r_outer.obj','exp_tyrant_head.obj']:
        old=ROOT/'Models'/obsolete
        if old.exists():old.unlink()
    B.stage_xml();B.save_manifest(str(HERE/'build_stats.json'),B.STATS)
    bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'batch10b_v2.blend'))
    for fam in ['exp_ergate','exp_march','exp_tyrant']:
        mf=B.MANIFESTS[fam];names=[Path(mf['body']).stem]+[Path(p['model']).stem for p in mf['parts']]
        print('TOTAL',fam,sum(B.STATS[n]['triangles'] for n in names),flush=True)

if __name__=='__main__':main()
