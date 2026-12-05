"""Batch 3A solid surface kit. All markings share vertices with their host skin.

No texture dependencies, intersecting decals, booleans or subdivision modifiers.
Authoring axes: X right, Y forward/South, Z up. Export through iso_export only.
"""
import sys, math, json
from pathlib import Path
sys.dont_write_bytecode = True
import bpy, bmesh
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT/'.local/tools'))
from iso_export import clear_scene, make_materials, finalize_and_validate, export_obj_clean, write_mtl, save_manifest
PI=math.pi

def circle(cx,cy,rx,ry=None,n=12):
    ry=rx if ry is None else ry
    return [(cx+rx*math.cos(2*PI*i/n),cy+ry*math.sin(2*PI*i/n)) for i in range(n)]

def inside(p,poly):
    x,y=p; hit=False
    for a,b in zip(poly,poly[1:]+poly[:1]):
        if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:hit=not hit
    return hit

def distseg(p,a,b):
    p,a,b=Vector(p),Vector(a),Vector(b);d=b-a
    t=max(0,min(1,(p-a).dot(d)/max(d.length_squared,1e-12)))
    return (p-a-t*d).length

def stroke(path,width):
    # Mitered, closed ribbon; relief remains integral to the closed wing surface.
    ls=[];rs=[]
    for i,p in enumerate(path):
        prev=Vector(path[max(i-1,0)]);nxt=Vector(path[min(i+1,len(path)-1)])
        t=(nxt-prev).normalized();n=Vector((-t.y,t.x))*width/2
        ls.append(tuple(Vector(p)+n));rs.append(tuple(Vector(p)-n))
    return ls+rs[::-1]

def tess(outer,patches=(),points=()):
    vv=[];ee=[]
    for poly in [outer]+[p[0] for p in patches]:
        o=len(vv);vv.extend(Vector(p) for p in poly)
        ee.extend((o+i,o+(i+1)%len(poly)) for i in range(len(poly)))
    vv.extend(Vector(p) for p in points)
    v,e,f,*_=delaunay_2d_cdt(vv,ee,[],1,1e-7)
    faces=[];mats=[]
    for tri in f:
        c=sum((v[i] for i in tri),Vector((0,0)))/3
        if not inside(c,outer):continue
        mat=None
        for poly,material,*extra in patches:
            if inside(c,poly):mat=material
        faces.append(tuple(tri));mats.append(mat)
    used=sorted({i for face in faces for i in face});remap={old:new for new,old in enumerate(used)}
    return [v[i] for i in used],[tuple(remap[i] for i in face) for face in faces],mats

class Kit:
    def __init__(self,key,palette):
        clear_scene();self.key=key;self.palette=palette
        self.mats=make_materials(palette);self.objs=[];self.parts=[];self.stats=[]
    def mesh(self,name,verts,faces,materials):
        mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update()
        ob=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(ob)
        for m in self.mats.values():mesh.materials.append(m)
        keys=list(self.mats)
        if isinstance(materials,str):materials=[materials]*len(faces)
        for p,m in zip(mesh.polygons,materials):p.material_index=keys.index(m)
        self.objs.append(ob);return ob
    def solid_panel(self,name,outer,mapper,thickness,base,patches=(),points=()):
        vv,ff,mm=tess(outer,patches,points)
        # Surface normals defined by mapper's planar basis.
        o=Vector(mapper(0,0));u=Vector(mapper(1,0))-o;v=Vector(mapper(0,1))-o
        normal=u.cross(v).normalized();coords=[]
        for sign in [1,-1]:
            for p in vv:
                d=min(distseg(p,a,b) for a,b in zip(outer,outer[1:]+outer[:1]))
                puff=.36+.64*min(d/.085,1)
                relief=.0015 if any(inside(p,pp[0]) for pp in patches) else 0
                coords.append(tuple(Vector(mapper(*p))+normal*sign*(thickness*puff/2+relief)))
        n=len(vv);faces=list(ff)+[tuple(i+n for i in reversed(f)) for f in ff]
        materials=[m or base for m in mm]*2
        from collections import Counter
        edges=Counter(tuple(sorted((a,b))) for f in ff for a,b in zip(f,f[1:]+f[:1]))
        for (a,b),count in edges.items():
            if count==1:faces.append((a,b,b+n,a+n));materials.append(base)
        return self.mesh(name,coords,faces,materials)
    def ellipsoid(self,name,center,radii,base,front=(),back=(),segments=24,crown=0,back_flat=False,back_shape=None):
        verts=[];faces=[];mats=[]
        outer=circle(0,0,1,n=segments);allpatch=list(front)+list(back);points=[]
        for r,n in [(.30,8),(.60,16),(.83,20),(.96,segments)]:
            for p in circle(0,0,r,n=n):
                points.append(p)
        for poly,material,*extra in allpatch:
            if extra:
                points.append(tuple(sum((Vector(p) for p in poly),Vector((0,0)))/len(poly)))
        vv,ff,_=tess(outer,allpatch,points)
        for sign,patches in [(1,front),(-1,back)]:
            offset=len(verts)
            for p in vv:
                x,z=p;r2=x*x+z*z;depth=0
                for poly,material,*extra in patches:
                    if extra and inside(p,poly):
                        d=min(distseg(p,a,b) for a,b in zip(poly,poly[1:]+poly[:1]))
                        depth=extra[0]*min(1,d/.045)*.08
                edge=min(distseg(p,a,b) for a,b in zip(outer,outer[1:]+outer[:1]))<1e-6
                if edge and r2>1e-9:x,z=x/math.sqrt(r2),z/math.sqrt(r2)
                yy=0 if edge or (back_flat and sign<0) else radii[1]*math.sqrt(max(0,1-r2))+depth
                position=(center[0]+radii[0]*x,center[1]+sign*yy,
                    center[2]+radii[2]*z+crown*max(0,z)**6*max(0,1-x*x))
                if back_shape and sign<0:position=back_shape(x,z,position,edge)
                verts.append(position)
            for tri in ff:
                c=sum((vv[i] for i in tri),Vector((0,0)))/3;mat=base
                for poly,material,*extra in patches:
                    if inside(c,poly):mat=material
                faces.append(tuple(i+offset for i in tri));mats.append(mat)
        return self.mesh(name,verts,faces,mats)
    def tube(self,name,path,radii,mat,sides=6):
        verts=[]
        for i,p in enumerate(path):
            t=(Vector(path[min(i+1,len(path)-1)])-Vector(path[max(0,i-1)])).normalized()
            normal=t.cross(Vector((0,1,0)))
            if normal.length<.01:normal=t.cross(Vector((1,0,0)))
            normal.normalize();binormal=t.cross(normal).normalized()
            for j in range(sides):
                a=2*PI*j/sides;verts.append(tuple(Vector(p)+radii[i]*(math.cos(a)*normal+math.sin(a)*binormal)))
        faces=[tuple(range(sides-1,-1,-1))]
        for i in range(len(path)-1):
            faces.extend((i*sides+j,i*sides+(j+1)%sides,(i+1)*sides+(j+1)%sides,(i+1)*sides+j) for j in range(sides))
        faces.append(tuple((len(path)-1)*sides+j for j in range(sides)))
        return self.mesh(name,verts,faces,mat)
    def lathe(self,name,stations,mat,segments=16):
        # stations: y, radius_x, radius_z, center_z, material for following interval
        verts=[];faces=[];mm=[]
        for y,rx,rz,z,*_ in stations:
            verts.extend((rx*math.cos(2*PI*j/segments),y,z+rz*math.sin(2*PI*j/segments)) for j in range(segments))
        faces.append(tuple(range(segments-1,-1,-1)));mm.append(stations[0][4] if len(stations[0])>4 else mat)
        for i in range(len(stations)-1):
            for j in range(segments):
                faces.append((i*segments+j,i*segments+(j+1)%segments,(i+1)*segments+(j+1)%segments,(i+1)*segments+j))
                mm.append(stations[i][4] if len(stations[i])>4 else mat)
        faces.append(tuple((len(stations)-1)*segments+j for j in range(segments)));mm.append(mat)
        return self.mesh(name,verts,faces,mm)
    def export(self,label,thing,budget,faction,head_target,notes):
        # Each rigid visible shell is exported independently to make inter-piece
        # collision auditing meaningful. A grounded, hidden axis anchor is 12 tris.
        visible=list(self.objs)
        bpy.ops.mesh.primitive_cube_add(size=.006,location=(0,0,.003))
        anchor=bpy.context.object;anchor.name=self.key+'_anchor';anchor.data.materials.append(next(iter(self.mats.values())))
        bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
        self.objs=[anchor]+visible
        for i,ob in enumerate(self.objs):
            if ob.name.startswith('firefly_wing'):
                bm=bmesh.new();bm.from_mesh(ob.data)
                bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0011)
                bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=1e-5)
                bm.to_mesh(ob.data);bm.free();ob.data.update()
            st=finalize_and_validate(ob,clamp_ground=False)
            assert st['non_manifold_edges']==0,(ob.name,st)
            assert st['volume']>0 or i==0,(ob.name,st)
            export_obj_clean(ob,str(ROOT/'Models'/f'{ob.name}.obj'),self.key+'.mtl')
            st['model']='Models/'+ob.name+'.obj';self.stats.append(st)
            if i:
                self.parts.append(dict(model=st['model'],motion='upper' if i==1 else 'fixed',
                    pivot=[0,0,0],**({} if i==1 else {'parent':visible[0].name})))
        write_mtl(str(ROOT/'Models'/f'{self.key}.mtl'),self.palette,comment='Batch 3A original GWD5 sprite palette; no external textures')
        total=sum(s['triangles'] for s in self.stats)
        mf=dict(name=self.key,label=label,thingDef=thing,defName='R3D_GWD5_'+label,
            model_dir=str(ROOT/'Models'),mtl=self.key+'.mtl',body='Models/'+anchor.name+'.obj',
            parts=self.parts,stats=self.stats,total_triangles=total,triangle_budget=budget,
            factionMaterials=[faction] if faction else [],smoothShading=True,scale=1,outlineMinSize=.02,
            preview=dict(outline_mode='isorim',head_target=head_target,head_ortho_scale=.72),notes=notes)
        save_manifest(str(HERE/f'manifest_{self.key}.json'),mf)
        bpy.ops.wm.save_as_mainfile(filepath=str(HERE/(self.key+'.blend')))
        print('BATCH3A_BUILT',self.key,total,'budget',budget,flush=True)
        assert total<=budget,(self.key,total,budget)
        return mf

def rounded_prism(k,name,outline,zfunc,depth,material,bevel=.025,segments=1):
    """Full-thickness curved prism, explicit cap triangles and perimeter bevels."""
    support=[(0,0)]
    for i in range(3):
        a=-2*PI*i/3;support.append((-.42*math.sin(a),.42*math.cos(a)))
    vv,ff,_=tess(outline,points=support);n=len(vv)
    verts=[(x,y,sgn*depth/2) for sgn in [-1,1] for x,y in vv]
    faces=[tuple(reversed(t)) for t in ff]+[tuple(i+n for i in t) for t in ff]
    from collections import Counter
    edges=Counter(tuple(sorted((a,b))) for t in ff for a,b in zip(t,t[1:]+t[:1]))
    feature=set()
    for (a,b),count in edges.items():
        if count==1:
            faces.append((a,b,b+n,a+n))
            feature.update([tuple(sorted(q)) for q in [(a,b),(a+n,b+n),(a,a+n),(b,b+n)]])
    ob=k.mesh(name,verts,faces,material)
    bm=bmesh.new();bm.from_mesh(ob.data);bm.verts.ensure_lookup_table()
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    geom=[e for e in bm.edges if tuple(sorted(v.index for v in e.verts)) in feature]
    bmesh.ops.bevel(bm,geom=geom,offset=bevel,segments=segments,affect='EDGES',clamp_overlap=True)
    for vertex in bm.verts:vertex.co.z+=zfunc(vertex.co.x,vertex.co.y)
    bm.to_mesh(ob.data);bm.free();ob.data.update()
    return ob

def palette(key,faction=(.90,.89,.86)):
    return {key+'_shell':(.90,.89,.86),key+'_shade':(.71,.72,.69),
        key+'_dark':(.19,.20,.20),key+'_lens':(.085,.095,.095),
        key+'_rim':(.30,.32,.30),key+'_faction':faction}
