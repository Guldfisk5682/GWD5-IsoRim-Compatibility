"""IsoRim exporter round-trip previews. Every PNG belongs to Batch 5."""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
import json, math
import bpy
from mathutils import Vector,Matrix
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'.local/tools'))
import preview_render as pr
OUT=ROOT/'.local/renders/batch5'

def damage_texture(obj):
    path='/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/Cont/Textures/Annihilator/Torso/Torso_Damaged.png'
    tex=bpy.data.images.load(path,check_existing=True)
    for slot in obj.material_slots:
        mat=slot.material
        if not mat or not mat.name.startswith('armor'):continue
        if mat.node_tree.nodes.get('GWD5_Damage_Crop'):continue
        bsdf=mat.node_tree.nodes.get('Principled BSDF')
        if bsdf is None:continue
        base=tuple(bsdf.inputs['Base Color'].default_value)
        node=mat.node_tree.nodes.new('ShaderNodeTexImage');node.name='GWD5_Damage_Crop';node.image=tex
        mix=mat.node_tree.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1
        mix.inputs[1].default_value=base
        mat.node_tree.links.new(node.outputs['Color'],mix.inputs[2]);mat.node_tree.links.new(mix.outputs[0],bsdf.inputs['Base Color'])

def scene_for(stem,scale=1):
    manifest={'model_dir':str(ROOT/'Models'),'mtl':stem+'.mtl','body':stem+'.obj',
              'parts':[],'smoothShading':True,'preview':{'outline_mode':'isorim'}}
    result=pr.build_scene(manifest,'young')
    scene,cam,cd,center,mins,maxs,_=result
    scene.render.film_transparent=True
    if 'corpse' in stem or 'torso_dmg' in stem:
        for o in scene.objects:
            if o.type=='MESH' and not o.name.endswith('_outline'):damage_texture(o)
    return result

def render(stem,view,out,res=640,ortho=None):
    scene,cam,cd,center,mins,maxs,_=scene_for(stem)
    if stem.startswith('annihilator_assembled') and view=='top':
        center.x=0;center.y=0 # world-registered silhouette comparison
    dims=maxs-mins
    views={'top':(0,-.001,24),'front':(0,24,0),'side':(24,0,0),'back':(0,-24,0),'hero':(15,-19,18),'under':(10,-14,-8)}
    loc=center+Vector(views[view])
    pr.render_view(scene,cam,cd,loc,center,ortho or max(dims)*1.14,str(OUT/(out+'.png')),res,16)

def scale_lineup():
    # Start with actual Annihilator, then import the two supplied centipede kits.
    scene,cam,cd,center,mins,maxs,_=scene_for('annihilator_assembled')
    for o in list(scene.objects):
        if o.type=='MESH':o.location.x+=14.5
    def import_kit(files,at,scale):
        # Importing another scene would reset this scene: use the same native
        # OBJ importer/materials/outline helpers, preserving world scale.
        for path in files:
            bpy.ops.object.select_all(action='DESELECT')
            bpy.ops.wm.obj_import(filepath=str(path))
            for o in list(bpy.context.selected_objects):
                o.location.x+=at;o.scale*=scale
                for slot in o.material_slots:
                    if slot.material:
                        rgb=slot.material.diffuse_color[:3]
                        slot.material=pr.make_flat_bsdf(slot.material.name+'_preview',rgb)
                bpy.context.view_layer.update()
                pr.isorim_outline(o,pr.make_outline_material())
    iso=Path('/mnt/h/Steam/steamapps/workshop/content/294100/3819577715/Models')
    import_kit([iso/p for p in ['centipede.obj','centipede_segment_2.obj','centipede_segment_3.obj','centipede_segment_4.obj','centipede_segment_5.obj','centipede_blaster_head.obj','centipede_blaster_weapon.obj']],1.8,1)
    cat=json.loads((ROOT/'.local/scripts/batch4/manifest_cataphract_centipede.json').read_text())
    files=[cat['body']]+[p['model'] for p in cat['parts'] if not p['model'].endswith('_weapon_sr.obj')]
    import_kit([ROOT/p for p in files],6.0,cat.get('scale',1))
    # Colonist 1x1 footprint, 1.75-cell neutral scale mannequin.
    for name,at,sz in [('head',(-.9,0,1.58),(.34,.32,.34)),('torso',(-.9,0,1.03),(.48,.28,.65)),
       ('legL',(-1.04,0,.36),(.18,.20,.72)),('legR',(-.76,0,.36),(.18,.20,.72)),
       ('armL',(-1.23,0,1.0),(.15,.20,.65)),('armR',(-.57,0,1.0),(.15,.20,.65))]:
        bpy.ops.mesh.primitive_cube_add(size=1,location=at);o=bpy.context.object;o.name='colonist_'+name;o.scale=sz
        o.data.materials.append(pr.make_flat_bsdf(name,(.67,.70,.72)))
    gridmat=pr.make_flat_bsdf('cell_grid',(.22,.27,.30))
    for x in range(-2,21):
        bpy.ops.mesh.primitive_cube_add(size=1,location=(x,0,-.028));o=bpy.context.object;o.scale=(.015,11,.016);o.data.materials.append(gridmat)
    for y in range(-5,7):
        bpy.ops.mesh.primitive_cube_add(size=1,location=(8.5,y,-.028));o=bpy.context.object;o.scale=(21,.015,.016);o.data.materials.append(gridmat)
    scene.render.resolution_x=1800;scene.render.resolution_y=1080;scene.cycles.samples=16
    cam.location=Vector((8.5,-21,20));pr.look_at(cam,Vector((8.5,.0,2.5)));cd.ortho_scale=25.5
    scene.render.filepath=str(OUT/'scale_lineup.png');bpy.ops.render.render(write_still=True)

def render_state(ancient=False,flying=False):
    """Review the same matrices as AnnihilatorRender, including missing legs."""
    scene,cam,cd,center,mins,maxs,_=scene_for('annihilator_assembled')
    for o in list(scene.objects):
        if o.type=='MESH':bpy.data.objects.remove(o,do_unlink=True)
    suffix='_ancient' if ancient else ''
    entries=[('annihilator_torso' if flying else 'annihilator_torso_dmg',Matrix.Identity(4)),('annihilator_joints',Matrix.Identity(4))]
    manifest=json.loads((HERE/'manifest_batch5.json').read_text())
    matrices={}
    for key in ('lf','rf','lm','rm','lh','rh'):
        p=Vector(manifest['pivots_blender'][key]);tuck=1 if flying else 0
        matrix=Matrix.Translation(p)@Matrix.Rotation(math.radians(manifest['fold_angles'][key]*tuck),4,Vector(manifest['fold_axes_blender'][key]))@Matrix.Translation(-p)
        matrices[key]=matrix
        entries.append(('annihilator_leg_'+key+('_dmg' if not flying and key in ('lf','rh') else ''),matrix))
    for key,mount in manifest['turret_mounts_blender'].items():
        if not flying and key in ('lf','rh'):continue
        p=Vector(mount)
        entries.append(('turret_annihilator_'+('charge' if key.endswith('f') else 'arc'),Matrix.Translation(p)))
    for stem,matrix in entries:
        bpy.ops.object.select_all(action='DESELECT')
        bpy.ops.wm.obj_import(filepath=str(ROOT/'Models'/(stem+suffix+'.obj')))
        palette=pr.parse_mtl(str(ROOT/'Models'/(stem+suffix+'.mtl')))
        for o in list(bpy.context.selected_objects):
            o.matrix_world=matrix@o.matrix_world
            for slot in o.material_slots:
                name=slot.material.name.split('.')[0]
                slot.material=pr.make_flat_bsdf(name+'_state',palette[name])
            if stem=='annihilator_torso_dmg':damage_texture(o)
            bpy.context.view_layer.update()
            pr.isorim_outline(o,pr.make_outline_material())
    center=Vector((0,0,2.85 if flying else 2.65))
    name='state_'+('ancient' if ancient else 'player')+('_flying' if flying else '_damaged_missing_lf_rh')
    pr.render_view(scene,cam,cd,center+Vector((15,-19,18)),center,13.0,str(OUT/(name+'.png')),640,16)

def main():
    quick='--quick' in sys.argv
    if '--scale-only' in sys.argv:
        scale_lineup();return
    if '--late-only' in sys.argv:
        for s in ('','_ancient'):
            for v in ('top','hero'):render('annihilator_corpse'+s,v,'corpse'+s+'_'+v)
        render('annihilator_torso_dmg','hero','part_annihilator_torso_dmg',480)
        for ancient in (False,True):
            for flying in (False,True):render_state(ancient,flying)
        if not (OUT/'scale_lineup.png').exists():scale_lineup()
        return
    for palette,suffix in [('player',''),('ancient','_ancient')]:
        for view in (['top','hero'] if quick else ['top','front','side','back','hero','under']):
            render('annihilator_assembled'+suffix,view,'live_'+palette+'_'+view)
    if quick:return
    for stem in ['annihilator_torso','annihilator_torso_dmg','annihilator_joints',
                 'annihilator_leg_lf','annihilator_leg_lm','annihilator_leg_lh',
                 'annihilator_leg_lf_dmg','annihilator_leg_lm_dmg','annihilator_leg_lh_dmg',
                 'turret_annihilator_arc','turret_annihilator_charge']:
        render(stem,'hero','part_'+stem,480)
    for s in ('','_ancient'):
        for v in ('top','hero'):render('annihilator_corpse'+s,v,'corpse'+s+'_'+v)
    render('annihilator_assembled','hero','blueprint_geometry',480)
    scale_lineup()
    for ancient in (False,True):
        for flying in (False,True):render_state(ancient,flying)
    print('BATCH5_RENDER_DONE')
if __name__=='__main__':main()
