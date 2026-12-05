"""Full final gates, reusing unchanged Firefly/Mosquito render sets by asset hash."""
import sys,subprocess,json,hashlib
from pathlib import Path
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
sys.path.insert(0,str(HERE))
from run_batch3a import run,env,BLENDER
from v4_guard import verify

def model_hashes(key):
 return {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'Models').glob(key+'*') if p.is_file()}
def render(script,log,keys):
 with (HERE/log).open('w') as f:
  subprocess.run([BLENDER,'-b','-t','4','--python-exit-code','1','--python',str(HERE/script),'--']+keys,cwd=ROOT,env=env,stdout=f,stderr=subprocess.STDOUT,check=True)
print('ISOLATION_BEFORE',verify(),flush=True)
before={key:model_hashes(key) for key in ['firefly','mosquito']}
run('build_batch3a.py','build.log')
changed=['observer']+[key for key in before if before[key]!=model_hashes(key)]
print('FINAL_RENDER_KEYS',changed,'unchanged model renders reused by exact asset hashes',flush=True)
for script,log in [('audit_batch3a.py','audit.log'),('audit_paint.py','paint.log'),('audit_refinement.py','refinement_audit.log')]:run(script,log)
with (HERE/'runtime_smoke.log').open('w') as f:
 subprocess.run(['/home/txc_king/.dotnet/dotnet','run','--project',str(HERE/'runtime_smoke/RuntimeSmoke.csproj'),'-c','Release','--no-restore'],cwd=ROOT,env=env,stdout=f,stderr=subprocess.STDOUT,check=True)
render('render_batch3a.py','render_observer_final.log',changed)
render('render_left.py','render_left_observer_final.log',changed)
subprocess.run([sys.executable,str(HERE/'compose_reviews.py')],cwd=ROOT,env=env,check=True)
subprocess.run([sys.executable,str(HERE/'final_validate.py')],cwd=ROOT,env=env,check=True)
print('ISOLATION_AFTER',verify(),flush=True)
print('BATCH3A_V4_COMPLETE')
