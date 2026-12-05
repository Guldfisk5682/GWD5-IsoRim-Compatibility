# Batch 8 Task — Phase 3 Core Mechanoid Facilities & Cluster Structures (17 ThingDefs)

You are working inside `/home/txc_king/dev/GWD5-IsoRim-Compatability` on **Batch 8** of the **GWD5 IsoRim Compatibility** 3D model pack for RimWorld 1.7 / IsoRim Waylith (Api 69+, tested against installed Api 82).

## STRICT CONCURRENCY ISOLATION RULES (NON-NEGOTIABLE)
Another Codex worker is running concurrently on Batch 7 (Turrets & Shields). You MUST ONLY create/modify files in:
- `Models/bldg_gwd5_*`
- `.local/scripts/batch8/` (Python/Blender builders, `compose_batch8.py`, `verify_batch8.py`, `report_batch8.py`, staged `GWD5_Models_batch8.xml`, staged `GWD5_Patches_batch8.xml`)
- `.local/renders/batch8/`

**DO NOT touch** `Defs/`, `Patches/`, `1.7/Assemblies/`, `.local/scripts/runtime_merged/`, or any files belonging to Batch 1–7. **DO NOT run `git add` or `git commit`.**
**DO NOT modify** anything under `/home/txc_king/dev/MechModel/` or `/mnt/h/Steam/...` (strictly read-only). **DO NOT copy/redistribute IsoRim's proprietary OBJ files** — author 100% original meshes under `Models/bldg_gwd5_*`.
Always invoke Blender as: `/home/txc_king/.local/bin/blender -b -t 4 --python-exit-code 1 -P ...`
Python with PIL: `/home/txc_king/.venvs/latticerun-vllm/bin/python`

---

## Step 1: Mandatory Ground-Truth Reading (Read-Only)
Before writing any geometry, inspect:
1. `/home/txc_king/dev/GWD5-IsoRim-Compatability/.local/docs/STYLE_BIBLE.md`, `.local/tools/iso_export.py`, `.local/tools/preview_render.py`
2. **IsoRim Building & Spinner Conventions**:
   - Inspect `/mnt/h/Steam/steamapps/workshop/content/294100/3819577715/Defs/Models.xml` for `R3D_BandNode`, `R3D_MechRecharger` / `MechCharger`, `R3D_PsychicDroner`, `R3D_CommsConsole` (check how `<builtFor>`, `<surfaceHeight>`, `<spinModel>`, `<spinSpeed>`, `<spinPivot>`, `<rotation>` work!).
   - Inspect `/mnt/h/Steam/steamapps/workshop/content/294100/3819577715/Source/Models.cs` around `<builtFor>`, `<spinModel>`, `<rotatable>` / `rotationByFacing` so multi-rotation buildings (`GD_CommunicationStation` 1×2, `GD_ShortWaveReceiver` 1×1, `CentralRecharger` 11×10) align 100% accurately with RimWorld's North/East/South/West placement & interaction cells!
3. **GWD5 Building XMLs (Read-Only)** — check exact `<size>`, `<drawSize>`, `<rotatable>`, `<interactionCellOffset>`, and `<comps>` for EVERY target:
   - `/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/1.7/Biotech/Defs/ThingDefs_Buildings/Buildings_Misc.xml` (`GD_BandNode`, `PsychicRadio`)
   - `/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/1.7/Default/Defs/ThingDefs_Buildings/Buildings_Communication.xml` (`GD_CommunicationStation`)
   - `/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/1.7/Odyssey/Defs/ThingDefs_Buildings/Buildings_Rechargers.xml` (`CentralRecharger`)
   - `/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/1.7/Default/Defs/ThingDefs_Buildings/Buildings_Mech_GiantCluster.xml` (`GiantChargeEnhancer`, `GiantPlasmaEnhancer`, `GD_ShortWaveReceiver`, `GD_MechanicalContainer`, `PsychicShieldMarrow`, `PsychicSuppressionMarrow`, `PsychicBerserkMarrow`, `ArchoTrap_BoobyMine`)
   - `/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/1.7/Default/Defs/ThingDefs_Buildings/Buildings_Mech_Spawners.xml` (`LargeMechCapsule`, `LargeMechCapsule_Empty`)
   - `/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/1.7/Default/Defs/ThingDefs_Buildings/Buildings_Mech_ConditionCausers.xml` (`MechAircraftFacility`)
   - `/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/1.7/Default/Defs/ThingDefs_Buildings/Buildings_Fortress.xml` (`MechServer_Normal`, `MechServer_True`, `MechServer_False`)
4. **ALL 2D Reference Textures** under `/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/Cont/Textures/Buildings/`:
   - `GDBandNode.png`, `GD_MechbandDish.png`
   - `GD_CommunicationStation_{north,south,west}.png`
   - `AnnihilatorCharger.png`
   - `GiantMechTurret/{GiantChargeEnhancer,GiantPlasmaEnhancer,ShortWaveReceiver,ShortWaveReceiver_north,ShortWaveReceiver_east,ShortWaveReceiver_south,ShortWaveReceiver_west,MechanicalContainer,ArchoBoobyMine}.png`
   - `LargeMechCapsule.png`, `LargeMechCapsule_empty.png`
   - `AircraftFacility.png`
   - `PsychicRadio.png`, `PsychicSuppressionMarrow.png`, `PsychicBerserkMarrow.png`
   - `Fortress/Server_{normal,true,false}.png` & `Server_*_upper.png`
   - Generate a clean composite reference sheet `.local/renders/batch8/ref_sheet.png` and inspect EVERY single sprite visually before modeling!

---

## Step 2: Targets (17 ThingDefs — 12 Sculpted Archetypes + Color/State Variants)

Maintain our crisp GWD5 hard-surface mechanoid aesthetic (ivory-white `#E8E6DF` / cool industrial grey `#6E737A` / dark charcoal `#25282D` / cyan `#1CE8FF` / bronze-gold archotech / faction-accurate accents from each 2D sprite!), clean bevels, zero mushy blobs, `0` tiny faces `< 1e-5`, outward normals, grounded at `Y = 0`, and sensible poly budgets (`~400–2,800 tris` per building; `<= 4,500 tris` for the giant `11×10` Central Recharger).

### Group A — Player & Odyssey Core Mechanoid Facilities (3 ThingDefs)
1. **`GD_BandNode`** (`builtFor (2,2)`, `drawSize 2.5`):
   - `Models/bldg_gwd5_band_node.obj` (armored 2×2 advanced mechanoid relay station matching `GDBandNode.png`, stepped ivory/dark-steel tower, cooling fins, glowing cyan signal strips) + optional rotating `<spinModel>Models/bldg_gwd5_band_node_dish.obj</spinModel>` matching `GD_MechbandDish.png` (verify whether `GD_BandNode` uses a rotating dish in XML/C#; if yes, wire `<spinModel>` + `<spinPivot>` cleanly!).
2. **`GD_CommunicationStation`** (`builtFor (1,2)` or check exact `<size>` in XML! Multi-rotatable):
   - `Models/bldg_gwd5_comm_station.obj` (faithful to `GD_CommunicationStation_{north,south,west}.png` — sleek mechanoid command console desk facing the interaction cell, angled dual holo-monitors, rear vertical transceiver rack & tall comms antenna mast; verify exact North-facing orientation so interaction cell sits in front of the console!).
3. **`CentralRecharger`** (`builtFor (11,10)`, `drawSize 11`, Odyssey colossal docking pad for `Mech_Annihilator`!):
   - `Models/bldg_gwd5_central_recharger.obj` (~`2,500–4,200 tris`, faithful to `AnnihilatorCharger.png`):
     - Massive low-profile armored docking & recharging apron spanning `11×10` cells (`<surfaceHeight>` set accurately to the recessed central landing deck ~`0.22–0.30` cells so our `9×9` `Mech_Annihilator` looks physically parked right onto the pad without sinking or clipping the perimeter towers!!);
     - Sculpted perimeter heavy power pylons, armored cable conduits converging toward the central hexagonal/circular induction core, glowing cyan charge strips & status bars, sturdy perimeter blast curbing!
     - **Scale Sanity Check**: Render our actual `Models/annihilator_assembled.obj` parked on top of `bldg_gwd5_central_recharger.obj` in a sanity tile to prove it fits like a glove!

### Group B — Giant Cluster Enhancers, Capsules, Hangar & Core Structures (14 ThingDefs)
4. **`GiantChargeEnhancer`** (`builtFor (3,3)`, `drawSize 4.95`):
   - `Models/bldg_gwd5_charge_enhancer.obj` (matching `GiantChargeEnhancer.png` — heavy 3×3 stepped ivory/dark-steel electromagnetic accelerator core with vertical cyan energy coils & armored buttresses).
5. **`GiantPlasmaEnhancer`** (`builtFor (3,3)`, `drawSize 4.95`):
   - `Models/bldg_gwd5_plasma_enhancer.obj` (matching `GiantPlasmaEnhancer.png` — heavy 3×3 thermal/plasma amplifier reactor with heat-sink fins & glowing orange/amber plasma chamber).
6. **`GD_ShortWaveReceiver`** (`builtFor (1,1)`, `drawSize 1.25`, 4-direction sprite):
   - `Models/bldg_gwd5_shortwave_receiver.obj` (matching `ShortWaveReceiver_{north,east,south,west}.png` — compact 1×1 directional sensor pedestal with angled parabolic/forked receiver dish).
7. **`LargeMechCapsule`** (`builtFor (5,5)`, `drawSize 7`):
   - `Models/bldg_gwd5_large_capsule.obj` (matching `LargeMechCapsule.png` — imposing 5×5 sealed armored orbital deployment pod/vault with ribbed heavy blast petals & cyan lock strips).
8. **`LargeMechCapsule_Empty`** (`builtFor (5,5)`, `drawSize 7`):
   - `Models/bldg_gwd5_large_capsule_empty.obj` (matching `LargeMechCapsule_empty.png` — same 5×5 vault blown open, heavy armored petals splayed outward revealing the recessed dark mechanical deployment bay inside!).
9. **`MechAircraftFacility`** (`builtFor (6,4)`, `drawSize 9`):
   - `Models/bldg_gwd5_aircraft_facility.obj` (matching `AircraftFacility.png` — massive 6×4 mechanoid drone/aircraft fabrication hangar with stepped launch bay deck, gantry arms, armored blast hood & glowing runway/status strips).
10. **`GD_MechanicalContainer`** (check exact `<size>` in `Buildings_Mech_GiantCluster.xml`, `drawSize (7.5, 6.3)`):
    - `Models/bldg_gwd5_mech_container.obj` (matching `MechanicalContainer.png` — colossal armored industrial cargo/core container bastion with heavy structural ribs, side vents, and glowing core seams).
11. **`PsychicRadio`**, **`PsychicShieldMarrow`**, **`PsychicSuppressionMarrow`**, **`PsychicBerserkMarrow`** (`builtFor (5,5)`, `drawSize 7.9`):
    - Build a cohesive architectural family matching `PsychicRadio.png`, `PsychicSuppressionMarrow.png`, and `PsychicBerserkMarrow.png`:
      - `Models/bldg_gwd5_psychic_radio.obj` (shared by `PsychicRadio` & `PsychicShieldMarrow` — towering 5×5 armored mechanoid psychic broadcast monolith / marrow spire with layered resonator rings and luminous cyan/ice psychic core matching `PsychicRadio.png`);
      - `Models/bldg_gwd5_psychic_suppression.obj` (matching `PsychicSuppressionMarrow.png` — distinct emitter crown/palette);
      - `Models/bldg_gwd5_psychic_berserk.obj` (matching `PsychicBerserkMarrow.png` — distinct aggressive crimson/amber emitter crown/palette).
12. **`ArchoTrap_BoobyMine`** (`builtFor (1,1)`, `drawSize 1.6`):
    - `Models/bldg_gwd5_archo_booby_mine.obj` (matching `ArchoBoobyMine.png` — low-profile geometric bronze-gold & olive-taupe archotech proximity mine with recessed glowing yellow-gold glyphs, stylistically cohesive with Batch 3A's `Drone_ArchoHunter`!).
13. **`MechServer_Normal`**, **`MechServer_True`**, **`MechServer_False`** (check exact `<size>` in `Buildings_Fortress.xml`, `drawSize (2.5, 2.0)`):
    - `Models/bldg_gwd5_mech_server_normal.obj`, `Models/bldg_gwd5_mech_server_true.obj`, `Models/bldg_gwd5_mech_server_false.obj` (matching `Fortress/Server_{normal,true,false}.png` — sleek armored vertical mechanoid server monolith sharing one crisp mesh with neutral/white, active cyan-green, and alert crimson indicator panels!).

---

## Step 3: Verification & Visual Renders (MANDATORY)
Write `compose_batch8.py`, `verify_batch8.py`, and `report_batch8.py` under `.local/scripts/batch8/`:
1. **Staged XMLs**:
   - `.local/scripts/batch8/GWD5_Models_batch8.xml` (all 17 `<IsoRim.ModelDef>` with verified `<builtFor>`, `<surfaceHeight>`, `<spinModel>` if applicable!)
   - `.local/scripts/batch8/GWD5_Patches_batch8.xml` (all 17 Api 69 `<PatchOperationAdd>` binding `<thingDef>` + `<smoothShading>true</smoothShading>`)
2. **Automated Verification (`verify_batch8.py`)**:
   - Load every single OBJ via native IsoRim Api 82 `ObjLoader.Load(...)` (0 dropped tiny faces `1e-5`, 0 NaN/Inf, outward normals, grounded at `Y = 0`).
   - Verify footprint bounds align cleanly with each building's `<builtFor>(w, h)</builtFor>` and `drawSize`.
   - Verify `Mech_Annihilator` (`Models/annihilator_assembled.obj`) clears `CentralRecharger`'s perimeter pylons when seated at `<surfaceHeight>`!
3. **Render Contact Sheets** into `.local/renders/batch8/`:
   - `facilities_player_comparison.png`: 2D sprites vs 3D Top / Side / Isometric Hero renders of `GD_BandNode`, `GD_CommunicationStation`, and `CentralRecharger` (PLUS a bonus tile showing `Mech_Annihilator` docked right on `CentralRecharger`!!).
   - `facilities_enhancers_capsules.png`: 2D sprites vs 3D Top / Side / Isometric renders of `GiantChargeEnhancer`, `GiantPlasmaEnhancer`, `GD_ShortWaveReceiver`, `LargeMechCapsule`, `LargeMechCapsule_Empty`, `ArchoTrap_BoobyMine`, and `MechServer` (3 states).
   - `facilities_megastructures_comparison.png`: 2D sprites vs 3D Top / Side / Isometric renders of `MechAircraftFacility`, `GD_MechanicalContainer`, `PsychicRadio`, `PsychicSuppressionMarrow`, and `PsychicBerserkMarrow`.
   - `facilities_scale_lineup.png`: 1:1 world-cell grid scale lineup from `1×1` Receiver/Mine up to `5×5` Capsule/Psychic Spire, `6×4` Aircraft Facility, and `11×10` `CentralRecharger`!
4. **Visually inspect EVERY rendered PNG yourself** and iterate if any structure feels boxy, bland, misaligned, or unfaithful to its 2D sprite!

When done, report: exact file list, triangle counts per OBJ, footprint/clearance check results (including Annihilator-on-CentralRecharger fit!), Api 82 load test results, and paths to all rendered PNGs.
