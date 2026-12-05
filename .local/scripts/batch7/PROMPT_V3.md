# Batch 7 v3 Surgical Polish — Swept-Back Inferno Vents, Tight Railgun Gap & Combined All-Turrets + All-Buildings Scale Lineup

The user loved Batch 7 v2 and requested just **2 super-targeted micro-adjustments** plus **1 combined scale lineup**:

1. **Sweep the 4 Inferno Thermal Vents BACKWARD (`GiantChargeInferno` & scaled-down `AutoInferno`)**:
   - Look closely at `GiantMechTurret_Inferno.png`: the 4 dark-charcoal/dark-crimson-ringed thermal exhaust pods (just like RimWorld Diabolus / 炼狱魔王's rear vents!) are **SWEPT BACKWARD-OUTWARD** (pointing toward the rear `-X` flanks, ~`125°–140°` away from the barrel muzzle direction!), NOT pointing forward toward the muzzle!
   - Flip/re-angle all 4 thermal pods on BOTH `Models/turret_gwd5_giant_top_inferno.obj` AND its scaled-down `Models/turret_gwd5_mech_inferno_top.obj` so they clearly sweep **backward-outward** from the rear/mid breech flanks, matching `GiantMechTurret_Inferno.png` faithfully (keep 360° yaw collision clearance clean!).

2. **Narrow the Twin-Rail Gap on `RailgunTurret` (`Models/turret_gwd5_railgun_top.obj`)**:
   - Look at `RailgunTurret_Top.png` vs `ArcTurret`: in v2, `RailgunTurret`'s two rails were spaced wide apart like a U-fork, making it look too similar in silhouette to `ArcTurret`.
   - Pull the two parallel rails of `turret_gwd5_railgun_top.obj` **much closer together** to create a **tight, narrow, sleek central accelerator slit** (roughly 1/3 the v2 gap width, with crisp slim tapered rail tips matching `RailgunTurret_Top.png`!) so `RailgunTurret` reads unmistakably as a sleek precision electromagnetic sniper cannon, clearly distinct from `ArcTurret`'s wide forked prongs!

3. **Keep ALL other 21 OBJs in Batch 7 byte-identical to v2!** (Do NOT alter `GiantChargeBlaster`, `GiantAutoMortar`, `EMPArtillery`, `AA`, `ChargeSleet`, `ArcTurret`, `LandingAutoMortar`, `BrokenTurret`, `AutoMiniTurret`, `Broadshields`, or any bases!)

4. **Generate the Updated Combined All-Turrets + All-Buildings 1:1 World-Cell Scale Lineup**:
   - Re-run `verify_batch7.py` (Api 82 24/24, 136 yaw poses 0 collisions, 0 tiny faces) and regenerate `turrets_giant_comparison.png`, `turrets_player_heavy_comparison.png`, `turrets_mech_and_shields.png`, and `turrets_scale_lineup.png`.
   - **ALSO render `.local/renders/batch7/all_turrets_and_buildings_scale_lineup.png`**: a crisp, well-composed **1:1 RimWorld cell-grid showcase** (shared orthographic/isometric camera, exact native world scale, clean grid squares + clear labels) displaying **ALL updated Batch 7 turrets/shields AND ALL Batch 8 facilities/megastructures** (read `Models/bldg_gwd5_*.obj` READ-ONLY!) arranged cleanly in 2 tidy rows (e.g., Row 1: all turrets & broadshields from 1×1 to 5×5; Row 2: all facilities & megastructures from 1×1 Receiver/Mine/Server up to 5×5 Capsule/Psychic Marrays, 6×4 Aircraft Facility, and 11×10 Central Recharger — so every single building & turret in Phase 3 so far can be compared side-by-side at true 1:1 world scale!).
   - Visually inspect `turrets_giant_comparison.png`, `turrets_player_heavy_comparison.png`, `turrets_mech_and_shields.png`, and `all_turrets_and_buildings_scale_lineup.png` yourself before reporting back!
   - Do NOT touch `Defs/`, `Patches/`, `1.7/`, `Models/bldg_gwd5_*`, or run `git add`/`commit`.
