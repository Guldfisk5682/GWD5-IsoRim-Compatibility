"""V4 hollow armor and raised optics. All surfaces are real closed geometry."""
from craft import *
from collections import Counter


def dome_height(x, z, spec):
    cx, cz, rx, rz, sag = spec
    q = math.hypot((x-cx)/rx, (z-cz)/rz)
    if q >= 1:
        return 0
    if q >= .88:
        return .002*(1-q)/.12
    if q >= .73:
        return .002
    return .002+sag*(1-(q/.73)**2)


def subdivide(poly, step=.16):
    out=[]
    for a,b in zip(poly,poly[1:]+poly[:1]):
        a,b=Vector(a),Vector(b);n=max(1,math.ceil((b-a).length/step))
        out.extend(tuple(a.lerp(b,j/n)) for j in range(n))
    return out


def hollow_helmet(k,name,c,outer_r,inner_r,base,patches,voids,domes,mapper,lon=40,lat=16,lower=-1.12):
    """Independent fine exterior / coarse interior joined on exact opening lips.

    The front optics belong to the outer surface. The interior has no repeated
    optics or hidden fine subdivisions. Longitude seams weld; both crown poles
    are closed, while the actual cheek/rear openings have finite-thickness rims.
    """
    limit=PI/2-.11
    rect=[(-PI,lower),(PI,lower),(PI,limit),(-PI,limit)]
    patches=[(subdivide(p),m,*v) for p,m,*v in patches]
    voids=[subdivide(p) for p in voids]
    constraints=patches+[(p,'_void') for p in voids]
    def valid(p):return -PI-1e-6<=p[0]<=PI+1e-6 and lower-1e-6<=p[1]<=limit+1e-6 and not any(inside(p,v) for v in voids)
    def clear(p):return min(distseg(p,a,b) for poly,*_ in constraints for a,b in zip(poly,poly[1:]+poly[:1]))>.026
    points=[]
    for i in range(1,lat):
        lam=-PI/2+PI*i/lat
        for j in range(lon+1):
            p=(-PI+2*PI*j/lon,lam)
            if valid(p) and clear(p) and not any(v and inside(p,poly) for poly,m,*v in patches):points.append(p)
    points.extend((-PI+2*PI*j/lon,limit) for j in range(lon+1))
    points.extend((-PI+2*PI*j/lon,lower) for j in range(lon+1) if valid((-PI+2*PI*j/lon,lower)))
    for poly,m,*offset in patches:
        if offset and offset[0]>=.002:
            points.append(tuple(sum((Vector(p) for p in poly),Vector((0,0)))/len(poly)))
    vv,ff,mm=tess(rect,constraints,points)
    keep=[i for i,face in enumerate(ff) if mm[i]!='_void']
    ff=[ff[i] for i in keep];mm=[mm[i] or base for i in keep]
    used=sorted({i for f in ff for i in f});remap={v:i for i,v in enumerate(used)}
    vv=[vv[i] for i in used];ff=[tuple(remap[i] for i in f) for f in ff]
    edges=Counter(tuple(sorted((a,b))) for f in ff for a,b in zip(f,f[1:]+f[:1]))
    boundary=[e for e,n in edges.items() if n==1]
    bverts=sorted({i for e in boundary for i in e});bi={old:i for i,old in enumerate(bverts)}
    iv=[vv[i] for i in bverts];ie=[(bi[a],bi[b]) for a,b in boundary]
    for i in range(1,lat):
        lam=-PI/2+PI*i/lat
        for j in range(19):
            p=(-PI+2*PI*j/18,lam)
            if valid(p) and min(distseg(p,vv[a],vv[b]) for a,b in boundary)>.025:iv.append(Vector(p))
    iv,_,iff,*_=delaunay_2d_cdt(iv,ie,[],1,1e-7)
    iff=[tuple(f) for f in iff if valid(sum((iv[i] for i in f),Vector((0,0)))/3)]
    def position(p,inner=False):
        phi,lam=p;x=math.sin(phi)*math.cos(lam);y=math.cos(phi)*math.cos(lam);z=math.sin(lam)
        def surface(ph,la):
            xx=math.sin(ph)*math.cos(la);yy=math.cos(ph)*math.cos(la);zz=math.sin(la)
            return Vector(mapper(ph,la,xx,yy,zz,Vector((c[0]+outer_r[0]*xx,c[1]+outer_r[1]*yy,c[2]+outer_r[2]*zz))))
        q=surface(phi,lam)
        dp=surface(phi+.0001,lam)-surface(phi-.0001,lam)
        dl=surface(phi,lam+.0001)-surface(phi,lam-.0001)
        normal=dl.cross(dp).normalized()
        if inner:
            q-=normal*.012
        if not inner:
            depth=0
            for poly,m,*v in patches:
                if v and (inside(p,poly) or min(distseg(p,a,b) for a,b in zip(poly,poly[1:]+poly[:1]))<1e-6):depth=v[0]
            lift=max([dome_height(x,z,s) for s in domes] or [0]) if y>0 else 0
            # Optical depths identify constrained rings, not recessed holes.
            if lift>0:q+=normal*lift
            elif depth:q-=normal*depth
        return tuple(q)
    s=Skin(k,name);s.v=[position(p) for p in vv]+[position(p,True) for p in iv]
    s.f=ff+[tuple(i+len(vv) for i in reversed(f)) for f in iff]
    s.m=mm+[base]*len(iff)
    imap={(round(p.x,6),round(p.y,6)):i+len(vv) for i,p in enumerate(iv)}
    for a,b in boundary:
        pa,pb=vv[a],vv[b]
        seam=abs(abs(pa.x)-PI)<1e-6 and abs(abs(pb.x)-PI)<1e-6
        top=abs(pa.y-limit)<1e-6 and abs(pb.y-limit)<1e-6
        if seam or top:continue
        aa=imap[(round(pa.x,6),round(pa.y,6))];bb=imap[(round(pb.x,6),round(pb.y,6))]
        s.face((a,b,bb,aa),base)
    # Two independent crown fans, one on each side of the finite armor sheet.
    for inner,params,offset in [(False,vv,0),(True,iv,len(vv))]:
        ids=sorted([i+offset for i,p in enumerate(params) if abs(p.y-limit)<1e-6],key=lambda i:params[i-offset].x)
        r=inner_r if inner else outer_r
        pole=mapper(0,PI/2,0,0,1,Vector((c[0],c[1],c[2]+r[2])))
        idx=s.ring([pole])[0]
        for a,b in zip(ids,ids[1:]):s.face((a,b,idx) if not inner else (b,a,idx),base)
    return s.object()


def fit_lateral(parts, parents, side, gap=.007):
    """Seat a rigid group without changing any mutual clearances or its shape."""
    def geometry(ob):
        ob.data.calc_loop_triangles()
        return [v.co.copy() for v in ob.data.vertices],[tuple(t.vertices) for t in ob.data.loop_triangles]
    parent_data=[geometry(ob) for ob in parents]
    parent_trees=[BVHTree.FromPolygons(v,f,all_triangles=True) for v,f in parent_data]
    children=[geometry(ob) for ob in parts]
    def clear(offset):
        delta=Vector((side*offset,0,0))
        for vv,ff in children:
            moved=[v+delta for v in vv];tree=BVHTree.FromPolygons(moved,ff,all_triangles=True)
            for (pv,pf),pt in zip(parent_data,parent_trees):
                if tree.overlap(pt):return False
                if min(pt.find_nearest(v)[3] for v in moved)<gap:return False
        return True
    lo,hi=0,.20
    assert clear(hi)
    if clear(0):
        lo,hi=-.10,0
        if clear(lo):lo=-.20
    for _ in range(24):
        mid=(lo+hi)/2
        if clear(mid):hi=mid
        else:lo=mid
    for ob in parts:
        for v in ob.data.vertices:v.co.x+=side*hi
        ob.data.update()
    return hi


def crawler_cowl(k,name,base,cy=-.24,cz=.375,n=32):
    """Hollow ellipsoidal crawler helmet, clipped on a true 45-degree rear plane.

    Each front socket wall closes on its own parallel plane. The sphere remains
    inside a real cavity, while the lower/rear hemisphere protrudes naturally.
    """
    def half(r,cut):
        skin=Skin(k,name);loops=[];rx,ry,rz=r
        axis=Vector((0,ry,rz)).normalized();u=Vector((1,0,0));v=axis.cross(u)
        for i in range(5):
            theta=PI*i/8
            if i==0:directions=[axis]
            else:directions=[axis*math.cos(theta)+(u*math.cos(2*PI*j/n)+v*math.sin(2*PI*j/n))*math.sin(theta) for j in range(n)]
            loops.append(skin.ring([(rx*d.x,cy+ry*d.y,cz+rz*d.z) for d in directions]))
        rear=[skin.v[j] for j in loops[-1]]
        for aa,bb in zip(loops,loops[1:]):skin.bridge(aa,bb,base)
        bm=bmesh.new();verts=[bm.verts.new(p) for p in skin.v]
        for face in skin.f:bm.faces.new([verts[j] for j in face])
        bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=1e-7,
            plane_co=(0,cut,0),plane_no=(0,1,0),clear_outer=True,clear_inner=False)
        front=[e for e in bm.edges if e.is_boundary and all(abs(q.co.y-cut)<2e-6 for q in e.verts)]
        caps=bmesh.ops.holes_fill(bm,edges=front,sides=0)['faces']
        if caps:bmesh.ops.poke(bm,faces=caps,center_mode='MEAN_WEIGHTED')
        wire=[e for e in bm.edges if not e.link_faces]
        if wire:bmesh.ops.delete(bm,geom=wire,context='EDGES')
        loose=[v for v in bm.verts if not v.link_faces]
        if loose:bmesh.ops.delete(bm,geom=loose,context='VERTS')
        bm.verts.ensure_lookup_table();bm.verts.index_update()
        coords=[tuple(v.co) for v in bm.verts];faces=[tuple(v.index for v in f.verts) for f in bm.faces]
        indices=[min(range(len(coords)),key=lambda j:(Vector(coords[j])-Vector(p)).length_squared) for p in rear]
        assert all((Vector(coords[j])-Vector(p)).length<1e-5 for j,p in zip(indices,rear))
        bm.free();return coords,faces,indices
    ov,of,oi=half((.350,.480,.340),.084)
    iv,iff,ii=half((.334,.464,.324),.066)
    skin=Skin(k,name);skin.v=ov+iv;skin.f=of+[tuple(i+len(ov) for i in reversed(f)) for f in iff];skin.m=[base]*len(skin.f)
    skin.bridge(oi,[i+len(ov) for i in ii],base)
    return skin.object()
