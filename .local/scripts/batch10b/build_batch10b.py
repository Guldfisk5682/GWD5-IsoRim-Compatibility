"""Batch 10B giant sculpts. All coordinates are actual world cells, scale=1.

Shared recipes and exporters are imported read-only with bytecode disabled.
Only exp_ergate*, exp_march*, exp_tyrant* and Batch 10B local paths are written.
"""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
import math, json, itertools
import xml.etree.ElementTree as ET
import bpy, bmesh
from mathutils import Vector, Matrix
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'.local/scripts/batch4'))
from geometry import Surface, material_name, circle, rect, stroke
sys.path.insert(0,str(ROOT/'.local/tools'))
from iso_export import *
sys.path.insert(0,str(ROOT/'.local/tools/_deps'))
import numpy as np
import manifold3d as md

BASE=dict(shell=(236/255,235/255,228/255),shade=(218/255,216/255,206/255),
          faction=(236/255,235/255,228/255),dark=(43/255,46/255,51/255),
          under=(.115,.127,.143),steel=(.29,.32,.34),rim=(.20,.23,.25),
          lens=(.040,.047,.055),lens_hi=(.34,.38,.41),thermal=(.88,.24,.08),
          amber=(226/255,136/255,32/255),jointcyan=(.38,.56,.58),
          taupe=(.57,.51,.45),guntrim=(.40,.35,.30),gunsteel=(.42,.46,.48),
          chargeglass=(.36,.62,.70))
MATERIALS={}; PARTS={}; MANIFESTS={}; STATS={}; FAMILY=''

def new(): return Surface(FAMILY)
def object_(s,name): return s.object(name,MATERIALS)

def solid(obj):
    finalize_and_validate(obj,clamp_ground=False)
    obj.data.calc_loop_triangles()
    grouped={}
    for t in obj.data.loop_triangles:
        grouped.setdefault(obj.data.polygons[t.polygon_index].material_index,[]).append(tuple(t.vertices))
    first=md.Manifold.reserve_ids(len(grouped));runs=[0];ids=[];ff=[]
    for i,(mi,faces) in enumerate(grouped.items()):
        ids.append(first+i); MATERIALS[first+i]=obj.data.materials[mi]
        ff.extend(faces);runs.append(len(ff)*3)
    out=md.Manifold(md.Mesh(np.array([tuple(v.co) for v in obj.data.vertices],dtype=np.float32),
        np.array(ff,dtype=np.uint32),run_index=np.array(runs,dtype=np.uint32),run_original_id=np.array(ids,dtype=np.uint32)))
    assert out.status()==md.Error.NoError,(obj.name,out.status())
    chunks=out.decompose()
    return md.Manifold.batch_boolean(chunks,md.OpType.Add) if len(chunks)>1 else out

def assign(obj,shape):
    assert shape.status()==md.Error.NoError,(obj.name,shape.status())
    mesh=shape.simplify(.001).to_mesh()
    data=bpy.data.meshes.new(obj.name+'_fused')
    data.from_pydata(mesh.vert_properties[:,:3].tolist(),[],mesh.tri_verts.tolist())
    slots={}
    for k,mi in enumerate(mesh.run_original_id):
        mat=MATERIALS.get(mi,MATERIALS[material_name(FAMILY,'dark')])
        if mat.name not in slots: slots[mat.name]=len(data.materials);data.materials.append(mat)
        for j in range(mesh.run_index[k]//3,mesh.run_index[k+1]//3):data.polygons[j].material_index=slots[mat.name]
    obj.data=data
    # Conservative 1e-5 area gate is much stricter than native Api82's gate.
    # Collapse sliver shortest edges while retaining closed component topology.
    for iteration in range(20):
        bm=bmesh.new();bm.from_mesh(obj.data)
        small=[f for f in bm.faces if f.calc_area()<1.15e-5]
        if not small:bm.free();break
        for face in sorted(small,key=lambda f:f.calc_area()):
            if not face.is_valid:continue
            edge=min(face.edges,key=lambda e:e.calc_length())
            bmesh.ops.pointmerge(bm,verts=list(edge.verts),merge_co=(edge.verts[0].co+edge.verts[1].co)/2)
        bmesh.ops.dissolve_degenerate(bm,dist=1e-7,edges=list(bm.edges))
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(obj.data);bm.free()
    st=finalize_and_validate(obj,clamp_ground=False)
    assert st['non_manifold_edges']==0,st
    return obj

def finish(s,name,motion='fixed',pivot=(0,0,0),parent=None,beat=0,swing=4,weapon=None):
    obj=object_(s,FAMILY+'_'+name)
    assign(obj,solid(obj))
    PARTS[obj.name]=dict(object=obj,motion=motion,pivot_blender=list(pivot),
        pivot=blender_to_isorim_pivot(pivot),parent=parent,beat=beat,swing=swing,weapon=weapon)
    return obj

def egg(s,c,r,mat='shell',n=16,lats=(-65,-40,-15,15,40,65)):
    s.egg(c,r,mat,n=n,latitudes=lats)

def sweep(s,points,radii,mat='dark',n=10):
    rr=[]
    for j,p in enumerate(points):
        p=Vector(p);t=(Vector(points[min(j+1,len(points)-1)])-Vector(points[max(0,j-1)])).normalized()
        u=t.cross(Vector((0,1,0)) if abs(t.y)<.9 else Vector((0,0,1))).normalized();v=t.cross(u)
        a,b=(radii[j],radii[j]) if isinstance(radii[j],(int,float)) else radii[j]
        rr.append(s.ring(p+u*a*math.cos(k*math.tau/n)+v*b*math.sin(k*math.tau/n) for k in range(n)))
    s.cap(rr[0],points[0],mat)
    for a,b in zip(rr,rr[1:]):s.bridge(a,b,mat)
    s.cap(rr[-1],points[-1],mat)

def ellipsoid_band(s,stations,n=24,paint=False,crest=0):
    """Closed gently beveled, crest-swept cross sections along the body axis."""
    rr=[]
    for y,z,rx,rz in stations:
        rr.append(s.ring((rx*math.sin(t),y-crest*max(0,math.cos(t))**5,
                          z+rz*math.cos(t)) for t in (k*math.tau/n for k in range(n))))
    s.cap(rr[0],(0,stations[0][0],stations[0][1]),'shade')
    for j,(a,b) in enumerate(zip(rr,rr[1:])):
        for k in range(n):
            # Vertex-aligned center crest and paired narrow swept shoulder marks.
            ispaint=paint and j in (1,2) and (k in (0,n-1) or k in (4,5,n-6,n-5))
            s.face((a[k],a[(k+1)%n],b[(k+1)%n],b[k]),'faction' if ispaint else 'shade' if j in (0,len(rr)-2) else 'shell')
    s.cap(rr[-1],(0,stations[-1][0],stations[-1][1]),'shade')

def carapace(s,y,z,rx,rz,length,n=20,crest=.10):
    """Hollow, thick, curved roof with only a thin beveled rim at each seam.

    Paired skins replace the exposed full oval end walls of a solid band.
    Every skirt and rim is bridged: the plate itself is watertight.
    """
    stations=[(.50,.86),(.34,.975),(.08,1.0),(-.22,.95),(-.50,.80)]
    layers=[]
    for inner in (False,True):
        rows=[]
        for j,(yy,rad) in enumerate(stations):
            row=[]
            for k in range(n+1):
                a=math.radians(-112+224*k/n);co=math.cos(a)
                x=rx*rad*math.sin(a)*(0.93 if inner else 1)
                height=rz*rad*co-(.10 if inner else 0)
                ridge=crest*max(0,co)**8*(.75 if inner else 1)
                row.append(s.vertex((x,y+yy*length-crest*.7*max(0,co)**4,z+height+ridge)))
            rows.append(row)
        layers.append(rows)
    for side,rows in enumerate(layers):
        for j,(a,b) in enumerate(zip(rows,rows[1:])):
            for k in range(n):
                paint=side==0 and j in (1,2) and (k in (n//2-1,n//2) or k in (3,n-4))
                s.face((a[k],a[k+1],b[k+1],b[k]),'faction' if paint else 'shade' if side else 'shell')
    for j in (0,len(stations)-1):
        for k in range(n):s.face((layers[0][j][k],layers[0][j][k+1],layers[1][j][k+1],layers[1][j][k]),'shade')
    for k in (0,n):
        for j in range(len(stations)-1):s.face((layers[0][j][k],layers[0][j+1][k],layers[1][j+1][k],layers[1][j][k]),'shade')

def continuous_carapace(s,stations,seams,n=24,crest=.0):
    """One smooth closed envelope with sculpted lapped seams in its edge loops.

    Avoids hidden interior skins and the full-width vertical ends of individual
    solid segments. The small radius dips are real recessed ceramic seams.
    """
    rows=[]
    for j,(y,z,rx,rz) in enumerate(stations):
        row=[]
        for k in range(n):
            a=k*math.tau/n;co=math.cos(a)
            swept=.20*max(0,co)**3
            ridge=crest*max(0,co)**8*max(0,1-abs(y)/3)
            row.append(s.vertex((rx*math.sin(a),y-swept,z+rz*co+ridge)))
        rows.append(row)
    s.cap(rows[0],(0,stations[0][0]+.035,stations[0][1]),'shade')
    for j,(a,b) in enumerate(zip(rows,rows[1:])):
        for k in range(n):
            co=math.cos((k+.5)*math.tau/n)
            mat='dark' if co<-.65 else 'shade' if j in seams else 'faction' if (k in (0,n-1) and j%4 in (1,2)) or (k in (4,n-5) and j%4==2) else 'shell'
            s.face((a[k],a[(k+1)%n],b[(k+1)%n],b[k]),mat)
    s.cap(rows[-1],(0,stations[-1][0]-.035,stations[-1][1]),'shell')

def reduce_body(obj,target):
    obj.data.calc_loop_triangles();count=len(obj.data.loop_triangles)
    if count<=target:return
    bpy.context.view_layer.objects.active=obj
    mod=obj.modifiers.new('Budget - preserve silhouette','DECIMATE');mod.ratio=target/count;mod.use_collapse_triangulate=True
    bpy.ops.object.modifier_apply(modifier=mod.name)
    assign(obj,solid(obj))

def optic(s,x,z,headc,headr,rx,rz,n=12,primary=False):
    cx,cy,cz=headc;hx,hy,hz=headr
    def y(xx,zz):return cy+hy*math.sqrt(max(.002,1-((xx-cx)/hx)**2-((zz-cz)/hz)**2))
    rr=[];depth_factor=min(1,rx/.17)
    for scale,depth in ((1,-.035),(1,.018),(.80,.07),(.42,.105)):
        rr.append(s.ring((x+rx*scale*math.cos(a),y(x+rx*scale*math.cos(a),z+rz*scale*math.sin(a))+depth*depth_factor,
                          z+rz*scale*math.sin(a)) for a in (k*math.tau/n for k in range(n))))
    s.cap(rr[0],(x,y(x,z)-.05*depth_factor,z),'rim')
    for j,(a,b) in enumerate(zip(rr,rr[1:])):
        for k in range(n):s.face((a[k],a[(k+1)%n],b[(k+1)%n],b[k]),'rim' if j==0 else 'lens_hi' if j==2 and k in (2,3) else 'lens')
    s.cap(rr[-1],(x,y(x,z)+.12*depth_factor,z),'lens')

def sensor_head(s,c,r,small=.064,main=.18):
    egg(s,c,r,n=16)
    optic(s,0,c[2]+.045,c,r,main,main,n=12,primary=True)
    for sign in (-1,1):
        for xx,zz in ((.23,.24),(.31,.01),(.22,-.22)):
            optic(s,sign*xx*r[0]/.52,c[2]+zz*r[2]/.55,c,r,small,small*1.16,n=8)

def make_ergate():
    global FAMILY
    FAMILY='exp_ergate'
    body=new();egg(body,(0,-.48,1.04),(.51,1.19,.43),'dark',20)
    # Raised abdomen: broad forward shoulder, curved uphill taper at the rear.
    continuous_carapace(body,[(.30,1.10,.30,.37),(.10,1.16,.49,.57),(-.20,1.25,.67,.79),
        (-.43,1.31,.72,.84),(-.48,1.32,.68,.78),(-.55,1.35,.73,.84),(-.92,1.43,.67,.80),
        (-.97,1.44,.62,.74),(-1.04,1.47,.65,.79),(-1.40,1.55,.48,.61),(-1.45,1.57,.43,.55),
        (-1.52,1.59,.45,.57),(-1.82,1.63,.22,.34),(-1.97,1.65,.05,.12)],{3,6,9},20)
    egg(body,(0,.35,1.05),(.40,.38,.36),'shade',16)
    body.tube((.49,-.10,1.17),(.94,-.10,1.49),.075,'steel',n=8)
    body.disc((.91,-.10,1.46),(1,0,.4),.12,.07,'dark','steel',10)
    for sign in (-1,1):
        a=(sign*.66,.28,.72);b=(sign*.58,.14,1.46)
        body.tube(a,b,.16,'dark',n=10)
        for k in range(4):
            t=k/4;p=Vector(a).lerp(Vector(b),t);q=Vector(a).lerp(Vector(b),t+.12)
            body.tube(p,q,.194,'steel',n=8)
        body.disc(b,Vector(b)-Vector(a),.17,.085,'shade','thermal',10)
    parent=FAMILY+'_body';finish(body,'body','upper')
    head=new();c=(0,1.08,.92);r=(.54,.68,.57)
    sensor_head(head,c,r,small=.057,main=.17)
    for sign in (-1,1):
        sweep(head,[(sign*.31,1.60,.62),(sign*.38,1.76,.40),(sign*.30,1.89,.30),(sign*.18,1.91,.36)], [.09,.085,.062,.025],'dark',10)
    headobj=finish(head,'head',parent=parent)
    for v in headobj.data.vertices:v.co.y-=.38*(v.co.z-.92)
    for i,y in enumerate([.53,-.25,-1.01]):
        for sign,side in [(-1,'l'),(1,'r')]:
            leg=new();p=(sign*.73,y,.80)
            sweep(leg,[p,(sign*.99,y+.06,.98),(sign*1.16,y+.15,.69),(sign*1.19,y+.34,.20),(sign*1.12,y+.46,.035)],
                  [.105,.135,.11,.068,.035],'dark',8)
            leg.disc((sign*.78,y,.83),(sign,0,0),.12,.12,'steel','dark',8)
            finish(leg,f'leg_{side}{i+1}','leg',p,parent,(i+(sign>0))%2*.5,5)
    gun=new()
    # Layered broad BuildingDestroyer receiver, U-notched twin front jaws.
    poly=[(-.62,.91),(-.36,.72),(.42,.76),(.49,.85),(.32,1.04),(.49,1.23),(-.36,1.27),(-.62,1.10)]
    markings=[(stroke([(-.52,.95),(-.35,.82),(.30,.85)],.027),'guntrim'),
        (stroke([(-.52,1.09),(-.35,1.20),(.30,1.18)],.027),'guntrim'),
        (circle(-.25,1.0,.112,n=12),'guntrim'),(circle(-.25,1.0,.078,n=12),'chargeglass')]
    for z in (.84,1.18):markings.append((rect(-.12,.30,z-.012,z+.012),'chargeglass'))
    for y in (-.51,-.43,-.35):markings.append((rect(y,y+.022,.96,1.08),'dark'))
    gun.slab(poly,.94,1.19,'taupe',bevel=.045,axis='x',side_mat='guntrim',markings=markings)
    for z in (.84,1.18):
        gun.slab([(-.36,z-.035),(.60,z-.035),(.60,z+.035),(-.36,z+.035)],.98,1.15,'gunsteel',bevel=.015,axis='x')
    # Three exposed cooling bows are part of the reference's receiver frame.
    for z in (.78,1.04,1.30):
        sweep(gun,[(1.02,-.42,z),(1.08,-.56,z+.04),(1.08,-.62,z+.10),(1.02,-.52,z+.15)], [.028]*4,'dark',6)
    gunobj=finish(gun,'weapon_mount','weapon',(1.06,-.05,1.55),parent,weapon='Gun_BuildingDestroyer')
    for v in gunobj.data.vertices:v.co.z+=.55
    register('Ergate','Mech_Ergate',4.2,6.0,(2.5,3.8),[3800,4800])

def shell_chamber(s,sector,total=12):
    """Thick radial whorl tiles with a logarithmic spiral warp, both flanks."""
    nr=6;na=5;rad=[.43,.64,.98,1.35,1.70,1.99];rows=[]
    # A paired left/right surface sharing the narrow rounded outer edge.
    for sign in (-1,1):
        side=[]
        for j,r in enumerate(rad):
            ring=[]
            for k in range(na):
                f=k/(na-1);theta=(sector+f)*math.tau/total+.73*(1-r/2)**1.3
                theta+=.014 if k==0 else -.014 if k==na-1 else 0
                y=-.59+r*math.sin(theta);z=2.13+r*math.cos(theta)
                x=sign*(1.45*math.sqrt(max(.018,1-(r/2.07)**2))-.065*(abs(f-.5)*2)**4)
                ring.append(s.vertex((x,y,z)))
            side.append(ring)
        rows.append(side)
    for side in rows:
        for j in range(nr-1):
            for k in range(na-1):
                # Flush paint stripe across the upper dorsal apex, per mask.
                theta=(sector+(k+.5)/(na-1))*math.tau/total
                mat='faction' if abs(math.sin(theta))<.14 and j in (2,3,4) else 'shell'
                s.face((side[j][k],side[j][k+1],side[j+1][k+1],side[j+1][k]),mat)
    for j in (0,nr-1):
        for k in range(na-1):s.face((rows[0][j][k],rows[0][j][k+1],rows[1][j][k+1],rows[1][j][k]),'shade')
    for k in (0,na-1):
        for j in range(nr-1):s.face((rows[0][j][k],rows[0][j+1][k],rows[1][j+1][k],rows[1][j][k]),'shade')

def shield_leg(s,sign,outer):
    x=1.57 if outer else .80;y=.60 if outer else .88
    # Proud, swept shield with a sharp bevel crease down its long center.
    stations=[(2.38,.12,.08,-.12),(2.03,.33,.17,.04),(1.47,.43,.24,.32),(.72,.29,.18,.75),(.04,.025,.025,1.27)]
    rr=[];n=10
    for z,rx,ry,dy in stations:
        rr.append(s.ring((sign*(x+rx*math.cos(k*math.tau/n)+(.16*(2.38-z) if outer else 0)),
                          y+dy+ry*math.sin(k*math.tau/n),z) for k in range(n)))
    s.cap(rr[0],(sign*x,y-.12,2.46),'shell')
    for j,(a,b) in enumerate(zip(rr,rr[1:])):
        for k in range(n):s.face((a[k],a[(k+1)%n],b[(k+1)%n],b[k]),'faction' if k in (1,2) else 'shade' if k in (5,6,7) else 'shell')
    s.cap(rr[-1],(sign*(x+(.38 if outer else 0)),y+1.28,0),'dark')
    # Small dark recessed muzzle, following the reference shield's forward face.
    s.disc((sign*(x+(.18 if outer else 0)),y+.72,1.10),(0,1,.20),.078,.055,'steel','lens',10)
    return (sign*x,y,1.20)

def make_march():
    global FAMILY
    FAMILY='exp_march';s=new()
    egg(s,(0,-.59,2.13),(1.30,1.93,1.93),'dark',24,(-70,-50,-30,-10,10,30,50,70))
    for i in range(12):shell_chamber(s,i)
    for sign in (-1,1):
        # Recessed shield-generator center, dark stepped collar and pale hub.
        s.disc((sign*1.46,-.59,2.13),(sign,0,0),.47,.16,'dark','steel',24)
        s.disc((sign*1.56,-.59,2.13),(sign,0,0),.30,.055,'steel','faction',20)
    egg(s,(0,.36,.65),(.91,1.29,.42),'dark',20)
    finish(s,'body','upper');parent=FAMILY+'_body'
    h=new();sensor_head(h,(0,1.54,1.05),(.39,.41,.31),.043,.115)
    finish(h,'head',parent=parent)
    for sign,side in [(-1,'l'),(1,'r')]:
        for outer,key in [(False,'inner'),(True,'outer')]:
            q=new();p=shield_leg(q,sign,outer)
            finish(q,'leg_'+side+'_'+key,'leg',p,parent,0 if (sign>0)==outer else .5,3)
    q=new();q.tube((0,1.65,.44),(0,2.42,.44),.16,'dark',n=16)
    q.tube((0,2.27,.44),(0,2.48,.44),.20,'steel',n=16)
    q.disc((0,2.50,.44),(0,1,0),.16,.025,'steel','lens',16)
    finish(q,'cannon_mount','weapon',(0,1.65,.44),parent,weapon='QCWF_MarchingDestroyerCannon')
    register('March','Mech_march',6,12.8,(4.0,5.2),[4500,5800])

def gauntlet(s,sign):
    # Dominant mole-cricket gauntlet: a continuously swept teardrop, not a box.
    n=18;stations=[(2.83,.18,.04,.045),(2.56,.35,.23,.25),(2.08,.61,.48,.42),
        (1.48,.99,.62,.59),(.93,1.38,.53,.57),(.50,1.79,.36,.46)]
    rr=[]
    for z,y,rx,ry in stations:
        rr.append(s.ring((sign*(1.50+rx*math.cos(k*math.tau/n)),y+ry*math.sin(k*math.tau/n),z) for k in range(n)))
    s.cap(rr[0],(sign*1.50,.15,2.92),'shell')
    for j,(a,b) in enumerate(zip(rr,rr[1:])):
        for k in range(n):
            mat='faction' if j in (1,2,3,4) and k in (1,2,3,4) else 'shade' if k in (8,9,10) else 'shell'
            s.face((a[k],a[(k+1)%n],b[(k+1)%n],b[k]),mat)
    # Amber blade is part of the same closed continuous shell.
    blade=s.ring((sign*(1.50+.24*math.cos(k*math.tau/n)),2.10+.36*math.sin(k*math.tau/n),.13) for k in range(n))
    s.bridge(rr[-1],blade,'amber');s.cap(blade,(sign*1.50,2.36,0),'amber')
    # Circular rotary cheek is a muted cyan-grey insert, with no emitted light.
    s.disc((sign*2.105,1.0,1.43),(sign,0,0),.32,.13,'steel','jointcyan',20)
    s.disc((sign*2.18,1.0,1.43),(sign,0,0),.21,.025,'dark','steel',16)
    return (sign*1.50,.47,1.44)

def make_tyrant():
    global FAMILY
    FAMILY='exp_tyrant';s=new()
    egg(s,(0,-.75,.88),(.90,1.65,.56),'dark',20)
    continuous_carapace(s,[(.93,1.12,.72,.72),(.65,1.24,.96,1.00),(.18,1.34,1.10,1.10),
        (-.15,1.32,1.08,1.06),(-.20,1.31,1.01,.98),(-.27,1.30,1.07,1.04),
        (-.90,1.18,.95,.94),(-.95,1.16,.88,.86),(-1.02,1.13,.92,.90),
        (-1.56,.96,.72,.73),(-1.61,.94,.65,.65),(-1.68,.91,.67,.68),
        (-2.20,.68,.47,.48),(-2.25,.66,.40,.40),(-2.32,.63,.42,.43),
        (-2.70,.43,.19,.22),(-2.91,.35,.035,.05)],{3,6,9,12},24,.32)
    finish(s,'body','upper');parent=FAMILY+'_body'
    h=new();sensor_head(h,(0,1.34,.90),(.61,.65,.43),.060,.16)
    finish(h,'head',parent=parent)
    for sign,side in [(-1,'l'),(1,'r')]:
        q=new();p=gauntlet(q,sign);finish(q,'claw_'+side,'leg',p,parent,0 if sign>0 else .5,3)
        for i,y in enumerate([-1.03,-1.91]):
            q=new();egg(q,(sign*1.03,y,.36),(.36,.37,.36),'dark',16)
            egg(q,(sign*1.03,y-.02,.59),(.35,.32,.21),'shade',16)
            finish(q,f'leg_{side}{i+1}','leg',(sign*.99,y,.53),parent,(i+(sign>0))%2*.5,4)
    register('Tyrant','Mech_tyrant',6,12.8,(4.2,5.4),[4500,5800])

def register(label,thing,drawsize,bodysize,target,budget):
    pp=[v for k,v in PARTS.items() if k.startswith(FAMILY+'_')]
    for p in pp:
        if p['motion']=='leg':
            dz=min(v.co.z for v in p['object'].data.vertices)
            for v in p['object'].data.vertices:v.co.z-=dz
            p['pivot_blender'][2]-=dz
    # Real clearance cavities, including all intermediate leg rotations and
    # the full 0.5-cell recoil travel. No overlap exemptions or hidden filters.
    bodypart=next(p for p in pp if p['object'].name.endswith('_body'))
    cutters=[]
    for p in pp:
        if p is bodypart:continue
        vv=[v.co.copy() for v in p['object'].data.vertices]
        poses=[]
        if p['motion']=='leg':
            pivot=Vector(p['pivot_blender'])
            for angle in [-p['swing'],-p['swing']/2,0,p['swing']/2,p['swing']]:
                rot=Matrix.Translation(pivot)@Matrix.Rotation(math.radians(angle),4,'X')@Matrix.Translation(-pivot)
                poses.extend(rot@v for v in vv)
        elif p['motion']=='weapon':poses=vv+[v+Vector((0,-.5,0)) for v in vv]
        else:poses=vv
        offsets=[Vector(o)*.028 for o in itertools.product((-1,1),repeat=3)]
        cutter=md.Manifold.hull_points(np.array([tuple(v+d) for v in poses for d in offsets],dtype=np.float64))
        cutters.append(cutter)
    shape=solid(bodypart['object'])-md.Manifold.batch_boolean(cutters,md.OpType.Add)
    assign(bodypart['object'],shape)
    reduce_body(bodypart['object'],{'exp_ergate':2150,'exp_march':4080,'exp_tyrant':3020}[FAMILY])
    points=[v.co for p in pp for v in p['object'].data.vertices]
    mins=Vector(tuple(min(v[i] for v in points) for i in range(3)));maxs=Vector(tuple(max(v[i] for v in points) for i in range(3)))
    factor=Vector((target[0]/(maxs.x-mins.x),target[1]/(maxs.y-mins.y),1))
    ycenter=(mins.y+maxs.y)/2
    for p in pp:
        for v in p['object'].data.vertices:v.co=Vector((v.co.x*factor.x,(v.co.y-ycenter)*factor.y,max(0,v.co.z)))
        px,py,pz=p['pivot_blender'];p['pivot_blender']=[px*factor.x,(py-ycenter)*factor.y,pz]
        p['pivot']=blender_to_isorim_pivot(p['pivot_blender'])
    # A closed 12-tri anchor, fully contained and never crossing a moving skin.
    anchor=new();az=.65
    anchor.slab(rect(-.025,.025,-.025,.025),az,az+.05,'dark',bevel=0,axis='z')
    obj=object_(anchor,FAMILY+'_anchor');assign(obj,solid(obj));PARTS[obj.name]=dict(object=obj,motion='root')
    body=FAMILY+'_body'
    mf=dict(label=label,thingDef=thing,defName='R3D_GWD5_Expanded_'+label,drawSize=drawsize,bodySize=bodysize,
        scale=1,model_dir=str(ROOT/'Models'),mtl=FAMILY+'.mtl',body='Models/'+obj.name+'.obj',
        smoothShading=True,factionMaterials=[FAMILY+'_faction'],budget=budget,
        parts=[{k:v for k,v in p.items() if k!='object'}|{'model':'Models/'+p['object'].name+'.obj'} for p in pp],
        preview={'outline_mode':'isorim','material_properties':{FAMILY+'_lens':{'Roughness':.20,'Specular IOR Level':.48}}})
    MANIFESTS[FAMILY]=mf

def standalone(fam,part,weapon,label):
    src=PARTS[fam+'_'+part]['object'];obj=src.copy();obj.data=src.data.copy();obj.name=fam+'_weapon';bpy.context.collection.objects.link(obj)
    coords=[v.co.copy() for v in obj.data.vertices];lo=Vector(tuple(min(v[i] for v in coords) for i in range(3)));hi=Vector(tuple(max(v[i] for v in coords) for i in range(3)))
    c=(lo+hi)/2
    for v in obj.data.vertices:
        x,y,z=v.co-c;v.co=Vector((y,-x,z+(hi.z-lo.z)/2))
    PARTS[obj.name]=dict(object=obj,motion='standalone')
    mf=dict(label=label,thingDef=weapon,defName='R3D_GWD5_Expanded_'+label,
        scale=1,model_dir=str(ROOT/'Models'),mtl=fam+'.mtl',body='Models/'+obj.name+'.obj',parts=[],
        centered_weapon=True,smoothShading=True,preview={'outline_mode':'isorim'},factionMaterials=[])
    MANIFESTS[obj.name]=mf

def stage_xml():
    defs=ET.Element('Defs');patch=ET.Element('Patch')
    op=ET.SubElement(patch,'Operation',Class='IsoRimPackGate.PatchOperation_IfIsoRimApi');ET.SubElement(op,'minVersion').text='69'
    apply=ET.SubElement(op,'apply',Class='PatchOperationSequence');ops=ET.SubElement(apply,'operations')
    for key,mf in MANIFESTS.items():
        d=ET.SubElement(defs,'IsoRim.ModelDef')
        for k,val in [('defName',mf['defName']),('model',mf['body']),('scale','1')]:ET.SubElement(d,k).text=str(val)
        if mf['parts']:
            ET.SubElement(d,'mech').text='true';ET.SubElement(d,'stride').text='1.2'
            fm=ET.SubElement(d,'factionMaterials');ET.SubElement(fm,'li').text=key+'_faction'
            parts=ET.SubElement(d,'mechParts')
            for p in mf['parts']:
                li=ET.SubElement(parts,'li')
                for k in ['model','motion','pivot','parent','weapon']:
                    val=p.get(k)
                    if val is not None:ET.SubElement(li,k).text=('('+', '.join(str(x) for x in val)+')') if k=='pivot' else str(val)
                if p['motion']=='leg':
                    ET.SubElement(li,'beat').text=str(p['beat']);ET.SubElement(li,'swing').text=str(p['swing'])
        else:ET.SubElement(d,'rotation').text='-18';ET.SubElement(d,'layFlat').text='true'
        li=ET.SubElement(ops,'li',Class='PatchOperationAdd');ET.SubElement(li,'xpath').text='/Defs/IsoRim.ModelDef[defName="'+mf['defName']+'"]'
        value=ET.SubElement(li,'value');ET.SubElement(value,'thingDef').text=mf['thingDef'];ET.SubElement(value,'smoothShading').text='true'
    for root,name in [(defs,'GWD5_Expanded_Models_10b.xml'),(patch,'GWD5_Expanded_Patches_10b.xml')]:
        ET.indent(root,space='  ');ET.ElementTree(root).write(HERE/name,encoding='utf-8',xml_declaration=True)

def main():
    clear_scene()
    for fam in ['exp_ergate','exp_march','exp_tyrant']:
        MATERIALS.update(make_materials({material_name(fam,k):v for k,v in BASE.items()}))
    make_ergate();make_march();make_tyrant()
    standalone('exp_ergate','weapon_mount','Gun_BuildingDestroyer','BuildingDestroyer')
    standalone('exp_march','cannon_mount','QCWF_MarchingDestroyerCannon','MarchingDestroyerCannon')
    for name,p in PARTS.items():
        obj=p['object'];stats=finalize_and_validate(obj,clamp_ground=False)
        assert stats['non_manifold_edges']==0 and stats['volume']>0,stats
        STATS[name]=stats
        fam=next(f for f in ['exp_ergate','exp_march','exp_tyrant'] if name.startswith(f))
        export_obj_clean(obj,str(ROOT/'Models'/(name+'.obj')),fam+'.mtl')
        print('PART',name,stats['triangles'],flush=True)
    for fam in ['exp_ergate','exp_march','exp_tyrant']:
        write_mtl(str(ROOT/'Models'/(fam+'.mtl')),{material_name(fam,k):v for k,v in BASE.items()},comment='Batch10B ivory ceramic, charcoal chassis; no emissive materials.')
    for key,mf in MANIFESTS.items():save_manifest(str(HERE/('manifest_'+key+'.json')),mf)
    stage_xml();save_manifest(str(HERE/'build_stats.json'),STATS)
    # Blend is reviewable and intentionally retains separate articulated parts.
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'batch10b.blend'))
    for key,mf in MANIFESTS.items():
        files=[Path(mf['body']).stem]+[Path(p['model']).stem for p in mf['parts']]
        print(key,sum(STATS[n]['triangles'] for n in files),flush=True)
if __name__=='__main__':
    # v1 Ergate is approved: default rebuilds must never regenerate its files.
    import runpy
    runpy.run_path(str(HERE/'build_batch10b_v2.py'),run_name='__main__')
