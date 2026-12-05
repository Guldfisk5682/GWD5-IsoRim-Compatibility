# Batch 9 Task — GWD5 Base Finale: `GD_Exostrider` (9×9 Boss Colossus + 5 Live Turrets + Wounded State) & Simple Vertical `PuzzlePillar`

You are working inside `/home/txc_king/dev/GWD5-IsoRim-Compatability` on **Batch 9** (the final GWD5 Base batch!) of the **GWD5 IsoRim Compatibility** 3D model pack for RimWorld 1.7 / IsoRim Waylith (Api 69+, tested against installed Api 82).

## STRICT PATH & ISOLATION RULES (NON-NEGOTIABLE)
You MUST ONLY create/modify files in:
- `Models/exostrider_*` and `Models/bldg_gwd5_puzzle_pillar*`
- `.local/scripts/batch9/` (Python/Blender builders, `compose_batch9.py`, `verify_batch9.py`, `report_batch9.py`, staged `GWD5_Models_batch9.xml`, staged `GWD5_Patches_batch9.xml`, staged `ExostriderRender.cs`, and `.local/scripts/batch9/compile_check/`)
- `.local/renders/batch9/`

**DO NOT touch** `Defs/`, `Patches/`, `1.7/Assemblies/`, `.local/scripts/runtime_merged/`, or any files belonging to Batch 1–8. **DO NOT run `git add` or `git commit`.**
**DO NOT modify** anything under `/home/txc_king/dev/MechModel/` or `/mnt/h/Steam/...` (strictly read-only).
Always invoke Blender as: `/home/txc_king/.local/bin/blender -b -t 4 --python-exit-code 1 -P ...`
Python with PIL: `/home/txc_king/.venvs/latticerun-vllm/bin/python`

---

## Step 1: Mandatory Ground-Truth Reading (Read-Only)
Before writing any geometry or C#, inspect:
1. `/home/txc_king/dev/GWD5-IsoRim-Compatability/.local/docs/STYLE_BIBLE.md`, `.local/tools/iso_export.py`
2. Existing production conventions in `.local/scripts/runtime_merged/AnnihilatorRender.cs` and `.local/scripts/batch5/` (see our proven `Mech_Annihilator v3` radial hexapod stance & Api 62/82 rendering architecture!) and `.local/scripts/batch7/` (our approved matte vanilla-mech palette & turret axis conventions!).
3. Read-only Diabolus reference if helpful for the 2 dorsal thermal stacks: `/home/txc_king/dev/MechModel/.local/scripts/` (strictly read-only!).
4. **GWD5 Exostrider & PuzzlePillar XML + C# Source (Read-Only)**:
   - `/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/1.7/Default/Defs/ThingDefs_Buildings/Buildings_Mech_GiantCluster.xml` (lines 1081–1379: `GD_Exostrider`, `Artillery_Exostrider`, `Artillery_Exostrider_Sub`, `Artillery_Exostrider_Charge`)
   - `/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/1.7/Default/Source/GD3/Script/Black/{Exostrider,CompExostriderTurret,CompProperties_ExostriderTurret,ExostriderExtension}.cs`
   - `/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/1.7/Biotech/Defs/ThingDefs_Buildings/Buildings_Puzzle.xml`
   - `/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/1.7/Default/Source/GD3/BlackApocriton/Puzzle/*.cs`
5. **IsoRim Building & Dynamic Turret Hooks (Read-Only)**:
   - `/mnt/h/Steam/steamapps/workshop/content/294100/3819577715/Source/Models.cs` & `Docs/Api.md` (check how `Building_Turret` / `ModelDef` `<topModel>`, `<byState>`, `Api.AddModelState`, and `DynamicModels.DrawLocal` interact with custom `Building_Turret` subclasses like `GD3.Exostrider` and `Comp.PostDraw` suppression in 3D view!).
6. **ALL 2D Reference Textures (Read-Only)**:
   - `/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/Cont/Textures/Exostrider.png`
   - `/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/Cont/Textures/Exostrider_Wounded.png`
   - `/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/Cont/Textures/Exostrider_m.png`
   - `/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/Cont/Textures/ExostriderCannon.png`
   - `/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/Cont/Textures/ExostriderSubCannon.png`
   - `/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/Cont/Textures/Buildings/Puzzle/{PuzzlePillar,PuzzlePillar_True,PuzzlePillar_Center}.png`
   - Build a clean `.local/renders/batch9/ref_sheet.png` and inspect every sprite visually before modeling!

---

## Step 2: Agreed 3D Architectural Specification (Locked with User!)

### Part A — `GD_Exostrider`（9×9 机械巨黾，`drawSize 11.8`）+ 5 Live Cannons + Wounded State
**Palette Discipline (STRICT)**: Match RimWorld vanilla mechanoid **matte pale warm olive-grey-white (`#C2C3B5` / `#AEAFA1` / `#D4D4CA`)**, matte dark charcoal mechanical joints & ribbed steel pipes (`#34373C` / `#555960`), warm muted bronze-taupe (`#8E7F6E` / `#726456`) on the main/sub cannon housings, crimson-red radiator rings ONLY on the 2 dorsal thermal stacks, and warm orange (`#EE6A1A`) ONLY inside the `"Styx Starlight"` sub-cannon emitter bore! **ZERO unrequested neon cyan/blue LEDs!**

1. **LEVEL / HORIZONTAL HULL (NO Forward Nose-Dive Pitch!)**:
   - The user explicitly confirmed: keep the central carapace **HORIZONTAL & LEVEL** (do NOT tilt the body nose-down!).
   - Why: All 5 turret wells (1 giant central `"Gate of Hell"` main turret ring + 2 rear-shoulder `"Styx Starlight"` mounts + 2 front-shoulder `"Charge"` mounts) sit **dead-level on horizontal armored decks**, so all 5 cannons can aim/rotate cleanly 360° without clipping into the hull!
   - Overall assembled bounds: fits the `9×9` cell footprint (`builtFor (9, 9)`) with visual leg splay spanning `~10.8–11.6` cells (within `drawSize 11.8`) and hull deck height `~3.8–4.4` cells (total height with main cannon `~5.2–5.8` cells — majestic equal/counterpart to our `9.48 × 9.53 × 5.19` `Mech_Annihilator v3`!).

2. **RADIAL HEXAPOD 6-LEG STANCE — 1 Master Sculpted Leg Reused × 6**:
   - Follow the exact same **physically balanced radial hexapod stance** we perfected on `Mech_Annihilator v3`:
     - **Front Pair (`LF / RF`)**: braced **forward-outward (`-Z, ±X`)**;
     - **Middle Pair (`LM / RM`)**: braced **laterally outward (`±X`, zero fore/aft skew!)**;
     - **Hind Pair (`LH / RH`)**: braced **rearward-outward (`+Z, ±X`)**!
   - Sculpt **ONE high-craft articulated curved arachnid-mech leg module** and cleanly instance/mirror it across all 6 radial sockets:
     - Heavy beveled olive-ivory upper femur armor shield with recessed dark-steel under-strut;
     - Rounded dark-steel knee hinge drum with recessed circular light-grey pivot bolt cap;
     - Sweeping curved, tapered **sickle-blade heavy armored shin greave** terminating in a grounded dark-iron claw tip planted cleanly on `Y = 0`!
   - Keep zero floating joints and zero leg-to-leg / leg-to-hull interpenetration!

3. **HEAD, OPTICS & TWIN UNDER-CHIN STEEL PIPES**:
   - Horizontal forward-facing armored brow & split cheek cowl (`-Z` / South prow) matching `Exostrider.png`;
   - **1 large convex protruding glossy-dark central main optic + 4 smaller convex protruding sub-optics** arranged cleanly beneath/around it in the dark recessed visor cavity;
   - **2 thick curved ribbed metallic steel conduit pipes** emerging from beneath the chin/cheeks and looping cleanly back into the lower chest hull!

4. **TWIN DORSAL THERMAL EXHAUST COLUMNS (Diabolus-Style)**:
   - Symmetrically mounted upright on the upper-mid chest deck directly ahead of the central turret well: **2 chunky dark-charcoal vertical cylindrical thermal stacks with recessed glowing crimson-red radiator rings** and beveled dark-steel rim caps (faithful to `Exostrider.png` & vanilla Diabolus!).

5. **WOUNDED HULL VARIANT (`Models/exostrider_hull_wounded.obj`)**:
   - Derived from the intact `Models/exostrider_hull.obj` matching `Exostrider_Wounded.png`:
     - **Breached/missing upper-right-rear carapace plate** revealing recessed dark-steel internal ribbed machinery pipes & conduits underneath;
     - Jagged battle notches/damage on the right-front shin and upper shoulder rim;
     - Weathered matte brown-rust battle scorch/crack plates/stripes across the carapace!

6. **5-CANNON ARMAMENT KIT (Exact 2D Fidelity & 360° Yaw Clearance)**:
   - **`Artillery_Exostrider` ("Gate of Hell" super-heavy main cannon)** → `Models/exostrider_cannon_main.obj` (`~950–1,400 tris`):
     - Faithful to `ExostriderCannon.png`: massive warm bronze-taupe star-faceted armored breech housing with a large elevated circular bronze-rimmed turret cap, side cooling louvers, **twin parallel heavy dark-steel twin-rail artillery barrels** with sharp notched muzzle tips, and the iconic sculpted **raised bronze half-moon barrel clamp/yoke** bridging across both barrels!
     - Seated dead-level on the central dorsal turret ring; verify **full 360° yaw rotation with ZERO collision** against the twin thermal stacks and the 4 shoulder sub-turrets!
   - **`Artillery_Exostrider_Sub` ("Styx Starlight" rapid sub-cannon ×2)** → `Models/exostrider_cannon_sub.obj` (`~450–650 tris`):
     - Faithful to `ExostriderSubCannon.png`: chunky chamfered warm bronze-taupe rectangular armored turret casing with cooling vents, twin serrated/toothed inner clamping rails, and a **tapered warm glowing orange (`#EE6A1A`) internal energy accelerator throat** terminating at a recessed steel muzzle aperture!
     - Mounted symmetrically on the 2 rear-shoulder decks (`±X, +Z` matching `drawOffset (±1.8, 0, +3.2)` scaled cleanly to the 3D shoulder turrets!).
   - **`Artillery_Exostrider_Charge` (front-shoulder charge sub-turret ×2)** → `Models/exostrider_cannon_charge.obj` (`~350–450 tris`, stylistically matching our Batch 7 v3 `turret_gwd5_mech_charge_top.obj` matte warm-taupe/ivory charge blaster head — scaled cleanly for the 2 mid-front shoulder decks matching `drawOffset (±1.5, 0, +0.6)`!).
   - **Poly Budget**: Intact hull + 6 legs `~7,000–9,200 tris` (`<= 9,500 tris`), wounded hull `<= 9,800 tris`, main cannon `<= 1,400 tris`, sub cannon `<= 650 tris`, charge sub-turret `<= 450 tris`. Total live assembled Exostrider with all 5 cannons `<= 12,000 tris`.

7. **RUNTIME C# (`ExostriderRender.cs`)**:
   - Zero hard compile-time reference to `GD3.dll` (reflection-only, same clean pattern as `AnnihilatorRender.cs`!). Test-compile in `.local/scripts/batch9/compile_check/` against installed Api 82 / .NET 10 with **0 warnings, 0 errors**!
   - Must cleanly handle:
     - **Intact vs Wounded hull switching**: via `Api.AddModelState` (or direct `byGraphic` matching `Exostrider_Wounded` — verify which works cleanly in IsoRim Api 82 for a custom `Building_Turret` overriding `Graphic`!) so when `health <= extension.health / 2`, the 3D hull swaps cleanly to `exostrider_hull_wounded.obj`!
     - **All 5 3D Turrets Live**:
       - Verify whether IsoRim's native `<topModel>` automatically drives `GD3.Exostrider` (which inherits `Building_Turret` NOT `Building_TurretGun`! Check `IsoRim/Source/` for `Building_TurretGun` vs `Building_Turret`!). If IsoRim only auto-draws `<topModel>` for `Building_TurretGun`, then draw the rotating `"Gate of Hell"` main cannon (`Exostrider.Top.CurRotation`) cleanly inside `ExostriderRender` via `DynamicModels.DrawLocal` AND suppress the flat 2D `Exostrider.DrawAt` turret draw (and `CompExostriderTurret.PostDraw` flat 2D planes) when IsoRim 3D view is active (`View3D.Active`)!
       - Draw all 4 shoulder sub-turrets (`2× exostrider_cannon_sub.obj` on rear shoulders + `2× exostrider_cannon_charge.obj` on front shoulders) rotating live with each `CompExostriderTurret` (`changeAngle ? curRotation : fixedSouth/forward`), with ZERO 2D sprite bleed-through!

### Part B — Simple Vertical 3D `PuzzlePillar`（`PuzzlePillar_True`, `PuzzlePillar_False`, `PuzzlePillar_Center`）
- Keep this super clean, simple, and low-poly (`~300–450 tris` each!), solving the IsoRim default horizontal-coffin extrusion issue cleanly:
  - `Models/bldg_gwd5_puzzle_pillar.obj` (inactive / dark socket): grounded squarely inside `1×1` footprint (`W ≈ 0.72 × D ≈ 0.72 × H ≈ 2.25` cells), beveled dark-charcoal pedestal base + tall vertical matte olive-ivory mechanoid monolith (`PuzzlePillar.png`) + subtle horizontal pale-yellow etched lines on lower & mid faces + recessed dark mid-band with a dark central square socket!
  - `Models/bldg_gwd5_puzzle_pillar_lit.obj` (active / lit yellow square socket matching `PuzzlePillar_True.png` & `PuzzlePillar_Center.png`!).
  - Inspect `1.7/Default/Source/GD3/BlackApocriton/Puzzle/*.cs` to wire `Api.AddModelState` + `<byState>` (or suppress flat 2D `Comp_Puzzle.PostDraw` in 3D view while switching `off` ↔ `lit` cleanly in `ExostriderRender.cs`!) so interacting with a puzzle pillar visibly toggles its 3D central yellow light!

---

## Step 3: Verification & Visual Inspection (MANDATORY)
Write `compose_batch9.py`, `verify_batch9.py`, and `report_batch9.py` under `.local/scripts/batch9/`:
1. **Staged XMLs**:
   - `.local/scripts/batch9/GWD5_Models_batch9.xml` (for `GD_Exostrider`, `Artillery_Exostrider`, `Artillery_Exostrider_Sub`, `Artillery_Exostrider_Charge`, `PuzzlePillar_True`, `PuzzlePillar_False`, `PuzzlePillar_Center`)
   - `.local/scripts/batch9/GWD5_Patches_batch9.xml` (Api 69 `<PatchOperationAdd>` bindings)
2. **Automated Verification (`verify_batch9.py`)**:
   - Load every single OBJ via native IsoRim Api 82 `ObjLoader.Load(...)` (`0` dropped/tiny faces `< 1e-5`, `0` NaN/Inf, outward normals, grounded soles on `Y = 0`).
   - Verify **full 360° yaw rotation** of the `"Gate of Hell"` main cannon AND both front-shoulder charge turrets (plus rear `"Styx Starlight"` turrets) produces **ZERO BVH collisions** against the hull, thermal stacks, and each other!
   - Compute top-down orthographic **silhouette overlap IoU** against `Exostrider.png` (target IoU `>= 0.80` with radial hexapod legs!).
   - Verify `ExostriderRender.cs` compiles cleanly (`0 warnings, 0 errors`) against installed Api 82 / .NET 10.
3. **Render Contact Sheets** into `.local/renders/batch9/`:
   - `exostrider_comparison.png`: 2D `Exostrider.png` + `Exostrider_Wounded.png` vs 3D Top / Front / Side / Back / Isometric Hero renders (both Intact & Wounded, showing all 5 cannons mounted + horizontal level stance + radial 6 legs!).
   - `exostrider_silhouette_overlay.png`: Top-down 1:1 orthographic silhouette overlap vs `Exostrider.png` with IoU metric.
   - `exostrider_armaments_and_details.png`: Close-up showcase of `"Gate of Hell"` main cannon (`vs ExostriderCannon.png`), `"Styx Starlight"` sub-cannon (`vs ExostriderSubCannon.png`), front-shoulder charge turret, 1 master sculpted leg + head optics/pipes + twin Diabolus-style thermal stacks + wounded breached-shoulder detail!
   - `exostrider_scale_comparison.png`: 1:1 RimWorld cell-grid boss lineup placing **Colonist (`1×1`)**, **Vanilla Centipede**, **Cataphract Centipede (`drawSize 8`)**, **`Mech_Annihilator v3` (`9×9`)**, and **`GD_Exostrider` (`9×9` + 5 cannons)** side-by-side!
   - `puzzle_pillar_comparison.png`: 2D `PuzzlePillar.png` vs 3D Front / Side / Isometric renders of Inactive, Lit (`True`), and Center vertical `1×1` obelisks (next to a `1×1` colonist mannequin for scale!).
4. **Visually inspect EVERY rendered PNG yourself** and self-critique/iterate until the silhouette, level radial stance, matte olive-ivory palette, and 5-cannon visual hierarchy look 10/10!

When done, report: exact file list, triangle counts per OBJ, world bounds (`W × L × H`), IoU, 360° turret BVH clearance, C# compile status, Api 82 load test results, and paths to all review PNGs.
