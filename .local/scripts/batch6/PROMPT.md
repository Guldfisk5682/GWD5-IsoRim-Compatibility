# Batch 6 Task — Phase 2 Apparel (`Apparel_GD_BlackHat`, `Apparel_GD_BlackWindbreaker` × 5 Body Types, `GD_PolarizedLight`)

You are working inside `/home/txc_king/dev/GWD5-IsoRim-Compatability` on **Batch 6** of the **GWD5 IsoRim Compatibility** 3D model pack for RimWorld 1.7 / IsoRim Waylith (Api 69+, tested against installed Api 82).

## STRICT CONCURRENCY ISOLATION RULES (NON-NEGOTIABLE)
Another Codex worker is running concurrently on Batch 5 (`Mech_Annihilator`). You MUST ONLY create/modify files in:
- `Models/apparel_gd_*`
- `.local/scripts/batch6/` (all Python/Blender builders, verification scripts, staged XML `GWD5_Apparel_batch6.xml`)
- `.local/renders/batch6/`

**DO NOT touch** `Defs/GWD5_Models.xml`, `Patches/GWD5_Models.xml`, `1.7/Assemblies/`, `.local/scripts/runtime_merged/`, or any files belonging to Batch 1–5. **DO NOT run `git commit` or `git add`.**
**DO NOT modify** anything under `/home/txc_king/dev/MechModel/` or `/mnt/h/Steam/...` (strictly read-only).
Always invoke Blender as: `/home/txc_king/.local/bin/blender -b -t 4 --python-exit-code 1 -P ...`
Python with PIL: `/home/txc_king/.venvs/latticerun-vllm/bin/python`

---

## Step 1: Mandatory Ground-Truth Reading (Read-Only)
Before writing any code, inspect:
1. `/home/txc_king/dev/GWD5-IsoRim-Compatability/.local/docs/STYLE_BIBLE.md`
2. `/home/txc_king/dev/GWD5-IsoRim-Compatability/.local/tools/iso_export.py` and `preview_render.py`
3. `/home/txc_king/dev/GWD5-IsoRim-Compatability/.local/scripts/batch2/noir_apparel_kit.py` (reference only — see our established noir hat/coat style)
4. IsoRim 1.7 Apparel & WornGear system (read-only):
   - `/mnt/h/Steam/steamapps/workshop/content/294100/3819577715/Docs/Api.md` (especially Part 3 Apparel Models, WornGear, and `stuff` material tinting rules!)
   - `/mnt/h/Steam/steamapps/workshop/content/294100/3819577715/Source/ApparelModels.cs`
   - `/mnt/h/Steam/steamapps/workshop/content/294100/3819577715/Source/WornGear.cs`
   - `/mnt/h/Steam/steamapps/workshop/content/294100/3819577715/Source/People.cs` (verify how `People.Dress` handles an apparel like `Apparel_GD_BlackWindbreaker` that covers `OnSkin + Middle + Shell` layers! Check whether `ApparelModelDef` `<slot>Body</slot>` replaces `coat`/`upper` cleanly on ALL 5 body types without leaving gaps or floating arms!)
   - `/mnt/h/Steam/steamapps/workshop/content/294100/3819577715/Defs/ApparelStyles.xml` and `Defs/WornGear.xml`
5. Load & measure IsoRim's ACTUAL official human reference meshes (read-only) in `/mnt/h/Steam/steamapps/workshop/content/294100/3819577715/Models/`:
   - `person_head.obj`, `person_hat_bowler_hat.obj`
   - `person_male_upper.obj`, `person_female_upper.obj`, `person_thin_upper.obj`, `person_fat_upper.obj`, `person_hulk_upper.obj`
   - `person_male_lower.obj`, `person_female_lower.obj`, `person_thin_lower.obj`, `person_fat_lower.obj`, `person_hulk_lower.obj` (check exact filenames in `Models/`)
   - `person_male_duster.obj`, `person_female_duster.obj`, `person_thin_duster.obj`, `person_fat_duster.obj`, `person_hulk_duster.obj`
   - `person_belt_shield.obj`
   - **CRITICAL**: Measure exact bounding boxes, forward axis (`+Z` vs `-Z`!), shoulder/chest/waist/arm cross-sections, material names, and clearances of EVERY single reference OBJ!
6. GWD5 Apparel XML & ALL 2D reference textures (read-only):
   - `/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/1.7/Biotech/Defs/ThingDefs_Misc/Apparel_Mechanitor.xml`
   - `/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/1.7/Biotech/Defs/ThingDefs_Misc/Apparel_Mech.xml`
   - `/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/Cont/Textures/Apparel/GD_BlackHat{,_south,_east,_north}.png`
   - `/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/Cont/Textures/Apparel/GD_BlackWindbreaker{,_Male_south,_Male_east,_Male_north,_Female_south,_Thin_south,_Fat_south,_Hulk_south}.png`
   - `/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/Cont/Textures/Apparel/Backlight_Male_{south,east,north}.png`
   - `/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/Cont/Textures/PolarizedLight.png`

---

## Step 2: Targets, Multi-Body-Type Fitting & Aesthetic Requirements

Deliver **3 GWD5 Base Apparel items** engineered for **100% compatibility across ALL IsoRim human body types (`Male`, `Female`, `Thin`, `Fat`, `Hulk`, plus automatic `Child` scaling via IsoRim `BodyScales`)**:

### 1. `Apparel_GD_BlackHat`（流浪者的礼帽）
- **Binding**: `<IsoRim.ApparelModelDef>` (`<apparel>Apparel_GD_BlackHat</apparel>`, `<slot>Head</slot>`).
- **File**: `Models/apparel_gd_black_hat.obj` (+ `.mtl`, target `~450–700 tris`).
- **Fit**: Modeled directly in `person_head.obj`'s coordinate space, referencing `person_hat_bowler_hat.obj` for exact crown seating, brim height (clears eyes/face cleanly!), and inner cavity clearance so zero scalp or face vertices poke through on any head type or child scale.
- **2D Art Fidelity (`GD_BlackHat_{south,east,north}.png`)**:
  - **Jauntily tilted (`~10–12°` roll)** matte charcoal-black fedora/bowler-hybrid crown with smoothly flared wide brim (NOT flat/stiff — follow the graceful slightly upturned brim silhouette of the 2D art!);
  - **Crisp pale silver-grey hatband** wrapping cleanly around the base of the crown;
  - **Raised round silver-metallic medallion/button pin** mounted on the side of the hatband matching the 2D south/east views!
  - **Material rule**: `Apparel_GD_BlackHat` is crafted from fixed `Cloth` (NOT `MadeFromStuff`), so use fixed matte charcoal-black (`#222428` / `#2A2D32`) + pale silver-grey (`#C5C9CE`) + bright brushed silver (`#DCE0E6`) materials — check `ApparelModels.cs` to ensure IsoRim preserves our fixed charcoal/silver palette (i.e. do NOT name them `stuff*` unless `CompColorable`/dyeing is intended; verify how IsoRim handles non-stuff materials!).

### 2. `Apparel_GD_BlackWindbreaker`（流浪者的风衣）
- **Binding**: `<IsoRim.ApparelModelDef>` (`<apparel>Apparel_GD_BlackWindbreaker</apparel>`, `<slot>Body</slot>`, `<under>Hidden</under>`) with **ALL 5 `<bodyModels>`**:
  - `<male>Models/apparel_gd_black_windbreaker_male.obj</male>`
  - `<female>Models/apparel_gd_black_windbreaker_female.obj</female>`
  - `<thin>Models/apparel_gd_black_windbreaker_thin.obj</thin>`
  - `<fat>Models/apparel_gd_black_windbreaker_fat.obj</fat>`
  - `<hulk>Models/apparel_gd_black_windbreaker_hulk.obj</hulk>`
  - Plus fallback `<model>Models/apparel_gd_black_windbreaker_male.obj</model>`.
  - Target `~1,100–1,600 tris` per body variant.
- **Multi-Body-Type Fitting Strategy (CRITICAL)**:
  - DO NOT blindly scale one mesh across all 5 bodies!
  - For each of the 5 builds (`male`, `female`, `thin`, `fat`, `hulk`), directly load IsoRim's `person_<build>_upper.obj` and `person_<build>_duster.obj` inside Blender/Python to extract exact per-height cross-section contours (neck collar, shoulder width & slope, chest depth, waist/belly profile — especially `fat` belly protrusion, `hulk` massive shoulders/chest, `female` hourglass taper, `thin` slender frame — and sleeve/arm envelope if arms are part of `upper`!).
  - Build a clean parametric tailoring generator (`.local/scripts/batch6/build_windbreaker.py`) that sculpts the gothic ranger cloak-windbreaker **directly around each build's exact `person_<build>_upper.obj` + `person_<build>_duster.obj` envelope**, maintaining a crisp positive clearance margin (`>= 0.008` world units) everywhere so **ZERO body vertices poke through** on any of the 5 builds while keeping each build's unmistakable silhouette!
  - Check `People.cs` carefully: since `Apparel_GD_BlackWindbreaker` covers `OnSkin + Middle + Shell`, verify whether IsoRim still draws the bare arms/legs or draws our `Body` model as the `coat` over `upper` — make sure sleeves/shoulders/neck/hem align seamlessly with `person_<build>_upper.obj` and `person_<build>_lower.obj`!
- **2D Art Fidelity (`GD_BlackWindbreaker_*_{south,east,north}.png` + `Backlight_*_north.png`)**:
  - **Dramatic high flared double collar / raised lapels** framing the neck with **crisp pale silver-grey edge piping**;
  - **Layered pointed shoulder-mantle / capelet flaps** draping over upper chest & shoulders, adorned with **sculpted raised silver-white baroque scroll/feather filigree** along the front capelet edges (matching the bright glowing silver embroidery on the 2D chest!);
  - **Open vertical front slit** edged with vertical **silver-grey trim piping**, revealing a sculpted **dark charcoal cross-laced inner vest/tunic** inside the opening;
  - **Flared A-line long coat skirt** hanging gracefully over the lower torso/hips with a subtle darker horizontal trim band near the hem and a sculpted **textured charcoal-grey brocade inner lining** visible where the lower front flaps flare apart;
  - **Back view (`_north.png` + `Backlight_Male_north.png`)**: smooth sweeping black cape-back with a **sculpted glowing silver-white gothic wing/scroll emblem (`Backlight`)** cleanly embossed on the upper-mid back (raised `~0.004–0.006` off the back surface with bright luminous silver-white material so it reads unmistakably from rear & isometric angles!).

### 3. `GD_PolarizedLight`（偏振光护盾腰带）
- **Binding**: `<IsoRim.WornGearDef>` (`<apparel>GD_PolarizedLight</apparel>`, `<mount>belt</mount>`).
  - Verify in `ApparelModels.cs` vs `WornGear.cs` whether `WornGearDef` is the cleanest native path (yes! `WornGear.Place()` automatically measures the outermost waist of `lower / upper / mid / coat / legArmour / overCoat` and scales X & Z horizontally from `BeltHalfWidth = 0.19f`, `BeltHalfDepth = 0.132f` while keeping height Y unstretched!). Also check if `ApparelModelDef` `<slot>Belt</slot><mount>belt</mount>` uses the exact same `WornGear.Place` logic — choose whichever is officially recommended in `Docs/Api.md` (and verify it loads in IsoRim Api 82!).
- **File**: `Models/apparel_gd_polarized_light.obj` (+ `.mtl`, target `~450–650 tris`).
- **Fit**: Inner belt ring built to exact IsoRim `WornGear` specification (half-width `0.19`, half-depth `0.132`, waist height `Y` matching `person_belt_shield.obj`, exact forward axis matching `person_belt_shield.obj`!).
- **2D Art Fidelity (`PolarizedLight.png`)**:
  - Sleek **dark slate-grey curved waist strap** encircling the waist (`0.19 × 0.132` inner ellipse);
  - **3 prominent chunky chamfered octagonal silver-white armored shield emitter pods** mounted side-by-side across the front/antero-lateral waist arc (with crisp chamfered top/bottom facets and recessed mid-body groove);
  - **3 parallel glowing pale-gold/yellow energy conduit rails** (`#E8DC4A`) bridging horizontally across and between the 3 pods, clearly visible from front and isometric views!

---

## Step 3: Automated Clearance Verification & 5-Body-Type Visual Inspection (MANDATORY)
Write `.local/scripts/batch6/verify_batch6.py` and `report_batch6.py` to verify AND render:
1. **Geometric Fit & Hygiene Audit (`verify_batch6.py`)**:
   - Check 0 NaN/Inf, 0 outward-normal errors, 0 tiny faces dropped by IsoRim `ObjLoader` (`1e-5` area threshold), triangle counts within budget.
   - **Per-Body-Type Poke-Through Test**: For EVERY build (`male`, `female`, `thin`, `fat`, `hulk`), verify mathematically against IsoRim's `person_<build>_upper.obj` that torso vertices do NOT poke through the windbreaker exterior (report exact min clearance & any protruding vertices = 0!).
   - **Hat Fit Test**: Verify `apparel_gd_black_hat.obj` against `person_head.obj` (clears scalp, clears eye line, aligns with `person_hat_bowler_hat.obj` elevation).
   - **Belt Auto-Fit Simulation Test**: Apply IsoRim's exact `WornGear.Place()` formula (`sx = (waist.x + 0.006) / 0.19`, `sz = (waist.y + 0.006) / 0.132`) over BOTH bare `person_<build>_upper` AND `apparel_gd_black_windbreaker_<build>` for all 5 builds, verifying zero clipping on all 10 combinations!
   - Validate `.local/scripts/batch6/GWD5_Apparel_batch6.xml` is well-formed XML matching IsoRim Api 82 schema (`ApparelModelDef` / `WornGearDef`).
2. **Render Contact Sheets** into `.local/renders/batch6/`:
   - `apparel_hat_belt_comparison.png`: 2D `GD_BlackHat` & `PolarizedLight` vs 3D close-up multi-angle renders (standalone + worn on `person_head` / `person_male_upper`).
   - `apparel_windbreaker_comparison.png`: 2D `GD_BlackWindbreaker_Male_{south,east,north}` + `Backlight_Male_north` vs 3D Front / Side / Back / Isometric renders of the Male windbreaker on IsoRim's Male body.
   - `apparel_all_bodies_fit.png`: **Full 5-Body-Type Lineup (`Male`, `Female`, `Thin`, `Fat`, `Hulk`)** — each IsoRim body (`upper + lower + head`) dressed in the complete ensemble (**`BlackHat` + `BlackWindbreaker_<build>` + `PolarizedLight` belt transformed by exact `WornGear.Place()`**) rendered in **Front, Back, Side, and Isometric** views!
   - `apparel_over_vanilla_check.png`: Quick sanity render showing `BlackHat` alone on a bare head and `PolarizedLight` belt fitted on a bare `Male` + `Fat` + `Hulk` body (without windbreaker) to prove standalone wear also looks crisp!
3. **Visually inspect EVERY rendered PNG yourself** (self-critique!). If collars look blocky, filigree is invisible/blurry, windbreaker clips arms/belly on Fat/Hulk, or hat floats/tilts awkwardly, iterate and refine BEFORE finishing.

When done, report: exact file list, triangle counts per OBJ, per-body-type clearance metrics, `GWD5_Apparel_batch6.xml` binding summary, and paths to all rendered PNGs.
