# Batch 10B v2 - March and Tyrant sculptural refinement

March and Tyrant refined as isolated model assets and staged XML. The approved Ergate model, weapon and review images remain byte-identical. Active Defs, Patches, 1.7, LoadFolders, Batch10A and shared runtime were not edited. No git add or commit was run.

Geometry is authored directly in world cells with explicit scale 1. Fully formed Animals.SizeOf is verified as 1 through the installed Api82 DLL. XML drawSize and baseBodySize are not used as implicit mesh scale.

| Mechanoid | Equipped triangles | W x L x H cells | drawSize |
|---|---:|---|---:|
| Mech_Ergate | 4,678 | 2.500000 x 3.800000 x 2.260000 | 4.2 |
| Mech_march | 5,372 | 4.900000 x 5.200000 x 4.119799 | 6 |
| Mech_tyrant | 5,632 | 4.200000 x 5.400000 x 3.560000 | 6 |

## Sculptural changes

March shell width increases from 2.959544 to 3.607480 cells: **21.89% wider**. The complete winged stance spans 4.9 x 5.2 cells. Rolled chamber lips and a recessed dark-steel shield hub replace the thin wheel appearance. Four bastion shields have raised central keels, projecting shoulder fins, dark armored backs, recessed seam slits and grounded tips. The integrated cannon is Models/exp_march_cannon.obj.

Tyrant has five distinct stepped, swept dorsal crests, a raised central ridge and an upturned curved tail. The optic face is fused into the broad chest carapace; the former separate head ball and OBJ are removed. Broad excavator gauntlets carry slate side armor and recessed rotary bearings angled toward both front and flank. Each amber wedge has two geometric chisel teeth separated by an open V-notch. Four narrow crawler modules fit beneath the abdomen instead of projecting sideways.

Independent vertical rays find **5 dorsal peaks**. Every crawler vertex lies inside the body footprint from above. Both physical teeth on each gauntlet touch Y=0, with a measured open notch between their ground contacts.

Approved Ergate preservation: **31 files checked, zero changed**. Baseline hashes: ergate_approved_hashes.json. V1 snapshots: snapshots/v1/.

## Exact part counts

| OBJ stem | Triangles |
|---|---:|
| exp_ergate_anchor | 12 |
| exp_ergate_body | 2,104 |
| exp_ergate_head | 854 |
| exp_ergate_leg_l1 | 186 |
| exp_ergate_leg_l2 | 186 |
| exp_ergate_leg_l3 | 186 |
| exp_ergate_leg_r1 | 190 |
| exp_ergate_leg_r2 | 190 |
| exp_ergate_leg_r3 | 190 |
| exp_ergate_weapon | 580 |
| exp_ergate_weapon_mount | 580 |
| exp_march_anchor | 12 |
| exp_march_body | 3,604 |
| exp_march_cannon | 216 |
| exp_march_head | 728 |
| exp_march_leg_l_inner | 200 |
| exp_march_leg_l_outer | 206 |
| exp_march_leg_r_inner | 200 |
| exp_march_leg_r_outer | 206 |
| exp_march_weapon | 216 |
| exp_tyrant_anchor | 12 |
| exp_tyrant_body | 2,744 |
| exp_tyrant_claw_l | 1,320 |
| exp_tyrant_claw_r | 1,316 |
| exp_tyrant_leg_l1 | 60 |
| exp_tyrant_leg_l2 | 60 |
| exp_tyrant_leg_r1 | 60 |
| exp_tyrant_leg_r2 | 60 |

Standalone BuildingDestroyer duplicates its mounted geometry at 580 triangles and is bound to Gun_BuildingDestroyer. March cannon duplicates its integrated 216-triangle geometry for dropped-weapon support. These separate standalone exports are not counted twice in the equipped totals.

## Verification

Installed native IsoRim Api 82: **28 actual ObjLoader.Load calls, 16766 assertions, zero dropped triangles**.
DLL: /mnt/h/Steam/steamapps/workshop/content/294100/3819577715/1.7/Assemblies/IsoRim.dll
SHA256: DAD98364FD9D0C86FD1A4ADDDF534921BFC88B3BADC2EA832FFF11FF837548A0

All OBJ coordinates, native normals, and native outline hull coordinates are finite. Native normals are unit length and agree with the loaded outward winding; loaded signed volume is positive. Each exported connected mesh component has positive signed volume; all edges have incidence two with consistent winding. Zero faces below 1e-5 cell squared. Zero nonadjacent-triangle self intersections. Feet and digging tips contact Y=0 in the exported rest pose. Zero emissive materials.

- exp_ergate: 192 aim/gait/recoil poses, 8,640 exact triangle BVH part-pair tests, 0 intersection poses.
- exp_march: 192 aim/gait/recoil poses, 5,376 exact triangle BVH part-pair tests, 0 intersection poses.
- exp_tyrant: 192 aim/gait/recoil poses, 5,376 exact triangle BVH part-pair tests, 0 intersection poses.

The BVH test includes the concealed root anchors and every exported mechPart; no intersecting pair is excluded. Ground contact is tested at rest; normal leg articulation raises/lowers feet during gait. Recoil clearance is swept from 0 to 0.5 cells.

Both staged XML files parse successfully, with five unique ModelDef names and five unique thingDef bindings behind Api69. Every model path exists. Faction paint uses flush shared mesh faces and the same base ivory Kd as the unpainted carapace. Native Marked and Weathered calls pass. March uses an exact weapon=QCWF_MarchingDestroyerCannon slot under its upper body; native Mechs.Draw claims that slot and suppresses the generic held weapon fallback.

The native DLL loader and geometry are tested locally. These staged definitions have not been installed or observed in a live game, so gameplay animation, expansion-specific visual effects and in-game art remain a live-review limitation.

## Scale calibration

The lineup uses the installed Api82 vanilla Centipede mesh, the approved Batch4 Cataphract at scale 8/3, and the three new equipped models at scale 1. All subjects share one orthographic camera and a checkerboard with exact one-cell squares. No per-subject image scaling is used. The colonist is a neutral 1.75-cell mannequin with a separately outlined 1x1-cell footprint.

Verified footprints: approved Ergate 2.5 x 3.8, widened March v2 4.9 x 5.2, Tyrant 4.2 x 5.4. Ratios drawSize/3 remain 1.4, 2.0, and 2.0. March v2 deliberately widens the transverse shell and winged stance to match the requested bulk upgrade.

## Review PNGs

- .local/renders/batch10b/ref_sheet.png
- .local/renders/batch10b/ref_masks.png
- .local/renders/batch10b/exp10b_ergate_comparison.png
- .local/renders/batch10b/exp10b_march_comparison.png
- .local/renders/batch10b/exp10b_tyrant_comparison.png
- .local/renders/batch10b/exp10b_scale_lineup.png
- .local/renders/batch10b/exp_ergate_inspection.png
- .local/renders/batch10b/exp_march_inspection.png
- .local/renders/batch10b/exp_tyrant_inspection.png
- .local/renders/batch10b/weapon_closeup.png
- .local/renders/batch10b/weapon_profile.png

The three inspection atlases include every individual model preview: young front, side, opposite flank, back, hero, top, underside, head closeup and play zoom; faction hero, side and top; native Ancient hero, front, side and back.

## Exact delivery files

- Models/exp_ergate.mtl
- Models/exp_ergate_anchor.obj
- Models/exp_ergate_body.obj
- Models/exp_ergate_head.obj
- Models/exp_ergate_leg_l1.obj
- Models/exp_ergate_leg_l2.obj
- Models/exp_ergate_leg_l3.obj
- Models/exp_ergate_leg_r1.obj
- Models/exp_ergate_leg_r2.obj
- Models/exp_ergate_leg_r3.obj
- Models/exp_ergate_weapon.obj
- Models/exp_ergate_weapon_mount.obj
- Models/exp_march.mtl
- Models/exp_march_anchor.obj
- Models/exp_march_body.obj
- Models/exp_march_cannon.obj
- Models/exp_march_head.obj
- Models/exp_march_leg_l_inner.obj
- Models/exp_march_leg_l_outer.obj
- Models/exp_march_leg_r_inner.obj
- Models/exp_march_leg_r_outer.obj
- Models/exp_march_weapon.obj
- Models/exp_tyrant.mtl
- Models/exp_tyrant_anchor.obj
- Models/exp_tyrant_body.obj
- Models/exp_tyrant_claw_l.obj
- Models/exp_tyrant_claw_r.obj
- Models/exp_tyrant_leg_l1.obj
- Models/exp_tyrant_leg_l2.obj
- Models/exp_tyrant_leg_r1.obj
- Models/exp_tyrant_leg_r2.obj

Staged integration fragments:

- .local/scripts/batch10b/GWD5_Expanded_Models_10b.xml
- .local/scripts/batch10b/GWD5_Expanded_Patches_10b.xml

Full local file inventory and SHA256 hashes are recorded in file_inventory.json. Runner transcripts are listed as live without a stable size or hash. Source builders, manifests, blend, native harness, verification JSON and render PNGs remain under the two authorized Batch10B local directories. Per-model render source hashes confirm the previews use the final delivered OBJ and MTL bytes.
