# Batch 7 v3 — rear-swept inferno vents, precision railgun and complete Phase 3 lineup

Batch 7 retains **24 OBJ/MTL pairs** bound to **21 ThingDefs**. This pass changes three turret-head meshes and adds a complete Phase 3 world-cell showcase.

24 OBJ + 24 matching MTL files: 23 original authored meshes and one oriented/scaled derivative of our approved arc mesh. This refinement writes only Batch 7 model, script and render paths. XML remains staged. No git staging or commits were performed.

## Exactly three mesh changes

- `Models/turret_gwd5_giant_top_inferno.obj`: all four thermal exhaust pods sweep rearward-outward at **132° yaw**, with 10° upward pitch. Measured from the actual exported vertex clouds, not just builder constants. All non-pod colored geometry is unchanged.
- `Models/turret_gwd5_mech_inferno_top.obj`: the same rear-swept exhaust geometry at the approved 0.48× scale, retaining the simplified v2 detail count.
- `Models/turret_gwd5_railgun_top.obj`: the accelerator slit at X=0.90 is **0.153334 cells**, versus **0.460000** in v2: **one-third** of the v2 width. Both rails and their collars move inward; tips taper closely and the thin matte channels remain seated within the taper.

**The other 21 Batch 7 OBJs are byte-identical to v2. All 24 MTLs, all Batch 8 OBJ/MTL files, the original approved arc, and the protected Defs/Patches/runtime DLL match the pre-edit SHA-256 baseline.** The approved v2 palette, bases, barrels, shields and other forms remain frozen.

V2 models, scripts, evidence and renders are archived under `.local/scripts/batch7/snapshot_v2/` and `.local/renders/batch7/snapshot_v2/`. V1 snapshots are also retained. Archives and drafts are excluded from the current deliverable inventory.

## Combined world-cell showcase

- `all_turrets_and_buildings_scale_lineup.png` contains **all 21 Batch 7 bindings in row 1** and **all 18 Batch 8 bindings in row 2**, including all **17 distinct facility meshes/states**. Shared appearances and faction/script variants are drawn separately and labeled.
- One scene, one shared orthographic camera, 45° elevation. Every grid square is exactly one world cell. Native footprint fit is applied, with no per-object presentation scaling. Every footprint border aligns to integer cell boundaries.
- Includes all shield variants, the open and sealed capsules, all three server states, all psychic marrow variants, the 6×4 aircraft facility and the 11×10 central recharger.
- Batch 8 models, materials and metadata were read only. Model hashes were checked again after rendering. Exact positions, fit factors, camera values, coverage and source hashes are recorded in `combined_lineup.json`.

## Verified conventions

- Native turret forward: **+X**, in raw OBJ and native loaded coordinates. Inspected the stock charge blaster, mortar and mini turrets; native draw code uses `aim - 90°`.
- Export axes: shared `iso_export.py` maps Blender `(x, y, z)` to OBJ `(x, z, -y)`; the native loader flips OBJ Z. All tops use an origin at `(0,0,0)` with a lower bearing at local Y=0.
- Stock large base spans X ±0.8576, OBJ Y 0–0.795. Its charge head spans X -0.40–0.72, Y -0.16–0.13 and uses topHeight 0.90. Stock gun meshes may extend below their pivot; our heads deliberately keep every moving vertex at or above the pivot.
- `ModelEntry.FootprintFit`: `sx = ThingDef.size.x / builtFor.x`, `sz = ThingDef.size.z / builtFor.y`, `sy = sqrt(sx * sz)`. `graphicData.drawSize` is not used. Actual installed Api 82 method invoked for every binding.
- AutoMortar uses builtFor `(2,2)` against real size `(3,3)`: base, head and topHeight all scale by 1.5. The rendered AutoMortar shows this fitted size.
- Arc wrapper: import the approved authored mesh, rotate Blender Z by **-90°**, apply uniform **1.20×** scale, export to `Models/turret_gwd5_arc_top.obj`. Original arc OBJ checksum is unchanged. No proprietary OBJ is copied or serialized.

## Verification results

- Installed **IsoRim Api 82**: **24/24** real `ObjLoader.Load` calls passed, with **zero dropped faces**, finite positions/normals, and actual native smooth-normal generation.
- All 21 staged definitions passed actual Verse XML deserialization after the actual `PatchOperationAdd.ApplyWorker` applied each Api 69 binding. The profiling wrapper requires a live game, so the harness invokes its native patch worker directly.
- All 24 meshes: zero tiny triangles below `1e-5`, zero NaN/Inf, zero nonmanifold or inconsistent edges, positive signed volume for every closed component, and minY=0 (within numerical tolerance).
- **17 rotating bindings × 8 yaw poses = 136 checks**, at 0°, 45°, 90°, 135°, 180°, 225°, 270°, 315°: **zero BVH triangle intersections**. Bearing clearance is 0.0150–0.0225 cells after footprint fitting.
- Base and head occupy strictly disjoint vertical intervals. This proves no containment and no collision for the continuous yaw sweep between the eight sampled poses as well.
- All barrel-forward checks match the measured native +X convention. Giant 4×4 bases span **4.6 cells**, and the 5×5 mortar base spans **5.8 cells**.
- Native DLL smoke tests and Blender previews were run. Live map rendering was not exercised in this pass.

## Exact mesh files and triangle counts

Each row lists an OBJ and its separate matching MTL. All paths are relative to the repository root.

| OBJ file | Triangles | MTL file |
|---|---:|---|
| `Models/shield_gwd5_high_angle.obj` | 536 | `Models/shield_gwd5_high_angle.mtl` |
| `Models/shield_gwd5_low_angle.obj` | 536 | `Models/shield_gwd5_low_angle.mtl` |
| `Models/turret_gwd5_aa_base.obj` | 514 | `Models/turret_gwd5_aa_base.mtl` |
| `Models/turret_gwd5_aa_mg_top.obj` | 856 | `Models/turret_gwd5_aa_mg_top.mtl` |
| `Models/turret_gwd5_aa_rocket_top.obj` | 768 | `Models/turret_gwd5_aa_rocket_top.mtl` |
| `Models/turret_gwd5_arc_top.obj` | 432 | `Models/turret_gwd5_arc_top.mtl` |
| `Models/turret_gwd5_broken.obj` | 604 | `Models/turret_gwd5_broken.mtl` |
| `Models/turret_gwd5_charge_sleet_top.obj` | 1000 | `Models/turret_gwd5_charge_sleet_top.mtl` |
| `Models/turret_gwd5_emp_artillery_base.obj` | 440 | `Models/turret_gwd5_emp_artillery_base.mtl` |
| `Models/turret_gwd5_emp_artillery_top.obj` | 628 | `Models/turret_gwd5_emp_artillery_top.mtl` |
| `Models/turret_gwd5_giant_base_charge.obj` | 900 | `Models/turret_gwd5_giant_base_charge.mtl` |
| `Models/turret_gwd5_giant_base_inferno.obj` | 900 | `Models/turret_gwd5_giant_base_inferno.mtl` |
| `Models/turret_gwd5_giant_base_mortar.obj` | 884 | `Models/turret_gwd5_giant_base_mortar.mtl` |
| `Models/turret_gwd5_giant_top_charge.obj` | 792 | `Models/turret_gwd5_giant_top_charge.mtl` |
| `Models/turret_gwd5_giant_top_inferno.obj` | 804 | `Models/turret_gwd5_giant_top_inferno.mtl` |
| `Models/turret_gwd5_giant_top_mortar.obj` | 564 | `Models/turret_gwd5_giant_top_mortar.mtl` |
| `Models/turret_gwd5_landing_mortar_base.obj` | 644 | `Models/turret_gwd5_landing_mortar_base.mtl` |
| `Models/turret_gwd5_mech_base_1x1.obj` | 476 | `Models/turret_gwd5_mech_base_1x1.mtl` |
| `Models/turret_gwd5_mech_base_2x2.obj` | 476 | `Models/turret_gwd5_mech_base_2x2.mtl` |
| `Models/turret_gwd5_mech_charge_top.obj` | 640 | `Models/turret_gwd5_mech_charge_top.mtl` |
| `Models/turret_gwd5_mech_inferno_top.obj` | 644 | `Models/turret_gwd5_mech_inferno_top.mtl` |
| `Models/turret_gwd5_mech_mini_top.obj` | 408 | `Models/turret_gwd5_mech_mini_top.mtl` |
| `Models/turret_gwd5_mech_mortar_top.obj` | 484 | `Models/turret_gwd5_mech_mortar_top.mtl` |
| `Models/turret_gwd5_railgun_top.obj` | 632 | `Models/turret_gwd5_railgun_top.mtl` |

Total unique mesh triangles: **15,562**. Base/static meshes: 400–1,400 target budget; tops: 350–1,100. All are within budget.

## Binding dimensions and bearing heights

`surfaceHeight=0` for all entries. Static wreck and shields deliberately have no topModel; the wreck does not rotate.

| ThingDef | builtFor | Real size | topHeight (before fit) |
|---|---|---|---:|
| `Turret_GiantChargeBlaster` | 4×4 | 4×4 | 1.535 |
| `PlayerTurret_GiantChargeBlaster` | 4×4 | 4×4 | 1.535 |
| `Turret_GiantChargeInferno` | 4×4 | 4×4 | 1.535 |
| `Turret_GiantAutoMortar` | 5×5 | 5×5 | 1.815 |
| `Turret_GiantAutoMortar_Script` | 5×5 | 5×5 | 1.815 |
| `PlayerTurret_EMPArtillery` | 3×3 | 3×3 | 1.115 |
| `PlayerTurret_AntiAirMachineGun` | 2×2 | 2×2 | 0.975 |
| `PlayerTurret_AntiAirRocketPod` | 2×2 | 2×2 | 0.975 |
| `PlayerTurret_ChargeSleetTurret` | 2×2 | 2×2 | 0.915 |
| `PlayerTurret_RailgunTurret` | 2×2 | 2×2 | 0.915 |
| `PlayerTurret_ArcTurret` | 2×2 | 2×2 | 0.915 |
| `Turret_LandingAutoMortar` | 2×2 | 2×2 | 0.875 |
| `PlayerTurret_LandingAutoMortar` | 2×2 | 2×2 | 0.875 |
| `PlayerTurret_Broken` | 2×2 | 2×2 | static |
| `PlayerTurret_AutoMiniTurret` | 1×1 | 1×1 | 0.835 |
| `PlayerTurret_AutoChargeBlaster` | 2×2 | 2×2 | 0.915 |
| `PlayerTurret_AutoInferno` | 2×2 | 2×2 | 0.915 |
| `PlayerTurret_AutoMortar` | 2×2 | 3×3 | 0.915 |
| `GD_FullAngelShieldProjector` | 1×1 | 1×1 | static |
| `GD_LowAngelShieldProjector` | 1×1 | 1×1 | static |
| `GD_AbilityShieldProjector` | 1×1 | 1×1 | static |

## Visual review and rendered PNGs

The changed inferno and railgun top/side/hero views were refreshed. The unchanged approved v2 views are reused in regenerated v3 comparison sheets. All three comparison sheets, the turret scale sheet and the combined two-row showcase were visually inspected. The combined render uses 20 Cycles samples with denoising; detail tiles use 32. All renders use Api 69-style outlines/smoothing.

The exact per-image review record, final PNG checksums and dimensions are in `visual_review.json`.

- `.local/renders/batch7/ref_sheet.png`
- `.local/renders/batch7/turrets_giant_comparison.png`
- `.local/renders/batch7/turrets_player_heavy_comparison.png`
- `.local/renders/batch7/turrets_mech_and_shields.png`
- `.local/renders/batch7/turrets_scale_lineup.png`
- `.local/renders/batch7/all_turrets_and_buildings_scale_lineup.png`

All individual render PNGs:

- `.local/renders/batch7/GD_FullAngelShieldProjector_hero.png`
- `.local/renders/batch7/GD_FullAngelShieldProjector_side.png`
- `.local/renders/batch7/GD_FullAngelShieldProjector_top.png`
- `.local/renders/batch7/GD_LowAngelShieldProjector_hero.png`
- `.local/renders/batch7/GD_LowAngelShieldProjector_side.png`
- `.local/renders/batch7/GD_LowAngelShieldProjector_top.png`
- `.local/renders/batch7/PlayerTurret_AntiAirMachineGun_hero.png`
- `.local/renders/batch7/PlayerTurret_AntiAirMachineGun_side.png`
- `.local/renders/batch7/PlayerTurret_AntiAirMachineGun_top.png`
- `.local/renders/batch7/PlayerTurret_AntiAirRocketPod_hero.png`
- `.local/renders/batch7/PlayerTurret_AntiAirRocketPod_side.png`
- `.local/renders/batch7/PlayerTurret_AntiAirRocketPod_top.png`
- `.local/renders/batch7/PlayerTurret_ArcTurret_hero.png`
- `.local/renders/batch7/PlayerTurret_ArcTurret_side.png`
- `.local/renders/batch7/PlayerTurret_ArcTurret_top.png`
- `.local/renders/batch7/PlayerTurret_AutoChargeBlaster_hero.png`
- `.local/renders/batch7/PlayerTurret_AutoChargeBlaster_side.png`
- `.local/renders/batch7/PlayerTurret_AutoChargeBlaster_top.png`
- `.local/renders/batch7/PlayerTurret_AutoInferno_hero.png`
- `.local/renders/batch7/PlayerTurret_AutoInferno_side.png`
- `.local/renders/batch7/PlayerTurret_AutoInferno_top.png`
- `.local/renders/batch7/PlayerTurret_AutoMiniTurret_hero.png`
- `.local/renders/batch7/PlayerTurret_AutoMiniTurret_side.png`
- `.local/renders/batch7/PlayerTurret_AutoMiniTurret_top.png`
- `.local/renders/batch7/PlayerTurret_AutoMortar_hero.png`
- `.local/renders/batch7/PlayerTurret_AutoMortar_side.png`
- `.local/renders/batch7/PlayerTurret_AutoMortar_top.png`
- `.local/renders/batch7/PlayerTurret_Broken_hero.png`
- `.local/renders/batch7/PlayerTurret_Broken_side.png`
- `.local/renders/batch7/PlayerTurret_Broken_top.png`
- `.local/renders/batch7/PlayerTurret_ChargeSleetTurret_hero.png`
- `.local/renders/batch7/PlayerTurret_ChargeSleetTurret_side.png`
- `.local/renders/batch7/PlayerTurret_ChargeSleetTurret_top.png`
- `.local/renders/batch7/PlayerTurret_EMPArtillery_hero.png`
- `.local/renders/batch7/PlayerTurret_EMPArtillery_side.png`
- `.local/renders/batch7/PlayerTurret_EMPArtillery_top.png`
- `.local/renders/batch7/PlayerTurret_LandingAutoMortar_hero.png`
- `.local/renders/batch7/PlayerTurret_LandingAutoMortar_side.png`
- `.local/renders/batch7/PlayerTurret_LandingAutoMortar_top.png`
- `.local/renders/batch7/PlayerTurret_RailgunTurret_hero.png`
- `.local/renders/batch7/PlayerTurret_RailgunTurret_side.png`
- `.local/renders/batch7/PlayerTurret_RailgunTurret_top.png`
- `.local/renders/batch7/Turret_GiantAutoMortar_hero.png`
- `.local/renders/batch7/Turret_GiantAutoMortar_side.png`
- `.local/renders/batch7/Turret_GiantAutoMortar_top.png`
- `.local/renders/batch7/Turret_GiantChargeBlaster_hero.png`
- `.local/renders/batch7/Turret_GiantChargeBlaster_side.png`
- `.local/renders/batch7/Turret_GiantChargeBlaster_top.png`
- `.local/renders/batch7/Turret_GiantChargeInferno_hero.png`
- `.local/renders/batch7/Turret_GiantChargeInferno_side.png`
- `.local/renders/batch7/Turret_GiantChargeInferno_top.png`
- `.local/renders/batch7/all_turrets_and_buildings_scale_lineup_raw.png`
- `.local/renders/batch7/lineup_raw.png`
- `.local/renders/batch7/references/BroadshieldProjector.png` (original 2D reference)
- `.local/renders/batch7/references/TurretMechLarge_Base.png` (original 2D reference)
- `.local/renders/batch7/references/TurretMechMini_Base.png` (original 2D reference)
- `.local/renders/batch7/references/TurretMechMini_Top.png` (original 2D reference)

## Staged XML, builders and evidence

- `.local/scripts/batch7/GWD5_Models_batch7.xml`
- `.local/scripts/batch7/GWD5_Patches_batch7.xml`
- `.local/scripts/batch7/reference_batch7.py`
- `.local/scripts/batch7/reference_v2.py`
- `.local/scripts/batch7/kit_batch7.py`
- `.local/scripts/batch7/build_batch7.py`
- `.local/scripts/batch7/build_v3.py`
- `.local/scripts/batch7/compose_batch7.py`
- `.local/scripts/batch7/verify_batch7.py`
- `.local/scripts/batch7/render_batch7.py`
- `.local/scripts/batch7/render_combined_lineup.py`
- `.local/scripts/batch7/compose_combined_lineup.py`
- `.local/scripts/batch7/sheets_batch7.py`
- `.local/scripts/batch7/report_batch7.py`
- `.local/scripts/batch7/runtime/Batch7Smoke.csproj`
- `.local/scripts/batch7/runtime/Program.cs`
- `.local/scripts/batch7/texture_runtime/TextureJoin.csproj`
- `.local/scripts/batch7/texture_runtime/Program.cs`
- `.local/scripts/batch7/reference_audit.json`
- `.local/scripts/batch7/reference_audit_v2.json`
- `.local/scripts/batch7/v1_baseline.json`
- `.local/scripts/batch7/v2_baseline.json`
- `.local/scripts/batch7/v3_preservation.json`
- `.local/scripts/batch7/manifest_batch7.json`
- `.local/scripts/batch7/roster_batch7.json`
- `.local/scripts/batch7/verification.json`
- `.local/scripts/batch7/runtime_verification.json`
- `.local/scripts/batch7/lineup_labels.json`
- `.local/scripts/batch7/combined_lineup.json`
- `.local/scripts/batch7/visual_review.json`
- `.local/scripts/batch7/build_v3.log`
- `.local/scripts/batch7/verify.log`
- `.local/scripts/batch7/runtime.log`
- `.local/scripts/batch7/render_v3.log`
- `.local/scripts/batch7/combined_render.log`

`file_list.txt` lists every deliverable, evidence file and rendered PNG exactly. `file_inventory.json` records sizes and SHA-256 checksums; recursive hashes exclude the inventory itself. Generated dotnet bin/obj dependency caches and pre-existing prompt/runner logs are excluded from the authored deliverable list.

## Reproduce

```bash
/home/txc_king/.local/bin/blender -b -t 4 --python-exit-code 1 -P .local/scripts/batch7/build_v3.py
/home/txc_king/.local/bin/blender -b -t 4 --python-exit-code 1 -P .local/scripts/batch7/verify_batch7.py
/home/txc_king/.local/bin/blender -b -t 4 --python-exit-code 1 -P .local/scripts/batch7/render_batch7.py -- --only Turret_GiantChargeInferno,PlayerTurret_AutoInferno,PlayerTurret_RailgunTurret,lineup
/home/txc_king/.local/bin/blender -b -t 4 --python-exit-code 1 -P .local/scripts/batch7/render_combined_lineup.py
/home/txc_king/.venvs/latticerun-vllm/bin/python -B .local/scripts/batch7/compose_combined_lineup.py
/home/txc_king/.venvs/latticerun-vllm/bin/python .local/scripts/batch7/sheets_batch7.py
/home/txc_king/.venvs/latticerun-vllm/bin/python .local/scripts/batch7/report_batch7.py
```
