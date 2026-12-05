"""Render fixed-color models with the shared Cycles/outline renderer only."""
from pathlib import Path
import subprocess,concurrent.futures,json
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
BLENDER='/home/txc_king/.local/bin/blender'
MECHS=['black_'+s for s in ['militor','scyther','lancer','legionary','tesseron','apocriton']]
PROPS=['weapon_high_charge_lance','weapon_needle_launcher_defence']+['floating_cannon_'+s for s in ['charge','emp','bomb','inferno']]
def render(name):
    out=ROOT/'.local/renders/batch2'/name;out.mkdir(parents=True,exist_ok=True)
    views='01_iso_front_right,02_iso_front_left,02b_iso_back_left,03_front,04_side_right,05_side_left,06_back,07_top,08_bottom_34,09_head_closeup,10_ingame_zoom' if name in MECHS else '01_iso_front_right,02b_iso_back_left,03_front,13_standalone_ground'
    cmd=[BLENDER,'-b','-t','4','--python-exit-code','1','--python',str(ROOT/'.local/tools/preview_render.py'),'--',
         '--manifest',str(HERE/f'manifest_{name}.json'),'--out',str(out),'--res','512','--samples','32','--only',views]
    with (HERE/f'render_{name}.log').open('w') as log:subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT,check=True,cwd=ROOT)
    if name in MECHS:(out/'underside.png').write_bytes((out/'08_bottom_34.png').read_bytes())
    print('RENDERED',name,flush=True)
if __name__=='__main__':
    import sys
    names=sys.argv[1:] or MECHS+PROPS
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:list(pool.map(render,names))
