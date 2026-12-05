"""V3 analytic skins, integral optical bevels, cambered panels and curved joints.

Every helper produces actual closed geometry. No layered optical decals, custom
OBJ normals or preview-only smoothing is used to conceal coarse geometry.
"""
from geometry import *
from mathutils.bvhtree import BVHTree

class Skin:
    def __init__(self,k,name):self.k=k;self.name=name;self.v=[];self.f=[];self.m=[]
    def ring(self,coords):
        out=list(range(len(self.v),len(self.v)+len(coords)));self.v.extend(tuple(p) for p in coords);return out
    def face(self,ids,mat):self.f.append(tuple(ids));self.m.append(mat)
    def bridge(self,a,b,mat):
        if len(a)==1:
            for j in range(len(b)):self.face((a[0],b[j],b[(j+1)%len(b)]),mat(j) if callable(mat) else mat)
        elif len(b)==1:
            for j in range(len(a)):self.face((a[j],b[0],a[(j+1)%len(a)]),mat(j) if callable(mat) else mat)
        else:
            for j in range(len(a)):self.face((a[j],a[(j+1)%len(a)],b[(j+1)%len(b)],b[j]),mat(j) if callable(mat) else mat)
    def object(self):return self.k.mesh(self.name,self.v,self.f,self.m)

def loft(k,name,profiles,base,n=32,axis='Y'):
    """Profiles along Y or X: (axis coordinate, radius1, radius2, height, material)."""
    s=Skin(k,name);rings=[]
    for t,r1,r2,z,*_ in profiles:
        if r1==0 and r2==0:rings.append(s.ring([(0,t,z) if axis=='Y' else (t,0,z)]));continue
        coords=[]
        for j in range(n):
            a=2*PI*j/n
            coords.append((r1*math.cos(a),t,z+r2*math.sin(a)) if axis=='Y' else (t,r1*math.cos(a),z+r2*math.sin(a)))
        rings.append(s.ring(coords))
    if len(rings[0])>1:s.face(tuple(reversed(rings[0])),profiles[0][4] if len(profiles[0])>4 else base)
    for i,(a,b) in enumerate(zip(rings,rings[1:])):s.bridge(a,b,profiles[i][4] if len(profiles[i])>4 else base)
    if len(rings[-1])>1:s.face(rings[-1],profiles[-1][4] if len(profiles[-1])>4 else base)
    return s.object()

def ellipsoid(k,name,c,r,base,n=24,rings=10,warp=None):
    s=Skin(k,name);loops=[]
    for i in range(rings+1):
        a=-PI/2+PI*i/rings
        coords=[(c[0],c[1],c[2]+r[2]*math.sin(a))] if i in [0,rings] else [
            (c[0]+r[0]*math.cos(a)*math.cos(2*PI*j/n),c[1]+r[1]*math.cos(a)*math.sin(2*PI*j/n),c[2]+r[2]*math.sin(a)) for j in range(n)]
        if warp:coords=[warp(p) for p in coords]
        loops.append(s.ring(coords))
    for a,b in zip(loops,loops[1:]):s.bridge(a,b,base)
    return s.object()

def optic(cx,cz,rx,rz,n,base,rim,lens):
    """Projected circular/oval optic loops mapped exactly onto the curved front."""
    patches=[]
    for scale,mat,depth in [(1,base,0),(.88,rim,.001),(.73,lens,.0025)]:
        poly=[]
        for x,z in circle(cx,cz,rx*scale,rz*scale,n=n):
            assert x*x+z*z<.9999,(x,z)
            poly.append((math.atan2(x,math.sqrt(1-x*x-z*z)),math.asin(z)))
        patches.append((poly,mat,depth))
    return patches

def angular_skin(k,name,c,r,base,patches,lon=36,lat=18,mapper=None,extra_lat=(),flat_back=False,constraint_step=None):
    """Regular angular support plus constrained shared optical/paint loops.

    Latitude is bounded below the pole; true shared pole fans close both ends.
    This avoids the singular projected-circle boundary used by the old dome.
    """
    if constraint_step:
        refined=[]
        for poly,mat,*extra in patches:
            fine=[]
            for a,b in zip(poly,poly[1:]+poly[:1]):
                a,b=Vector(a),Vector(b);n=max(1,math.ceil((b-a).length/constraint_step))
                fine.extend(tuple(a.lerp(b,j/n)) for j in range(n))
            refined.append((fine,mat,*extra))
        patches=refined
    limit=PI/2-.11
    lats=sorted(set([-limit,limit]+[-PI/2+PI*i/lat for i in range(1,lat)]+list(extra_lat)))
    lats=[a for a in lats if -limit<=a<=limit]
    outer=[(-PI,-limit),(PI,-limit),(PI,limit),(-PI,limit)]
    points=[]
    for a in lats:
        for j in range(lon+1):
            p=(-PI+2*PI*j/lon,a)
            # Do not leave narrow triangles between a regular point and an optic loop.
            if any(offset and inside(p,poly) for poly,mat,*offset in patches):continue
            if min(distseg(p,a,b) for poly,*_ in patches for a,b in zip(poly,poly[1:]+poly[:1]))<.025:continue
            points.append(p)
    for poly,mat,*depth in patches:
        if depth and depth[0]>=.002:points.append(tuple(sum((Vector(p) for p in poly),Vector((0,0)))/len(poly)))
    vv,ff,mm=tess(outer,patches,points);coords=[]
    for p in vv:
        phi,lam=p;x=math.sin(phi)*math.cos(lam);z=math.sin(lam);y=math.cos(phi)*math.cos(lam)
        depth=0
        for poly,mat,*offset in patches:
            if offset and (inside(p,poly) or min(distseg(p,a,b) for a,b in zip(poly,poly[1:]+poly[:1]))<1e-6):depth=offset[0]
        point=(c[0]+r[0]*x,c[1]+(0 if flat_back and y<0 else r[1]*y)-depth*max(0,math.cos(phi)),c[2]+r[2]*z)
        if mapper:point=mapper(phi,lam,x,y,z,point)
        coords.append(point)
    s=Skin(k,name);s.v=coords;s.f=list(ff);s.m=[m or base for m in mm]
    # Cap the latitude boundaries with one exact pole each.
    for sign in [-1,1]:
        ids=sorted([i for i,p in enumerate(vv) if abs(p.y-sign*limit)<1e-6],key=lambda i:vv[i].x)
        pole=(c[0],c[1],c[2]+sign*r[2])
        if mapper:pole=mapper(0,sign*PI/2,0,0,sign,pole)
        pidx=s.ring([pole])[0]
        for a,b in zip(ids,ids[1:]):s.face((a,b,pidx),base)
    return s.object()

def projected_poly(poly,rear=False):
    # Parametric patch on a rear longitude interval, away from the seam at +/-pi.
    out=[]
    for x,z in poly:
        phi=math.atan2(x,math.sqrt(max(1e-8,1-x*x-z*z)))
        out.append((PI-phi if rear else phi,math.asin(max(-.99,min(.99,z)))))
    return out

def bezier_curve(points,t):
    p=[Vector(x) for x in points]
    return p[0]*(1-t)**3+p[1]*3*t*(1-t)**2+p[2]*3*t*t*(1-t)+p[3]*t**3

def claw(k,name,points,base,radius=.037,n=10,steps=10,ground=False):
    s=Skin(k,name);loops=[]
    ts=[i/steps for i in range(steps+1)]
    for i,t in enumerate(ts):
        c=bezier_curve(points,t)
        if i==steps:loops.append(s.ring([c]));continue
        tangent=(bezier_curve(points,min(t+.002,1))-bezier_curve(points,max(0,t-.002))).normalized()
        u=tangent.cross(Vector((0,1,0)))
        if u.length<.01:u=tangent.cross(Vector((1,0,0)))
        u.normalize();v=tangent.cross(u).normalized()
        taper=(1-t)**.62
        bulb=.82+.35*math.sin(min(t/.25,1)*PI/2)
        rr=radius*taper*bulb
        loops.append(s.ring([c+rr*(u*math.cos(2*PI*j/n)+v*math.sin(2*PI*j/n)) for j in range(n)]))
    s.face(tuple(reversed(loops[0])),base)
    for a,b in zip(loops,loops[1:]):s.bridge(a,b,base)
    ob=s.object()
    if ground:
        bottom=min(v.co.z for v in ob.data.vertices)
        for v in ob.data.vertices:v.co.z-=bottom
    return ob

def seat(child,parent,gap=.007,iterations=5,root_only=False):
    """Translate a distinct rigid part to a measured, positive socket clearance."""
    def data(ob):
        ob.data.calc_loop_triangles()
        return [v.co.copy() for v in ob.data.vertices],[tuple(t.vertices) for t in ob.data.loop_triangles]
    pv,pf=data(parent);tree=BVHTree.FromPolygons(pv,pf,all_triangles=True)
    for _ in range(iterations):
        best=min([(tree.find_nearest(v.co)[3],v.co.copy(),tree.find_nearest(v.co)[0]) for v in child.data.vertices],key=lambda t:t[0])
        d,point,target=best
        if abs(d-gap)<.0001:break
        delta=(target-point).normalized()*(d-gap)
        for v in child.data.vertices:
            weight=max(0,1-4*child.data.attributes['param_u'].data[v.index].value)**2 if root_only else 1
            v.co+=delta*weight
        child.data.update()

def panel(k,name,outer,mapper,thickness,base,patches=(),points=(),bevel=.07):
    center=sum((Vector(p) for p in outer),Vector((0,0)))/len(outer)
    inset=[tuple(Vector(p).lerp(center,bevel)) for p in outer]
    # Inset boundary makes a real continuous chamfer around every plate.
    vv,ff,mm=tess(outer,[(inset,base)]+list(patches),points)
    o=Vector(mapper(0,0));u=Vector(mapper(1,0))-o;v=Vector(mapper(0,1))-o;normal=u.cross(v).normalized()
    coords=[]
    for sign in [1,-1]:
        for p in vv:
            outer_d=min(distseg(p,a,b) for a,b in zip(outer,outer[1:]+outer[:1]))
            inner_d=min(distseg(p,a,b) for a,b in zip(inset,inset[1:]+inset[:1]))
            fraction=1 if inside(p,inset) else outer_d/max(outer_d+inner_d,1e-9)
            height=thickness*(.26+.74*fraction)/2
            coords.append(tuple(Vector(mapper(*p))+normal*sign*height))
    n=len(vv);faces=list(ff)+[tuple(i+n for i in reversed(f)) for f in ff];mats=[m or base for m in mm]*2
    from collections import Counter
    e=Counter(tuple(sorted((a,b))) for f in ff for a,b in zip(f,f[1:]+f[:1]))
    for (a,b),count in e.items():
        if count==1:faces.append((a,b,b+n,a+n));mats.append(base)
    ob=k.mesh(name,coords,faces,mats)
    attr=ob.data.attributes.new('param_u','FLOAT','POINT')
    for i in range(len(coords)):attr.data[i].value=vv[i%n].x
    return ob

def clean_native_slivers(ob):
    """Collapse only sub-pixel machined-edge slivers using the manifold link test."""
    bm=bmesh.new();bm.from_mesh(ob.data)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    for _ in range(48):
        tiny=[f for f in bm.faces if f.calc_area()<5.5e-7]
        if not tiny:break
        chosen=None
        for f in tiny:
            for edge in sorted(f.edges,key=lambda e:e.calc_length()):
                a,b=edge.verts
                aa={e.other_vert(a) for e in a.link_edges};bb={e.other_vert(b) for e in b.link_edges}
                if edge.is_manifold and len(aa&bb)==2:chosen=edge;break
            if chosen:break
        if not chosen:break
        bmesh.ops.collapse(bm,edges=[chosen],uvs=False)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(ob.data);bm.free();ob.data.update()
