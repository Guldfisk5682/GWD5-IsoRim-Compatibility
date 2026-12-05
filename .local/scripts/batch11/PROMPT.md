# Batch 11 Task — GWD5 Expansion Remaining Buildings, Capsules, Assemblers & Reuse Bindings (26 ThingDefs)

You are working inside `/home/txc_king/dev/GWD5-IsoRim-Compatability` on **Batch 11** of the **GWD5 IsoRim Compatibility** 3D model pack for RimWorld 1.7 / IsoRim Waylith (Api 69+, verified locally against Api 82).

The player Exostrider variant (`QCWF_ExostriderPlayer`, `Artillery_ExostriderPlayer`, `Artillery_Exostrider_SubPlayer`) is **ALREADY DONE AND COMMITTED** under `Models/exp_exostrider_player_*`, `1.7/Assemblies/GWD5IsoRimCompat.dll`, and `1.7/Expanded/{Defs,Patches}/GWD5_Expanded_Models.xml`. **DO NOT modify** any of those existing 28 Expanded ModelDefs/Patches or any Base assets (`Defs/`, `Patches/`, `Models/bldg_*`, `Models/turret_*`, etc.).

Always use:
- Blender: `/home/txc_king/.local/bin/blender -b -t 4 --python-exit-code 1 -P ...`
- Python (with PIL): `/home/txc_king/.venvs/latticerun-vllm/bin/python`
- .NET 10: `export DOTNET_ROOT=/home/txc_king/.dotnet PATH="/home/txc_king/.dotnet:/home/txc_king/.dotnet/tools:$PATH"`

**DO NOT modify** `/home/txc_king/dev/MechModel/` or `/mnt/h/Steam/...` (strictly read-only).
**DO NOT copy or redistribute IsoRim's proprietary OBJ files** from `/mnt/h/Steam/steamapps/workshop/content/294100/3819577715/Models/` — author 100% original meshes under `Models/exp_bldg_*.obj`.
**DO NOT run `git add`, `git commit`, or `git push`.**

---

## Step 1: Mandatory Ground-Truth Inspection (Read-Only)
Before authoring any geometry:
1. Read `.local/docs/STYLE_BIBLE.md` (if present), `.local/tools/iso_export.py`, `.local/tools/preview_render.py`, and inspect how Batch 8 authored buildings under `.local/scripts/batch8/` (`common.py`, `build_batch8.py`, `capsule_recipe.py`, `verify_batch8.py`, `render_batch8.py`, `compose_batch8.py`).
2. Inspect `/mnt/h/Steam/steamapps/workshop/content/294100/3819577715/Source/Models.cs` and `Defs/Models.xml` (`R3D_MechAssembler`, `R3D_MechCapsule`, `R3D_BandNode`) so `<builtFor>`, `<emptyModel>`, `<rotation>`, `<ignoreRotation>`, and `<surfaceHeight>` align accurately with IsoRim Waylith Api 82.
3. Read ALL 1.7 Expanded building definitions under `/mnt/h/Steam/steamapps/workshop/content/294100/3550578949/1.7/Cont/Defs/ThingDefs_Buildings/`:
   - `Buildings_BandNode.xml`
   - `Buildings_ClusterConstruction.xml`
   - `Buildings_LegionMechAssemblers.xml`
   - `Buildings_March.xml`
   - `Buildings_MechCapsule.xml`
   - `Buildings_MechanicalContainer.xml`
   - `Buildings_PrecisionArmourPlate.xml`
   Also check `MK3expand.Graphic_MechCapsuleNorth` in `/mnt/h/Steam/steamapps/workshop/content/294100/3550578949/1.7/Assemblies/MK3expand.dll` (via `ilspycmd`) to verify how `QCWF_tyrantMechCapsule` / `_Empty` and `QCWF_marchMechCapsule` / `_Empty` behave when rotated or opened.
4. Visually inspect EVERY 2D reference texture under `/mnt/h/Steam/steamapps/workshop/content/294100/3550578949/Cont/Textures/Things/Building/` (including ALL 4 directional sprites `_north/_south/_east/_west` for multi-direction buildings and capsule `_Empty` / `Open` textures!) — generate a labeled reference sheet `.local/renders/batch11/ref_buildings_sheet.png` and inspect it before modeling.

---

## Step 2: Targets — All 26 Remaining Expanded Buildings

Keep our crisp hard-surface GWD5/RimWorld matte ceramic palette (no emissive shaders in `.mtl` — use matte `Kd` accent colors matching each 2D sprite!), clean bevels, manifold outward-normal geometry, grounded at `Z = 0` (`Y = 0` in Unity world space; match `.local/tools/iso_export.py` conventions used in Batch 8/10), `0` tiny/degenerate faces `< 1e-5`, sensible triangle budgets (~`300–3,200` tris per building).

### Group A — 10 Bespoke New Building Families (`Models/exp_bldg_*.obj` + `.mtl`, 13 ModelDefs)
1. **`QCWF_BandNode`** (`2×2`, `rotatable=false`, `Power/QCWF_BandNode.png`, `drawSize (3,3)`):
   - `Models/exp_bldg_band_node.obj` — armored 2×2 high-band relay station with stepped front status console, central domed sphere node core, twin front exhaust vents, and 6 distinct upper vertical whip/rod antennae along the stepped rear spine.
2. **`QCWF_WirelessCharge`** (`1×1`, `rotatable=false`, `Power/QCWF_WirelessCharge.png`, `drawSize (2,2)`):
   - `Models/exp_bldg_wireless_charge.obj` — tall slender 1×1 cylindrical power pylon with armored octagonal base collar, exposed white ceramic fluted core columns, mid-height steel ring hoop, cyan status slits, and multi-petal top emitter cap.
3. **`QCWF_PrecisionArmouredBattery`** (`1×2`, `Graphic_Multi`, `Power/PrecisionArmouredBattery_{north,south,east,west}.png`, `drawSize 3`):
   - `Models/exp_bldg_precision_battery.obj` — sleek armored `1×2` industrial capacitor bank faithfully matching all 4 directional sprites (`south` front terminal end, `north` back cap, `east`/`west` side profile, crisp recessed charge window/ribbed casing, proper North-facing orientation alignment with RimWorld `(1,2)` rotation!).
4. **`QCWF_HighEnergyPulseReactor`** (`2×2`, `rotatable=false`, `Power/HighEnergyPulseReactor.png`, `drawSize 4`):
   - `Models/exp_bldg_pulse_reactor.obj` — low-slung square 2×2 armored pedestal deck with corner bolt/rivet housings, bevelled edge conduits, and central frosted ceramic hemispherical containment dome studded with 6 radial sensor nodes.
5. **`QCWF_SealerBox`** (`3×3`, `Graphic_Multi`, `QCWF_SealerBox.png`, `drawSize 9`):
   - `Models/exp_bldg_sealer_box.obj` — note `drawSize` vs `size=(3,3)`: inspect `QCWF_SealerBox.png` pixel bounds vs canvas to match its true visual `3×3` footprint (an armored `~3×3` square slab pad centered under an ivory-white interlocking isometric puzzle-cube armored vault box!).
6. **`QCWF_ShortWaveReceiver`** (`1×1`, `Graphic_Multi`, `QCWF_ShortWaveReceiver_{north,south,east,west}.png`, `drawSize 3`):
   - `Models/exp_bldg_shortwave_receiver.obj` — directional `1×1` mineral/shortwave detector pedestal matching all 4 directional textures (bevelled armored plinth + directional articulated sensor/dish assembly aligned with North/East/South/West facings).
7. **`QCWF_RooLeeAh`** (`1×1`, `Graphic_Multi`, `QCWF_RooLeeAh_{north,south,east,west}.png`, `drawSize 1`):
   - `Models/exp_bldg_rooleeah.obj` — compact `1×1` directional wireless radar station matching all 4 directional sprites (`north/south/east/west`), cleanly aligned with RimWorld facings.
8. **`QCWF_ShieldGenerator` & `QCWF_AbilityShieldProjector`** (`1×1`, `rotatable=false`, `QCWF_BroadshieldProjector.png`):
   - `Models/exp_bldg_broadshield.obj` — low-profile `1×1` rounded segmented grey/taupe hemisphere dome with radial rib plates and a pale-yellow top emitter eye.
   - Bind `QCWF_ShieldGenerator` (`scale 1`, `builtFor (1, 1)`) and `QCWF_AbilityShieldProjector` (`scale 0.7`, `builtFor (1, 1)`, matching `drawSize 0.7` in XML).
9. **`QCWF_marchMechCapsule` & `QCWF_marchMechCapsule_Empty`** (`5×5`, `rotatable=true`, `LargeMechCapsule/MarchMechanicalCompartment.png` & `_Empty.png`):
   - `Models/exp_bldg_march_capsule.obj` — imposing `5×5` heavy dark-charcoal/slate hexagonal orbital drop-vault with chamfered six-sided armored walls and glowing-yellow (matte golden-yellow `Kd`) chevron/lock strips on the top hatch and side ribs.
   - `Models/exp_bldg_march_capsule_empty.obj` — same `5×5` hexagonal vault with the top hatch petals opened, revealing the dark mechanical interior socket, internal orange-red core thruster/conduit hub, and golden-yellow March crest insignia on the inner rear bulkhead.
   - Note: inspect `Buildings_March.xml` (`rotatable` is `true` in `GD5Expansion_MarchMechCapsuleBase`); ensure clear directional front/insignia orientation.
10. **`QCWF_tyrantMechCapsule` & `QCWF_tyrantMechCapsule_Empty`** (`5×5`, `rotatable=true`, `LargeMechCapsule/TyrantMechanicalCompartment.png` & `_Empty.png`):
    - `Models/exp_bldg_tyrant_capsule.obj` — heavy `5×5` circular dark-grey & olive-slate deployment bunker ringed by 4 diagonal yellow-striped outrigger Stabilizer feet, recessed top annular ring, and central yellow beacon eye.
    - `Models/exp_bldg_tyrant_capsule_empty.obj` — opened `5×5` circular deployment bay revealing recessed ribbed interior walls, red-orange central core socket, yellow concentric bay rings, and the golden Tyrant teardrop/3-eye insignia on the inner upper bulkhead.

### Group B — 2 Original Vanilla-Style Local Models (6 ModelDefs)
Because IsoRim resolves `<model>` paths relative to THIS mod's root (`Models/...`), create original vanilla-inspired meshes (DO NOT copy IsoRim's OBJs):
11. **`Models/exp_bldg_mech_assembler.obj`** (`3×3`, matte vanilla/GWD5 mech steel + pale ceramic trim + cyan conduit accents matching RimWorld `MechAssembler` silhouette):
    - Bind to:
      - `QCWF_MechAssemblerLegionHermitCrab`
      - `QCWF_MechAssemblerBayonetHermitCrab`
      - `QCWF_MechAssemblerDUN`
12. **`Models/exp_bldg_small_capsule_closed.obj` + `Models/exp_bldg_small_capsule_open.obj`** (`2×3`, using `<model>` + `<emptyModel>` just like `R3D_MechCapsule` in IsoRim `Models.xml`):
    - Bind to:
      - `QCWF_ApocritonMechCapsule`
      - `QCWF_TunnelerMechCapsule`
      - `QCWF_ScytherMechCapsule`

### Group C — 7 Direct Reuse Bindings to Existing Base Models (7 ModelDefs, Zero New OBJs)
Match the exact `<builtFor>`, `<model>`, `<rotation>`, `<ignoreRotation>` conventions from Base `Defs/GWD5_Models.xml`:
13. `QCWF_InactivePsychicBerserkMarrow` -> `Models/bldg_gwd5_psychic_berserk.obj` (`5×5`)
14. `QCWF_UnfinishedGiantChargeBlaster` -> `Models/turret_gwd5_giant_base_charge.obj` (`4×4`)
15. `QCWF_UnfinishedGiantChargeInferno` -> `Models/turret_gwd5_giant_base_inferno.obj` (`4×4`)
16. `QCWF_UnfinishedGiantAutoMortar` -> `Models/turret_gwd5_giant_base_mortar.obj` (`5×5`)
17. `QCWF_ClusterSmallTurretFoundation` -> `Models/turret_gwd5_mech_base_2x2.obj` (`2×2`)
18. `QCWF_MineMechanicalContainer` -> `Models/bldg_gwd5_mech_container.obj` (`5×5`)
19. `QCWF_ClusterMechanicalContainer` -> `Models/bldg_gwd5_mech_container.obj` (`5×5`)

---

## Step 3: Integration, Verification & Renders
1. **Staged + Merged Expanded XMLs**:
   - Preserve ALL 28 existing `<IsoRim.ModelDef>` and `<li Class="PatchOperationAdd">` entries in `1.7/Expanded/Defs/GWD5_Expanded_Models.xml` and `1.7/Expanded/Patches/GWD5_Expanded_Models.xml`, and append all 26 new Batch 11 entries (`28 + 26 = 54` total Expanded ModelDefs / PatchOps). Also save the Batch 11 fragments in `.local/scripts/batch11/GWD5_Expanded_Models_11.xml` & `GWD5_Expanded_Patches_11.xml`.
   - `1.7/Expanded/Patches/GWD5_Expanded_Models.xml` MUST keep `<Operation Class="IsoRimPackGate.PatchOperation_IfIsoRimApi"><minVersion>69</minVersion><apply Class="PatchOperationSequence">...` (NEVER `<match>`!). Set `<smoothShading>true</smoothShading>` cleanly on each new patch op where appropriate.
2. **Smoke Test (`FullPackSmoke` Api 82)**:
   - Update `.local/scripts/runtime_merged_smoke/Program.cs` expected Expanded count (`28 -> 54`), rebuild `FullPackSmoke.csproj`, and run `FullPackSmoke.dll` -> assert `FULL_PACK_SMOKE_PASS` (`Base 77 + Expanded 54 = 131 ModelDefs`).
   - Run an inventory check asserting `0` missing OBJs and `0` orphaned `Models/exp_*.obj` files.
3. **Geometry Audit (`verify_batch11.py`)**:
   - Audit every new `Models/exp_bldg_*.obj`: non-empty, `0` non-manifold / tiny `< 1e-5` / NaN faces, world footprint matches `builtFor` (`(W, H)`), grounded cleanly at ground plane (`Z = 0` in Blender), valid `.mtl` references, zero emissive terms.
4. **Visual Comparison Renders (`.local/renders/batch11/`)**:
   - Render each bespoke archetype (Top / Front / Side / Hero, plus all 4 rotated facings vs 2D directional sprites for `PrecisionArmouredBattery`, `ShortWaveReceiver`, `RooLeeAh`!) and compose comparison sheets (`exp11_power_and_tech.png`, `exp11_capsules_and_assemblers.png`, `exp11_multidir_rotations.png`, and `exp11_scale_lineup.png` on a `1×1` world-cell grid with colonist reference).
   - Visually inspect all rendered comparison sheets before finishing!
5. Print a clear summary of generated files, triangle counts, smoke test output, and render paths in your final message. Remember: **DO NOT run `git commit` or `git push`.**
