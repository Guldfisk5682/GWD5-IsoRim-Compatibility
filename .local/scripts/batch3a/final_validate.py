"""Validate deliverables and record final file hashes; no asset mutations."""
import ast,hashlib,json,re,sys,xml.etree.ElementTree as ET
sys.dont_write_bytecode=True
from pathlib import Path
from PIL import Image
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];OUT=ROOT/'.local/renders/batch3a'
sys.path.insert(0,str(HERE))
from v3_guard import verify
assert verify()==28
from v4_guard import verify as verify_all
assert verify_all()["all_protected_files"]==1278
KEYS=['observer','archo_hunter','firefly','mosquito']
for p in HERE.glob('*.py'):ast.parse(p.read_text(),filename=str(p))
for name in ['defs_batch3a.xml','patches_batch3a.xml']:assert len(ET.parse(HERE/name).getroot())==4
audit=json.loads((HERE/'audit_batch3a.json').read_text());assert audit['issues']==0
manifests=[json.loads((HERE/f'manifest_{key}.json').read_text()) for key in KEYS]
triangles=sum(m['triangles'] for m in audit['models']);files=sum(1+len(m['parts']) for m in manifests)
runtime=(HERE/'runtime_smoke.log').read_text()
match=re.search(r'RUNTIME_SMOKE_PASS (\d+) checks; Api 82; 4 defs; (\d+) OBJ files; (\d+) triangles',runtime)
assert match and int(match[2])==files and int(match[3])==triangles
assert 'NATIVE_TRIANGLE_FILTER' not in runtime and 'Unhandled exception' not in runtime
assets=json.loads((HERE/'assets_sha256.json').read_text());assert len(assets)==files+4
for p,digest in assets.items():assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==digest,p
render_report={'settings':{'source_resolution':[512,512],'cycles_samples':32,'blender_threads':4,'model_views_cast_shadows':False,'gameplay_cast_shadows':True},'models':{}}
base=['young_'+v for v in ['south','east','north','iso','back_iso','top','underside','detail','gameplay','left','iso_left']]
base += ['faction_'+v for v in ['south','east','north','iso','back_iso']]
base += ['old_'+v for v in ['south','east','north']]
for key in KEYS:
    stems=base+([] if key=='archo_hunter' else ['mask_south','mask_east','mask_north'])
    images={}
    for stem in stems:
        p=OUT/key/(stem+'.png')
        with Image.open(p) as img:assert img.size==(512,512),(p,img.size);img.verify()
        images[p.name]=hashlib.sha256(p.read_bytes()).hexdigest()
    with Image.open(OUT/key/'review_comparison.png') as img:img.verify()
    render_report['models'][key]={'images':images,'review_comparison_sha256':hashlib.sha256((OUT/key/'review_comparison.png').read_bytes()).hexdigest()}
with Image.open(OUT/'batch3a_overview.png') as img:img.verify()
(HERE/'render_manifest.json').write_text(json.dumps(render_report,indent=2)+'\n')
assert json.loads((HERE/'refinement_audit.json').read_text())['structure']['observer']['dorsal_intake_components']==2
print(f'FINAL_DELIVERABLES_PASS: {files+4} model assets; {triangles} triangles; {match[1]} native checks; 85 source renders; 4 comparison sheets; overview; staged XML; all audits.')
