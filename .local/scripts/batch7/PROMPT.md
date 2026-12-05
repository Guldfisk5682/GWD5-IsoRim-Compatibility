# Batch 7 Task — Phase 3 Core Turrets & Shield Projectors (18 ThingDefs)

You are working inside `/home/txc_king/dev/GWD5-IsoRim-Compatability` on **Batch 7** of the **GWD5 IsoRim Compatibility** 3D model pack for RimWorld 1.7 / IsoRim Waylith (Api 69+, tested against installed Api 82).

## STRICT CONCURRENCY ISOLATION RULES (NON-NEGOTIABLE)
Another Codex worker is running concurrently on Batch 8 (Core Facilities). You MUST ONLY create/modify files in:
- `Models/turret_gwd5_*` and `Models/shield_gwd5_*`
- `.local/scripts/batch7/` (Python/Blender builders, `compose_batch7.py`, `verify_batch7.py`, `report_batch7.py`, staged `GWD5_Models_batch7.xml`, staged `GWD5_Patches_batch7.xml`)
- `.local/renders/batch7/`

**DO NOT touch** `Defs/`, `Patches/`, `1.7/Assemblies/`, `.local/scripts/runtime_merged/`, or any files belonging to Batch 1–6 or Batch 8. **DO NOT run `git add` or `git commit`.**
**DO NOT modify** anything under `/home/txc_king/dev/MechModel/` or `/mnt/h/Steam/...` (strictly read-only). **DO NOT copy/redistribute IsoRim's proprietary OBJ files** — author 100% original meshes under `Models/turret_gwd5_*` and `Models/shield_gwd5_*` (you MAY reference our already-authored `Models/turret_annihilator_arc.obj` in XML!).
Always invoke Blender as: `/home/txc_king/.local/bin/blender -b -t 4 --python-exit-code 1 -P ...`
Python with PIL: `/home/txc_king/.venvs/latticerun-vllm/bin/python`

---

## Step 1: Mandatory Ground-Truth Reading (Read-Only)
Before writing any geometry, inspect:
1. `/home/txc_king/dev/GWD5-IsoRim-Compatability/.local/docs/STYLE_BIBLE.md`, `.local/tools/iso_export.py`, `.local/tools/preview_render.py`
2. **IsoRim Turret Conventions (CRITICAL!)**:
   - Inspect `/mnt/h/Steam/steamapps/workshop/content/294100/3819577715/Defs/Models.xml` for `R3D_Turret_AutoMiniTurret`, `R3D_Turret_AutoChargeBlaster`, `R3D_Turret_AutoInferno`, `R3D_Turret_AutoMortar`, `R3D_BroadshieldProjector`.
   - Measure `/mnt/h/Steam/steamapps/workshop/content/294100/3819577715/Models/mech_turret_large.obj`, `mech_turret_gun_chargeblaster.obj`, `mech_turret_gun_mortar.obj`, `turret_mini.obj`, `turret_gun_mini.obj` (READ-ONLY) to verify:
     - Exact barrel forward axis (`+Z` vs `-Z` vs `+X`) for `<topModel>`!
     - Exact turret pivot `(0,0,0)` placement and `<topHeight>` elevation relative to the base's turret ring!
     - Exact `<builtFor>(w, h)</builtFor>` cell footprint scaling in IsoRim `Models.cs` (`size` vs `drawSize`)!
3. **GWD5 Building XMLs (Read-Only)**:
   - `/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/1.7/Default/Defs/ThingDefs_Buildings/Buildings_Mech_GiantCluster.xml`
   - `/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/1.7/Default/Defs/ThingDefs_Buildings/Buildings_Mech_Turrets.xml`
   - `/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/1.7/Default/Defs/ThingDefs_Buildings/Buildings_Quest.xml`
   - `/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/1.7/Default/Defs/ThingDefs_Buildings/Buildings_Security.xml`
   - `/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/1.7/Default/Defs/ThingDefs_Buildings/Buildings_Shields.xml`
4. **ALL 2D Reference Textures** under `/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/Cont/Textures/Buildings/`:
   - Giant Cluster: `GiantMechTurret/GiantMechTurretBase.png`, `GiantMechTurretBase_Charge.png`, `GiantMechTurretBase_Inferno.png`, `GiantMechTurret_Charge.png`, `GiantMechTurret_Inferno.png`, `GiantMortarTurret.png`
   - Player Heavy & AA: `EMPArtillery_base.png`, `EMPArtillery_Top.png`, `AntiAirTurret_Base.png`, `AntiAirMachineGun.png`, `AntiAirRocketPod.png`, `ChargeSleetTurret_Top.png`, `RailgunTurret_Top.png`, `ArcThrower_Top.png`, `MortarMechLarge_Base.png`, `BrokenTurret.png`
   - Also build a clean composite reference sheet `.local/renders/batch7/ref_sheet.png` and inspect EVERY sprite visually before modeling!

---

## Step 2: Targets (18 ThingDefs — Clean Modular Hard-Surface Turret Kit)

Every turret MUST follow IsoRim's native `<model>` (base) + `<builtFor>(w, h)</builtFor>` + `<topModel>` (rotating gun head, pivot at `(0,0,0)`, exact IsoRim barrel forward axis!) + `<topHeight>` convention so barrels turn smoothly and aim in-game! Keep all geometry **crisp, beveled, hard-surface industrial mechanoid style** (matching our Batch 1–5 ivory-white `#E8E6DF` / steel-grey `#6E737A` / dark charcoal `#25282D` / cyan `#1CE8FF` or warm orange-amber `#E87A24` accents from the 2D art!), with strict low-to-mid poly discipline (`~400–1,400 tris` per base, `~350–1,100 tris` per turret top; `0` tiny faces `< 1e-5`, outward normals, grounded at `Y = 0`).

### Group A — Giant Mech Cluster Turrets (4×4 & 5×5 Boss Emplacements)
1. **`Turret_GiantChargeBlaster`** & **`PlayerTurret_GiantChargeBlaster`** (`builtFor (4,4)`, visual span ~`4.4–4.8` cells):
   - Base: `Models/turret_gwd5_giant_base_charge.obj` (chunky octagonal/cross-buttressed ivory & dark-steel fortress plinth matching `GiantMechTurretBase_Charge.png`, glowing cyan energy channels, elevated armored turret ring).
   - Top: `Models/turret_gwd5_giant_top_charge.obj` (massive twin/multi-barrel heavy charge blaster battery matching `GiantMechTurret_Charge.png`, stepped armored breech, cooling ribs, glowing cyan coils).
2. **`Turret_GiantChargeInferno`** (`builtFor (4,4)`, visual span ~`4.4–4.8` cells):
   - Base: `Models/turret_gwd5_giant_base_inferno.obj` (matching `GiantMechTurretBase_Inferno.png`, heavy thermal heat-sink vents & orange-amber warning/fuel accents).
   - Top: `Models/turret_gwd5_giant_top_inferno.obj` (colossal siege inferno cannon matching `GiantMechTurret_Inferno.png`, wide thermal shroud, heavy mortar-bore muzzle, pressurized side fuel drums).
3. **`Turret_GiantAutoMortar`** & **`Turret_GiantAutoMortar_Script`** (`builtFor (5,5)`, visual span ~`5.5–6.0` cells):
   - Base: `Models/turret_gwd5_giant_base_mortar.obj` (massive `5×5` splayed armored bastion matching `GiantMechTurretBase.png`, recessed blast ring, ammo feed chutes).
   - Top: `Models/turret_gwd5_giant_top_mortar.obj` (colossal high-elevation siege auto-mortar matching `GiantMortarTurret.png`, twin heavy recoil cylinders, elevated breech & reinforced muzzle brake).

### Group B — Player Bespoke Artillery, Anti-Air & Specialized Mech Turrets (2×2 & 3×3)
4. **`PlayerTurret_EMPArtillery`** (`builtFor (3,3)`):
   - Base: `Models/turret_gwd5_emp_artillery_base.obj` (matching `EMPArtillery_base.png` — heavy stabilized 3×3 capacitor platform with outrigger legs and blue/cyan coil buses).
   - Top: `Models/turret_gwd5_emp_artillery_top.obj` (matching `EMPArtillery_Top.png` — long twin-rail heavy EMP railgun barrel with exposed magnetic accelerator rings & capacitor bank).
5. **`PlayerTurret_AntiAirMachineGun`** (`builtFor (2,2)`):
   - Base: `Models/turret_gwd5_aa_base.obj` (shared 2×2 high-angle swivel pedestal matching `AntiAirTurret_Base.png`).
   - Top: `Models/turret_gwd5_aa_mg_top.obj` (matching `AntiAirMachineGun.png` — elevated quad-barrel anti-air autocannon mount with dual side ammo drums & tracking radar dish).
6. **`PlayerTurret_AntiAirRocketPod`** (`builtFor (2,2)`):
   - Base: reuses `Models/turret_gwd5_aa_base.obj`.
   - Top: `Models/turret_gwd5_aa_rocket_top.obj` (matching `AntiAirRocketPod.png` — elevated quad-pod SAM/AA missile launcher rack with recessed warhead tubes & sensor head).
7. **`PlayerTurret_ChargeSleetTurret`** (`builtFor (2,2)`):
   - Base: `Models/turret_gwd5_mech_base_2x2.obj` (clean GWD5-authored 2×2 heavy mechanoid octagonal turret plinth).
   - Top: `Models/turret_gwd5_charge_sleet_top.obj` (matching `ChargeSleetTurret_Top.png` — wide multi-barrel scatter/sleet charge cannon with broad armored cowling & cyan emitter strip).
8. **`PlayerTurret_RailgunTurret`** (`builtFor (2,2)`):
   - Base: reuses `Models/turret_gwd5_mech_base_2x2.obj`.
   - Top: `Models/turret_gwd5_railgun_top.obj` (matching `RailgunTurret_Top.png` — sleek high-velocity twin-rail electromagnetic sniper turret).
9. **`PlayerTurret_ArcTurret`** (`builtFor (2,2)`):
   - Base: reuses `Models/turret_gwd5_mech_base_2x2.obj`.
   - Top: **reuses our approved `Models/turret_annihilator_arc.obj`!** (Verify its axis & scale match IsoRim `<topModel>` convention! If `turret_annihilator_arc.obj` needs a yaw/scale wrapper or offset, note `<topHeight>` or export a clean oriented `Models/turret_gwd5_arc_top.obj` derived from the same geometry — DO NOT overwrite `turret_annihilator_arc.obj`!).
10. **`Turret_LandingAutoMortar`** & **`PlayerTurret_LandingAutoMortar`** (`builtFor (2,2)`):
    - Base: `Models/turret_gwd5_landing_mortar_base.obj` (matching `MortarMechLarge_Base.png` — compact drop-deployed 2×2 armored mortar base with stabilizing blast spades).
    - Top: `Models/turret_gwd5_mech_mortar_top.obj` (crisp mechanoid auto-mortar tube & elevation cradle).
11. **`PlayerTurret_Broken`** (`builtFor (2,2)`):
    - `Models/turret_gwd5_broken.obj` (matching `BrokenTurret.png` — wrecked, scorched 2×2 turret base with shattered turret ring & slumped broken barrel).

### Group C — Player Replicated Vanilla-Style Mech Turrets & Shield Projectors (6 ThingDefs)
12. **`PlayerTurret_AutoMiniTurret`** (`builtFor (1,1)`): `Models/turret_gwd5_mech_base_1x1.obj` + `Models/turret_gwd5_mech_mini_top.obj` (compact ivory/dark-steel 1×1 mech mini-turret).
13. **`PlayerTurret_AutoChargeBlaster`** (`builtFor (2,2)`): reuses `Models/turret_gwd5_mech_base_2x2.obj` + `Models/turret_gwd5_mech_charge_top.obj` (heavy 2×2 ivory/cyan mechanoid charge blaster head).
14. **`PlayerTurret_AutoInferno`** (`builtFor (2,2)`): reuses `Models/turret_gwd5_mech_base_2x2.obj` + `Models/turret_gwd5_mech_inferno_top.obj` (heavy 2×2 ivory/orange mechanoid inferno cannon head).
15. **`PlayerTurret_AutoMortar`** (`builtFor (3,3)`): reuses `Models/turret_gwd5_mech_base_2x2.obj` (with `<builtFor>(2,2)</builtFor>` so IsoRim scales it to `3×3`, OR dedicated `3×3` `builtFor (3,3)` base!) + `Models/turret_gwd5_mech_mortar_top.obj`.
16. **`GD_FullAngelShieldProjector`**, **`GD_LowAngelShieldProjector`**, **`GD_AbilityShieldProjector`** (`builtFor (1,1)`):
    - `Models/shield_gwd5_high_angle.obj` (for `GD_FullAngelShieldProjector` & `GD_AbilityShieldProjector` — sleek domed ivory/dark-steel mechanoid shield emitter pylon with luminous cyan-blue core ring)
    - `Models/shield_gwd5_low_angle.obj` (for `GD_LowAngelShieldProjector` — matching sleek emitter pylon with warm amber-gold core ring & angled lateral projector fins so players tell high-angle vs low-angle shields apart at a glance!).

---

## Step 3: Verification & Visual Renders (MANDATORY)
Write `compose_batch7.py`, `verify_batch7.py`, and `report_batch7.py` under `.local/scripts/batch7/`:
1. **Staged XMLs**:
   - `.local/scripts/batch7/GWD5_Models_batch7.xml` (all 18 `<IsoRim.ModelDef>` with exact `<builtFor>`, `<topModel>`, `<topHeight>`, `<surfaceHeight>`!)
   - `.local/scripts/batch7/GWD5_Patches_batch7.xml` (all 18 Api 69 `<PatchOperationAdd>` binding `<thingDef>` + `<smoothShading>true</smoothShading>`)
2. **Automated Verification (`verify_batch7.py`)**:
   - Load every single OBJ via native IsoRim Api 82 `ObjLoader.Load(...)` (0 dropped tiny faces `1e-5`, 0 NaN/Inf, outward normals, grounded base `minY ≈ 0`).
   - Verify EVERY `<topModel>` sits cleanly on its base at `<topHeight>` and sweeps a full **360° yaw rotation (`0°, 45°, 90°, ..., 315°`) with ZERO BVH collision** against its base!
   - Verify every barrel forward axis matches IsoRim's verified `mech_turret_gun_chargeblaster.obj` axis!
3. **Render Contact Sheets** into `.local/renders/batch7/`:
   - `turrets_giant_comparison.png`: 2D sprites vs 3D Top / Side / Isometric Hero renders of `Turret_GiantChargeBlaster`, `Turret_GiantChargeInferno`, and `Turret_GiantAutoMortar`.
   - `turrets_player_heavy_comparison.png`: 2D sprites vs 3D Top / Side / Isometric Hero renders of `PlayerTurret_EMPArtillery`, `AntiAirMachineGun`, `AntiAirRocketPod`, `ChargeSleetTurret`, `RailgunTurret`, `ArcTurret`, `LandingAutoMortar`, and `BrokenTurret`.
   - `turrets_mech_and_shields.png`: 3D Top / Side / Isometric renders of `AutoMiniTurret`, `AutoChargeBlaster`, `AutoInferno`, `AutoMortar`, `HighAngleShield`, and `LowAngleShield`.
   - `turrets_scale_lineup.png`: 1:1 grid scale lineup comparing 1×1 Mini/Shield, 2×2 AA/Railgun/Arc, 3×3 EMP Artillery, 4×4 Giant Charge/Inferno, and 5×5 Giant Auto-Mortar!
4. **Visually inspect EVERY rendered PNG yourself** and iterate if any turret looks blocky, floating, misaligned, or unfaithful to its 2D sprite!

When done, report: exact file list, triangle counts per OBJ, 360° yaw clearance check results, Api 82 load test results, and paths to all rendered PNGs.
