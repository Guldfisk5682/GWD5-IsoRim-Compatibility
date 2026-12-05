"""Preview-only centered weapons and the actual four-pod orbital fixture.

No extra vanilla weapon ModelDefs or distributable OBJs are created.
"""
import sys,math,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from noir_apparel_kit import *
ASSETS=HERE/'showcase_models'
def load(path):
    bpy.ops.object.select_all(action='DESELECT');bpy.ops.wm.obj_import(filepath=str(path))
    obj=bpy.context.selected_objects[0];world=obj.matrix_world.copy()
    for p in obj.data.vertices:p.co=world@p.co
    obj.matrix_world=Matrix.Identity(4)
    return obj
def center(obj):
    vv=[p.co for p in obj.data.vertices]
    c=Vector(tuple((min(p[i] for p in vv)+max(p[i] for p in vv))/2 for i in range(3)))
    for p in obj.data.vertices:p.co-=c
def output(obj,name,extra=None):
    obj.name=name;st=finalize_and_validate(obj,False)
    assert st['non_manifold_edges']==0 and st['volume']>0,st
    path=ASSETS/(name+'.obj');export_obj_clean(obj,str(path),'black_mech.mtl')
    mf=dict(model_dir=str(ASSETS),mtl='black_mech.mtl',body=str(path),parts=[],smoothShading=True,
       total_triangles=st['triangles'],stats=[st],bounds_blender=st['bounds_blender'],
       preview=dict(outline_mode='isorim'),preview_only=True)
    if extra:mf.update(extra)
    save_manifest(str(HERE/('manifest_'+name+'.json')),mf)
    return path,mf
def main():
    clear_scene();ASSETS.mkdir(exist_ok=True)
    specs=[('high_charge_lance','weapon_high_charge_lance'),('needle_launcher_defence','weapon_needle_launcher_defence'),
       ('mini_shotgun','black_militor_weapon'),('beam_graser','black_tesseron_weapon'),('black_cane','black_apocriton_cane')]
    specs += [('floating_'+k,'floating_cannon_'+k) for k in ['charge','emp','bomb','inferno']]
    for name,stem in specs:
        obj=load(ROOT/'Models'/(stem+'.obj'));center(obj)
        if name in ('mini_shotgun','beam_graser'):
            for p in obj.data.vertices:x,y,z=p.co;p.co=(y,-x,z)
        if name=='black_cane':
            rot=Matrix.Rotation(math.radians(-33),4,'X')
            for p in obj.data.vertices:p.co=rot@p.co
        center(obj);output(obj,'showcase_'+name,dict(centered_weapon=True));bpy.data.objects.remove(obj,do_unlink=True)
    # The adult body scale, .8-cell orbital radius, 1.13-cell height and phases
    # are identical to the runtime helper/native comp configuration.
    source=json.loads((HERE/'manifest_black_tesseron.json').read_text());parts=[];stats=[]
    for i,part in enumerate([dict(model=source['body'])]+source['parts']):
        obj=load(ROOT/part['model'])
        for p in obj.data.vertices:p.co*=1.066667
        name='orbit_'+Path(part['model']).stem;path,mf=output(obj,name)
        stats+=mf['stats']
        if i==0:body=str(path)
        else:parts.append(dict(model=str(path),motion='fixed'))
        bpy.data.objects.remove(obj,do_unlink=True)
    for kind,angle in [('charge',0),('inferno',90),('bomb',180),('emp',270)]:
        obj=load(ROOT/f'Models/floating_cannon_{kind}.obj');a=math.radians(angle);rot=Matrix.Rotation(a,4,'Z')
        for p in obj.data.vertices:p.co=rot@p.co+Vector((.8*math.cos(a),.8*math.sin(a),1.13))
        path,mf=output(obj,'orbit_pod_'+kind);parts.append(dict(model=str(path),motion='fixed'));stats+=mf['stats']
        bpy.data.objects.remove(obj,do_unlink=True)
    write_mtl(str(ASSETS/'black_mech.mtl'),PALETTE,comment='Batch 2 showcase-only palette; no additional game bindings.')
    save_manifest(str(HERE/'manifest_tesseron_orbit_showcase.json'),dict(model_dir=str(ASSETS),mtl='black_mech.mtl',body=body,
       parts=parts,stats=stats,total_triangles=sum(s['triangles'] for s in stats),bounds_blender=bounds(stats),
       smoothShading=True,preview=dict(outline_mode='isorim'),preview_only=True,
       fixture='Adult scale 1.066667; live orbit phases/radius/height; illustrative outward aim, not a live-game screenshot.'))
    print('SHOWCASE_ASSETS_PASS: 9 centered props; adult Tesseron + four native orbit phases; preview-only.')
if __name__=='__main__':main()
