"""Reproducible sequential driver. Never writes shared XML, assemblies or other batches."""
import os,sys,subprocess,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
BLENDER='/home/txc_king/.local/bin/blender'
env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',DOTNET_CLI_TELEMETRY_OPTOUT='1',DOTNET_NOLOGO='1')
def run(script,log):
    with (HERE/log).open('w') as f:
        subprocess.run([BLENDER,'-b','-t','4','--python-exit-code','1','--python',str(HERE/script)],cwd=ROOT,env=env,stdout=f,stderr=subprocess.STDOUT,check=True)
if __name__=='__main__':
    sys.path.insert(0,str(HERE))
    from v4_guard import verify
    print('APPROVED_FILES_UNCHANGED_BEFORE',verify(),flush=True)
    for script,log in [('build_batch3a.py','build.log'),('audit_batch3a.py','audit.log'),('audit_paint.py','paint.log'),('audit_refinement.py','refinement_audit.log')]:run(script,log)
    with (HERE/'runtime_smoke.log').open('w') as f:
        subprocess.run(['/home/txc_king/.dotnet/dotnet','run','--project',str(HERE/'runtime_smoke/RuntimeSmoke.csproj'),'-c','Release','--no-restore'],cwd=ROOT,env=env,stdout=f,stderr=subprocess.STDOUT,check=True)
    run('render_batch3a.py','render.log')
    run('render_left.py','render_left.log')
    subprocess.run([sys.executable,str(HERE/'compose_reviews.py')],cwd=ROOT,env=env,check=True)
    subprocess.run([sys.executable,str(HERE/'final_validate.py')],cwd=ROOT,env=env,check=True)
    print('APPROVED_FILES_UNCHANGED_AFTER',verify())
    print('BATCH3A_COMPLETE')
