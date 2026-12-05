# Batch 5 Task — `Mech_Annihilator` (9×9 Boss Colossus) + Leg Turrets + Corpse/Ruin + Blueprint

You are working inside `/home/txc_king/dev/GWD5-IsoRim-Compatability` on **Batch 5** of the **GWD5 IsoRim Compatibility** 3D model pack for RimWorld 1.7 / IsoRim Waylith (Api 69+, tested against installed Api 82).

## STRICT CONCURRENCY ISOLATION RULES (NON-NEGOTIABLE)
Another Codex worker is running concurrently on Batch 6 (Apparel). You MUST ONLY create/modify files in:
- `Models/annihilator*` and `Models/turret_annihilator*`
- `.local/scripts/batch5/` (all Python/Blender builders, verification scripts, staged XMLs `GWD5_Models_batch5.xml` & `GWD5_Patches_batch5.xml`, and staged C# `AnnihilatorRender.cs`)
- `.local/renders/batch5/`

**DO NOT touch** `Defs/GWD5_Models.xml`, `Patches/GWD5_Models.xml`, `1.7/Assemblies/`, `.local/scripts/runtime_merged/`, or any files belonging to Batch 1–4 or Batch 6. **DO NOT run `git commit` or `git add`.**
**DO NOT modify** anything under `/home/txc_king/dev/MechModel/` or `/mnt/h/Steam/...` (strictly read-only).
Always invoke Blender as: `/home/txc_king/.local/bin/blender -b -t 4 --python-exit-code 1 -P ...`
Python with PIL: `/home/txc_king/.venvs/latticerun-vllm/bin/python`

---

## Step 1: Mandatory Ground-Truth Reading (Read-Only)
Before writing any code, inspect:
1. `/home/txc_king/dev/GWD5-IsoRim-Compatability/.local/docs/STYLE_BIBLE.md`
2. `/home/txc_king/dev/GWD5-IsoRim-Compatability/.local/tools/iso_export.py` and `preview_render.py`
3. `/home/txc_king/dev/GWD5-IsoRim-Compatability/.local/scripts/runtime_merged/` (see how `NoirRenderExtras.cs`, `CataphractAncientPaint.cs`, and `MarineWeaponSelection.cs` hook into IsoRim Api 82 cleanly!)
4. `/mnt/h/Steam/steamapps/workshop/content/294100/3819577715/Source/Mechs.cs` and `DynamicModels.cs` — **CRITICAL**: verify exact orientation & scaling for a mechanoid with `<size>(9,9)</size>`, `<drawSize>10</drawSize>`, `<useFixedRotation>true</useFixedRotation>`, `<fixedRotation>East</fixedRotation>`! Check what yaw IsoRim applies when `pawn.Rotation == Rot4.East` so that the 3D Annihilator's nose/wedge points **North (`+Z` on the RimWorld map)** matching `Annihilator.png`!
5. GWD5 Odyssey XML & C# source (read-only):
   - `/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/1.7/Odyssey/Defs/ThingDefs_Races/Races_MechanoidOdyssey.xml`
   - `/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/1.7/Odyssey/Defs/PawnRenderTreeDefs/PawnRenderTreeDefs_Odyssey.xml`
   - `/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/1.7/Odyssey/Defs/ThingDefs_Buildings/Buildings_Annihilator.xml`
   - `/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/1.7/Odyssey/Defs/ThingDefs_Misc/Weapons_Annihilator.xml`
   - `/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/1.7/Odyssey/Defs/AnimationDefs/Annihilator.xml`
   - `/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/1.7/Default/Source/GD3/Odyssey/{Annihilator,Building_Annihilator,PawnRenderNode_Annihilator,PawnRenderNode_Annihilator_Part,CompAnnihilatorTurretGun}.cs`
6. Inspect ALL reference textures visually (or extract clean composite ref sheet in `.local/renders/batch5/ref_sheet.png` and inspect it):
   - `/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/Cont/Textures/Annihilator/Annihilator.png`
   - `/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/Cont/Textures/Annihilator/Annihilator_Ancient.png`
   - `/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/Cont/Textures/Annihilator/AnnihilatorCorpse.png`
   - `/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/Cont/Textures/Annihilator/AnnihilatorCorpse_Ancient.png`
   - `/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/Cont/Textures/Annihilator/Torso/*.png`
   - `/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/Cont/Textures/Annihilator/Leg/*.png`
   - `/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/Cont/Textures/Annihilator/Joint/*.png`
   - `/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/Cont/Textures/Buildings/ArcThrower_Top.png`
   - Also inspect `/mnt/h/Steam/steamapps/workshop/content/294100/3819577715/Models/` for vanilla `charge_blaster_turret` reference if one exists.

---

## Step 2: Targets, Modular Decomposition & Poly Budget

We are delivering **6 ThingDefs** cleanly from ONE cohesive modular hard-surface kit:
1. **`Mech_Annihilator`** (`9×9`, `drawSize 10`, live mechanoid boss — both Player ivory+cyan and Ancient weathered+red palettes!)
2. **`Turret_Annihilator_Charge`** (front-leg rapid charge turret head, mounted at LF & RF)
3. **`Turret_Annihilator_Arc`** (hind-leg twin-prong arc-rail turret head, mounted at LH & RH — faithful to `Buildings/ArcThrower_Top.png`, also reusable later for `PlayerTurret_ArcTurret`)
4. **`PlayerBuilding_Annihilator`** (`9×9` player construction/placement blueprint reusing the assembled Annihilator geometry)
5. **`AnnihilatorCorpse`** (`7×7`, `drawSize 10`, Player-palette collapsed wreckage matching `AnnihilatorCorpse.png`)
6. **`AnnihilatorCorpse_Ancient`** (`7×7`, `drawSize 10`, Ancient rusty/weathered collapsed wreckage matching `AnnihilatorCorpse_Ancient.png`)

### Architectural & Aesthetic Rules (CRITICAL)
- **Strict Poly Budget**: Full live `Mech_Annihilator` (torso + joints + 6 legs + 4 mounted turrets) MUST stay within **`6,500 – 8,800 tris` total**! Every triangle must earn its keep via **crisp hard-surface beveled armor plates, recessed shadow gaps, stepped mechanical layering, and clear silhouette**. NO wasteful high-subdivision spheres or messy overlapping primitives.
- **Strict Bilateral Symmetry**: Build left-side legs (`LF`, `LM`, `LH`) and cleanly mirror across X to create `RF`, `RM`, `RH` (recalculate/verify outward normals!).
- **Modular Script Separation** under `.local/scripts/batch5/`:
  - `build_torso.py`: Central hull (`Models/annihilator_torso.obj`, target `~1,800–2,300 tris`) + damaged torso (`Models/annihilator_torso_dmg.obj` or clean modular damaged plate swap) + hex-axial chassis truss (`Models/annihilator_joints.obj`, target `~600–800 tris`).
    - Must capture EVERY iconic silhouette detail from `Torso_Normal.png` & `Annihilator.png`:
      - Tapered heavy central carapace shell with **layered beveled armor plates**, bold **twin central dorsal ridges** straddling a recessed spine channel;
      - **Upper wedge-shaped command spire / nose prow** at the North (`+Z`) apex with stepped top ridge and recessed dark side intake vents;
      - **Twin swept diagonal ear-fins / stabilizer blades** flanking the upper prow;
      - **Twin large recessed dark circular optic/emitter wells** on the upper-mid sloped cheeks with radial tick notches around their rims;
      - **Twin crisp vertical glowing cyan slit strips** (`#1CE8FF` on Player, crimson/orange-red on Ancient) embedded in the lower-mid dorsal ridges;
      - **Heavy dark charcoal plasma drill / downward nozzle core** visible at the South (`-Z`) stern recess and underbelly (this is a planet-drilling star-slayer!).
  - `build_legs.py`: 3 distinct heavy industrial leg assemblies × L/R mirror (`Models/annihilator_leg_{lf,rf,lm,rm,lh,rh}.obj`, `~500–650 tris` each) + 6 matching low-poly destroyed leg stumps (`Models/annihilator_leg_{lf,rf,lm,rm,lh,rh}_dmg.obj`, `~180–250 tris` each):
    - **Front legs (`LF` / `RF`)**: Sweeping forward-and-down (South-outward in `Annihilator.png`!), massive layered ivory/light-grey armored thigh & shin greaves, dark-steel knee/ankle joints, bright cyan horizontal indicator strip near the lower shin, heavy dark charcoal curved wedge claws planted firmly on `Y = 0`!
    - **Mid legs (`LM` / `RM`)**: Flanking outboard of the front legs, stepped heavy angled ivory/grey armor cowling with side-facing cyan accent strip, dark hydraulic piston linkage, sturdy grounded dark claws.
    - **Hind legs (`LH` / `RH`)**: Sweeping outward-North (`+Z` flanks in `Annihilator.png`), massive **dark steel-grey heavy thruster/stabilizer pods & angled armored shoulders** supporting the rear turret deck and grounding the colossal hull.
    - Each leg OBJ must be exported cleanly around its own pivot (or world-anchored consistently with `AnnihilatorRender.cs` — document the exact pivot coordinates!) so `AnnihilatorRender.cs` can swap intact ↔ damaged stump AND animate leg tuck/spread during `Flying`/jump/suspend!
  - `build_turrets.py`:
    - `Models/turret_annihilator_arc.obj` (`~350–450 tris`): Faithful 3D twin-pronged arc-rail turret matching `Buildings/ArcThrower_Top.png` (rounded warm taupe-bronze cylindrical breech with circular top sensor node & recessed cooling slots, twin parallel stepped dark-bronze/steel notched outer prongs, silver-white coiled capacitors at the prong roots). Export with barrel pointing along `+Z` (verify IsoRim turret yaw convention!) and turret pivot at `(0,0,0)`.
    - `Models/turret_annihilator_charge.obj` (`~350–450 tris`): Heavy mechanoid rapid-fire charge blaster turret head (stepped armored turret housing, twin heavy charge barrels with cooling fins and subtle cyan energy coils, pivot at `(0,0,0)`).
  - `build_corpse.py`: Builds `Models/annihilator_corpse.obj` (`~4,200–5,500 tris`, plus `annihilator_corpse_ancient.mtl` or dedicated ancient OBJ) directly reusing the sculpted torso/joints/leg sub-assemblies from `build_torso.py` & `build_legs.py` — **tilted, cracked, collapsed, legs snapped and piled asymmetrically across the hull** closely matching `AnnihilatorCorpse.png` & `AnnihilatorCorpse_Ancient.png` (including exposed broken cubic joint housings, bent fins, jagged battle cracks, and brown-rust/scorch weathering on the hull!). Grounded cleanly on `Y = 0` within the `7×7` footprint (`drawSize 10` visual overhang matching RimWorld).
  - `compose_batch5.py`: Runs all builders, exports all OBJs/MTLs (and optional Ancient-palette MTL copies for `AnnihilatorRender.cs` so Ancient vs Player switching is zero-hack and crisp!), checks world scale (`W ≈ 9.2–9.8`, `L ≈ 9.5–10.0`, `H ≈ 4.5–5.5` world cells so it towers majestically over Cataphract Centipede's `4.0 × 7.5 × 5.1`!), and generates staged XMLs:
    - `.local/scripts/batch5/GWD5_Models_batch5.xml`
    - `.local/scripts/batch5/GWD5_Patches_batch5.xml`
  - `.local/scripts/batch5/AnnihilatorRender.cs`: Clean, self-contained Harmony runtime module (targeting net472, referencing the same RimWorld/IsoRim/GWD5 APIs via reflection just like `NoirRenderExtras.cs` — NO hard compile-time reference to `GD3.dll` so the pack compiles cleanly even without GWD5 assemblies in the build dir!). Must handle:
    - Exact screen orientation for `<fixedRotation>East</fixedRotation>` so the 3D Annihilator faces North (`+Z`) matching `Annihilator.png`;
    - Live Ancient (`Faction != Faction.OfPlayer`) vs Player (`Faction == Faction.OfPlayer`) palette & Damaged (`Damaged` property) swap;
    - Per-leg intact vs destroyed (`annihilator_leg_*` vs `annihilator_leg_*_dmg`) based on missing body parts in `Annihilator_Leg_*` groups;
    - Live 4-turret rendering (`Turret_Annihilator_Charge` at LF/RF, `Turret_Annihilator_Arc` at LH/RH) rotating with each `CompAnnihilatorTurretGun.curRotation` (hidden when `TurretDestroyed`);
    - Smooth vertical hover/jump/ambient bobbing reading `Annihilator.Flying`, `drawPosOffset`, and animation state.
    - **Make sure `AnnihilatorRender.cs` compiles with zero errors** against RimWorld + IsoRim Api 82 (test-compile it in a scratch csproj under `.local/scripts/batch5/compile_check/` — do NOT overwrite `1.7/Assemblies/`!).

---

## Step 3: Self-Verification & Visual Inspection (MANDATORY)
Write `verify_batch5.py` and `report_batch5.py` under `.local/scripts/batch5/` to verify AND render:
1. **Mesh Hygiene**: 0 NaN/Inf, 0 degenerate/tiny faces dropped by IsoRim `ObjLoader` (`1e-5` area threshold), outward-facing normals, grounded feet on `Y = 0`, 0 unintended severe mesh interpenetration, total live triangle count within `6,500–8,800 tris`.
2. **Top-down Silhouette Overlap Check**: Overlay an orthographic top-down render of the assembled 3D `Mech_Annihilator` side-by-side (and semi-transparent overlay) against `Annihilator.png` to verify proportions, leg splay, turret positions, and overall footprint match!
3. **Render Contact Sheets** into `.local/renders/batch5/`:
   - `annihilator_comparison.png`: 2D `Annihilator.png` + `Annihilator_Ancient.png` alongside 3D Top / Front / Side / Back / Isometric Hero renders (showing both Player ivory+cyan and Ancient weathered+red!).
   - `annihilator_parts_and_turrets.png`: Modular breakdown (torso, joints, intact vs damaged legs, `Turret_Annihilator_Arc` vs 2D `ArcThrower_Top.png`, `Turret_Annihilator_Charge`).
   - `annihilator_corpse_comparison.png`: 2D `AnnihilatorCorpse.png` + `AnnihilatorCorpse_Ancient.png` vs 3D Top + Isometric renders of both ruin variants.
   - `annihilator_scale_comparison.png`: 1:1 world-cell grid lineup of **Colonist (`1×1`)**, **Vanilla Centipede**, **Cataphract Centipede (`drawSize 8`)**, and **Mech_Annihilator (`9×9`, `drawSize 10`)**!
4. **Visually inspect EVERY rendered PNG yourself** (self-critique!). If the silhouette feels boxy, plain, off-proportion, or misaligned with `Annihilator.png` or `AnnihilatorCorpse.png`, iterate and refine BEFORE finishing.

When done, report: exact file list, triangle counts per part and total, world bounding box (`W × L × H`), verification check results, compile check result for `AnnihilatorRender.cs`, and the paths to all rendered review PNGs.
