# Batch 5 v3 radial hexapod refinement report

Live silhouette IoU: **0.823**. Independent exported-triangle projection: **0.821**. Both pass the retained 0.82 target. V2 was 0.915; v3 changes the middle/hind foot placements to correct their three-dimensional bracing directions.

Live assembled geometry: **8,620 triangles**; damaged hull with all limbs and turrets: **8,764**. Limit: 9,000. Blueprint reuses the assembled mesh.
World bounds: **9.4800 W x 9.5349 L x 5.1920 H cells**.

## Visual changes

- Approved v2 torso, damaged torso, front legs/stumps, turret heads and both ruins are byte-identical, including their Player/Ancient MTLs. 36 asset hashes enforce preservation.
- Front feet retain their forward/outward brace. Middle hips and feet share the same map Z coordinate; their heavy ivory greaves splay laterally. Hind feet plant behind and outward from their hips, with broad dark steel armor and grounded claws.
- The chassis carries new middle/rear C-cups at radial hip positions. Spherical 0.25-cell gimbals seat concentrically inside their 0.29-cell cups. Structural necks embed into the proximal armor instead of ending above it.
- Six hydraulic struts follow the reference fan: front forward/outward, middle lateral, hind rearward/outward. Each limb folds 18 degrees in its own bracing plane; all roots stay fixed throughout the sweep.
- Broad fixed dark steel thigh cowls cover the active rear hip cups and retain the source shoulder mass. They are part of the updated chassis OBJ, clearing the preserved torso and the moving hind shins.
- Existing flush turret mounts remain unchanged on the approved shoulder decks. Ancient live cyan #38D8EE and the compact red-indicator ruins are preserved.

## Exact triangle counts

| Exported module | Triangles each |
|---|---:|
| annihilator_torso | 3,952 |
| annihilator_torso_dmg | 4,096 |
| annihilator_joints | 796 |
| annihilator_leg_lf | 448 |
| annihilator_leg_rf | 448 |
| annihilator_leg_lm | 308 |
| annihilator_leg_rm | 308 |
| annihilator_leg_lh | 312 |
| annihilator_leg_rh | 312 |
| annihilator_leg_lf_dmg | 120 |
| annihilator_leg_rf_dmg | 120 |
| annihilator_leg_lm_dmg | 116 |
| annihilator_leg_rm_dmg | 116 |
| annihilator_leg_lh_dmg | 116 |
| annihilator_leg_rh_dmg | 116 |
| turret_annihilator_charge | 436 |
| turret_annihilator_arc | 432 |
| annihilator_corpse | 5,484 |

Ancient counterparts have identical geometry. Torso retains the approved fixed shoulder armor. Updated joints carry the active middle/hind cups; lower limbs contain the matching concentric gimbals, greaves and claws.

## Verification

- 38 exported OBJs: finite coordinates, zero tiny faces below 1e-5 area, zero non-manifold edges, outward winding in every closed component, zero native-loader triangle loss.
- All intact/destroyed L/R pairs mirror exactly across X; intact soles and compact 6.84x6.84-cell ruins are grounded at Y=0.
- **0 BVH intersections across 360 poses**: normal, damaged, LF+RH missing, middle pair missing, hind pair missing, all legs missing; five fold amounts; twelve turret yaw angles.
- Ground-support centroids measured from actual exported Y=0 vertices confirm forward front legs, zero fore/aft middle slant and rearward hind legs. Actual exported gimbal/cup geometry is checked for concentricity.
- Maximum bearing-centre displacement: **0.00000000 cells**. Native C# matrices additionally preserve all six pivots through 21 fold samples each.
- **1807 native Api82 assertions pass**, including real reflected GD3 hooks, OBJ/UV loading, palette and dead-indicator checks, bearing transforms and turret yaw.
- AnnihilatorRender.cs compiles against the installed Api82 / .NET10 assemblies with **0 warnings and 0 errors**, without a GD3 compile dependency.
- Installed game/Harmony are .NET10; the net472 incompatibility recorded in v1 remains unchanged. No in-game replay was run.
- V3 writes only Models/annihilator*, .local/scripts/batch5/ and .local/renders/batch5/. No shared XML, shipped assemblies, runtime_merged source or turret-head files were written; no git add or commit.
- The older shared-file baseline differs at: Defs/GWD5_Models.xml, Patches/GWD5_Models.xml, 1.7/Assemblies/GWD5IsoRimCompat.dll. These paths are read-only to this task in the concurrent workspace; baseline differences are retained in verification.json rather than overwritten. All 36 protected v2 model files match exactly.

## Rig and material handoff

Exact world-anchored pivots, foot markers, hinge axes, per-limb fold angles and static turret mounts are in manifest_batch5.json. compose_batch5.py synchronizes those constants into AnnihilatorRender.cs. Blender state previews and the verifier use the same data. All root housings, turrets and limbs receive one common whole-body hover/jump transform; only lower limbs fold.

Measured hip-to-ground-support vectors, in map (X, Y up, Z North) cells. Right limbs mirror X exactly:

| Left limb | Outward X | Down Y | Fore/aft Z |
|---|---:|---:|---:|
| LF | 0.7638 | -2.5600 | -3.5718 |
| LM | 1.7311 | -2.4000 | +0.0000 |
| LH | 0.7350 | -2.6500 | +1.3474 |

Damaged torso and corpse armor reuse an opaque 96x96 corrosion crop from the read-only GWD5 texture through native content lookup Annihilator/Torso/Torso_Damaged. No source texture was changed. Six ModelDefs and Api69-gated bindings remain staged.

## Review PNGs

- .local/renders/batch5/annihilator_comparison.png
- .local/renders/batch5/annihilator_corpse_comparison.png
- .local/renders/batch5/annihilator_parts_and_turrets.png
- .local/renders/batch5/annihilator_scale_comparison.png
- .local/renders/batch5/annihilator_silhouette_overlay.png
- .local/renders/batch5/annihilator_states.png

## Files and rollback

Complete deliverable paths: file_list.txt. SHA-256 inventory: file_inventory.json. Preserved v2 assets, builders, manifest and renders: snapshot_v2/. Approved v2 assets are imported for composition without rewriting their delivered files. The required frozen builder inputs are included in the inventory; other rollback copies and build caches are excluded.

## Rebuild

```bash
/home/txc_king/.local/bin/blender -b -t 4 --python-exit-code 1 -P .local/scripts/batch5/compose_batch5.py
/home/txc_king/.local/bin/blender -b -t 4 --python-exit-code 1 -P .local/scripts/batch5/verify_batch5.py
/home/txc_king/.dotnet/dotnet build .local/scripts/batch5/compile_check/AnnihilatorInstalled.csproj -c Release
/home/txc_king/.dotnet/dotnet run --project .local/scripts/batch5/compile_check/Batch5RuntimeSmoke.csproj -c Release
/home/txc_king/.venvs/latticerun-vllm/bin/python .local/scripts/batch5/report_batch5.py --render
```

Integration remains a coordinator step: merge the staged XML and runtime source, compile for the installed game, then test live faction transfer, damage, each missing limb, four independent targets, jump, suspend and landing.
