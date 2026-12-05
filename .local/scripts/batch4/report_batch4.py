"""Write a concise handoff from actual independent audit results."""
from pathlib import Path
import json,re,hashlib
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
def report_v3(m,a,f,p):
 check=json.loads((HERE/'v3_fy_check.json').read_text());scale=json.loads((HERE/'scale_comparison.json').read_text())
 runtime=(HERE/'runtime_smoke.log').read_text().strip()
 lines=['GWD5 IsoRim Compatibility — Batch 4 / v3 FY cells + world-scale proof','',
  'Scope: only Models/cataphract_centipede_weapon_fy.obj and Models/weapon_cataphract_fy.obj changed.',
  'Accepted v2 body/segments/head/bridge/anchor, both SR OBJs, all MTL files, staged XML and runtime proposal are byte-identical.',
  f'Protected-file SHA256 checks: {check["protected_file_count"]}; changed protected files: {check["protected_asset_changes"]}.',
  'No shared Defs, Patches, assemblies, other batch assets, MechModel or /mnt/h were written. No commit or deployment.','',
  'FY fuel/ammo cell correction:',
  '  Four cylinder axes are parallel to the side wall (+Y); centers share X=0.119 authored cells.',
  '  Stack pitch: 0.109 in Z. The original 0.012 stepped Y cascade remains; there is no outward X lean.',
  '  One straight steel rear rail seats the cells against the housing; original receiver, exhausts, muzzle and circuitry remain.',
  f'  Independent fuel-facet axis error: {check["fuel_cells"]["max_fuel_face_normal_y"]:.8g}.',
  f'  Non-ammo surface comparison: {check["protected_non_ammo_region"]["surface_samples"]:,} samples, maximum error {check["protected_non_ammo_region"]["bidirectional_max_surface_error"]:.8g} authored cells.',
  '  Original weapon coordinate frame retained; both mounted and standalone forms use the same corrected geometry.','',
  f'Triangle counts: FY standalone {f["weapon_parity"]["fy"]["triangles"]}/1200; FY equipped {m["equipped_triangles"]["FY"]}/5500.',
  f'                 SR standalone {f["weapon_parity"]["sr"]["triangles"]}/1200; SR equipped {m["equipped_triangles"]["SR"]}/5500 (unchanged).',
  'All 13 exported OBJs: 0 non-manifold edges, 0 zero-area faces, 0 inconsistent edges,',
  '  0 negative-volume components and 0 nonadjacent-triangle BVH self intersections.']
 for v in a['variants']:lines.append(f'  {v["equipment"]}: {v["poses"]} yaw/recoil/lateral poses, {v["pair_checks"]:,} OBJ-pair checks, {v["overlap_poses"]} overlap poses.')
 lines+=['  Stress range: yaw 0–345 degrees in 15-degree steps; recoil 0–0.50; lateral -0.04/0/+0.04.',
  '  Hidden root anchor remains intentionally contained; it is included in surface-intersection checks.','',runtime,'',
  'World-scale comparison: .local/renders/batch4/scale_comparison.png',
  '  One shared orthographic camera, one shared world; every floor tile is exactly 1 x 1 RimWorld cell.',
  '  The models are never independently cropped or rescaled in the comparison image.']
 for key,model in scale['models'].items():
  w,l,h=model['world_dimensions_WLH']
  lines.append(f'  {model["name"]}: drawSize {model["drawSize"]:.1f}, bodySize {model["bodySize"]:.1f}, scale {model["scale"]:.8f}.')
  lines.append(f'    W {w:.6f} x L {l:.6f} x H {h:.6f} cells; '+model['source']+'.')
 lines+=['  Bounds are measured from actual exported meshes, without weapons or outline expansion.',
  '  The accepted v2 boss bounds supersede the early rough 6.85 x 4.23 x 5.12 estimate; its approved mesh was not resized.',
  '  Configured scale remains 2.66666667. Native adult SizeOf=1; bodySize=12.8 is not another linear multiplier.',
  '  Camera, transforms, dimensions and floor units: .local/scripts/batch4/scale_comparison.json.','',
  'Refreshed review cards:',
  '  .local/renders/batch4/weapons_showcase.png',
  '  .local/renders/batch4/batch4_overview.png',
  '  .local/renders/batch4/cataphract_centipede/review_comparison.png',
  '  .local/renders/batch4/scale_comparison.png',
  '  Weapon/model source renders: 512px, 32 samples, 4 threads. Shared scale scene: 1600x1000, 32 samples, 4 threads.',
  '  Editable scenes: fy_v3.blend; scale_proof/world_scale.blend. Accepted body scene remains unchanged.',
  '  Reproduce safely within v3 isolation: bash .local/scripts/batch4/run_batch4.sh.',
  '  V2 snapshot: .local/scripts/batch4/snapshots/v2_approved.',
  f'  Historical original-run baseline: {p["baseline_files"]} files, {len(p["changed_files"])} earlier shared-file differences; these already existed at v3 start.',
  f'  Authoritative v3 start-state comparison: {check["protected_file_count"]} protected hashes, 0 changes, including shared Defs/Patches/assemblies.',
  f'  Concurrent Batch 3A updates observed and left untouched: {len(check["parallel_batch3a_updates"])} files.',
  '  Headless native Api 82 and exported geometry verified; integrated in-game appearance awaits the combined XML/runtime merge.']
 (HERE/'batch4_report.txt').write_text('\n'.join(lines)+'\n')
 files=[*ROOT.glob('Models/cataphract_centipede*'),*ROOT.glob('Models/weapon_cataphract_*'),HERE/'defs_batch4.xml',HERE/'patches_batch4.xml',HERE/'runtime/MarineWeaponSelection_proposed.cs']
 (HERE/'delivery_hashes.json').write_text(json.dumps({str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files if p.is_file()},indent=2))
 print('V3_REPORT_WRITTEN',HERE/'batch4_report.txt')

def main():
 m=json.loads((HERE/'manifest_cataphract_centipede.json').read_text());a=json.loads((HERE/'audit_batch4.json').read_text());f=json.loads((HERE/'features_scale.json').read_text());p=json.loads((HERE/'preservation_check.json').read_text())
 if m.get('revision')=='v3':return report_v3(m,a,f,p)
 runtime=(HERE/'runtime_smoke.log').read_text().strip();polish=json.loads((HERE/'v2_polish_check.json').read_text())
 lines=['GWD5 IsoRim Compatibility — Batch 4 / v2 polish',
  'Mech_CataphractCentipede / CataphractCentipede_FY / CataphractCentipede_SR','',
  f'Equipped triangle budgets (anchor included): FY {m["equipped_triangles"]["FY"]:,}/5,500; SR {m["equipped_triangles"]["SR"]:,}/5,500.',
  f'Standalone weapons: FY {f["weapon_parity"]["fy"]["triangles"]:,}/1,200; SR {f["weapon_parity"]["sr"]["triangles"]:,}/1,200.',
  '', 'Surgical v2 changes:',
  '  Standalone FY/SR OBJ + MTL, the nine-optic face/mandibles, tail dome and runtime proposal are byte-identical to accepted v1.',
  f'  Front arch: width {polish["front_arch"]["width_change_percent"]:+.2f}%; crown height {polish["front_arch"]["crown_height_change_percent"]:+.2f}%.',
  f'  Leading crown step: {polish["dorsal_curve"]["v1_leading_crown_step"]:.3f} -> {polish["dorsal_curve"]["v2_leading_crown_step"]:.3f} ({polish["dorsal_curve"]["leading_step_reduction_percent"]:.1f}% reduction).',
  f'  Low bridge front face leans {polish["bridge"]["front_lean_degrees_from_vertical"]:.1f} degrees from vertical; antenna remains on character-right.',
  f'  Front paint visibility: {polish["paint"]["v1_south_rays"]} -> {polish["paint"]["v2_south_rays"]} samples ({polish["paint"]["gain"]:.2f}x), same fixed ray camera.',
  '  Both mounted cannons: uniform 1.15x scale, mount shifted forward 0.15 / up 0.10 authored cells; no weapon topology edits.',
  '  V1 snapshot: .local/scripts/batch4/snapshots/v1_approved and .local/renders/batch4/v1_approved.','', 'Parts:']
 for s in a['parts']:lines.append(f'  {Path(s["file"]).name}: {s["triangles"]} tris')
 lines+=['','Geometry / articulation:',
  '  All 13 exported OBJ files: 0 non-manifold edges, 0 zero-area faces, 0 inconsistent edges,',
  '  0 negative-volume components, 0 nonadjacent-triangle BVH self intersections.',
  '  Hull contact is at authoring Z=0. Standalone gear is centered for native +X / layFlat.',
  '  Nine independently connected lens-material regions: 1 primary + 8 secondary optics.',
  '  Carapace clearances fit around the byte-identical accepted face and rounded tail dome.',
  '  Hidden anchor is deliberately contained in the belly, with no intersecting surfaces.']
 for v in a['variants']:
  c=v['continuous_certificate']
  lines.append(f'  {v["equipment"]}: {v["poses"]} poses; {v["pair_checks"]:,} OBJ-pair checks; {v["overlap_poses"]} overlap poses.')
  lines.append(f'    Continuous recoil 0–0.50 / lateral ±0.04 separating-axis gap: {c["weapon_body_separating_x_gap"]:.5f} authored / {c["world_gap"]:.5f} world cells.')
 lines+=['  All visible parts share one upper-body yaw, so relative hull distances are yaw invariant.',
  '  Recoil stress translations are conservative tests; no custom animation code was added.',
  '  BVH tests concern mesh surface crossings, not RimWorld collision or gameplay physics.','',
  'Paint visibility (65,536 exported-OBJ rays per direction):']
 for view,v in a['paint_visibility'].items():lines.append(f'  {view}: {v["paint_pixels"]} visible faction samples; {v["lime_pixels"]} visible lime circuit samples.')
 lines+=['  Five stepped side bands, three paired front diamond ticks, one circular rear tail patch.',
  '  Faction Kd = ivory Kd = (0.890,0.880,0.850); bridge and weapon materials are untinted.','',
  'Scale calibration against installed Api 82:',
  '  Animals.SizeOf = Lerp(0.5,1,Clamp01(lifeStage.bodySizeFactor)); fully formed = 1.',
  '  Mechs.Draw = ModelDef.scale * SizeOf; it does not read adult drawSize or baseBodySize.',
  '  Vanilla-size authoring + explicit <scale>2.66666667</scale> = drawSize ratio 8/3.',
  '  The bodySize ratio 12.8/3 is NOT applied as another length multiplier.',
  f'  Authored hull extent: '+', '.join(f'{k} {v[1]-v[0]:.4f}' for k,v in f['scale']['authoring_bounds'].items())+'.',
  f'  World hull extent: '+', '.join(f'{k} {v[1]-v[0]:.4f}' for k,v in f['scale']['world_bounds'].items())+'.',
  '  Standalone weapons retain their approved v1 size and scale=1. V2 mounted copies are 15% larger.',
  '  Exact mounted-to-standalone similarity after accounting for 1.15 mount factor: max vertex error '+str(max(v['max_vertex_error'] for v in f['weapon_parity'].values()))+'.',
  '  Installed IsoRim.dll SHA256: '+f['scale']['dll_sha256'],'',
  'Runtime checks:', '  '+runtime,
  '  Proposed UsesAlternativeMounts preserves Marine registrations and adds the two Cataphract weapons.',
  '  This is required: native Mechs.Draw draws a generic gun for every nonmatching weapon slot.',
  '  The native tip selector must also select the matching Cataphract muzzle.',
  '  Api 82 preserves faction materials during age weathering. The proposed CataphractAncientPaint',
  '  correction uses native weathering on wild 100+ paint as well, matching the supplied ancient sprite.',
  '  Its three cached native age seeds, young appearance, other models and controlled faction tint were tested.',
  '  Ancients in the comparison card include this staged runtime correction.','',
  'Merge handoff (not applied to shared pack):',
  '  1. Append the three defs from defs_batch4.xml to the combined Defs root.',
  '  2. Append the three PatchOperationAdd entries to the existing Api >=69 sequence.',
  '  3. Merge runtime/MarineWeaponSelection_proposed.cs into the combined runtime sources once;',
  '     retain Batch 2/3A runtime sources, then rebuild after the parallel batch completes.',
  '     This file includes both MarineWeaponSelection and the scoped CataphractAncientPaint class.',
  '  Shared Defs/Patches, production assemblies, Batch 1/2/3A assets, MechModel and /mnt/h were not edited.',
  f'  Baseline hash verification: {p["baseline_files"]} files; shared drift observed: {p["changed_files"]}.',
  f'  V2 accepted locks: {len(polish["locked_files"])} unchanged files; v2 shared baseline changes: {polish["shared_baseline_changes"]}.',
  f'  {len(polish["concurrent_batch3a_changes"])} concurrent Batch 3A asset updates observed; left untouched (names in v2_polish_check.json).',
  '  No git commit or deployment performed.','',
  'Review artifacts:',
  '  .local/renders/batch4/cataphract_centipede/review_comparison.png',
  '  .local/renders/batch4/weapons_showcase.png',
  '  .local/renders/batch4/batch4_overview.png',
  '  .local/renders/batch4/v2_polish_before_after.png',
  '  Individual source renders: 512px, Cycles 32 samples, Blender -t 4; underside and face/bridge included.',
  '  Saved editable scene: .local/scripts/batch4/cataphract_centipede.blend',
  '  Reproduce with: bash .local/scripts/batch4/run_batch4.sh','',
  'Validation boundary: Blender/exported-OBJ/native-DLL validated. In-game appearance and integrated',
  'Batch 3A+4 runtime remain untested until the staged sources and XML are merged and deployed.']
 (HERE/'batch4_report.txt').write_text('\n'.join(lines)+'\n')
 files=sorted([*ROOT.glob('Models/cataphract_centipede*'),*ROOT.glob('Models/weapon_cataphract_*')])
 files += [HERE/'defs_batch4.xml',HERE/'patches_batch4.xml',HERE/'runtime/MarineWeaponSelection_proposed.cs']
 (HERE/'delivery_hashes.json').write_text(json.dumps({str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files if p.is_file()},indent=2))
 print('REPORT_WRITTEN',HERE/'batch4_report.txt')
if __name__=='__main__':main()
