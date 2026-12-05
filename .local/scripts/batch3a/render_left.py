"""Complementary left flank checks using the same 512px/32-sample pipeline."""
import sys,json
from pathlib import Path
sys.dont_write_bytecode=True
from mathutils import Vector
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'.local/tools'))
import preview_render as pr
keys=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['observer','firefly','mosquito']
for key in keys:
    mf=json.loads((HERE/f'manifest_{key}.json').read_text())
    scene,cam,data,c,lo,hi,_=pr.build_scene(mf,'young')
    scene.render.threads_mode='FIXED';scene.render.threads=4
    for ob in scene.objects:
        if ob.type=='MESH':ob.visible_shadow=False
    for ob in scene.objects:
        if ob.name.startswith(key+'_anchor_outline'):ob.hide_render=True
    for name,loc in [('young_left',Vector((-4.5,c.y,c.z))),('young_iso_left',Vector((-3.2,2.9,2.35)))]:
        pr.render_view(scene,cam,data,loc,c,max(hi-lo)*1.2,str(ROOT/'.local/renders/batch3a'/key/(name+'.png')),512,32)
print('LEFT_FLANKS_DONE')
