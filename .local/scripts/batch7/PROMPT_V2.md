# Batch 7 v2 Refinement — Strict Vanilla Mech Pale Grey-White Palette, Heavy Barrels, True Cannon EMPArtillery & 2D-Faithful Broadshields

The user inspected Batch 7 v1 and praised the Anti-Air turrets and player turret forms, but gave **7 crystal-clear art-direction corrections** because v1 strayed too far from RimWorld/GWD5's 2D art style (especially overusing bright neon-cyan/neon-orange highlights):

Keep strict concurrency isolation (ONLY touch `Models/turret_gwd5_*`, `Models/shield_gwd5_*`, `.local/scripts/batch7/`, `.local/renders/batch7/`; DO NOT touch `Defs/`, `Patches/`, `1.7/`, `runtime_merged/`, or Batch 8; DO NOT run `git add`/`commit`).

## Required Fixes (ALL 7 MUST BE APPLIED)

1. **Unify Art Style to Vanilla Mechanoid Pale Grey-White & Strip Redundant Neon Glows (ALL 24 OBJs)**:
   - Match RimWorld's vanilla mechanoid palette & GWD5's 2D sprites faithfully: **matte pale warm grey-white / light olive-ivory (`#D8D6CC`, `#C4C2B6`, `#AAA79A`)**, matte industrial gunmetal/slate (`#52565C`, `#36393E`), and warm muted bronze-taupe (`#8E7F70`, `#73665A`) where the 2D art uses it!
   - **REMOVE ALL UNREQUESTED NEON-CYAN (`#1CE8FF`) AND NEON-ORANGE GLOWING CORNER PADS / LIGHT BARS!** Look at `GiantMechTurretBase.png`, `GiantMechTurretBase_Charge.png`, `GiantMechTurretBase_Inferno.png`, `AntiAirTurret_Base.png`, `EMPArtillery_base.png`, `MortarMechLarge_Base.png`: NONE of them have bright glowing cyan/orange corner squares or glowing neon trim strips! Replace those with subtle, matte 2D-faithful beveled recesses / small muted markings only where they exist in the 2D sprite!

2. **Make `GiantAutoMortar` & `GiantChargeInferno` Barrels MUCH Thicker & Chunkier (Especially the Mortar!)**:
   - **`turret_gwd5_giant_top_mortar.obj`**: Look directly at `GiantMortarTurret.png`! In 2D it is a **MASSIVE, SHORT, ULTRA-THICK OCTAGONAL SIEGE MORTAR BARREL** with a giant dark circular bore, thick chamfered octagonal pale olive-grey armor shroud, and twin sleek grey side recoil cylinders — **make the barrel ~1.8–2.2× thicker/beefier in diameter** so it dominates the 5×5 bastion as a true colossal siege mortar (NOT a thin pipe!).
   - **`turret_gwd5_giant_top_inferno.obj`**: Look directly at `GiantMechTurret_Inferno.png`! Make the main gunmetal barrel **~1.5× thicker and wider** with crisp recessed dorsal cooling slits, wrapped in the broad matte pale-taupe/grey-white hexagonal breech jacket; replace the floating neon-orange-striped boxes with **4 angled dark-charcoal side thermal coil cylinders with muted dark crimson-red ribs** tucked cleanly into the breech flanks!
   - **`turret_gwd5_giant_top_charge.obj`**: Match `GiantMechTurret_Charge.png` — broad faceted pale warm-taupe/grey-ivory housing, circular lateral capacitor drums, dark cooling vent louvers, twin tapered shrouds, and a **muted pale ice-grey (`#A8B8C0`)** central emitter rod (NO blazing neon cyan!).

3. **Rebuild `PlayerTurret_EMPArtillery` as a TRUE Single-Barrel Artillery Cannon (NOT an Energy Railgun!)**:
   - Look directly at `EMPArtillery_Top.png` & `EMPArtillery_base.png`!
   - **Completely replace** v1's twin-pronged glowing cyan railgun with a **SOLID, HEAVY SINGLE ARTILLERY CANNON BARREL** (thick rounded/octagonal matte slate-gunmetal cannon barrel with **3 dark recessed rectangular cooling slots** on top and dark navy side trim bands) emerging from a wide stepped **muted slate-navy/steel** armored breech box with dark rear louver vents and the subtle **pale ice-blue cross-dagger crest** on top — **ZERO neon cyan rails or glowing cyan pods!**
   - Clean up `turret_gwd5_emp_artillery_base.obj` to match `EMPArtillery_base.png` (clean matte slate-navy square bastion with raised corner blocks, NO neon cyan edge strips).

4. **Unify Anti-Air Turrets (`AntiAirMachineGun` & `AntiAirRocketPod`) Palette Without Changing Their Great Geometry**:
   - The user explicitly praised both AA turret designs! Keep their crisp silhouettes, quad elevated barrels / quad rocket pods, and triangular 3-footed pedestal — ONLY unify their colors to match `AntiAirTurret_Base.png`, `AntiAirMachineGun.png`, `AntiAirRocketPod.png` (matte pale warm grey-ivory / light olive-tan base & housing, muted dark brick-red drum covers on the MG, matte pale grey-tan launcher boxes on the Rocket Pod, **ZERO neon cyan LEDs**!).

5. **Unify Player Specialist Turrets (`ChargeSleetTurret`, `RailgunTurret`, `ArcTurret`, `LandingAutoMortar`, `BrokenTurret`)**:
   - Keep their good silhouettes and refine their palettes strictly to their 2D art:
     - `turret_gwd5_mech_base_2x2.obj`: clean vanilla mechanoid pale warm grey-white octagonal turret plinth with matte dark-charcoal collar & subtle rivets (NO glowing cyan back lights!).
     - `ChargeSleetTurret_Top.png` & `RailgunTurret_Top.png`: warm muted taupe-grey / pale grey-white body matching the 2D art, with only a **subtle thin pale ice-blue (`#9DB6C4`)** recessed barrel channel (NO huge blazing neon-cyan bricks!).
     - `ArcTurret` & `BrokenTurret` & `LandingAutoMortar`: clean matte pale grey-white/olive-taupe bases matching `MortarMechLarge_Base.png` & `BrokenTurret.png` (subtle tiny muted orange dots on `LandingAutoMortar` base where 2D shows 4 tiny dots; zero neon).

6. **Directly Scale-Down & Simplify the Upgraded Giant Turrets for `AutoChargeBlaster`, `AutoInferno`, `AutoMortar` & `LandingAutoMortar` Top**:
   - Follow the user's exact instruction: generate `turret_gwd5_mech_charge_top.obj`, `turret_gwd5_mech_inferno_top.obj`, and `turret_gwd5_mech_mortar_top.obj` directly from our upgraded chunky Giant Charge / Giant Inferno / Giant Mortar turret builders (scaled down cleanly to `2×2` / `3×3` proportions with slightly simplified micro-detail & lower triangle count) so the small and giant mechanoid turrets share 100% cohesive RimWorld vanilla DNA!
   - Also unify `AutoMiniTurret` (`1×1`) to matte pale grey-white + dark gunmetal (remove the bright cyan glowing top block!).

7. **Rebuild Shield Projectors (`shield_gwd5_high_angle.obj` & `shield_gwd5_low_angle.obj`) Faithful to Vanilla 2D `BroadshieldProjector`**:
   - Match vanilla RimWorld `BroadshieldProjector` / IsoRim `broadshield_projector.obj` (`~0.68 × 0.47 × 0.71` cells — low, compact, squat!):
   - Sculpt a **low, compact, rounded pale grey-white cylindrical/domed mechanical projector hub** (`H ≈ 0.45–0.50` cells, NOT a tall `0.95`-cell snowman with giant neon prongs!) with a matte dark-charcoal armored collar, top circular metallic emitter cap, and subtle low-profile side stabilizer lugs — differentiating High-Angle (`GD_FullAngelShieldProjector` / `GD_AbilityShieldProjector`) vs Low-Angle (`GD_LowAngelShieldProjector`) cleanly via a **subtle recessed muted pale-blue vs muted warm-amber indicator band** around the emitter cap!

Re-run `compose_batch7.py`, `verify_batch7.py` (Api 82 load 24/24, 360° yaw zero BVH collisions, 0 tiny faces), and regenerate all 4 review sheets under `.local/renders/batch7/`. Visually inspect every updated sheet yourself against the 2D sprites on the left before reporting back!
