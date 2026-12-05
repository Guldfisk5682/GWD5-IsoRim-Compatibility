# Batch 10A Task — GWD5 Expansion Small & Medium Mechanoids (6 New + 6 Reuse/Derivative Bindings)

You are working inside `/home/txc_king/dev/GWD5-IsoRim-Compatability` on **Batch 10A** of **GWD5 IsoRim Compatibility**, adding 3D model support for **Glitterworld Destroyer 5 Expansion** (`qiuci.GD5.Expansion`, Workshop `3550578949`) on RimWorld 1.7 / IsoRim Waylith (Api 69+, tested against installed Api 82).

## STRICT CONCURRENCY ISOLATION RULES (NON-NEGOTIABLE)
Another Codex worker is running concurrently on Batch 10B (`Mech_Ergate`, `Mech_march`, `Mech_tyrant`). You MUST ONLY create/modify files in:
- `Models/exp_knight_*`, `Models/exp_phoenix_*`, `Models/exp_grenadier_*`, `Models/exp_hermit_*`, `Models/exp_bayonet_*`, `Models/exp_pit_truck*`, `Models/exp_weapon_*`, `Models/exp_notircopa*`
- `.local/scripts/batch10a/` (Python/Blender builders, `compose_batch10a.py`, `verify_batch10a.py`, `report_batch10a.py`, staged `GWD5_Expanded_Models_10a.xml`, staged `GWD5_Expanded_Patches_10a.xml`)
- `.local/renders/batch10a/`

**DO NOT touch** `Defs/`, `Patches/`, `1.7/`, `LoadFolders.xml`, `.local/scripts/runtime_merged/`, or any files belonging to Batch 1–9 or Batch 10B. **DO NOT run `git add` or `git commit`.**
**DO NOT modify** anything under `/home/txc_king/dev/MechModel/` or `/mnt/h/Steam/...` (strictly read-only).
Always invoke Blender as: `/home/txc_king/.local/bin/blender -b -t 4 --python-exit-code 1 -P ...`
Python with PIL: `/home/txc_king/.venvs/latticerun-vllm/bin/python`

---

## Step 1: Mandatory Ground-Truth Reading (Read-Only)
Before writing any geometry, inspect:
1. `/home/txc_king/dev/GWD5-IsoRim-Compatability/.local/docs/STYLE_BIBLE.md`, `.local/tools/iso_export.py`, `.local/tools/preview_render.py`
2. Read-only vanilla mechanoid builder templates in `/home/txc_king/dev/MechModel/.local/scripts/` (especially Legionary, Tesseron, Pikeman, Apocriton, Constructoid/Agrihand!) AND our approved Batch 1–3A scripts in `.local/scripts/batch1/`, `.local/scripts/batch2/`, `.local/scripts/batch3a/` so our proportions, smooth ivory-white vanilla mechanoid curvature, protruding convex optics, and `mechParts` articulation match 100%!
3. **GWD5 Expanded XMLs (Read-Only)** under `/mnt/h/Steam/steamapps/workshop/content/294100/3550578949/1.7/Cont/Defs/`:
   - `ThingDefs_Races/Races_Mechanoids_{KnightLegionary,PhoenixTesseron,GrenadierPikeman,March,PitTruck,BlackLancer,BlackLegionary,BlackScyther,BlackTesseron,BlackNotircopa,Notircopa}.xml`
   - `ThingDefs_Races/Races_ConstructionLegionHermitCrab.xml`
   - `ThingDefs_Misc/Weapons/{BuildingDestroyer,BlackCane,LegionWeapons}.xml`
4. **ALL 2D Reference Sprites (Read-Only)** under `/mnt/h/Steam/steamapps/workshop/content/294100/3550578949/Cont/Textures/`:
   - `KnightLegionary_{south,east,north}.png` (+ `Ancient` + check `*m.png` masks!)
   - `PhoenixTesseron_{south,east,north}.png` (+ `Ancient` + check masks!)
   - `GrenadierPikeman_{south,east,north}.png` (+ `Ancient` + check masks!)
   - `LegionHermitCrab_{south,east,north}.png` (+ `Ancient` + check masks!)
   - `BayonetHermitCrab_{south,east,north}.png` (+ `Ancient` + check masks!)
   - `QCWF_PitTruck_{south,east,north}.png` (+ check masks!)
   - `QCWF_B{Lancer,Legionary,Scyther,Tesseron,Apocriton}_{south,east,north}.png`
   - Weapon sprites: `Things/Rangeweapon/{QCWFNailgun,PhoenixImpact,BigSniper,QCWF_ChargeLanceCannon,QCWF_IceAge,NeedleGun,miaomiaogongju}.png`, `BlackCane.png`
   - **CRITICAL CHECK**: Check what `miaomiaogongju.png` is (invisible/tiny placeholder?) and check `IsoRim/Source/Mechs.cs` & `Models.cs` for how `<mechParts>` `<motion>weapon</motion>` or `<hideWeapon>` suppresses a floating 2D gun card when a mechanoid's weapon is integrated into its body (like `GrenadierPikeman`'s dorsal mortar & the Hermit Crabs' claws)!
   - Build a clean `.local/renders/batch10a/ref_sheet.png` showing South/East/North views of all 6 new mechanoids + weapons and inspect it visually before modeling!

---

## Step 2: Targets — Style, Poly Budget & Articulation

**Aesthetic Mandate**: Strictly honor our established **RimWorld Vanilla Mechanoid Style** — **smooth rounded ivory-white ceramic carapace (`#ECEBE4` / `#DAD8CE`), crisp dark-charcoal mechanical recesses & joints (`#2B2E33`), protruding convex glossy-black/colored optics, crisp beveled armor panel seams, ZERO over-decorated neon clutter!** Match every 2D sprite's exact silhouette and color accents (and add IsoRim `<factionMaterials>` where the sprite uses `CutoutWithOverlay` faction-painted panels!).

### Group 1 — 6 New Sculpted Mechanoids (with IsoRim `mechParts` articulation!)
1. **`Mech_KnightLegionary`（骑士机械盾螳，`drawSize 1.8`）**:
   - Upgraded vanilla Legionary hover-walker: smooth spherical dark lower hover-chassis with rounded ivory cowling & twin side thruster vents, broad layered curved ivory chest/shoulder pauldrons, iconic **horned/twin-eared armored knight helm** with **large protruding luminous cyan-blue central circular optic** + crisp visor recess!
   - Articulated `<mechParts>`: hover base, torso, head, weapon mount carrying bespoke **`QCWFNailgun`** (`Models/exp_weapon_nailgun.obj`, ~350 tris, waist-hugged grip matching our Batch 1/2 standard!).
   - Poly budget: `~2,400–3,200 tris`.
2. **`Mech_PhoenixTesseron`（凤凰机械耀螳，`drawSize 2.0`）**:
   - Upgraded vanilla Tesseron mono-wheel walker: dark sphere-wheel lower drive inside curved ivory fender, slim upright armored torso with **flared wing-like phoenix shoulder mantle**, rear twin slim vertical thermal/antenna spires, and **swept pointed-beak aerodynamic phoenix helmet** with sleek glowing red-orange side optic slits!
   - Articulated `<mechParts>`: wheel/base, torso, head, weapon mount carrying bespoke **`DeathRays`** (`Models/exp_weapon_deathrays.obj`, ~350 tris, Phoenix beam cannon).
   - Poly budget: `~2,400–3,200 tris`.
3. **`Mech_GrenadierPikeman`（掷弹机械蝎蝽，`drawSize 2.4`）**:
   - Upgraded vanilla Pikeman quadruped artillery walker: chunky smooth rounded ivory dome-shell carapace with recessed dark multi-optic cyclops face on the front, **4 sweeping curved armored sickle-legs** (`leg` motion parts grounded on `Y = 0`), and a **heavy elevated armored dorsal mortar tube** mounted cleanly on top of the carapace (matching `GrenadierPikeman_{south,east,north}.png`!)!
   - Verify weapon handling for `QCWF_HighExplosivesMortar` / `QCWF_AirburstMortar` (`miaomiaogongju` texture) so NO weird floating 2D gun card hovers beside it!
   - Poly budget: `~2,600–3,400 tris`.
4. **`Mech_LegionHermitCrab`（军团盾蟹，`drawSize 1.1`）** + **`QCWF_ConstructionLegionHermitCrab`** (reuses same model!):
   - Adorable, super-clean smooth **spiraled ivory-white shell** (layered curved nautilus/whelk whorls tapering gracefully to the back!), dark under-body tucked underneath, and **4 sharp beveled ivory-white armored shield-claws** clustered cleanly across the front/sides guarding its dark optic face (with articulated legs/claws grounded on `Y = 0`)!
   - Poly budget: `~2,000–2,800 tris`.
5. **`Mech_BayonetHermitCrab`（军团镰蟹，`drawSize 1.1`）**:
   - Shares the Hermit Crab proportion/skeleton, upgraded with a **layered spiked/armored overlapping petal-scale shell** culminating in a dark-steel rear apex spike, plus **sharper spiked bayonet shield-claws** matching `BayonetHermitCrab_{south,east,north}.png`!
   - Poly budget: `~2,200–3,000 tris`.
6. **`Mech_PitTruck`（采矿机，`drawSize 1.4`）**:
   - Compact industrial mechanoid mining hauler matching `QCWF_PitTruck_{south,east,north}.png`: **dark-charcoal dual crawler tracks** grounded on `Y = 0`, sleek sloped **ivory-white front bulldozer/scoop blade & cab nose** with forward light/sensor slot, and a **warm olive-brown / khaki-bronze boxy rear dump hopper bed** flanked by vertical dark-steel hydraulic dump struts!
   - Poly budget: `~1,600–2,400 tris`.

### Group 2 — Clean Zero-Duplication Reuse Bindings (6 Player/Variant Mechanoids + Bespoke Weapons)
In staged `GWD5_Expanded_Models_10a.xml` & `GWD5_Expanded_Patches_10a.xml`:
- Reuse our ALREADY-SHIPPED Batch 2 Black-Clad `Models/black_*` OBJs cleanly (same mod RootDir!) for:
  - `Mech_BlackScyther_player` → reuses Batch 2 Black Scyther rig (`scale` matching `drawSize 1.6`);
  - `Mech_BlackLancer_player` → reuses Batch 2 Black Lancer rig (`scale` matching `drawSize 1.6`, weapon slot supporting `QCWF_Gun_HighChargeLance`);
  - `Mech_BlackLegionary_player` → reuses Batch 2 Black Legionary rig (`scale` matching `drawSize 1.4`, weapon slot supporting `Gun_NeedleLauncher_Defence` / `QCWF_NailgunBlack`);
  - `Mech_BlackTesseron_player` → reuses Batch 2 Black Tesseron rig (`scale` matching `drawSize 1.4`, weapon slot supporting `QCWF_IceAge` — note in report if `NoirRenderExtras` should also recognize `Mech_BlackTesseron_player` for its 4 floating cannons!);
  - `Mech_BlackNotircopa`（黑衣欢愉魅蜂，`drawSize 3.0`）→ reuses Batch 2 Black Apocriton rig (`drawSize 3.0`!) + bespoke weapon `BigSniper` (`Models/exp_weapon_big_sniper.obj`, ~350 tris) & `QCWF_BlackCane` (reusing our approved `Models/black_apocriton_cane.obj`!).
- `Mech_Notircopa`（欢愉魅蜂，`drawSize 2.0`, uses vanilla `Apocriton` texture）→ build a clean lightweight ivory-white Apocriton-style hover-mech (`Models/exp_notircopa_*.obj`, `~2,000 tris`, referencing `/home/txc_king/dev/MechModel/.local/scripts/` Apocriton proportions read-only) so it has full 3D support without depending on IsoRim's private OBJs!
- Standalone weapon `ModelDef`s for `QCWFNailgun`, `DeathRays`, `BigSniper`, `QCWF_IceAge` (`Models/exp_weapon_ice_age.obj`, ~300 tris), `QCWF_Gun_HighChargeLance` (reusing Batch 2 `weapon_high_charge_lance.obj`), `QCWF_NailgunBlack` (reusing Batch 2 `weapon_needle_launcher_defence.obj`), and `QCWF_BlackCane` (reusing Batch 2 `black_apocriton_cane.obj`).

---

## Step 3: Automated Verification & Visual Inspection (MANDATORY)
Write `compose_batch10a.py`, `verify_batch10a.py`, and `report_batch10a.py` under `.local/scripts/batch10a/`:
1. **Mesh & Api 82 Verification**:
   - Load every single OBJ via native IsoRim Api 82 `ObjLoader.Load(...)` (0 dropped tiny faces `1e-5`, 0 NaN/Inf, outward normals, grounded on `Y = 0`, 0 unintended severe BVH overlaps across `mechParts`).
   - Validate staged `GWD5_Expanded_Models_10a.xml` & `GWD5_Expanded_Patches_10a.xml` are well-formed with zero duplicate `defName` / `thingDef` against `Defs/GWD5_Models.xml`.
2. **Render Contact Sheets** into `.local/renders/batch10a/`:
   - `exp10a_walkers_comparison.png`: 2D South/East/North sprites vs 3D Front / Side / Back / Isometric Hero renders of **`Mech_KnightLegionary`**, **`Mech_PhoenixTesseron`**, and **`Mech_GrenadierPikeman`**.
   - `exp10a_crabs_truck_comparison.png`: 2D South/East/North sprites vs 3D Front / Side / Back / Isometric Hero renders of **`Mech_LegionHermitCrab`**, **`Mech_BayonetHermitCrab`**, and **`Mech_PitTruck`**.
   - `exp10a_weapons_and_notircopa.png`: Showcase of `Mech_Notircopa` + bespoke weapons (`QCWFNailgun`, `DeathRays`, `BigSniper`, `QCWF_IceAge`) vs their 2D sprites.
   - `exp10a_scale_lineup.png`: 1:1 grid lineup of all 6 new Batch 10A mechanoids next to a `1×1` colonist and vanilla Lancer/Scyther scale reference!
3. **Visually inspect EVERY rendered PNG yourself** and refine before finishing!

When done, report: exact file list, triangle counts per mechanoid/weapon, Api 82 load & BVH check results, any runtime notes (e.g., `Mech_BlackTesseron_player` floating cannons / `GrenadierPikeman` dual mortar weapon guard), and paths to all review PNGs.
