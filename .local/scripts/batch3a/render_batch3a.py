"""Preview wrapper: shared IsoRim renderer, 512px / 32 samples / four threads.

Adds exact unlit material-ID R masks and identical-camera detail views.
"""
import sys,json,math
from pathlib import Path
sys.dont_write_bytecode=True
import bpy
from mathutils import Vector
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'.local/tools'))
import preview_render as pr

def main():
    keys=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['observer','firefly','mosquito']
    for key in keys:
        mf=json.loads((HERE/f'manifest_{key}.json').read_text());out=ROOT/'.local/renders/batch3a'/key;out.mkdir(parents=True,exist_ok=True)
        for mode in ['young','faction','old','mask']:
            scene,cam,data,center,mins,maxs,_=pr.build_scene(mf,'young' if mode=='mask' else mode,faction_rgb=(.08,.80,.98))
            scene.render.threads_mode='FIXED';scene.render.threads=4
            span=max(maxs-mins);scale=span*1.20
            # Model inspection isolates the actual smooth surfaces from Cycles
            # inter-part cast shadows. The separate gameplay view retains them.
            for ob in scene.objects:
                if ob.type=='MESH':ob.visible_shadow=False
            # Native ModelDef.outlineMinSize suppresses the grounded axis anchor's hull.
            for ob in scene.objects:
                if ob.name.startswith(key+'_anchor_outline'):ob.hide_render=True
            if mode=='mask':
                for ob in list(scene.objects):
                    if ob.type!='MESH':continue
                    if ob.name.endswith('_outline'):ob.hide_render=True;continue
                    ob.modifiers.clear()
                    for slot in ob.material_slots:
                        if not slot.material:continue
                        name=slot.material.name.split('.')[0]
                        mat=bpy.data.materials.new('mask_'+name);mat.use_nodes=True
                        mat.node_tree.nodes.clear();output=mat.node_tree.nodes.new('ShaderNodeOutputMaterial');em=mat.node_tree.nodes.new('ShaderNodeEmission')
                        v=1 if name in mf['factionMaterials'] else 0;em.inputs['Color'].default_value=(v,v,v,1)
                        mat.node_tree.links.new(em.outputs[0],output.inputs[0]);slot.material=mat
                scene.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(0,0,0,1)
            views=[('south',Vector((0,4.5,center.z)),center,scale),('east',Vector((4.5,center.y,center.z)),center,scale),
                ('north',Vector((0,-4.5,center.z)),center,scale)]
            if mode in ['young','faction']:
                views.extend([('iso',Vector((3.2,2.9,2.35)),center,scale),('back_iso',Vector((-3.2,-2.9,2.35)),center,scale)])
            if mode=='young':
                ht=Vector(mf['preview']['head_target'])
                views.extend([('top',Vector((0,center.y-.01,5)),center,scale),('underside',Vector((2.6,2.1,-1.55)),center,scale),
                    ('detail',ht+Vector((.8,2.7,.45)),ht,.80)])
            if mode=='mask' and not mf['factionMaterials']:continue
            for name,loc,tgt,sc in views:
                pr.render_view(scene,cam,data,loc,tgt,sc,str(out/f'{mode}_{name}.png'),512,32,fit=name!='detail')
            if mode=='young':
                for ob in scene.objects:
                    if ob.type=='MESH' and not ob.name.endswith('_outline'):ob.visible_shadow=True
                bpy.ops.mesh.primitive_plane_add(size=5,location=(0,0,-.015))
                ground=bpy.context.object;ground.name='preview_ground'
                ground.data.materials.append(pr.make_flat_bsdf('preview_ground',(.31,.34,.31)))
                gridmat=pr.make_flat_bsdf('preview_grid',(.40,.44,.40))
                for axis in [0,1]:
                    for i in range(-2,3):
                        curve=bpy.data.curves.new('one_cell_grid','CURVE');curve.dimensions='3D';curve.bevel_depth=.002
                        spl=curve.splines.new('POLY');spl.points.add(1)
                        for j,t in enumerate([-2.5,2.5]):spl.points[j].co=(i,t,-.010,1) if axis==0 else (t,i,-.010,1)
                        ob=bpy.data.objects.new('one_cell_grid',curve);scene.collection.objects.link(ob);curve.materials.append(gridmat)
                pr.render_view(scene,cam,data,Vector((3.2,2.9,2.35)),Vector((0,0,.55)),2.5,
                    str(out/'young_gameplay.png'),512,32,fit=False)
            print('RENDER_MODE_DONE',key,mode,flush=True)
        print('RENDER_MODEL_DONE',key,flush=True)
if __name__=='__main__':main()
