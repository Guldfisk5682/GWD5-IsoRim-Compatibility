"""Validate staged merge documents and independent artifacts within Batch 4."""
from pathlib import Path
import json,copy,re,hashlib
import xml.etree.ElementTree as ET
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
def main():
 defs=ET.parse(HERE/'defs_batch4.xml').getroot();patch=ET.parse(HERE/'patches_batch4.xml').getroot()
 names=['R3D_GWD5_CataphractCentipede','R3D_GWD5_CataphractCentipede_FY','R3D_GWD5_CataphractCentipede_SR']
 assert [d.findtext('defName') for d in defs]==names
 gate=patch.find('Operation');assert gate.get('Class')=='IsoRimPackGate.PatchOperation_IfIsoRimApi' and gate.findtext('minVersion')=='69'
 ops=gate.findall('apply/operations/li');assert len(ops)==3
 for api in (68,69,82):
  ds={d.findtext('defName'):copy.deepcopy(d) for d in defs}
  if api>=69:
   for op in ops:
    assert op.get('Class')=='PatchOperationAdd';name=re.search('defName="([^"]+)"',op.findtext('xpath')).group(1)
    for node in op.find('value'):ds[name].append(copy.deepcopy(node))
  for d in ds.values():assert (d.find('thingDef') is not None)==(api>=69) and (d.findtext('smoothShading')=='true')==(api>=69)
 files=set()
 for d in defs:
  assert d.find('thingDef') is None and d.find('smoothShading') is None
  seen=set()
  for p in d.findall('mechParts/li'):
   assert p.findtext('parent') is None or p.findtext('parent') in seen
   assert p.findtext('motion')!='head'
   seen.add(Path(p.findtext('model')).stem)
  for model in d.findall('.//model'):
   path=ROOT/model.text;assert path.is_file();files.add(model.text)
   assert path.name.startswith(('cataphract_centipede','weapon_cataphract_'))
   text=path.read_text();mtl=re.findall('^mtllib (.+)$',text,re.M);assert len(mtl)==1
   material=(path.parent/mtl[0]).read_text();assert set(re.findall('^usemtl (.+)$',text,re.M))<=set(re.findall('^newmtl (.+)$',material,re.M))
 assert len(files)==13
 m=json.loads((HERE/'manifest_cataphract_centipede.json').read_text());assert abs(float(defs[0].findtext('scale'))-8/3)<1e-8
 assert {p.findtext('weapon') for p in defs[0].findall('mechParts/li') if p.find('weapon') is not None}==set(m['equipment_variants'])
 audit=json.loads((HERE/'audit_batch4.json').read_text());assert audit['issues']==[]
 assert len(audit['variants'])==2 and all(v['overlap_poses']==0 and v['triangles']<=5500 for v in audit['variants'])
 assert 'BATCH4_RUNTIME_PASS' in (HERE/'runtime_smoke.log').read_text()
 locked=json.loads((HERE/('v3_locked_assets.json' if m.get('revision')=='v3' else 'v2_locked_assets.json')).read_text())
 for file,digest in locked.items():assert hashlib.sha256((ROOT/file).read_bytes()).hexdigest()==digest,('Approved asset changed',file)
 polish=json.loads((HERE/'v2_polish_check.json').read_text())
 assert polish['locked_asset_changes']==[] and polish['paint']['gain']>=2
 if m.get('revision')=='v3':
  v3=json.loads((HERE/'v3_fy_check.json').read_text());assert v3['issues']==[] and v3['protected_asset_changes']==[]
  scale=json.loads((HERE/'scale_comparison.json').read_text());assert scale['grid_cell_size']==1 and scale['shared_orthographic_camera']
  assert abs(scale['models']['cataphract']['scale']-8/3)<1e-7
 baseline=json.loads((HERE/'baseline_readonly.json').read_text());changed=[]
 for name,digest in baseline.items():
  p=Path(name)
  if hashlib.sha256(p.read_bytes()).hexdigest()!=digest:changed.append(name)
 # Concurrent batches own their own additions. Record shared-file drift rather
 # than overwrite or revert another batch's work to make our baseline pass.
 assert not any('/MechModel/' in p or '/mnt/h/' in p or '/batch1/' in p or '/Models/' in p for p in changed),changed
 preservation=dict(baseline_files=len(baseline),changed_files=changed,note='Historical original-run baseline; current v3 start-state locks are checked separately. No shared files are restored or overwritten.')
 if m.get('revision')=='v3':preservation.update(v3_start_protected_files=len(locked),v3_start_protected_changes=[])
 (HERE/'preservation_check.json').write_text(json.dumps(preservation,indent=2))
 for f in ('cataphract_centipede/review_comparison.png','weapons_showcase.png','batch4_overview.png'):assert (ROOT/'.local/renders/batch4'/f).is_file()
 if m.get('revision')=='v3':assert (ROOT/'.local/renders/batch4/scale_comparison.png').is_file()
 from PIL import Image
 for view in ('south','east','north'):
  im=Image.open(ROOT/f'.local/renders/batch4/cataphract_centipede/mask_{view}.png').convert('RGBA')
  assert im.size==(512,512)
  white=sum(r>200 and g>200 and b>200 and alpha>200 for r,g,b,alpha in im.get_flattened_data())
  assert white>200,(view,'faction mask was obscured',white)
 print('BATCH4_VALIDATION_PASS: 3 defs, 3 API-gated bindings, 13 scoped OBJ/MTL paths; API 68/69/82 replay; independent geometry and native runtime pass; current protected hashes unchanged:',len(locked),'; historical original-run differences:',len(changed))
if __name__=='__main__':main()
