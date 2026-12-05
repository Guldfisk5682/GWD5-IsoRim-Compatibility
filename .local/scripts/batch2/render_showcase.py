"""512px / 32-sample side, iso and dropped previews of nine weapons/props."""
from pathlib import Path
import subprocess,concurrent.futures
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
NAMES=['high_charge_lance','needle_launcher_defence','mini_shotgun','beam_graser','black_cane']+['floating_'+k for k in ['charge','emp','bomb','inferno']]
def render(name):
    folder=ROOT/'.local/renders/batch2/showcase'/name;folder.mkdir(parents=True,exist_ok=True)
    orbit=name=='tesseron_orbit';manifest='tesseron_orbit_showcase' if orbit else 'showcase_'+name
    flat='04_side_right' if name.startswith('floating_') else '06_back'
    views='01_iso_front_right,02b_iso_back_left' if orbit else flat+',01_iso_front_right,13_standalone_ground'
    cmd=['/home/txc_king/.local/bin/blender','-b','-t','4','--python-exit-code','1','--python',str(ROOT/'.local/tools/preview_render.py'),'--',
        '--manifest',str(HERE/f'manifest_{manifest}.json'),'--out',str(folder),'--res','512','--samples','32','--only',views]
    with (HERE/f'render_showcase_{name}.log').open('w') as log:subprocess.run(cmd,cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,check=True)
    if not orbit:(folder/'profile.png').write_bytes((folder/(flat+'.png')).read_bytes())
    print('SHOWCASE_RENDERED',name,flush=True)
if __name__=='__main__':
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:list(pool.map(render,NAMES+['tesseron_orbit']))
