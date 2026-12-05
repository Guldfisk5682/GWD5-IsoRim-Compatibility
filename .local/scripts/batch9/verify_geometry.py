"""Blender-native BVH and continuous arbitrary-yaw clearance certification."""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
import json,math,itertools
import bpy,bmesh
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
sys.path.insert(0,str(HERE))
from kit_batch9 import MOUNTS,MAIN_HEIGHT

def read(stem):
    v=[];f=[]
    for l in (ROOT/'Models'/(stem+'.obj')).read_text().splitlines():
        if l.startswith('v '):
            x,y,z=map(float,l.split()[1:4]);v.append(Vector((x,-z,y)))
        if l.startswith('f '):f.append(tuple(int(k.split('/')[0])-1 for k in l.split()[1:]))
    return v,f

def tree(v,f):return BVHTree.FromPolygons(v,f,all_triangles=True,epsilon=0)

def topology(stem):
    v,f=read(stem);d=bpy.data.meshes.new(stem);d.from_pydata(v,[],f);d.update();bm=bmesh.new();bm.from_mesh(d)
    bad=sum(not e.is_manifold for e in bm.edges);tiny=sum(t.calc_area()<1e-5 for t in bm.faces)
    unseen=set(bm.faces);volumes=[]
    while unseen:
        start=unseen.pop();group={start};stack=[start]
        while stack:
            for e in stack.pop().edges:
                for q in e.link_faces:
                    if q in unseen:unseen.remove(q);group.add(q);stack.append(q)
        vol=sum(face.verts[0].co.dot(face.verts[1].co.cross(face.verts[2].co))/6 for face in group)
        volumes.append(vol)
    bm.free();assert bad==0 and tiny==0 and min(volumes)>0,(stem,bad,tiny,min(volumes))
    return {'non_manifold_edges':bad,'tiny_area_below_1e_5':tiny,'closed_components':len(volumes),'inward_components':sum(x<=0 for x in volumes),'minimum_component_volume':min(volumes)}

def xy_dist(p,a,b,c):
    # Minimum planar distance to a projected triangle, including degeneracies.
    def cross(a,b):return a.x*b.y-a.y*b.x
    e=[cross(b-a,p-a),cross(c-b,p-b),cross(a-c,p-c)]
    area=abs(cross(b-a,c-a))
    if area>1e-12 and (min(e)>=0 or max(e)<=0):return 0
    out=[]
    for a,b in [(a,b),(b,c),(c,a)]:
        d=b-a;l=d.length_squared;t=max(0,min(1,(p-a).dot(d)/l)) if l else 0
        out.append((p-(a+d*t)).length)
    return min(out)

def profile(v,f,at=(0,0,0)):
    at=Vector(at);out=[]
    for q in f:
        pts=[v[i]+at for i in q]
        out.append((min(p.z for p in pts),max(p.z for p in pts),max(math.hypot(v[i].x,v[i].y) for i in q)))
    return out

def continuous(guns,hulls):
    result=[]
    for name,(v,f,at) in guns.items():
        pr=profile(v,f,at);center=Vector((at[0],at[1]));worst=1e9
        for hname,(hv,hf) in hulls.items():
            margin=1e9;compared=0
            for q in hf:
                pts=[hv[i] for i in q];z0=min(p.z for p in pts);z1=max(p.z for p in pts)
                rs=[r for a,b,r in pr if a<=z1+1e-7 and b>=z0-1e-7]
                if not rs:continue
                dist=xy_dist(center,*[p.xy for p in pts]);m=dist-max(rs);margin=min(margin,m);compared+=1
            assert margin>0,(name,hname,'continuous yaw envelope',margin)
            result.append({'a':name,'b':hname,'type':'swept radial bound vs projected hull triangles with overlapping height intervals','minimum_planar_gap':margin,'overlapping_height_triangles':compared})
            worst=min(worst,margin)
    for (a,(av,af,aa)),(b,(bv,bf,ba)) in itertools.combinations(guns.items(),2):
        pa=profile(av,af,aa);pb=profile(bv,bf,ba);distance=math.hypot(aa[0]-ba[0],aa[1]-ba[1]);margin=1e9;count=0
        for a0,a1,ar in pa:
            rs=[br for b0,b1,br in pb if a0<=b1+1e-7 and a1>=b0-1e-7]
            if rs:margin=min(margin,distance-ar-max(rs));count+=bool(rs)
        assert margin>0,(a,b,'independent continuous yaw envelopes',margin)
        result.append({'a':a,'b':b,'type':'independent 360-degree swept radial bounds at overlapping height intervals','minimum_planar_gap':None if margin==1e9 else margin,'overlapping_height_triangles':count})
    return result

def main():
    manifest=json.loads((HERE/'manifest_batch9.json').read_text())
    topo={stem:topology(stem) for stem in manifest['stats']}
    hulls={n:read(n) for n in ['exostrider_hull','exostrider_hull_wounded']}
    guns={'main':(*read('exostrider_cannon_main'),(0,0,MAIN_HEIGHT))}
    for k,at in MOUNTS.items():guns[k]=(*read('exostrider_cannon_'+('sub' if k.startswith('sub') else 'charge')),at)
    proof=continuous(guns,hulls)
    hulltrees={k:tree(*v) for k,v in hulls.items()};pairs=0;contacts=[]
    for degree in range(360):
        trees={}
        for i,(name,(v,f,at)) in enumerate(guns.items()):
            # Each gun traverses every integer yaw, with different phase.
            m=Matrix.Translation(Vector(at))@Matrix.Rotation(math.radians(degree+i*73),4,'Z')
            t=tree([m@p for p in v],f);trees[name]=t
            for hname,ht in hulltrees.items():
                hit=t.overlap(ht);pairs+=1
                if hit:contacts.append([degree,name,hname,len(hit)])
        for (a,ta),(b,tb) in itertools.combinations(trees.items(),2):
            hit=ta.overlap(tb);pairs+=1
            if hit:contacts.append([degree,a,b,len(hit)])
    assert not contacts,contacts[:20]
    static={k:json.loads((HERE/n).read_text()) for k,n in [('intact','leg_contacts_probe.json'),('wounded','leg_contacts_wounded.json')]}
    assert not any(static.values()),static
    soles={k:json.loads((HERE/('sole_checks_'+k+'.json')).read_text()) for k in ['intact','wounded']}
    assert all(q['grounded'] for s in soles.values() for q in s.values())
    result={'pass':True,'topology':topo,'turrets':{'yaw_range':'0 through 359 degrees, step 1 degree per gun','bvh_pair_queries':pairs,'bvh_intersection_pairs':len(contacts),'continuous_arbitrary_independent_yaw_proof':proof,'bearing_vertical_gap_cells':.02},'leg_to_leg_and_leg_to_hull_bvh_contacts':static,'sole_checks':soles}
    (HERE/'geometry_checks.json').write_text(json.dumps(result,indent=2)+'\n')
    print('BATCH9_GEOMETRY_PASS',pairs,'BVH queries, zero contacts; continuous arbitrary yaw separation certified')

if __name__=='__main__':main()
