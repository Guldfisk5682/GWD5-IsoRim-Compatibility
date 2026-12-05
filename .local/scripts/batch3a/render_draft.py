"""Fast canonical visual gate, using the final requested 512px / 32 samples."""
import sys,json
from pathlib import Path
sys.dont_write_bytecode=True
import bpy
from mathutils import Vector
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'.local/tools'))
import preview_render as pr
keys=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['observer','firefly','mosquito']
for key in keys:
    mf=json.loads((HERE/f'manifest_{key}.json').read_text());out=ROOT/'.local/renders/batch3a'/key
    scene,cam,data,c,lo,hi,_=pr.build_scene(mf,'faction',faction_rgb=(.08,.80,.98))
    scene.render.threads_mode='FIXED';scene.render.threads=4
    for ob in scene.objects:
        if ob.type=='MESH':ob.visible_shadow=False
    for ob in scene.objects:
        if ob.name.startswith(key+'_anchor_outline'):ob.hide_render=True
    for name,loc in [('south',Vector((0,4.5,c.z))),('east',Vector((4.5,c.y,c.z))),
                     ('north',Vector((0,-4.5,c.z))),('iso',Vector((3.2,2.9,2.35)))]:
        pr.render_view(scene,cam,data,loc,c,max(hi-lo)*1.20,str(out/f'draft_v2_{name}.png'),512,32)
print('DRAFT_DONE')
