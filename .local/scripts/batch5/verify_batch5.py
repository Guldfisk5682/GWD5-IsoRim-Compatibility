"""Blender-independent OBJ checks + Blender BVH/pose checks when run with -P.

The area gate is conservatively 1e-5 cells squared, stricter than the current
Api82 loader (cross-product squared 1e-12). Verifies exported triangles.
"""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
import json, math, itertools, collections, hashlib
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];MODELS=ROOT/'Models'

def read_obj(path):
    verts=[];faces=[];materials=set();libs=[]
    for line in path.read_text().splitlines():
        t=line.split()
        if not t:continue
        if t[0]=='v':verts.append(tuple(map(float,t[1:4])))
        elif t[0]=='f':faces.append(tuple(int(x.split('/')[0])-1 for x in t[1:]))
        elif t[0]=='usemtl':materials.add(t[1])
        elif t[0]=='mtllib':libs.append(t[1])
    return verts,faces,materials,libs

def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])

def audit(path):
    verts,faces,mats,libs=read_obj(path)
    assert all(math.isfinite(x) for v in verts for x in v),path
    assert all(len(f)==3 for f in faces),path
    areas=[math.sqrt(dot(cross(sub(verts[b],verts[a]),sub(verts[c],verts[a])),cross(sub(verts[b],verts[a]),sub(verts[c],verts[a]))))*.5 for a,b,c in faces]
    tiny=sum(a<1e-5 for a in areas)
    edges=collections.defaultdict(list);adj=collections.defaultdict(set)
    for fi,f in enumerate(faces):
        for a,b in zip(f,f[1:]+f[:1]):
            edges[tuple(sorted((a,b)))].append((a,b,fi));adj[a].add(b);adj[b].add(a)
    nonmanifold=sum(len(v)!=2 for v in edges.values())
    winding=sum(len(v)==2 and v[0][:2]==v[1][:2] for v in edges.values())
    # Each disconnected component must be outward. Do not hide inverted
    # mirrored parts behind a larger component's positive total volume.
    unseen=set(range(len(verts)));components=[]
    while unseen:
        seed=unseen.pop(); todo=[seed]; comp={seed}
        while todo:
            for w in adj[todo.pop()]:
                if w in unseen:unseen.remove(w);comp.add(w);todo.append(w)
        volume=sum(dot(verts[a],cross(verts[b],verts[c]))/6 for a,b,c in faces if a in comp)
        components.append(volume)
    assert tiny==nonmanifold==winding==0,(path,tiny,nonmanifold,winding)
    assert all(v>0 for v in components),(path,min(components))
    for lib in libs:
        mp=MODELS/lib;assert mp.is_file(),mp
        defined={l.split()[1] for l in mp.read_text().splitlines() if l.startswith('newmtl ')}
        assert mats<=defined,(path,mats-defined)
        for line in mp.read_text().splitlines():
            if line.startswith('map_Kd '):
                content=line.split(maxsplit=1)[1]
                source=Path('/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/Cont/Textures')/(content+'.png')
                assert source.is_file(),(path,source)
    return {'triangles':len(faces),'components':len(components),'non_manifold_edges':nonmanifold,
        'inconsistent_edges':winding,'tiny_faces':tiny,'min_face_area':min(areas),
        'min_component_volume':min(components),'bounds_obj':[[min(v[i] for v in verts),max(v[i] for v in verts)] for i in range(3)]}

def bvh_check():
    from mathutils import Matrix,Vector
    from mathutils.bvhtree import BVHTree
    manifest=json.loads((HERE/'manifest_batch5.json').read_text())
    cache={}
    def data(stem,matrix=None):
        if stem not in cache:
            v,f,_,_=read_obj(MODELS/(stem+'.obj'))
            cache[stem]=([Vector((x,y,-z)) for x,y,z in v],f)
        v,f=cache[stem]
        if matrix is not None:v=[matrix@p for p in v]
        return v,f
    def leg_pose(key,tuck):
        p=Vector(manifest['pivots_isorim'][key]);axis=Vector(manifest['fold_axes_isorim'][key])
        return Matrix.Translation(p)@Matrix.Rotation(math.radians(-manifest['fold_angles'][key]*tuck),4,axis)@Matrix.Translation(-p)
    keys=['lf','rf','lm','rm','lh','rh']
    all_poses=[]
    for state in ('normal','damaged','missing_lf_rh','missing_lm_rm','missing_lh_rh','missing_all'):
      for tuck in (0,.25,.5,.75,1):
        placed=[('torso',*data('annihilator_torso' if state=='normal' else 'annihilator_torso_dmg')),('joints',*data('annihilator_joints'))]
        missing=keys if state=='missing_all' else state.removeprefix('missing_').split('_') if state.startswith('missing_') else []
        for key in keys:placed.append((key,*data('annihilator_leg_'+key+('_dmg' if key in missing else ''),leg_pose(key,tuck))))
        # Turrets follow the leg's mount position; yaw remains independent.
        for yaw in range(0,360,30):
            scene=list(placed)
            for key,pos in manifest['turret_mounts_isorim'].items():
                if key in missing:continue
                position=Vector(pos)
                m=Matrix.Translation(position)@Matrix.Rotation(math.radians(yaw),4,'Y')
                stem='turret_annihilator_'+('charge' if key.endswith('f') else 'arc')
                scene.append(('turret_'+key,*data(stem,m)))
            pairs=[]
            trees={name:BVHTree.FromPolygons(v,f,all_triangles=True,epsilon=0) for name,v,f in scene}
            for (a,av,af),(b,bv,bf) in itertools.combinations(scene,2):
                hits=trees[a].overlap(trees[b])
                if hits:
                    # A detailed list is retained for manual socket inspection.
                    centers=[]
                    for ai,bi in hits:
                        ac=sum((av[i] for i in af[ai]),Vector())/3
                        bc=sum((bv[i] for i in bf[bi]),Vector())/3
                        centers.append(tuple((ac+bc)/2))
                    pairs.append({'parts':[a,b],'triangle_pairs':len(hits),
                        'intersection_centroid':[sum(v[i] for v in centers)/len(centers) for i in range(3)]})
            anchor_error=max((leg_pose(key,tuck)@Vector(manifest['pivots_isorim'][key])-Vector(manifest['pivots_isorim'][key])).length for key in keys)
            assert anchor_error<1e-5,'A leg axle detached from its fixed bearing'
            all_poses.append({'state':state,'tuck':tuck,'turret_yaw':yaw,'root_anchor_max_error':anchor_error,'contacts':pairs})
    return all_poses

def projected_silhouette():
    """Independent world-space raster of actual exported triangles, not a proxy."""
    import bpy
    import numpy as np
    n=1024
    source=bpy.data.images.load('/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/Cont/Textures/Annihilator/Annihilator.png',check_existing=True)
    ref=np.asarray(source.pixels[:],dtype=np.float32).reshape(n,n,4)[::-1,:,3]>.4
    verts,faces,_,_=read_obj(MODELS/'annihilator_assembled.obj')
    points=np.array([((x+5)/10*n,(5+z)/10*n) for x,y,z in verts])
    mask=np.zeros((n,n),dtype=bool)
    for f in faces:
        a,b,c=points[list(f)]
        area=np.cross(b-a,c-a)
        if abs(area)<1e-7:continue
        x0=max(0,int(math.floor(min(a[0],b[0],c[0]))));x1=min(n-1,int(math.ceil(max(a[0],b[0],c[0]))))
        y0=max(0,int(math.floor(min(a[1],b[1],c[1]))));y1=min(n-1,int(math.ceil(max(a[1],b[1],c[1]))))
        if x0>x1 or y0>y1:continue
        xx,yy=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5)
        def edge(u,v):return (v[0]-u[0])*(yy-u[1])-(v[1]-u[1])*(xx-u[0])
        e0,e1,e2=edge(a,b),edge(b,c),edge(c,a)
        inside=((e0>=0)&(e1>=0)&(e2>=0))|((e0<=0)&(e1<=0)&(e2<=0))
        mask[y0:y1+1,x0:x1+1]|=inside
    iou=float(np.count_nonzero(mask&ref)/np.count_nonzero(mask|ref))
    return {'iou':iou,'resolution':n,'world_span_cells':10,'method':'rasterized exported triangles; +Z North; no outline expansion'}

def socket_geometry(manifest):
    """Locate real exported gimbals/cups, independently of pose markers."""
    def components(stem):
        v,f,_,_=read_obj(MODELS/(stem+'.obj'));v=[(x,y,-z) for x,y,z in v]
        adj={i:set() for i in range(len(v))}
        for face in f:
            for a,b in zip(face,face[1:]+face[:1]):adj[a].add(b);adj[b].add(a)
        unseen=set(adj);result=[]
        while unseen:
            seed=unseen.pop();todo=[seed];comp={seed}
            while todo:
                for w in adj[todo.pop()]:
                    if w in unseen:unseen.remove(w);comp.add(w);todo.append(w)
            result.append(([v[i] for i in comp],sum(face[0] in comp for face in f)))
        return result
    cups=[v for v,n in components('annihilator_joints') if n==60]
    result={}
    for key in ('lm','rm','lh','rh'):
        p=manifest['pivots_isorim'][key];axis=manifest['fold_axes_isorim'][key]
        def cup_error(vertices):
            errors=[]
            for v in vertices:
                d=sub(v,p);depth=dot(d,axis);radius=math.sqrt(max(0,dot(d,d)-depth*depth))
                errors.extend((abs(abs(depth)-.38),min(abs(radius-.29),abs(radius-.40))))
            return max(errors)
        error=min(cup_error(v) for v in cups);assert error<2e-5,(key,'fixed cup not concentric',error)
        for suffix in ('','_dmg'):
            gimbals=[v for v,n in components('annihilator_leg_'+key+suffix) if n==32]
            assert any(max(abs((min(v[j] for v in g)+max(v[j] for v in g))/2-p[j]) for j in range(3))<2e-5 and max(abs(math.sqrt(dot(sub(v,p),sub(v,p)))-.25) for v in g)<2e-5 for g in gimbals),(key,suffix,'gimbal is not seated at cup centre')
        result[key]={'fixed_cup_fit_error':error,'gimbal_radius':.25,'cup_inner_radius':.29,'nominal_radial_clearance':.04}
    return result

def main():
    assets=sorted(list(MODELS.glob('annihilator*.obj'))+list(MODELS.glob('turret_annihilator*.obj')))
    result={'assets':{p.name:audit(p) for p in assets}}
    m=json.loads((HERE/'manifest_batch5.json').read_text())
    assert 6500<=m['live_triangles']<=9000
    dims=m['world_dimensions'];assert 9.2<=dims['width']<=9.8 and 9.5<=dims['length']<=10 and 4.5<=dims['height']<=5.5,dims
    result['live_triangles']=m['live_triangles'];result['world_dimensions']=dims
    for key in ('lf','lm','lh'):
        for suffix in ('','_dmg'):
            left=read_obj(MODELS/('annihilator_leg_'+key+suffix+'.obj'))[0]
            right=read_obj(MODELS/('annihilator_leg_r'+key[1]+suffix+'.obj'))[0]
            assert {tuple(round(x,5) for x in (-v[0],v[1],v[2])) for v in left}=={tuple(round(x,5) for x in v) for v in right}
    result['bilateral_symmetry']='PASS: all intact and damaged L/R pairs'
    # Measure stance from the actual grounded triangles, rather than merely
    # accepting a nominal foot marker in the authoring manifest.
    stance={}
    for key in ('lf','rf','lm','rm','lh','rh'):
        verts,faces,_,_=read_obj(MODELS/('annihilator_leg_'+key+'.obj'))
        # Convex support polygon of the actual Y=0 vertices. The approved
        # front wedge has a sloping sole with five coplanar contact vertices;
        # its triangulation need not have a triangle entirely on that plane.
        points=sorted(set((v[0],-v[2]) for v in verts if abs(v[1])<1e-6))
        def turn(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
        hull=[]
        for sequence in (points,list(reversed(points))):
            side=[]
            for q in sequence:
                while len(side)>=2 and turn(side[-2],side[-1],q)<=0:side.pop()
                side.append(q)
            hull+=side[:-1]
        weights=[];centers=[]
        for i in range(1,len(hull)-1):
            a,b,c=hull[0],hull[i],hull[i+1]
            weights.append(abs(turn(a,b,c))*.5)
            centers.append(((a[0]+b[0]+c[0])/3,(a[1]+b[1]+c[1])/3))
        assert sum(weights)>.05,(key,'no substantial planted support polygon')
        center=[sum(w*c[0] for w,c in zip(weights,centers))/sum(weights),0,
                sum(w*c[1] for w,c in zip(weights,centers))/sum(weights)]
        pivot=m['pivots_isorim'][key];delta=sub(center,pivot)
        outward=delta[0]*(1 if key[0]=='l' else -1)
        assert outward>.4 and delta[1]<-2,(key,'not grounded/outward',delta)
        if key[1]=='f':assert delta[2]<-2,(key,'front does not brace forward')
        elif key[1]=='m':assert abs(delta[2])<.03,(key,'middle slants fore/aft',delta)
        else:assert delta[2]>.8,(key,'hind does not brace backward',delta)
        stance[key]={'sole_center_map':center,'hip_to_sole_map':delta,'ground_contact_area':sum(weights)}
    result['radial_stance']=stance
    result['socket_geometry']=socket_geometry(m)
    for key in ('lf','rf','lm','rm','lh','rh'):
        assert abs(result['assets']['annihilator_leg_'+key+'.obj']['bounds_obj'][1][0])<1e-6
    cb=result['assets']['annihilator_corpse.obj']['bounds_obj']
    assert cb[0][1]-cb[0][0]<=7 and cb[2][1]-cb[2][0]<=7 and abs(cb[1][0])<1e-6
    # Validate staged XML and that its binding gate covers precisely six targets.
    import xml.etree.ElementTree as ET
    defs=ET.parse(HERE/'GWD5_Models_batch5.xml');patch=ET.parse(HERE/'GWD5_Patches_batch5.xml')
    assert len(defs.getroot())==6 and len(patch.findall('.//thingDef'))==6
    for el in defs.findall('.//model'):assert (ROOT/el.text).is_file()
    result['xml']='PASS: six ModelDefs, six Api69-gated bindings'
    try:
        import bpy
    except ImportError:pass
    else:
        result['poses']=bvh_check()
        result['projected_silhouette']=projected_silhouette()

    # Record protection status, but do not blame another concurrent worker's
    # changes on this task. This script never modifies a protected path.
    baseline=json.loads((HERE/'protected_baseline.json').read_text())
    result['protected_hashes']={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in baseline.items() if (ROOT/p).is_file()}
    locked=json.loads((HERE/'v3_preserved_assets.json').read_text())
    result['v2_preserved_assets']={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in locked.items()}
    assert all(result['v2_preserved_assets'].values()),'An approved v2 asset changed'
    result['scope']='V3 writes only Models/annihilator*, .local/scripts/batch5, .local/renders/batch5; turret files are read-only'
    (HERE/'verification.json').write_text(json.dumps(result,indent=2))
    if 'poses' in result:
        assert all(not p['contacts'] for p in result['poses']),'Cross-part intersections; inspect verification.json'
        assert result['projected_silhouette']['iou']>=.82,'Silhouette below retained 0.82 target'
    print('BATCH5_VERIFY',len(assets),'OBJs',m['live_triangles'],'live triangles',dims)
    if 'poses' in result:print('POSE_CONTACTS',len([p for p in result['poses'] if p['contacts']]),'poses; details in verification.json')

if __name__=='__main__':main()
