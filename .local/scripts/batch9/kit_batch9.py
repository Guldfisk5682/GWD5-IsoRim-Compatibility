"""Batch 9 closed solids. Blender X east, Y north, Z up; forward is -Y.

All shipping geometry is exported by the repository's iso_export module.
Native ObjLoader flips OBJ Z back to north. Cannon local forward is +X,
matching native TurretTop aim-90 and Batch 7.
"""
import sys
sys.dont_write_bytecode = True
from pathlib import Path
import math, json, hashlib
import bpy, bmesh
from mathutils import Vector, Matrix

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / '.local/renders/batch9'
sys.path.insert(0, str(ROOT / '.local/tools'))
from iso_export import clear_scene, make_materials, finalize_and_validate, export_obj_clean, write_mtl

def rgb(h): return tuple(int(h[i:i+2], 16)/255 for i in (0,2,4))
PALETTE = {k: rgb(v) for k,v in {
    'exo_armor':'C2C3B5', 'exo_edge':'AEAFA1', 'exo_high':'D4D4CA',
    'exo_dark':'34373C', 'exo_steel':'555960', 'exo_recess':'202328',
    'exo_lens':'16191B', 'exo_glint':'717779', 'exo_bronze':'8E7F6E',
    'exo_bronze_dark':'726456', 'exo_bronze_high':'AEA18D',
    'exo_rust':'74604D', 'exo_scorch':'51473E',
    'glow_thermal':'A62B36', 'glow_styx':'EE6A1A', 'exo_etch':'CFCD83',
    'glow_puzzle':'DFDD65'}.items()}
MATS = {}; STATS = {}
MAIN_HEIGHT = 4.64
# Source offsets are remapped onto physically separated horizontal shoulder decks.
MOUNTS = {'sub_l':(-2.45,3.20,4.14), 'sub_r':(2.45,3.20,4.14),
          'charge_l':(-2.52,.60,4.14), 'charge_r':(2.52,.60,4.14)}
LEG_RIG = {
    'lf':((-2.60,-1.50,0),(-.64278761,-.76604444)),
    'rf':((2.60,-1.50,0),(.64278761,-.76604444)),
    'lm':((-2.22,-.095,0),(-1,0)), 'rm':((2.22,-.095,0),(1,0)),
    'lh':((-1.784,1.575,0),(-.96592583,.25881905)),
    'rh':((1.784,1.575,0),(.96592583,.25881905))}

def reset():
    clear_scene(); MATS.update(make_materials(PALETTE)); OUT.mkdir(parents=True,exist_ok=True)
    for n,m in MATS.items():
        m.diffuse_color=(*PALETTE[n],1)
        s=m.node_tree.nodes.get('Principled BSDF')
        if n=='exo_lens':
            s.inputs['Roughness'].default_value=.19
            s.inputs['Specular IOR Level'].default_value=.38
        if n.startswith('glow_'):
            s.inputs['Emission Color'].default_value=s.inputs['Base Color'].default_value
            s.inputs['Emission Strength'].default_value=.45

def mesh(name,vs,fs,mat='exo_armor',fm=None):
    d=bpy.data.meshes.new(name); d.from_pydata(vs,[],fs); d.update()
    o=bpy.data.objects.new(name,d); bpy.context.collection.objects.link(o)
    for m in MATS.values(): d.materials.append(m)
    keys=list(MATS)
    for i,p in enumerate(d.polygons): p.material_index=keys.index(fm[i] if fm else mat)
    bm=bmesh.new();bm.from_mesh(d);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(d);bm.free()
    return o

def join(name,objects):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objects:o.select_set(True)
    bpy.context.view_layer.objects.active=objects[0];bpy.ops.object.join()
    o=objects[0];o.name=name
    o.data.transform(o.matrix_world);o.matrix_world=Matrix.Identity(4)
    return o

def clone(o,name,mat=None):
    c=o.copy();c.data=o.data.copy();c.name=name;bpy.context.collection.objects.link(c)
    if mat:c.data.transform(mat)
    return c

def slab(name,poly,lo,hi,mat='exo_armor',bevel=.05,edge='exo_edge'):
    n=len(poly);cx=sum(p[0] for p in poly)/n;cy=sum(p[1] for p in poly)/n
    def z(f,x,y):return f(x,y) if callable(f) else f
    if not bevel:
        vs=[(x,y,z(h,x,y)) for h in (lo,hi) for x,y in poly]
        fs=[tuple(reversed(range(n))),tuple(range(n,2*n))]
        fs += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
        return mesh(name,vs,fs,mat)
    vs=[]
    for j in range(4):
        for x,y in poly:
            dx,dy=cx-x,cy-y;l=math.hypot(dx,dy)
            if j in (0,3):x+=bevel*dx/l;y+=bevel*dy/l
            a,b=z(lo,x,y),z(hi,x,y)
            vs.append((x,y,(a,a+bevel,b-bevel,b)[j]))
    fs=[tuple(reversed(range(n)))];fm=[edge]
    for j in range(3):
        for i in range(n):
            fs.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
            fm.append(edge if j<2 else mat)
    fs.append(tuple(range(3*n,4*n)));fm.append(mat)
    return mesh(name,vs,fs,mat,fm)

def box(name,c,d,mat='exo_armor',bevel=.035,cut=.13):
    x,y,z=c;w,l,h=d;a=w/2;b=l/2;k=min(w,l)*cut
    poly=[(-a+k,-b),(a-k,-b),(a,-b+k),(a,b-k),(a-k,b),(-a+k,b),(-a,b-k),(-a,-b+k)]
    poly=[(x+u,y+v) for u,v in poly]
    return slab(name,poly,z-h/2,z+h/2,mat,min(bevel,h*.24),
                'exo_edge' if mat in ('exo_armor','exo_high') else mat)

def rect(name,c,d,mat='exo_dark'):
    x,y,z=c;w,l,h=d
    return slab(name,[(x-w/2,y-l/2),(x+w/2,y-l/2),(x+w/2,y+l/2),(x-w/2,y+l/2)],z-h/2,z+h/2,mat,0)

def radial(name,c,stations,mat='exo_dark',n=12,axis=(0,0,1),rm=None):
    ax=Vector(axis).normalized();c=Vector(c);u=ax.cross(Vector((0,1,0)))
    if u.length<.1:u=ax.cross(Vector((1,0,0)))
    u.normalize();v=ax.cross(u)
    vs=[tuple(c+ax*t+r*(u*math.cos(math.tau*i/n)+v*math.sin(math.tau*i/n))) for t,r in stations for i in range(n)]
    fs=[tuple(reversed(range(n)))];fm=[mat]
    for j in range(len(stations)-1):
        for i in range(n):fs.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i));fm.append(rm[j] if rm else mat)
    fs.append(tuple(range((len(stations)-1)*n,len(stations)*n)));fm.append(mat)
    return mesh(name,vs,fs,mat,fm)

def cyl(name,c,r,h,mat='exo_dark',n=10,axis=(0,0,1),bevel=.025):
    q=min(bevel,h*.22,r*.22)
    s=[(-h/2,r-q),(-h/2+q,r),(h/2-q,r),(h/2,r-q)] if q else [(-h/2,r),(h/2,r)]
    return radial(name,c,s,mat,n,axis)

def ring(name,c,outer,inner,h,mat='exo_steel',n=16,axis=(0,0,1)):
    # Closed annulus; no capped solid hiding a second overlapping axle.
    ax=Vector(axis).normalized();c=Vector(c);u=ax.cross(Vector((0,1,0)))
    if u.length<.1:u=ax.cross(Vector((1,0,0)))
    u.normalize();v=ax.cross(u)
    vs=[tuple(c+ax*t+r*(u*math.cos(math.tau*i/n)+v*math.sin(math.tau*i/n)))
        for r,t in [(outer,-h/2),(outer,h/2),(inner,h/2),(inner,-h/2)] for i in range(n)]
    fs=[(j*n+i,j*n+(i+1)%n,((j+1)%4)*n+(i+1)%n,((j+1)%4)*n+i) for j in range(4) for i in range(n)]
    return mesh(name,vs,fs,mat)

def tube(name,a,b,r,bore,mat='exo_steel',n=8):
    a=Vector(a);b=Vector(b);ax=(b-a).normalized();l=(b-a).length
    return radial(name,a,[(0,r*.93),(l-.045,r),(l,r*.95),(l,bore),(l-.14,bore)],mat,n,ax,
                  [mat,mat,mat,'exo_recess'])

def sweep(name,stations,mat='exo_armor',n=8,face_mats=None):
    # Sweep in XZ, with independent across width and in-plane thickness.
    vs=[]
    for j,(x,z,width,thick) in enumerate(stations):
        a=Vector((stations[max(0,j-1)][0],0,stations[max(0,j-1)][1]))
        b=Vector((stations[min(len(stations)-1,j+1)][0],0,stations[min(len(stations)-1,j+1)][1]))
        t=(b-a).normalized();normal=Vector((-t.z,0,t.x))
        for i in range(n):
            q=math.tau*(i+.5)/n
            vs.append(tuple(Vector((x,0,z))+Vector((0,math.cos(q)*width/2,0))+normal*(math.sin(q)*thick/2)))
    fs=[tuple(reversed(range(n)))];fm=['exo_edge' if mat=='exo_armor' else mat]
    for j in range(len(stations)-1):
        for i in range(n):
            fs.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
            fm.append((face_mats or [mat]*n)[i])
    fs.append(tuple(range((len(stations)-1)*n,len(stations)*n)));fm.append(mat)
    return mesh(name,vs,fs,mat,fm)

def pipe(name,points,r=.12,n=8,ribs=True):
    vs=[];fs=[];fm=[];expanded=[];previous_u=None
    for j in range(len(points)-1):
        a,b=Vector(points[j]),Vector(points[j+1])
        for k in range(4 if ribs else 1):
            t=k/(4 if ribs else 1);expanded.append((a.lerp(b,t),r*(1.12 if k%2 else .9)))
    expanded.append((Vector(points[-1]),r*.9))
    for j,(p,radius) in enumerate(expanded):
        a=expanded[max(0,j-1)][0];b=expanded[min(len(expanded)-1,j+1)][0]
        axis=(b-a).normalized()
        # Parallel-transport the section frame through the curved return.
        # Rebuilding cross(X) at every station twists a tube near an X tangent.
        u=previous_u-axis*previous_u.dot(axis) if previous_u is not None else axis.cross(Vector((1,0,0)))
        if u.length<.01:u=axis.cross(Vector((0,1,0)))
        u.normalize();v=axis.cross(u)
        previous_u=u.copy()
        vs.extend(tuple(p+radius*(u*math.cos(i*math.tau/n)+v*math.sin(i*math.tau/n))) for i in range(n))
    fs.append(tuple(reversed(range(n))));fm.append('exo_dark')
    for j in range(len(expanded)-1):
        for i in range(n):fs.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i));fm.append('exo_steel' if j%2 else 'exo_dark')
    fs.append(tuple(range((len(expanded)-1)*n,len(expanded)*n)));fm.append('exo_dark')
    return mesh(name,vs,fs,'exo_steel',fm)

def optic(name,c,r):
    return radial(name,c,[(0,r),(.055,r*1.04),(.15,r*.90),(.22,r*.62),(.245,r*.16)],
                  'exo_lens',10,(0,-1,0),['exo_dark','exo_lens','exo_lens','exo_lens'])

def export(o,stem,group):
    s=finalize_and_validate(o,clamp_ground=False)
    assert s['non_manifold_edges']==0 and s['volume']>0,(stem,s)
    # recalc_face_normals establishes consistency but mirrored, disconnected
    # manufactured components each need their own signed-volume orientation.
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces))
    unseen=set(bm.faces);repaired=0
    while unseen:
        f=unseen.pop();group_faces={f};stack=[f]
        while stack:
            for e in stack.pop().edges:
                for q in e.link_faces:
                    if q in unseen:unseen.remove(q);group_faces.add(q);stack.append(q)
        volume=sum(f.verts[0].co.dot(f.verts[1].co.cross(f.verts[2].co))/6 for f in group_faces)
        if volume<0:bmesh.ops.reverse_faces(bm,faces=list(group_faces));repaired+=1
    bm.to_mesh(o.data);bm.free();o.data.update();s['inward_components_repaired']=repaired
    path=ROOT/'Models'/(stem+'.obj')
    export_obj_clean(o,str(path),stem+'.mtl')
    used={o.data.materials[p.material_index].name.split('.')[0] for p in o.data.polygons}
    write_mtl(str(path.with_suffix('.mtl')),{k:v for k,v in PALETTE.items() if k in used},comment='Batch 9 / matte GWD5 Exostrider and vertical pillar')
    s['group']=group;s['sha256']=hashlib.sha256(path.read_bytes()).hexdigest();STATS[stem]=s
    return s
