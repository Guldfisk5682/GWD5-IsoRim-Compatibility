"""Render the canonical batch, swap variants, unarmed comparisons and dropped gear.

Usage: python3 .local/scripts/batch1/render_batch1.py [--res 512 --samples 32]
This calls the repository's preview_render.py for every preview.
"""
import argparse,subprocess
from concurrent.futures import ThreadPoolExecutor,as_completed
from pathlib import Path
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[2]
BLENDER='/home/txc_king/.local/bin/blender'

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--res',type=int,default=512);ap.add_argument('--samples',type=int,default=32)
    ap.add_argument('--models',default='',help='Comma-separated manifest stems for targeted refinement renders')
    args=ap.parse_args()
    jobs=[('marine_lancer_charge','marine_lancer',''),('recon_scyther','recon_scyther',''),
          ('centipede_sword','centipede_sword',''),('marine_lancer_psy','marine_lancer/psy_equipped',''),
          ('marine_lancer_unarmed','marine_lancer/unarmed','')]
    for name,out in [('weapon_marine_charge_lance','marine_lancer/weapons/charge_lance'),
                     ('weapon_marine_psy_lance','marine_lancer/weapons/psy_lance'),
                     ('weapon_heavy_plasma_sword','centipede_sword/weapons/plasma_sword')]:
        jobs.append((name,out,'01_iso_front_right,02_iso_front_left,06_back,07_top,13_standalone_ground'))
    if args.models:jobs=[j for j in jobs if j[0] in args.models.split(',')]
    def render(job):
        name,out,only=job;log=HERE/('render_'+name+'.log')
        cmd=[BLENDER,'-b','-t','6','--python-exit-code','1','--python',str(ROOT/'.local/tools/preview_render.py'),'--',
             '--manifest',str(HERE/('manifest_'+name+'.json')),'--out',str(ROOT/'.local/renders/batch1'/out),
             '--res',str(args.res),'--samples',str(args.samples)]
        if only: cmd+=['--only',only]
        with log.open('w') as f: subprocess.run(cmd,cwd=ROOT,stdout=f,stderr=subprocess.STDOUT,check=True)
        return out
    with ThreadPoolExecutor(max_workers=3) as pool:
        futures=[pool.submit(render,j) for j in jobs]
        for f in as_completed(futures): print('RENDER_DONE',f.result(),flush=True)
    print('BATCH1_RENDER_COMPLETE',flush=True)

if __name__=='__main__': main()
