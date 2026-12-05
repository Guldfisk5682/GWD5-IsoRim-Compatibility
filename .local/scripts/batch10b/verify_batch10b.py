"""Independent exported-triangle audit, XML checks, and animated BVH sweep.

Run under Blender for native mathutils BVH; invokes the installed Api82 DLL
through the separate .NET loader harness after export checks pass.
"""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
import json,math,itertools,collections,subprocess,xml.etree.ElementTree as ET
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'.local/scripts/batch5'))
from verify_batch5 import read_obj,audit

def geometry(path):
    from mathutils import Vector
    v,f,_,_=read_obj(path)
    return [Vector((x,-z,y)) for x,y,z in v],f

def checks(mf):
    from mathutils import Matrix,Vector
    from mathutils.bvhtree import BVHTree
    parts=[dict(model=mf['body'],motion='root')]+mf['parts'];cache={p['model']:geometry(ROOT/p['model']) for p in parts}
    pts=[v for vv,ff in cache.values() for v in vv];bounds=[[min(v[i] for v in pts),max(v[i] for v in pts)] for i in range(3)]
    rest=[];failures=[];pairs=0;poses=0
    for yaw,phase,recoil in itertools.product([0,45,90,135,180,225,270,315],[0,.125,.25,.375,.5,.625,.75,.875],[0,.25,.5]):
        transforms={};trees={};placed={}
        for p in parts:
            own=Matrix.Identity(4);pivot=Vector(p.get('pivot_blender',(0,0,0)))
            if p['motion']=='upper':own=Matrix.Rotation(math.radians(yaw),4,'Z')
            if p['motion']=='leg':
                angle=math.sin((phase+p['beat'])*math.tau)*p['swing']
                own=Matrix.Translation(pivot)@Matrix.Rotation(math.radians(angle),4,'X')@Matrix.Translation(-pivot)
            if p['motion']=='weapon':own=Matrix.Translation((0,-recoil,0))
            stem=Path(p['model']).stem;mat=transforms.get(p.get('parent'),Matrix.Identity(4))@own;transforms[stem]=mat
            v,f=cache[p['model']];v=[mat@q for q in v];placed[stem]=(v,f)
            trees[stem]=BVHTree.FromPolygons(v,f,all_triangles=True,epsilon=0)
        hits=[]
        for a,b in itertools.combinations(trees,2):
            pairs+=1;hh=trees[a].overlap(trees[b])
            if hh:
                av,af=placed[a];bv,bf=placed[b]
                centers=[(sum((av[i] for i in af[ai]),Vector())+sum((bv[i] for i in bf[bi]),Vector()))/6 for ai,bi in hh]
                hits.append(dict(a=a,b=b,triangle_pairs=len(hh),center=list(sum(centers,Vector())/len(centers))))
        if hits:failures.append(dict(yaw=yaw,phase=phase,recoil=recoil,contacts=hits))
        poses+=1
    for p in parts:
        if p['motion']=='leg':
            vv,_=cache[p['model']];rest.append(dict(part=p['model'],min_height=min(v.z for v in vv)))
    return dict(bounds_blender=bounds,world_dimensions_WLH=[b-a for a,b in bounds],poses=poses,pair_checks=pairs,
        overlap_poses=len(failures),failures=failures,grounded_parts=rest)

def v2_features():
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    previous,_=geometry(HERE/'snapshots/v1/Models/exp_march_body.obj')
    current,_=geometry(ROOT/'Models/exp_march_body.obj')
    width=lambda vv:max(v.x for v in vv)-min(v.x for v in vv)
    ratio=width(current)/width(previous);assert 1.20<=ratio<=1.45,ratio
    body,faces=geometry(ROOT/'Models/exp_tyrant_body.obj');tree=BVHTree.FromPolygons(body,faces,all_triangles=True,epsilon=0)
    pads={}
    for path in sorted((ROOT/'Models').glob('exp_tyrant_leg_*.obj')):
        vv,_=geometry(path);outside=[]
        for i,p in enumerate(vv):
            hit,normal,index,d=tree.ray_cast(Vector((p.x,p.y,5)),Vector((0,0,-1)),10)
            if hit is None or hit.z<p.z:outside.append(i)
        pads[path.stem]=dict(vertices=len(vv),outside_body_footprint=len(outside))
        assert not outside,(path.name,'crawler protrudes beyond body',outside)
    # Independently sample the exported central dorsal silhouette with rays.
    samples=[];ymin=min(p.y for p in body)
    for i in range(501):
        yy=ymin+(1.0-ymin)*i/500
        hit,_,_,_=tree.ray_cast(Vector((0,yy,6)),Vector((0,0,-1)),12)
        samples.append((yy,hit.z if hit else 0))
    peaks=[]
    for i in range(1,len(samples)-1):
        y,h=samples[i]
        if h<1.2 or not(samples[i-1][1]<h>=samples[i+1][1]):continue
        left=min(z for yy,z in samples[max(0,i-30):i]);right=min(z for yy,z in samples[i+1:min(len(samples),i+31)])
        if h-left>.13 and h-right>.13:peaks.append([y,h])
    assert len(peaks)==5,('Expected five distinct dorsal peaks',peaks)
    # Check Tyrant curved opposing pincer jaw gap & March right-flank cannon mount.
    pincers={}
    for path in sorted((ROOT/'Models').glob('exp_tyrant_claw_*.obj')):
        vv,_=geometry(path);ground=sorted(set(round(p.x,6) for p in vv if p.z<.06))
        gaps=[b-a for a,b in zip(ground,ground[1:])]
        assert gaps and max(gaps)>.06,(path.name,ground)
        pincers[path.stem]=dict(jaw_gap=max(gaps),min_z=min(p.z for p in vv))
    mc,_=geometry(ROOT/'Models/exp_march_cannon.obj')
    assert min(p.x for p in mc)>1.2,('March cannon not mounted on right flank',min(p.x for p in mc))
    return dict(march_shell_width_v1=width(previous),march_shell_width_v2=width(current),march_shell_ratio=ratio,
        tyrant_dorsal_peaks=peaks,tyrant_crawler_containment=pads,tyrant_pincers=pincers,march_cannon_min_x=min(p.x for p in mc))

def main():
    files=sorted(p for prefix in ['exp_ergate','exp_march','exp_tyrant'] for p in (ROOT/'Models').glob(prefix+'*.obj'))
    result=dict(method='Actual exported OBJ triangles; edge incidence, each component signed volume, face area >=1e-5, animated triangle BVH, not AABB proxies.',parts={},mechs={},issues=[])
    for p in files:
        try:
            result['parts'][p.stem]=audit(p)
            from mathutils.bvhtree import BVHTree
            vv,ff=geometry(p);tree=BVHTree.FromPolygons(vv,ff,all_triangles=True,epsilon=0)
            hits=set(tuple(sorted((a,b))) for a,b in tree.overlap(tree) if a!=b and not set(ff[a])&set(ff[b]))
            result['parts'][p.stem]['self_intersections']=len(hits)
            if hits:result['parts'][p.stem]['self_intersection_examples']=[dict(indices=[a,b],triangles=[[list(vv[i]) for i in ff[t]] for t in (a,b)]) for a,b in sorted(hits)[:10]]
            if hits:result['issues'].append(p.stem+' self intersections '+str(len(hits)))
        except AssertionError as ex:result['issues'].append(str(ex))
    for fam in ['exp_ergate','exp_march','exp_tyrant']:
        mf=json.loads((HERE/('manifest_'+fam+'.json')).read_text());r=checks(mf)
        r['triangles']=sum(result['parts'].get(Path(p).stem,{}).get('triangles',0) for p in [mf['body']]+[q['model'] for q in mf['parts']])
        r['budget']=mf['budget'];result['mechs'][fam]=r
        if not mf['budget'][0]<=r['triangles']<=mf['budget'][1]:result['issues'].append(fam+' budget '+str(r['triangles']))
        if r['overlap_poses']:result['issues'].append(fam+' BVH contacts')
        if any(abs(p['min_height'])>1e-5 for p in r['grounded_parts']):result['issues'].append(fam+' ungrounded')
    defs=ET.parse(HERE/'GWD5_Expanded_Models_10b.xml').getroot();patch=ET.parse(HERE/'GWD5_Expanded_Patches_10b.xml').getroot()
    names=[d.findtext('defName') for d in defs];things=[n.text for n in patch.findall('.//thingDef')]
    assert len(names)==len(set(names))==5 and len(things)==len(set(things))==5
    assert all((ROOT/n.text).is_file() for n in defs.findall('.//model'))
    assert all(d.find('thingDef') is None and d.find('smoothShading') is None for d in defs)
    assert patch.findtext('.//minVersion')=='69'
    existing_names=set();existing_things=set()
    for path in (ROOT/'Defs').rglob('*.xml'):existing_names.update(x.text for x in ET.parse(path).findall('.//IsoRim.ModelDef/defName'))
    for path in (ROOT/'Patches').rglob('*.xml'):existing_things.update(x.text for x in ET.parse(path).findall('.//value/thingDef'))
    assert not set(names)&existing_names and not set(things)&existing_things
    result['xml']=dict(defNames=names,thingDefs=things,duplicates=0,existing_definition_collisions=0,existing_binding_collisions=0,api_gate=69)
    scale_path=HERE/'scale_lineup.json'
    if scale_path.is_file() and '--skip-lineup' not in sys.argv:
        scale=json.loads(scale_path.read_text());assert scale['grid_cell_size']==1 and scale['shared_orthographic_camera'] and not scale['independent_image_scaling']
        lookup={e['key']:e for e in scale['models']}
        assert abs(lookup['cataphract']['scale']-8/3)<1e-8 and lookup['vanilla']['scale']==1
        for fam in ['exp_ergate','exp_march','exp_tyrant']:
            assert lookup[fam]['scale']==1
            assert all(abs(a-b)<1e-5 for a,b in zip(lookup[fam]['world_dimensions_WLH'],result['mechs'][fam]['world_dimensions_WLH']))
        result['scale_lineup']=scale
    result['ergate_revision']=json.loads((HERE/'manifest_exp_ergate.json').read_text()).get('revision','v3')
    if json.loads((HERE/'manifest_exp_tyrant.json').read_text()).get('revision') in ('v2','v3','v4'):result['v2_features']=v2_features()
    if not result['issues']:
        dotnet='/home/txc_king/.dotnet/dotnet'
        build=subprocess.run([dotnet,'build',str(HERE/'runtime/Batch10BSmoke.csproj'),'-c','Release','--nologo'],cwd=ROOT,capture_output=True,text=True)
        (HERE/'runtime_build.log').write_text(build.stdout+build.stderr);assert build.returncode==0,build.stdout+build.stderr
        run=subprocess.run([dotnet,str(HERE/'runtime/bin/Release/net10.0/Batch10BSmoke.dll')],cwd=ROOT,capture_output=True,text=True)
        (HERE/'api82.log').write_text(run.stdout+run.stderr);assert run.returncode==0,run.stdout+run.stderr
        native=json.loads((HERE/'api82_results.json').read_text())
        result['native_api82']={k:native[k] for k in ['api','checks','loaded','droppedTriangles','nativeFullyFormedSize','assemblySha256']}
    (HERE/'verification.json').write_text(json.dumps(result,indent=2));print(json.dumps({k:{a:b for a,b in v.items() if a not in ('failures','grounded_parts')} for k,v in result['mechs'].items()},indent=2))
    print('ISSUES',result['issues'],flush=True)
    assert not result['issues'],result['issues']
if __name__=='__main__':main()
