"""Generate an exact Batch 7 deliverable inventory and review report."""
import sys
sys.dont_write_bytecode=True
import json,hashlib
from pathlib import Path
from datetime import datetime,timezone
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];OUT=ROOT/'.local/renders/batch7'

SOURCES=['reference_batch7.py','reference_v2.py','kit_batch7.py','build_batch7.py','build_v3.py','compose_batch7.py','verify_batch7.py','render_batch7.py','render_combined_lineup.py','compose_combined_lineup.py','sheets_batch7.py','report_batch7.py','runtime/Batch7Smoke.csproj','runtime/Program.cs','texture_runtime/TextureJoin.csproj','texture_runtime/Program.cs']
EVIDENCE=['reference_audit.json','reference_audit_v2.json','v1_baseline.json','v2_baseline.json','v3_preservation.json','manifest_batch7.json','roster_batch7.json','verification.json','runtime_verification.json','lineup_labels.json','combined_lineup.json','visual_review.json','build_v3.log','verify.log','runtime.log','render_v3.log','combined_render.log']
STAGED=['GWD5_Models_batch7.xml','GWD5_Patches_batch7.xml']
SHEETS=['ref_sheet.png','turrets_giant_comparison.png','turrets_player_heavy_comparison.png','turrets_mech_and_shields.png','turrets_scale_lineup.png','all_turrets_and_buildings_scale_lineup.png']

def main():
 v=json.loads((HERE/'verification.json').read_text());assert v['pass_']
 native=v['native'];entries=json.loads((HERE/'roster_batch7.json').read_text())
 files=[]
 for name in sorted(v['assets']):
  files.extend([ROOT/'Models'/name,(ROOT/'Models'/name).with_suffix('.mtl')])
 files.extend(HERE/name for name in SOURCES+EVIDENCE+STAGED)
 files.extend(sorted(OUT.glob('*.png')))
 files.extend(sorted((OUT/'references').glob('*.png')))
 files.extend([HERE/'REPORT.md',HERE/'file_list.txt',HERE/'file_inventory.json'])
 paths=sorted(set(str(p.relative_to(ROOT)) for p in files))
 (HERE/'file_list.txt').write_text('\n'.join(paths)+'\n')
 min_gap=min(a['vertical_separation'] for s in v['yaw_sweeps'] for a in s['angles']);max_gap=max(a['vertical_separation'] for s in v['yaw_sweeps'] for a in s['angles'])
 surgical=v['surgical_v3'];combined=json.loads((HERE/'combined_lineup.json').read_text())
 lines=['# Batch 7 v3 — rear-swept inferno vents, precision railgun and complete Phase 3 lineup','',
 'Batch 7 retains **24 OBJ/MTL pairs** bound to **21 ThingDefs**. This pass changes three turret-head meshes and adds a complete Phase 3 world-cell showcase.','',
 '24 OBJ + 24 matching MTL files: 23 original authored meshes and one oriented/scaled derivative of our approved arc mesh. This refinement writes only Batch 7 model, script and render paths. XML remains staged. No git staging or commits were performed.','',
 '## Exactly three mesh changes','',
 '- `Models/turret_gwd5_giant_top_inferno.obj`: all four thermal exhaust pods sweep rearward-outward at **132° yaw**, with 10° upward pitch. Measured from the actual exported vertex clouds, not just builder constants. All non-pod colored geometry is unchanged.',
 '- `Models/turret_gwd5_mech_inferno_top.obj`: the same rear-swept exhaust geometry at the approved 0.48× scale, retaining the simplified v2 detail count.',
 f'- `Models/turret_gwd5_railgun_top.obj`: the accelerator slit at X=0.90 is **{surgical["rail_gap_at_x_0_9"]["v3"]:.6f} cells**, versus **{surgical["rail_gap_at_x_0_9"]["v2"]:.6f}** in v2: **one-third** of the v2 width. Both rails and their collars move inward; tips taper closely and the thin matte channels remain seated within the taper.',
 '', '**The other 21 Batch 7 OBJs are byte-identical to v2. All 24 MTLs, all Batch 8 OBJ/MTL files, the original approved arc, and the protected Defs/Patches/runtime DLL match the pre-edit SHA-256 baseline.** The approved v2 palette, bases, barrels, shields and other forms remain frozen.',
 '', 'V2 models, scripts, evidence and renders are archived under `.local/scripts/batch7/snapshot_v2/` and `.local/renders/batch7/snapshot_v2/`. V1 snapshots are also retained. Archives and drafts are excluded from the current deliverable inventory.','',
 '## Combined world-cell showcase','',
 '- `all_turrets_and_buildings_scale_lineup.png` contains **all 21 Batch 7 bindings in row 1** and **all 18 Batch 8 bindings in row 2**, including all **17 distinct facility meshes/states**. Shared appearances and faction/script variants are drawn separately and labeled.',
 '- One scene, one shared orthographic camera, 45° elevation. Every grid square is exactly one world cell. Native footprint fit is applied, with no per-object presentation scaling. Every footprint border aligns to integer cell boundaries.',
 '- Includes all shield variants, the open and sealed capsules, all three server states, all psychic marrow variants, the 6×4 aircraft facility and the 11×10 central recharger.',
 '- Batch 8 models, materials and metadata were read only. Model hashes were checked again after rendering. Exact positions, fit factors, camera values, coverage and source hashes are recorded in `combined_lineup.json`.','',
 '## Verified conventions','',
 '- Native turret forward: **+X**, in raw OBJ and native loaded coordinates. Inspected the stock charge blaster, mortar and mini turrets; native draw code uses `aim - 90°`.',
 '- Export axes: shared `iso_export.py` maps Blender `(x, y, z)` to OBJ `(x, z, -y)`; the native loader flips OBJ Z. All tops use an origin at `(0,0,0)` with a lower bearing at local Y=0.',
 '- Stock large base spans X ±0.8576, OBJ Y 0–0.795. Its charge head spans X -0.40–0.72, Y -0.16–0.13 and uses topHeight 0.90. Stock gun meshes may extend below their pivot; our heads deliberately keep every moving vertex at or above the pivot.',
 '- `ModelEntry.FootprintFit`: `sx = ThingDef.size.x / builtFor.x`, `sz = ThingDef.size.z / builtFor.y`, `sy = sqrt(sx * sz)`. `graphicData.drawSize` is not used. Actual installed Api 82 method invoked for every binding.',
 '- AutoMortar uses builtFor `(2,2)` against real size `(3,3)`: base, head and topHeight all scale by 1.5. The rendered AutoMortar shows this fitted size.',
 '- Arc wrapper: import the approved authored mesh, rotate Blender Z by **-90°**, apply uniform **1.20×** scale, export to `Models/turret_gwd5_arc_top.obj`. Original arc OBJ checksum is unchanged. No proprietary OBJ is copied or serialized.','',
 '## Verification results','',
 f'- Installed **IsoRim Api {native["api"]}**: **24/24** real `ObjLoader.Load` calls passed, with **zero dropped faces**, finite positions/normals, and actual native smooth-normal generation.',
 '- All 21 staged definitions passed actual Verse XML deserialization after the actual `PatchOperationAdd.ApplyWorker` applied each Api 69 binding. The profiling wrapper requires a live game, so the harness invokes its native patch worker directly.',
 '- All 24 meshes: zero tiny triangles below `1e-5`, zero NaN/Inf, zero nonmanifold or inconsistent edges, positive signed volume for every closed component, and minY=0 (within numerical tolerance).',
 f'- **17 rotating bindings × 8 yaw poses = 136 checks**, at 0°, 45°, 90°, 135°, 180°, 225°, 270°, 315°: **zero BVH triangle intersections**. Bearing clearance is {min_gap:.4f}–{max_gap:.4f} cells after footprint fitting.',
 '- Base and head occupy strictly disjoint vertical intervals. This proves no containment and no collision for the continuous yaw sweep between the eight sampled poses as well.',
 '- All barrel-forward checks match the measured native +X convention. Giant 4×4 bases span **4.6 cells**, and the 5×5 mortar base spans **5.8 cells**.',
 '- Native DLL smoke tests and Blender previews were run. Live map rendering was not exercised in this pass.','',
 '## Exact mesh files and triangle counts','',
 'Each row lists an OBJ and its separate matching MTL. All paths are relative to the repository root.','',
 '| OBJ file | Triangles | MTL file |','|---|---:|---|']
 for name,a in sorted(v['assets'].items()):lines.append(f'| `Models/{name}` | {a["triangles"]} | `Models/{Path(name).with_suffix(".mtl").name}` |')
 lines += ['',f'Total unique mesh triangles: **{sum(a["triangles"] for a in v["assets"].values()):,}**. Base/static meshes: 400–1,400 target budget; tops: 350–1,100. All are within budget.','',
 '## Binding dimensions and bearing heights','',
 '`surfaceHeight=0` for all entries. Static wreck and shields deliberately have no topModel; the wreck does not rotate.','',
 '| ThingDef | builtFor | Real size | topHeight (before fit) |','|---|---|---|---:|']
 for e in entries:
  sz=e['builtFor'][0];actual=3 if e['thing']=='PlayerTurret_AutoMortar' else sz
  height=f"{e['topHeight']:.3f}" if e['top'] else 'static'
  lines.append(f'| `{e["thing"]}` | {sz}×{sz} | {actual}×{actual} | {height} |')
 lines += ['','## Visual review and rendered PNGs','',
 'The changed inferno and railgun top/side/hero views were refreshed. The unchanged approved v2 views are reused in regenerated v3 comparison sheets. All three comparison sheets, the turret scale sheet and the combined two-row showcase were visually inspected. The combined render uses 20 Cycles samples with denoising; detail tiles use 32. All renders use Api 69-style outlines/smoothing.','',
 'The exact per-image review record, final PNG checksums and dimensions are in `visual_review.json`.','']
 for name in SHEETS:lines.append(f'- `{str((OUT/name).relative_to(ROOT))}`')
 lines += ['', 'All individual render PNGs:','']
 for p in sorted(OUT.glob('*.png')):
  if p.name not in SHEETS:lines.append(f'- `{p.relative_to(ROOT)}`')
 for p in sorted((OUT/'references').glob('*.png')):lines.append(f'- `{p.relative_to(ROOT)}` (original 2D reference)')
 lines += ['','## Staged XML, builders and evidence','']
 for name in STAGED+SOURCES+EVIDENCE:lines.append(f'- `.local/scripts/batch7/{name}`')
 lines += ['','`file_list.txt` lists every deliverable, evidence file and rendered PNG exactly. `file_inventory.json` records sizes and SHA-256 checksums; recursive hashes exclude the inventory itself. Generated dotnet bin/obj dependency caches and pre-existing prompt/runner logs are excluded from the authored deliverable list.','',
 '## Reproduce','',
 '```bash',
 '/home/txc_king/.local/bin/blender -b -t 4 --python-exit-code 1 -P .local/scripts/batch7/build_v3.py',
 '/home/txc_king/.local/bin/blender -b -t 4 --python-exit-code 1 -P .local/scripts/batch7/verify_batch7.py',
 '/home/txc_king/.local/bin/blender -b -t 4 --python-exit-code 1 -P .local/scripts/batch7/render_batch7.py -- --only Turret_GiantChargeInferno,PlayerTurret_AutoInferno,PlayerTurret_RailgunTurret,lineup',
 '/home/txc_king/.local/bin/blender -b -t 4 --python-exit-code 1 -P .local/scripts/batch7/render_combined_lineup.py',
 '/home/txc_king/.venvs/latticerun-vllm/bin/python -B .local/scripts/batch7/compose_combined_lineup.py',
 '/home/txc_king/.venvs/latticerun-vllm/bin/python .local/scripts/batch7/sheets_batch7.py',
 '/home/txc_king/.venvs/latticerun-vllm/bin/python .local/scripts/batch7/report_batch7.py','```','']
 (HERE/'REPORT.md').write_text('\n'.join(lines))
 missing=[str(p) for p in files if not p.exists() and p.name!='file_inventory.json'];assert not missing,missing
 inventory={str(p.relative_to(ROOT)):{'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(set(files)) if p.exists() and p.name!='file_inventory.json'}
 (HERE/'file_inventory.json').write_text(json.dumps(dict(created=datetime.now(timezone.utc).isoformat(),files=inventory),indent=2)+'\n')
 print(f'BATCH7_REPORT: {len(v["assets"])} meshes, {len(entries)} bindings, {len(list(OUT.glob("*.png")))} PNGs, {len(paths)} exact deliverable paths.')
if __name__=='__main__':main()
