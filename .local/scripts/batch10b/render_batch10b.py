"""Round-trip exported OBJ previews and one-camera world-cell scale lineup."""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
import json,math,hashlib
import bpy
from mathutils import Vector,Matrix
from bpy_extras.object_utils import world_to_camera_view
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];OUT=ROOT/'.local/renders/batch10b'
sys.path.insert(0,str(ROOT/'.local/tools'))
import preview_render as pr

def setup(mf,mode):
    result=pr.build_scene(mf,mode,(.08,.80,.98) if mode=='faction' else None)
    sc=result[0];sc.render.threads_mode='FIXED';sc.render.threads=4
    sc.cycles.use_denoising=True;sc.render.film_transparent=False
    sc.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.64,.67,.66,1)
    return result

def render_mech(fam,quick=False):
    assert fam in ('exp_ergate','exp_march','exp_tyrant')
    mf=json.loads((HERE/('manifest_'+fam+'.json')).read_text());out=OUT/fam;out.mkdir(exist_ok=True)
    modes=['young'] if quick else ['young','faction','old']
    for mode in modes:
        sc,cam,cd,c,lo,hi,_=setup(mf,mode);span=max(hi-lo)
        views={'hero':(10,13,9),'front':(0,20,0),'side':(20,0,0),'back':(0,-20,0),
               'top':(0,-.001,20),'under':(12,14,-9),'head':(5,16,4),'zoom':(10,13,9),'left':(-20,0,0)}
        names=['hero','side','front','back'] if quick else list(views) if mode=='young' else ['hero','side','top'] if mode=='faction' else ['hero','front','side','back']
        for name in names:
            target=c.copy();scale=span*1.16;fit=True
            if name=='head':target=Vector((0,hi.y*.64,hi.z*.42));scale=span*.60;fit=False
            loc=target+Vector(views[name]);res=180 if name=='zoom' else 640
            pr.render_view(sc,cam,cd,loc,target,scale,str(out/(mode+'_'+name+'.png')),res,12,fit=fit)
    sources=[mf['body']]+[p['model'] for p in mf['parts']]+['Models/'+mf['mtl']]
    if not quick:(HERE/('render_sources_'+fam+'.json')).write_text(json.dumps({f:hashlib.sha256((ROOT/f).read_bytes()).hexdigest() for f in sources},indent=2))

def render_weapon():
    mf=json.loads((HERE/'manifest_exp_ergate_weapon.json').read_text())
    sc,cam,cd,c,lo,hi,_=setup(mf,'young')
    for name,direction in [('weapon_closeup',(2,-5,3)),('weapon_profile',(0,-6,0))]:
        pr.render_view(sc,cam,cd,c+Vector(direction),c,max(hi-lo)*1.20,str(OUT/(name+'.png')),720,16)

def add_line(name,pts,mat,width=.01):
    curve=bpy.data.curves.new(name,'CURVE');curve.dimensions='3D';curve.bevel_depth=width;curve.bevel_resolution=0
    sp=curve.splines.new('POLY');sp.points.add(len(pts)-1)
    for p,q in zip(sp.points,pts):p.co=(*q,1)
    ob=bpy.data.objects.new(name,curve);bpy.context.collection.objects.link(ob);ob.data.materials.append(mat)

def lineup():
    # Stock Api82 Centipede files; approved Cataphract files retain scale 8/3.
    stock=Path('/mnt/h/Steam/steamapps/workshop/content/294100/3819577715/Models')
    vf=[str(stock/(s+'.obj')) for s in ['centipede','centipede_segment_2','centipede_segment_3','centipede_segment_4','centipede_segment_5','centipede_blaster_head']]
    cat=json.loads((ROOT/'.local/scripts/batch4/manifest_cataphract_centipede.json').read_text())
    entries=[dict(key='colonist',name='Colonist',drawSize=1,scale=1,files=[],x=-1.5),
        dict(key='vanilla',name='Vanilla Centipede',drawSize=3,scale=1,files=vf,x=.7)]
    for fam,x in [('exp_ergate',4.0),('exp_march',8.8),('exp_tyrant',14.8)]:
        m=json.loads((HERE/('manifest_'+fam+'.json')).read_text())
        entries.append(dict(key=fam,name=m['label'],drawSize=m['drawSize'],scale=1,
            files=[m['body']]+[p['model'] for p in m['parts']],x=x))
    entries.append(dict(key='cataphract',name='Cataphract Centipede',drawSize=8,scale=8/3,
        files=[cat['body']]+[p['model'] for p in cat['parts'] if p['motion'] not in ('weapon','turret')],x=20.6))
    # The front-facing camera sees world +X toward screen left.
    for entry in entries:entry['x']=20-entry['x']
    mf=json.loads((HERE/'manifest_exp_ergate.json').read_text());sc,cam,cd,_,_,_,_=setup(mf,'young')
    for ob in list(sc.objects):
        if ob.type=='MESH':bpy.data.objects.remove(ob,do_unlink=True)
    outline=pr.make_outline_material();allpts=[]
    for entry in entries:
        obs=[]
        for f in entry['files']:
            path=Path(f) if Path(f).is_absolute() else ROOT/f
            pal={}
            for lib in [l.split(maxsplit=1)[1] for l in path.read_text().splitlines() if l.startswith('mtllib ')]:
                pal.update(pr.parse_mtl(str(path.parent/lib)))
            bpy.ops.object.select_all(action='DESELECT');bpy.ops.wm.obj_import(filepath=str(path))
            for ob in list(bpy.context.selected_objects):
                ob.data.transform(ob.matrix_world);ob.matrix_world=Matrix.Identity(4)
                for slot in ob.material_slots:
                    if slot.material:
                        name=slot.material.name.split('.')[0];slot.material=pr.make_flat_bsdf(name+'_lineup',pal.get(name,(.7,.7,.67)))
                for poly in ob.data.polygons:poly.use_smooth=True
                ob.scale*=entry['scale'];obs.append(ob)
        if not obs:
            skin=pr.make_flat_bsdf('mannequin',(.69,.71,.70))
            for name,at,sz in [('head',(0,0,1.55),(.17,.15,.20)),('torso',(0,0,1.02),(.24,.16,.36)),
                ('leg_l',(-.14,0,.36),(.11,.13,.36)),('leg_r',(.14,0,.36),(.11,.13,.36)),
                ('arm_l',(-.34,0,1.03),(.095,.13,.32)),('arm_r',(.34,0,1.03),(.095,.13,.32))]:
                bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,location=at)
                ob=bpy.context.object;ob.name='colonist_'+name;ob.scale=sz;ob.data.materials.append(skin);obs.append(ob)
        bpy.context.view_layer.update();pts=[ob.matrix_world@v.co for ob in obs for v in ob.data.vertices]
        lo=Vector(tuple(min(p[i] for p in pts) for i in range(3)));hi=Vector(tuple(max(p[i] for p in pts) for i in range(3)))
        shift=Vector((entry['x'],-hi.y+2.8,-lo.z));entry['world_dimensions_WLH']=list(hi-lo);entry['translation']=list(shift)
        for ob in obs:
            ob.location+=shift;bpy.context.view_layer.update();pr.isorim_outline(ob,outline)
            allpts.extend(ob.matrix_world@v.co for v in ob.data.vertices)
    tile=[pr.make_flat_bsdf('cell_a',(.32,.37,.39)),pr.make_flat_bsdf('cell_b',(.35,.40,.42))]
    verts=[];faces=[]
    for x in range(-3,24):
        for y in range(-6,5):
            n=len(verts);verts.extend([(x,y,-.015),(x+1,y,-.015),(x+1,y+1,-.015),(x,y+1,-.015)]);faces.append((n,n+1,n+2,n+3))
    data=bpy.data.meshes.new('one_cell_grid');data.from_pydata(verts,[],faces)
    for mat in tile:data.materials.append(mat)
    for i,p in enumerate(data.polygons):p.material_index=(i//11+i%11)%2
    grid=bpy.data.objects.new(data.name,data);sc.collection.objects.link(grid)
    # 1x1 colonist square explicitly shows the requested one-cell reference.
    gold=pr.make_flat_bsdf('cell_reference',(.95,.77,.28));colonist=entries[0];xx=colonist['x'];yy=colonist['translation'][1]
    add_line('colonist_1x1', [(xx-.5,yy-.5,.005),(xx+.5,yy-.5,.005),(xx+.5,yy+.5,.005),(xx-.5,yy+.5,.005),(xx-.5,yy-.5,.005)],gold,.02)
    cam.location=Vector((10,31,24));pr.look_at(cam,Vector((10,-.4,1.7)));cd.ortho_scale=29
    sc.render.resolution_x=2400;sc.render.resolution_y=1150;sc.render.resolution_percentage=100;sc.cycles.samples=20
    bpy.context.view_layer.update()
    for e in entries:
        co=world_to_camera_view(sc,cam,Vector((e['x'],2.9,.0)));e['label_pixel']=[co.x*2400,(1-co.y)*1150]
    sc.render.filepath=str(OUT/'scale_lineup_scene.png');bpy.ops.render.render(write_still=True)
    (HERE/'scale_lineup.json').write_text(json.dumps(dict(grid_cell_size=1,shared_orthographic_camera=True,independent_image_scaling=False,
        camera=dict(location=list(cam.location),rotation=list(cam.rotation_euler),ortho_scale=cd.ortho_scale,resolution=[2400,1150]),models=entries),indent=2))

def main():
    if '--lineup-only' in sys.argv:lineup();return
    if '--weapon-only' in sys.argv:raise RuntimeError('Approved Ergate weapon views are locked')
    quick='--quick' in sys.argv
    if '--family' in sys.argv:
        render_mech(sys.argv[sys.argv.index('--family')+1],quick);return
    for fam in ['exp_ergate','exp_march','exp_tyrant']:render_mech(fam,quick)
    if not quick:lineup()
if __name__=='__main__':main()
