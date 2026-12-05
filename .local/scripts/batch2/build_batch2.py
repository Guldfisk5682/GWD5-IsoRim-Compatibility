"""Rebuild Batch 2 without touching Batch 1 or either read-only installation.

Run with ordinary Python. Use --render for the standardized preview pass.
"""
from pathlib import Path
import sys,subprocess,concurrent.futures
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
BLENDER='/home/txc_king/.local/bin/blender'
def run(script):
    with (HERE/('rebuild_'+Path(script).stem+'.log')).open('w') as log:
        subprocess.run([BLENDER,'-b','-t','4','--python-exit-code','1','--python',str(HERE/script)],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,check=True)
def main():
    # Scripts share black_mech.mtl, so exports are deliberately sequential.
    for name in ['militor','scyther','lancer','legionary','tesseron','apocriton']:run('build_black_'+name+'.py')
    run('build_floating_cannons.py')
    subprocess.run([sys.executable,str(HERE/'wire_batch2.py')],cwd=ROOT,check=True)
    for script in ['audit_batch2.py','regression_batch1.py','validate_apparel_kit.py','build_showcase_assets.py','audit_showcase.py']:run(script)
    subprocess.run([sys.executable,str(HERE/'validate_batch2.py')],cwd=ROOT,check=True)
    subprocess.run([sys.executable,str(HERE/'audit_orbit_clearance.py')],cwd=ROOT,check=True)
    subprocess.run([sys.executable,str(HERE/'audit_v2_refinements.py')],cwd=ROOT,check=True)
    if '--render' in sys.argv:
        subprocess.run([sys.executable,str(HERE/'render_batch2.py')],cwd=ROOT,check=True)
        subprocess.run([sys.executable,str(HERE/'render_showcase.py')],cwd=ROOT,check=True)
        subprocess.run(['/home/txc_king/.venvs/latticerun-vllm/bin/python',str(HERE/'compose_batch2.py')],cwd=ROOT,check=True)
        subprocess.run(['/home/txc_king/.venvs/latticerun-vllm/bin/python',str(HERE/'compose_weapons_showcase.py')],cwd=ROOT,check=True)
    print('BATCH2_REBUILD_PASS; runtime helper projects and smoke harness are under runtime/ and runtime_smoke/.')
if __name__=='__main__':main()
