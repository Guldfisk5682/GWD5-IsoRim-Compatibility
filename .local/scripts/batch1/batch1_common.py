"""Batch 1 closed mesh recipes. Blender authoring: +X right, +Y aim, +Z up.

Materials on armor and weapon panels are integrated face inlays, never decals.
All exports go through this repository's iso_export.py.
"""
import math
import sys
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector, Matrix
from mathutils.geometry import delaunay_2d_cdt

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / '.local/tools'))
from iso_export import (clear_scene, make_materials, write_mtl, export_obj_clean,
                        finalize_and_validate, save_manifest, blender_to_isorim_pivot)

IVORY = (.905, .895, .850)
COMMON = dict(shell=IVORY, shade=(.775,.770,.730), faction=IVORY,
              dark=(.215,.225,.235), under=(.145,.155,.165),
              visor=(.085,.095,.105), steel=(.54,.55,.55),
              hub=(.62,.63,.61), pack=(.42,.44,.43), pack_dark=(.29,.31,.30),
              lime=(.85,.91,.20), cyan=(.62,.86,.88), red=(.80,.075,.065),
              blade=(.84,.85,.84), blade_edge=(.64,.66,.65),
              taupe=(.59,.545,.485), gun_dark=(.235,.225,.215),
              olive=(.48,.52,.43), gold=(1.,.79,.015), orange=(1.,.40,.015),
              core=(1.,.64,.015), guide=(.60,.61,.59))
GLOW_CHANNELS={'cyan','red','lime','gold','orange','core'}
def material_name(family,suffix): return ('glow_' if suffix in GLOW_CHANNELS else '')+family+'_'+suffix

def inside(p, poly):
    x,y = p; result = False
    for a,b in zip(poly, poly[1:]+poly[:1]):
        if (a[1]>y)!=(b[1]>y) and x < (b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:
            result = not result
    return result

def circle(cx,cy,rx,ry=None,n=12):
    ry = rx if ry is None else ry
    return [(cx+rx*math.cos(i*math.tau/n), cy+ry*math.sin(i*math.tau/n)) for i in range(n)]

def rect(a,b,c,d):
    return [(a,c),(b,c),(b,d),(a,d)]

def stroke(points, width):
    """Mitered closed outline for an open, constant-width circuit or vent stroke."""
    out=[[],[]]
    for i,p in enumerate(points):
        t=Vector(points[min(i+1,len(points)-1)])-Vector(points[max(0,i-1)])
        t.normalize(); n=Vector((-t.y,t.x))*width/2
        for k,s in enumerate((1,-1)):
            out[k].append(tuple(Vector(p)+s*n))
    return out[0]+list(reversed(out[1]))

def inset(poly, amount):
    poly=list(poly)
    area=sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(poly,poly[1:]+poly[:1]))
    if area<0: poly.reverse()
    out=[]
    for i,p in enumerate(poly):
        a=Vector(poly[i-1]); b=Vector(p); c=Vector(poly[(i+1)%len(poly)])
        e1=(b-a).normalized(); e2=(c-b).normalized()
        n1=Vector((-e1.y,e1.x)); n2=Vector((-e2.y,e2.x))
        bis=n1+n2
        if bis.length<1e-7: bis=n1
        bis.normalize()
        out.append(tuple(b+bis*amount/max(.32,bis.dot(n1))))
    return out

class Surface:
    def __init__(self, family):
        self.family=family; self.vertices=[]; self.faces=[]; self.face_materials=[]
        self.cache={}
    def vertex(self,p):
        p=tuple(float(x) for x in p)
        key=tuple(round(x,8) for x in p)
        if key not in self.cache:
            self.cache[key]=len(self.vertices); self.vertices.append(p)
        return self.cache[key]
    def ring(self,points): return [self.vertex(p) for p in points]
    def face(self,inds,mat):
        self.faces.append(tuple(inds)); self.face_materials.append(material_name(self.family,mat))
    def bridge(self,a,b,mat):
        for i in range(len(a)):
            j=(i+1)%len(a); self.face((a[i],a[j],b[j],b[i]),mat)
    def cap(self,ring,p,mat):
        v=self.vertex(p)
        for i in range(len(ring)): self.face((ring[i],ring[(i+1)%len(ring)],v),mat)
    def loft(self,rings,start,end,mats):
        rings=[self.ring(r) for r in rings]
        self.cap(rings[0],start,mats[0])
        for i,(a,b) in enumerate(zip(rings,rings[1:])): self.bridge(a,b,mats[min(i+1,len(mats)-1)])
        self.cap(rings[-1],end,mats[-1])
    def egg(self,c,r,mat='shell',n=16,latitudes=(-65,-40,-15,15,40,65),power=1.):
        cx,cy,cz=c; rx,ry,rz=r
        def sp(x): return math.copysign(abs(x)**power,x)
        rings=[]
        for ld in latitudes:
            a=math.radians(ld); cl=math.cos(a); sl=math.sin(a)
            rings.append([(cx+rx*sp(cl*math.cos(t*math.tau/n)),cy+ry*sp(cl*math.sin(t*math.tau/n)),cz+rz*sp(sl)) for t in range(n)])
        self.loft(rings,(cx,cy,cz-rz),(cx,cy,cz+rz),[mat]*(len(rings)+1))
    def tube(self,start,end,r,mat,n=8,r_end=None):
        a=Vector(start); b=Vector(end); d=(b-a).normalized()
        side=d.cross(Vector((0,0,1)) if abs(d.z)<.95 else Vector((0,1,0))).normalized()
        other=d.cross(side).normalized(); r_end=r if r_end is None else r_end
        rings=[]
        for p,rr in ((a,r),(b,r_end)):
            rings.append([p+rr*(math.cos(t*math.tau/n)*side+math.sin(t*math.tau/n)*other) for t in range(n)])
        self.loft(rings,a,b,[mat]*3)
    def disc(self,c,axis,r,depth,ring_mat='dark',core='hub',n=12):
        c=Vector(c); a=Vector(axis).normalized()
        u=a.cross(Vector((0,0,1)) if abs(a.z)<.95 else Vector((0,1,0))).normalized(); v=a.cross(u)
        rings=[]
        for rr,dd in ((r,-depth/2),(r,depth*.15),(r*.76,depth/2)):
            rings.append([c+a*dd+rr*(u*math.cos(t*math.tau/n)+v*math.sin(t*math.tau/n)) for t in range(n)])
        self.loft(rings,c-a*depth/2,c+a*depth/2,[ring_mat,ring_mat,ring_mat,core])
    def panel_cap(self,perimeter,markings,point,mat):
        """Constrained triangulation shares cap vertices with the slab's side rim."""
        verts=[]; edges=[]
        for poly in [perimeter]+[p for p,m in markings]:
            offset=len(verts); verts.extend(Vector(p) for p in poly)
            edges.extend((offset+i,offset+(i+1)%len(poly)) for i in range(len(poly)))
        vv,ee,ff,_,_,_=delaunay_2d_cdt(verts,edges,[],0,1e-8)
        ids=[self.vertex(point(p)) for p in vv]
        for f in ff:
            center=sum((vv[i] for i in f),Vector((0.,0.)))/len(f)
            if not inside(center,perimeter): continue
            color=mat
            for poly,m in markings:
                if inside(center,poly): color=m
            self.face([ids[i] for i in f],color)
        # Constraints can split a perimeter edge. Return those stations so the
        # chamfer has identical topology and cannot acquire cap T-junctions.
        border=[]
        for j,a in enumerate(perimeter):
            a=Vector(a); b=Vector(perimeter[(j+1)%len(perimeter)]); d=b-a
            ts=[]
            for p in vv:
                t=(p-a).dot(d)/d.length_squared
                if -.000001<=t<.999999 and (p-a-d*t).length<.000001:
                    ts.append(max(0.,t))
            for t in sorted(set(round(t,7) for t in ts)): border.append((j,t))
        return border
    def slab(self,poly,a0,a1,mat,bevel=.012,markings=(),axis='x',side_mat=None):
        """Beveled extruded silhouette; all painted details are shared, flush cap faces."""
        poly=inset(poly,0); inner=inset(poly,bevel*.65)
        def pt(a,p):
            if axis=='x': return (a,p[0],p[1])
            if axis=='y': return (p[0],a,p[1])
            return (p[0],p[1],a)
        border=self.panel_cap(inner,list(markings),lambda p:pt(a0,p),mat)
        self.panel_cap(inner,list(markings),lambda p:pt(a1,p),mat)
        def expand(pp):
            return [Vector(pp[j]).lerp(Vector(pp[(j+1)%len(pp)]),t) for j,t in border]
        inner=expand(inner); poly=expand(poly)
        bands=([(a0,inner),(a0+bevel,poly),(a1-bevel,poly),(a1,inner)] if bevel>0 else [(a0,inner),(a1,inner)])
        rr=[self.ring(pt(a,p) for p in pp) for a,pp in bands]
        for a,b in zip(rr,rr[1:]): self.bridge(a,b,side_mat or mat)
    def object(self,name,mats):
        mesh=bpy.data.meshes.new(name); mesh.from_pydata(self.vertices,[],self.faces)
        slots={m:i for i,m in enumerate(dict.fromkeys(self.face_materials))}
        for m in slots: mesh.materials.append(mats[m])
        for p,m in zip(mesh.polygons,self.face_materials): p.material_index=slots[m]
        obj=bpy.data.objects.new(name,mesh); bpy.context.collection.objects.link(obj)
        return obj

def palette(family): return {material_name(family,k):v for k,v in COMMON.items()}

def entry(obj,motion,pivot=(0,0,0),parent=None,weapon=None):
    result=dict(model='Models/'+obj.name+'.obj',motion=motion,pivot=blender_to_isorim_pivot(pivot))
    if parent: result['parent']=parent
    if weapon: result['weapon']=weapon
    return result

def bounds(stats):
    return {a:[min(s['bounds_blender'][a][0] for s in stats),max(s['bounds_blender'][a][1] for s in stats)] for a in ('x','y_north','z_up')}

def fuse_components(obj):
    """Fuse touching mechanical solids, preserving every visible material face.

    Removing hidden interior skins prevents their expanded outlines from
    showing through the white armor beside the drive roller.
    """
    sys.path.insert(0,str(ROOT/'.local/tools/_deps'))
    import numpy as np
    import manifold3d as md
    finalize_and_validate(obj,clamp_ground=False);obj.data.calc_loop_triangles()
    grouped={}
    for t in obj.data.loop_triangles:
        grouped.setdefault(obj.data.polygons[t.polygon_index].material_index,[]).append(tuple(t.vertices))
    first=md.Manifold.reserve_ids(len(grouped));ids=[];runs=[0];faces=[];materials={}
    for i,(mat,ff) in enumerate(grouped.items()):
        ids.append(first+i);materials[first+i]=obj.data.materials[mat];faces.extend(ff);runs.append(len(faces)*3)
    solid=md.Manifold(md.Mesh(np.array([tuple(v.co) for v in obj.data.vertices],dtype=np.float32),np.array(faces,dtype=np.uint32),
        run_index=np.array(runs,dtype=np.uint32),run_original_id=np.array(ids,dtype=np.uint32)))
    assert solid.status()==md.Error.NoError,(obj.name,solid.status())
    chunks=solid.decompose();solid=chunks[0]
    for chunk in chunks[1:]:solid=solid+chunk
    mesh=solid.simplify(.0001).to_mesh();data=bpy.data.meshes.new(obj.name+'_solid')
    data.from_pydata(mesh.vert_properties[:,:3].tolist(),[],mesh.tri_verts.tolist());slots={}
    for run,mid in enumerate(mesh.run_original_id):
        mat=materials[mid]
        if mat.name not in slots:slots[mat.name]=len(data.materials);data.materials.append(mat)
        for j in range(mesh.run_index[run]//3,mesh.run_index[run+1]//3):data.polygons[j].material_index=slots[mat.name]
    obj.data=data
    return obj

def finish(objects,pal,mtl,manifest_name,body,parts,faction,preview=None,extra=None,ground_required=True):
    model_dir=ROOT/'Models'; model_dir.mkdir(exist_ok=True)
    for ob in bpy.context.scene.objects:
        ob.hide_viewport=False; ob.hide_render=False; ob.hide_set(False)
    stats=[]
    for o in objects:
        s=finalize_and_validate(o,clamp_ground=False)
        o.data.calc_loop_triangles()
        s['zero_area_faces']=sum(1 for t in o.data.loop_triangles if t.area<1e-10)
        if s['non_manifold_edges']:
            bm=bmesh.new(); bm.from_mesh(o.data)
            print('BAD_EDGES',[(tuple(e.verts[0].co),tuple(e.verts[1].co),len(e.link_faces)) for e in bm.edges if not e.is_manifold][:24])
            bm.free()
        assert s['non_manifold_edges']==0 and s['zero_area_faces']==0 and s['volume']>0,s
        if ground_required: assert s['bounds_blender']['z_up'][0]>=-.00001,s
        stats.append(s)
        export_obj_clean(o,str(model_dir/(o.name+'.obj')),mtl)
        print('PART',s)
    # Exporter may overwrite a same-stem .mtl, so write the shared palette LAST.
    write_mtl(str(model_dir/mtl),pal,comment='GWD5 Batch 1: self-contained palette; sRGB Kd; integrated faction inlays')
    manifest=dict(model_dir=str(model_dir),mtl=mtl,smoothShading=True,
                  factionMaterials=faction,body='Models/'+body.name+'.obj',parts=parts,
                  stats=stats,total_triangles=sum(s['triangles'] for s in stats),bounds_blender=bounds(stats),
                  preview=dict(outline_mode='isorim',**(preview or {})))
    if extra: manifest.update(extra)
    save_manifest(str(HERE/('manifest_'+manifest_name+'.json')),manifest)
    visible=set(objects)
    alternatives=[p for p in parts if p.get('motion')=='weapon']
    if len(alternatives)>1:
        active=Path(alternatives[0]['model']).stem
        visible={ob for ob in visible if not any(Path(p['model']).stem==ob.name and ob.name!=active for p in alternatives)}
    for ob in bpy.context.scene.objects:
        ob.hide_render=ob not in visible; ob.hide_set(ob not in visible)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/(manifest_name+'.blend')))
    return manifest

def standalone(source,name,mtl,pal,family):
    """Exact mounted geometry, excluding tagged mount; +X barrel for ground gear."""
    obj=source.copy(); obj.data=source.data.copy(); obj.name=name
    bpy.context.collection.objects.link(obj)
    # Mounted aim +Y -> dropped +X. The guide's side faces remain vertical;
    # IsoRim layFlat rotates it to its shelf/ground plane at runtime.
    coords=[v.co.copy() for v in obj.data.vertices]
    cx=(min(p.x for p in coords)+max(p.x for p in coords))/2
    cy=(min(p.y for p in coords)+max(p.y for p in coords))/2
    cz=(min(p.z for p in coords)+max(p.z for p in coords))/2
    zz=max(p.z for p in coords)-min(p.z for p in coords)
    for v in obj.data.vertices:
        x,y,z=v.co; v.co=(y-cy,-(x-cx),z-cz)
    return finish([obj],pal,mtl,name,obj,[],[],preview={'front_ortho_scale':1.8,'head_target':(0,0,0),'head_ortho_scale':1.5},
                  extra={'centered_weapon':True},ground_required=False)
