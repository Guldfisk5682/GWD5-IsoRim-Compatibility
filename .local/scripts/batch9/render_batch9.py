"""Round-trip OBJ reviews using the established IsoRim outline renderer."""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
import math,json
import bpy
from mathutils import Vector,Matrix
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];OUT=ROOT/'.local/renders/batch9'
sys.path[:0]=[str(HERE),str(ROOT/'.local/tools')]
import preview_render as pr
from kit_batch9 import MAIN_HEIGHT,MOUNTS

def load(path,at=(0,0,0),angle=0,scale=1):
    path=Path(path);pal={}
    for l in path.read_text().splitlines():
        if l.startswith('mtllib '):pal.update(pr.parse_mtl(str(path.parent/l[7:].strip())))
    mats={k:pr.make_flat_bsdf(k+'_b9review',c) for k,c in pal.items()}
    bpy.ops.object.select_all(action='DESELECT');bpy.ops.wm.obj_import(filepath=str(path))
    objects=list(bpy.context.selected_objects)
    for o in objects:
        o.data.transform(o.matrix_world);o.matrix_world=Matrix.Identity(4)
        for sl in o.material_slots:
            if sl.material:sl.material=mats.get(sl.material.name.split('.')[0],sl.material)
        for p in o.data.polygons:p.use_smooth=True
        o.matrix_world=Matrix.Translation(Vector(at))@Matrix.Rotation(math.radians(angle),4,'Z')@Matrix.Scale(scale,4)
        bpy.context.view_layer.update();pr.isorim_outline(o,pr.make_outline_material(),.023)
        mod=o.modifiers.new('Crease70','EDGE_SPLIT');mod.split_angle=math.radians(70)
    return objects

def scene(stem):
    m={'model_dir':str(ROOT/'Models'),'mtl':stem+'.mtl','body':stem+'.obj','parts':[],
       'smoothShading':True,'preview':{'outline_mode':'isorim'}}
    s,cam,cd,*_=pr.build_scene(m,'young');s.render.film_transparent=True
    return s,cam,cd

def mounted(wound=False):
    s,cam,cd=scene('exostrider_hull_wounded' if wound else 'exostrider_hull')
    load(ROOT/'Models/exostrider_cannon_main.obj',(0,0,MAIN_HEIGHT),-90)
    for k,p in MOUNTS.items():load(ROOT/('Models/exostrider_cannon_'+('sub' if k.startswith('sub') else 'charge')+'.obj'),p,-90)
    return s,cam,cd

def view(s,cam,cd,name,offset,target,span,res=720):
    pr.render_view(s,cam,cd,Vector(target)+Vector(offset),Vector(target),span,str(OUT/(name+'.png')),res,16,fit=False)

def mannequin(at=(0,0,0)):
    mat=pr.make_flat_bsdf('colonist_neutral',(.56,.60,.62));at=Vector(at)
    for n,c,d in [('head',(0,0,1.58),(.32,.30,.34)),('torso',(0,0,1.04),(.46,.28,.66)),
        ('left_leg',(-.13,0,.37),(.18,.23,.74)),('right_leg',(.13,0,.37),(.18,.23,.74)),
        ('left_arm',(-.32,0,1.04),(.16,.23,.65)),('right_arm',(.32,0,1.04),(.16,.23,.65))]:
        bpy.ops.mesh.primitive_cube_add(size=1,location=at+Vector(c));o=bpy.context.object;o.name='mannequin_'+n;o.scale=d;o.data.materials.append(mat)
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        b=o.modifiers.new('Soft_chamfers','BEVEL');b.width=.035;b.segments=1

def lineup():
    s,cam,cd=mounted()
    for o in s.objects:
        if o.type=='MESH':o.location.x+=26
    load(ROOT/'Models/annihilator_assembled.obj',(14.5,0,0),180)
    cat=json.loads((ROOT/'.local/scripts/batch4/manifest_cataphract_centipede.json').read_text())
    for f in [cat['body']]+[p['model'] for p in cat['parts'] if not p['model'].endswith('_weapon_sr.obj')]:load(ROOT/f,(6.5,0,0),180,cat.get('scale',1))
    iso=Path('/mnt/h/Steam/steamapps/workshop/content/294100/3819577715/Models')
    for f in ['centipede.obj','centipede_segment_2.obj','centipede_segment_3.obj','centipede_segment_4.obj','centipede_segment_5.obj','centipede_blaster_head.obj','centipede_blaster_weapon.obj']:load(iso/f,(1.3,0,0),180)
    mannequin((-1.5,0,0));mat=pr.make_flat_bsdf('cell_grid',(.27,.31,.31))
    for x in range(-3,34):
        bpy.ops.mesh.primitive_cube_add(size=1,location=(x,0,-.035));o=bpy.context.object;o.scale=(.012,12,.018);o.data.materials.append(mat)
    for y in range(-6,7):
        bpy.ops.mesh.primitive_cube_add(size=1,location=(15,y,-.035));o=bpy.context.object;o.scale=(36,.012,.018);o.data.materials.append(mat)
    cam.location=Vector((15,-30,23));pr.look_at(cam,Vector((15,0,2.2)));cd.ortho_scale=38
    s.render.resolution_x=2400;s.render.resolution_y=1050;s.cycles.samples=20;s.render.filepath=str(OUT/'scale_lineup_raw.png');bpy.ops.render.render(write_still=True)

def main():
    quick='--quick' in sys.argv
    wound_only='--wound-only' in sys.argv
    if '--pillar-side-only' in sys.argv:
        for state,stem in [('inactive','bldg_gwd5_puzzle_pillar'),('lit','bldg_gwd5_puzzle_pillar_lit'),('center','bldg_gwd5_puzzle_pillar_lit')]:
            s,cam,cd=scene(stem);mannequin((0,1.0,0));view(s,cam,cd,'pillar_'+state+'_side',(12,0,0),(0,.45,1.10),3.2,600)
        return
    for wounded in ((True,) if wound_only else (False,True)):
        s,cam,cd=mounted(wounded);state='wounded' if wounded else 'intact'
        for v,offset in {'top':(0,-.001,25),'front':(0,-25,0),'side':(25,0,0),'back':(0,25,0),'hero':(16,-22,17)}.items():
            if quick and v not in ('top','hero'):continue
            target=(0,0,0) if v=='top' else (0,0,2.5)
            view(s,cam,cd,state+'_'+v,offset,target,12.4 if v=='top' else 14.3,800)
    if quick:return
    if wound_only:
        s,cam,cd=scene('exostrider_hull_wounded');view(s,cam,cd,'detail_breach',(5,6,9),(1.5,2.6,3.9),3.8,700);return
    for stem in ['exostrider_cannon_main','exostrider_cannon_sub','exostrider_cannon_charge','exostrider_leg_master']:
        s,cam,cd=scene(stem)
        c=(1.45,0,1.8) if stem.endswith('master') else ((.65,0,.55) if stem.endswith('main') else (.12,0,.3))
        span=5.3 if stem.endswith('master') else 5.1 if stem.endswith('main') else 2.1
        view(s,cam,cd,'detail_'+stem,(7,-10,9),c,span,700)
    for name,wound,target,offset,span in [('head',False,(0,-2.9,3.0),(3,-10,3),4.4),
          ('thermal',False,(0,-1.65,4.0),(3,-5,6),4.3),('breach',True,(1.5,2.6,3.9),(5,6,9),3.8)]:
        s,cam,cd=scene('exostrider_hull_wounded' if wound else 'exostrider_hull')
        view(s,cam,cd,'detail_'+name,offset,target,span,700)
    for state,stem in [('inactive','bldg_gwd5_puzzle_pillar'),('lit','bldg_gwd5_puzzle_pillar_lit'),('center','bldg_gwd5_puzzle_pillar_lit')]:
        for v,offset in {'front':(0,-12,0),'side':(12,0,0),'hero':(8,-12,8)}.items():
            s,cam,cd=scene(stem);mannequin((0,1.0,0) if v=='side' else (1.0,0,0));view(s,cam,cd,'pillar_'+state+'_'+v,offset,(0,.45,1.10) if v=='side' else (.45,0,1.10),3.2,600)
    lineup();print('BATCH9_RENDERS_DONE')

if __name__=='__main__':main()
