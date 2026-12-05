"""Assemble final Batch 10A evidence and exact handoff inventories."""
from pathlib import Path
import json,hashlib,html,xml.etree.ElementTree as ET
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];OUT=ROOT/'.local/renders/batch10a'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 g=json.loads((HERE/'geometry_checks.json').read_text());api=json.loads((HERE/'api82_checks.json').read_text())
 defs=ET.parse(HERE/'GWD5_Expanded_Models_10a.xml').getroot();patch=ET.parse(HERE/'GWD5_Expanded_Patches_10a.xml').getroot()
 things={p.findtext('xpath').split('"')[1]:p.findtext('value/thingDef') for p in patch.findall('.//li[@Class="PatchOperationAdd"]')}
 byfile={m['file']:m for m in api['models']};manifest=[json.loads(p.read_text()) for p in sorted(HERE.glob('manifest_exp_*.json'))]
 new=[m for m in api['models'] if m['new_10a']];legacy=[m for m in api['models'] if not m['new_10a']]
 new_geom=[m for m in g['meshes'] if Path(m['file']).name.startswith('exp_')]
 new_pass=all(not any(m[k] for k in ['non_manifold_edges','inconsistent_winding_edges','inward_components','tiny_faces_1e_5','native_drop_threshold']) for m in new_geom)
 bvh_pass=all(not m['intersections'] for m in g['bvh']['models'])
 assert new_pass and bvh_pass and api['pass']
 rows=[]
 for d in defs:
  paths=[d.findtext('model')]+[p.findtext('model') for p in d.findall('mechParts/li')]
  rows.append({'thingDef':things[d.findtext('defName')],'defName':d.findtext('defName'),'mech':d.findtext('mech')=='true','scale':float(d.findtext('scale','1')),'files':paths,'triangles_exported':sum(byfile[p]['exported_triangles'] for p in paths),'triangles_loaded':sum(byfile[p]['native_triangles'] for p in paths)})
 notes=[
  'Staging only. Production Defs/, Patches/, 1.7/, LoadFolders.xml and runtime_merged were not edited. No git add or git commit. No installation or Workshop writes.',
  'All seven new sculptures and four bespoke weapon drops are self-contained. Construction crab binds the exact Legion Hermit Crab rig. The five black variants reuse shipped OBJs in the same compatibility-pack RootDir without mesh copies.',
  'Installed Api82 Mechs.cs / Models.cs has no hideWeapon field. A single unkeyed motion=weapon part consumes the equipped-weapon drawing and bypasses the generic held-card fallback. Grenadier, both crabs and Construction crab use a closed, outline-suppressed consumer contained in their actual muzzle / snout. Dorsal mortar and claws are fixed/arm parts and remain present outside combat. The wildcard deliberately covers HE and airburst swaps and all MarchPattern / ImpactShotgun variants. It also consumes unrelated replacement guns on these integrated-weapon rigs.',
  'Native headless tests confirm weaponPart=true, wildcard parsing, hidden-consumer outline suppression, and hierarchy. Actual GPU rendering and live firing / weapon-change replay were not run; no claim of live runtime visual validation.',
  'Black Lancer and Legionary use one unkeyed approved weapon slot, supporting canonical and QCWF aliases without duplicate fallback draws. Black Tesseron retains one BeamGraser-keyed slot; QCWF_IceAge uses native mismatched-slot HeldWeapon3D at that waist mount, resolved to its bespoke anyArt 3D drop. Black Notircopa uses the approved cane as its one keyed weapon slot; BigSniper swaps use the same native own-model fallback. Seven standalone weapon bindings use anyArt=true and layFlat=true.',
  'Merge-time runtime follow-up: NoirRenderExtras.UsesOrbitalPods currently recognizes only R3D_GWD5_BlackTesseron. Add R3D_GWD5_Exp10A_Mech_BlackTesseron_player to that predicate so its four GD3.CompFloatingCannon companions render in 3D. This shared runtime file is outside 10A authorization and was left untouched.',
  'Reuse scale: Black Scyther/Lancer 1.066667 for drawSize 1.6; Black Legionary/Tesseron 0.9333333 for drawSize 1.4; Black Notircopa keeps the already drawSize-3.0 Black Apocriton scale 1.0. Graphic drawSize does not automatically scale native Mechs.Draw; these explicit scale factors preserve the approved calibration.',
  'Inherited geometry limitation: 23 reused Batch2 OBJs were loaded unchanged. 18 contain a total of 610 raw faces below area 1e-5. Api82 drops 73 of these and retains 537 tiny faces; unit normals on some inherited tiny faces collapse to zero. All positions/normals remain finite. The inherited Black Apocriton hover rig minimum is Y=0.04. These defects cannot be repaired while obeying the shared-file freeze and zero-duplication requirement. Full all-OBJ zero-dropped/tiny certification is therefore NOT satisfied.',
  'The new 55 OBJs have zero dropped faces, zero area<1e-5 faces, zero non-manifold edges, zero inconsistent winding and zero inward closed components. All seven assembled new mechs have ground Y=0; individual raised rig pieces and centered drop weapons intentionally need not touch the ground.',
  'BVH scope: exact exported triangle surfaces, no part-pair exclusions, 36 full aiming directions times three signed gait/work endpoints per distinct rig. Wheel samples include 0/90/180-degree rolling. Twelve distinct new/reused mech rigs pass 25,596 pair queries. The duplicate Construction binding is identical to the tested Hermit rig. Tiny consumers/anchors are intentional complete enclosures rather than surface intersections. No continuous-animation or live recoil replay claim.',
  'Ground truth: all named Expansion race/weapon XMLs, all South/East/North body sprites, Ancient variants, explicit Mech_* R masks, black reuse sprites and weapons were read. miaomiaogongju is 256x256 with all alpha zero. No *m.png masks exist here; graphicData.maskPath points to Mech_* textures. Vanilla Apocriton 2D and allegiance masks were extracted read-only from Biotech Assets.zip. Legionary/Tesseron/Pikeman/Apocriton and approved Batch1-3A scripts were inspected; no Constructoid or Agrihand builders exist in the designated template checkout.',
  'Visual sheets include every generated raw preview, with duplicated alias PNGs also inventoried. Young, faction, 100+ age, top, underside, both sides, closeup, in-game zoom and hero views were reviewed. The scale lineup shares one camera and one-cell grid; no per-mech image scaling. Colonist marker is 1x1 footprint and 1.50-cell height; vanilla Lancer and Scyther geometry is loaded read-only for the reference image only.',
 ]
 review_files=['ref_sheet.png','ref_ancient_masks_reuse.png','ref_notircopa.png','exp10a_walkers_comparison.png','exp10a_crabs_truck_comparison.png','exp10a_weapons_and_notircopa.png','exp10a_scale_lineup.png']
 model_files=set()
 for mf in manifest:
  model_files.add(ROOT/'Models'/mf['mtl']);model_files.add(ROOT/mf['body'])
  model_files.update(ROOT/p['model'] for p in mf['parts'])
 asset_paths=sorted(str(p.relative_to(ROOT)) for p in model_files)
 result=dict(status='staged_for_review_with_inherited_geometry_gate_failure',new_geometry_pass=new_pass,bvh_pass=bvh_pass,all_obj_zero_dropped_and_tiny_gate=False,api82=api['api'],native_checks=api['checks'],native_obj_loads=api['obj_loads'],new_obj_files=len(new),reused_obj_files=len(legacy),new_native_dropped=sum(m['dropped'] for m in new),new_native_tiny=sum(m['tiny_area_1e_5'] for m in new),inherited_native_dropped=api['inherited_dropped_faces'],inherited_native_tiny=api['inherited_loaded_tiny_faces'],bvh_queries=g['bvh']['queries'],bindings=rows,manifests=manifest,asset_files=asset_paths,review_pngs=[str((OUT/f).relative_to(ROOT)) for f in review_files],notes=notes)
 (HERE/'report_batch10a.json').write_text(json.dumps(result,indent=2))
 lines=['Batch 10A staged handoff','',f"Native Api82: {api['checks']} checks; {api['obj_loads']} OBJ loads; 20 ModelDefs / 13 mechanoid bindings / 7 standalone weapon bindings.",f"New mesh gate: PASS ({len(new)} OBJ files). BVH gate: PASS ({g['bvh']['queries']} pair queries).",'Full all-OBJ zero tiny/dropped gate: FAIL due to unchanged Batch2 source geometry.','', 'TRIANGLES (exported / native loaded)']
 lines += [f"{r['thingDef']}: {r['triangles_exported']} / {r['triangles_loaded']} ; scale {r['scale']:g}" for r in rows]
 lines+=['','PART COUNTS']
 for mf in manifest:
  lines.append(mf['key']+': '+', '.join(s['name']+'='+str(s['triangles']) for s in mf['stats']))
 lines+=['','RUNTIME AND SCOPE NOTES']+[f'{i+1}. {x}' for i,x in enumerate(notes)]
 lines+=['','REVIEW PNGS']+result['review_pngs']+['','EXACT NEW MODEL / PALETTE FILES']+asset_paths
 lines+=['','STAGED XML','.local/scripts/batch10a/GWD5_Expanded_Models_10a.xml','.local/scripts/batch10a/GWD5_Expanded_Patches_10a.xml','','REPRODUCE',
  'PYTHONDONTWRITEBYTECODE=1 /home/txc_king/.local/bin/blender -b -t 4 --python-exit-code 1 -P .local/scripts/batch10a/build_batch10a.py',
  'PYTHONDONTWRITEBYTECODE=1 /home/txc_king/.venvs/latticerun-vllm/bin/python .local/scripts/batch10a/compose_batch10a.py',
  'PYTHONDONTWRITEBYTECODE=1 /home/txc_king/.local/bin/blender -b -t 4 --python-exit-code 1 -P .local/scripts/batch10a/verify_batch10a.py -- --strict --new-only',
  '/home/txc_king/.dotnet/dotnet build .local/scripts/batch10a/api82/Api82.csproj -c Release',
  '/home/txc_king/.dotnet/dotnet .local/scripts/batch10a/api82/bin/Release/net10.0/Api82.dll /home/txc_king/dev/GWD5-IsoRim-Compatability',
  'PYTHONDONTWRITEBYTECODE=1 /home/txc_king/.local/bin/blender -b -t 4 --python-exit-code 1 -P .local/scripts/batch10a/render_batch10a.py',
  'PYTHONDONTWRITEBYTECODE=1 /home/txc_king/.local/bin/blender -b -t 4 --python-exit-code 1 -P .local/scripts/batch10a/render_details.py',
  'PYTHONDONTWRITEBYTECODE=1 /home/txc_king/.local/bin/blender -b -t 4 --python-exit-code 1 -P .local/scripts/batch10a/render_lineup.py',
  'PYTHONDONTWRITEBYTECODE=1 /home/txc_king/.venvs/latticerun-vllm/bin/python .local/scripts/batch10a/compose_reviews.py',
  'PYTHONDONTWRITEBYTECODE=1 /home/txc_king/.venvs/latticerun-vllm/bin/python .local/scripts/batch10a/report_batch10a.py',
  'Omit --new-only from strict verification to reproduce the inherited all-OBJ failure.']
 (HERE/'REPORT.txt').write_text('\n'.join(lines)+'\n')
 text='<html><meta charset="utf-8"><title>Batch 10A review</title><style>body{font:16px system-ui;background:#1d2228;color:#e4e8ec;margin:36px}a{color:#77d1ea}table{border-collapse:collapse}td,th{border:1px solid #53606b;padding:8px}img{width:100%;max-width:1800px}pre{white-space:pre-wrap}</style><h1>Batch 10A — staged review</h1><p>New geometry and native Api82 binding checks pass. The all-OBJ zero-tiny/dropped gate remains blocked by unchanged Batch2 geometry.</p><p><a href="REPORT.txt">Full report, exact part counts and runtime notes</a> · <a href="file_list.txt">Complete exact file inventory</a> · <a href="api82_checks.json">Native Api82 evidence</a> · <a href="geometry_checks.json">Topology and BVH evidence</a></p><table><tr><th>ThingDef</th><th>Exported / loaded tris</th><th>Scale</th></tr>'
 for r in rows:text+='<tr><td>'+html.escape(r['thingDef'])+'</td><td>'+str(r['triangles_exported'])+' / '+str(r['triangles_loaded'])+'</td><td>'+str(r['scale'])+'</td></tr>'
 text+='</table>'
 for f in review_files:text+='<h2>'+f+'</h2><a href="../../renders/batch10a/'+f+'"><img src="../../renders/batch10a/'+f+'"></a>'
 text+='<h2>Runtime and scope</h2>'+''.join('<p>'+html.escape(n)+'</p>' for n in notes)+'</html>'
 (HERE/'review.html').write_text(text)
 # Exact inventory includes local builders, blend sources, evidence, render aliases and logs.
 files=sorted(set(p for d in [HERE,OUT] for p in d.rglob('*') if p.is_file())|model_files)
 inventory=[dict(file=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)) for p in files if p.name not in ('file_inventory.json','file_list.txt')]
 (HERE/'file_inventory.json').write_text(json.dumps(inventory,indent=2));(HERE/'file_list.txt').write_text('\n'.join(i['file'] for i in inventory)+'\n.local/scripts/batch10a/file_inventory.json\n.local/scripts/batch10a/file_list.txt\n')
 print('REPORT_READY',len(asset_paths),'new model/palette files;',len(rows),'bindings;',len(inventory)+2,'total exact files inventoried')
if __name__=='__main__':main()
